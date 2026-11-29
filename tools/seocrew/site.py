"""Site geneli denetim: robots.txt, sitemap, host birleştirme, TLS, güvenlik
başlıkları, hata sayfaları, DNS ve test alt alan adları.
"""
from __future__ import annotations

import datetime as dt
import gzip
import secrets
import socket
import ssl
import urllib.parse
import xml.etree.ElementTree as ET
from collections import Counter

from . import ag, robots

SITEMAP_YOLLARI = ("/sitemap.xml", "/sitemap_index.xml", "/wp-sitemap.xml", "/sitemap-index.xml")
TEST_ALT_ALANLARI = ("test", "dev", "staging", "beta", "demo")


def _kok(url: str) -> tuple[str, str]:
    p = urllib.parse.urlsplit(url)
    return f"{p.scheme}://{p.netloc}", p.netloc.lower()


# ---------------------------------------------------------------- robots.txt
def robots_denetle(kok: str, ornek_yollar: list[str]) -> dict:
    y = ag.getir(kok + "/robots.txt")
    sonuc: dict = {"url": kok + "/robots.txt", "durum": y.get("durum"), "hata": y.get("hata"),
                   "zincir": y.get("zincir"), "bulgular": []}
    b = sonuc["bulgular"]
    if y.get("hata"):
        b.append(("A02.2", "kritik", "robots_erisilemedi", f"robots.txt alınamadı: {y['hata']}"))
        return sonuc
    durum = y["durum"]
    if durum >= 500 or durum == 429:
        b.append(("A02.1", "kritik", "robots_sunucu_hatasi",
                  f"robots.txt {durum} döndü; Google ilk 12 saat taramayı durdurur"))
        return sonuc
    if durum == 404:
        b.append(("A01.3", "bilgi", "robots_yok", "robots.txt yok (404); her şey taramaya açık sayılır"))
        sonuc["ayrik"] = robots.ayristir("")
        return sonuc
    if durum >= 400:
        b.append(("A01.1", "yuksek", "robots_4xx", f"robots.txt {durum} döndü"))
        return sonuc
    metin, _ = ag.metne_cevir(y["govde"], y["basliklar"].get("content-type", ""))
    tip = y["basliklar"].get("content-type", "")
    sonuc.update({"icerik_tipi": tip, "bayt": len(y["govde"]), "metin": metin[:20000]})
    ayrik = robots.ayristir(metin)
    sonuc["ayrik"] = ayrik
    son_host = urllib.parse.urlsplit(y["son_url"]).netloc.lower()
    if son_host != urllib.parse.urlsplit(kok).netloc.lower():
        b.append(("A01.10", "bilgi", "robots_baska_host",
                  f"robots.txt {son_host} adresine yönleniyor; kurallar oradan okunur"))
    if "<html" in metin[:2000].lower() or not ayrik["gruplar"]:
        if "<html" in metin[:2000].lower():
            b.append(("A01.9", "kritik", "robots_html",
                      "robots.txt bir HTML sayfası döndürüyor; robots.txt yok sayılır"))
        else:
            b.append(("A01.8", "orta", "robots_grup_yok", "robots.txt içinde User-agent grubu yok"))
    if "text/plain" not in tip.lower():
        b.append(("A01.5", "dusuk", "robots_icerik_tipi", f"robots.txt içerik tipi text/plain değil ({tip})"))
    if len(y["govde"]) > 500 * 1024:
        b.append(("A01.6", "yuksek", "robots_buyuk", "robots.txt 500 KiB'ı aşıyor; fazlası okunmaz"))
    if ayrik["taninmayan"]:
        b.append(("A01.8", "dusuk", "robots_taninmayan_satir",
                  f"Tanınmayan satırlar: {ayrik['taninmayan'][:5]}"))
    if any(d.startswith("noindex") for d in ayrik["diger"]):
        b.append(("A03.9", "orta", "robots_noindex", "robots.txt içinde Noindex satırı (desteklenmiyor)"))
    if not ayrik["sitemapler"]:
        b.append(("A04.1", "orta", "robots_sitemap_yok", "robots.txt içinde Sitemap satırı yok"))
    tablo = robots.matris(ayrik, ornek_yollar)
    sonuc["matris"] = tablo
    engelli_arama = [s for s in tablo if not s["izinli"] and s["tur"] == "arama"]
    if any(s["yol"] == "/" for s in engelli_arama):
        b.append(("A03.2", "kritik", "ana_sayfa_engelli",
                  f"Ana sayfa şu arama botlarına kapalı: {sorted({s['bot'] for s in engelli_arama if s['yol'] == '/'})}"))
    elif engelli_arama:
        b.append(("A03.3", "kritik", "onemli_yol_engelli",
                  f"Engelli yol / bot: {[(s['yol'], s['bot'], s['kural']) for s in engelli_arama][:8]}"))
    engelli_ai_arama = sorted({s["bot"] for s in tablo
                               if not s["izinli"] and s["tur"] == "ai-arama" and s["yol"] == "/"})
    if engelli_ai_arama:
        b.append(("A09", "yuksek", "ai_arama_botu_engelli",
                  f"Yapay zekâ arama botları engelli: {engelli_ai_arama}"))
    engelli_egitim = sorted({s["bot"] for s in tablo
                             if not s["izinli"] and s["tur"] == "ai-egitim" and s["yol"] == "/"})
    if engelli_egitim:
        b.append(("A10", "bilgi", "ai_egitim_botu_engelli", f"Eğitim botları engelli: {engelli_egitim}"))
    return sonuc


# ------------------------------------------------------------------- sitemap
def _xml_oku(govde: bytes) -> ET.Element:
    if govde[:2] == b"\x1f\x8b":
        govde = gzip.decompress(govde)
    return ET.fromstring(govde)


def _yerel(etiket: str) -> str:
    return etiket.rsplit("}", 1)[-1].lower()


def sitemap_denetle(kok: str, robots_sitemapleri: list[str], *, azami_alt: int = 30,
                    ornek: int = 20) -> dict:
    host = urllib.parse.urlsplit(kok).netloc.lower().removeprefix("www.")
    sonuc: dict = {"dosyalar": [], "bulgular": [], "url_sayisi": 0, "ornek_urller": [],
                   "tum_urller": [], "kaynak": None}
    b = sonuc["bulgular"]
    kuyruk: list[tuple[str, str | None]] = []
    # Önce robots.txt'de beyan edilenler; hiçbiri çalışmıyorsa bilinen yollar denenir.
    for aday in dict.fromkeys(robots_sitemapleri):
        y = ag.getir(aday)
        if y.get("hata") or y.get("durum") != 200:
            b.append(("A04.3", "yuksek", "robots_sitemap_olu",
                      f"robots.txt'deki sitemap çalışmıyor: {aday} ({y.get('durum') or y.get('hata')})"))
            continue
        kuyruk.append((y["son_url"], None))
        sonuc["kaynak"] = "robots.txt"
    if not kuyruk:
        for yol in SITEMAP_YOLLARI:
            y = ag.getir(kok + yol)
            if not y.get("hata") and y.get("durum") == 200 and b"<" in y["govde"][:200]:
                kuyruk.append((y["son_url"], None))
                sonuc["kaynak"] = f"bilinen yol ({yol})"
                break
    islenen: set[str] = set()
    tum: list[str] = []
    lastmodlar: list[str] = []
    alt_sayac = 0
    while kuyruk:
        adres, ust = kuyruk.pop(0)
        if adres in islenen:
            continue
        islenen.add(adres)
        y = ag.getir(adres)
        kayit = {"url": adres, "ust": ust, "durum": y.get("durum")}
        sonuc["dosyalar"].append(kayit)
        if y.get("hata") or y.get("durum") != 200:
            kayit["hata"] = y.get("hata") or f"HTTP {y.get('durum')}"
            b.append(("I04.1", "yuksek", "sitemap_alt_dosya_hatali", f"Sitemap alınamadı: {adres}"))
            continue
        try:
            kok_el = _xml_oku(y["govde"])
        except (ET.ParseError, OSError) as e:
            kayit["hata"] = f"XML ayrıştırılamadı: {e}"
            b.append(("I02.1", "kritik", "sitemap_xml_bozuk", f"{adres}: {e}"))
            continue
        tur = _yerel(kok_el.tag)
        kayit["tur"] = tur
        kayit["onbellek"] = {k: y["basliklar"].get(k) for k in ("age", "cf-cache-status", "x-cache")
                             if y["basliklar"].get(k)}
        if tur == "sitemapindex":
            if ust:
                b.append(("I04.2", "yuksek", "ic_ice_index", f"Sitemap index içinde index: {adres}"))
                continue
            altlar = [el.text.strip() for el in kok_el.iter() if _yerel(el.tag) == "loc" and el.text]
            kayit["alt_sayisi"] = len(altlar)
            if len(altlar) > 100:
                b.append(("I04.3", "bilgi", "cok_alt_sitemap", f"Index'te {len(altlar)} alt sitemap var"))
            for alt in altlar:
                if alt_sayac >= azami_alt:
                    sonuc["kesildi"] = f"İlk {azami_alt} alt sitemap okundu; kalanı atlandı"
                    break
                alt_sayac += 1
                kuyruk.append((alt, adres))
        elif tur == "urlset":
            urller, mods = [], []
            for url_el in kok_el:
                if _yerel(url_el.tag) != "url":
                    continue
                for cocuk in url_el:
                    ad = _yerel(cocuk.tag)
                    if ad == "loc" and cocuk.text:
                        urller.append(cocuk.text.strip())
                    elif ad == "lastmod" and cocuk.text:
                        mods.append(cocuk.text.strip())
            kayit.update({"url_sayisi": len(urller), "lastmod_sayisi": len(mods), "bayt": len(y["govde"])})
            if len(urller) > 50000:
                b.append(("I03.1", "kritik", "sitemap_50000", f"{adres}: {len(urller)} URL"))
            if len(y["govde"]) > 50 * 1024 * 1024:
                b.append(("I03.2", "kritik", "sitemap_50mb", f"{adres}: 50MB'ı aşıyor"))
            tum.extend(urller)
            lastmodlar.extend(mods)
        else:
            kayit["hata"] = f"Beklenmeyen kök etiket: {tur}"
            b.append(("I02.2", "yuksek", "sitemap_bicim", f"{adres}: kök etiket {tur}"))
    if not sonuc["dosyalar"]:
        b.append(("I01", "yuksek", "sitemap_bulunamadi",
                  "Sitemap bulunamadı (robots.txt ve bilinen yollar denendi)"))
        return sonuc
    sonuc["url_sayisi"] = len(tum)
    sayim = Counter(tum)
    kopyalar = [u for u, n in sayim.items() if n > 1]
    if kopyalar:
        b.append(("I08", "orta", "sitemap_kopya_url", f"{len(kopyalar)} URL birden çok kez listelenmiş"))
    yabanci = [u for u in sayim if urllib.parse.urlsplit(u).netloc.lower().removeprefix("www.") != host]
    if yabanci:
        yerel = [u for u in yabanci if any(x in u for x in ("localhost", "127.0.0.1", "staging", "test."))]
        b.append(("I07.3" if yerel else "I07.1", "kritik" if yerel else "orta", "sitemap_yabanci_host",
                  f"{len(yabanci)} URL başka host'a ait: {yabanci[:5]}"))
    http_olan = [u for u in sayim if u.startswith("http://")]
    if http_olan:
        b.append(("I11.1", "orta", "sitemap_http", f"{len(http_olan)} URL http ile listelenmiş"))
    if tum and not lastmodlar:
        b.append(("I05.1", "dusuk", "lastmod_yok", "Sitemap'te lastmod yok"))
    elif lastmodlar:
        en_cok, adet = Counter(m[:10] for m in lastmodlar).most_common(1)[0]
        if len(lastmodlar) >= 10 and adet / len(lastmodlar) >= 0.9:
            b.append(("I06.1", "dusuk", "lastmod_tek_tarih",
                      f"lastmod'ların %{round(100 * adet / len(lastmodlar))}'i aynı tarih ({en_cok})"))
        sonuc["lastmod"] = {"en_eski": min(lastmodlar), "en_yeni": max(lastmodlar)}
    benzersiz = list(sayim)
    sonuc["tum_urller"] = benzersiz
    adim = max(1, len(benzersiz) // ornek)
    sonuc["ornek_urller"] = benzersiz[::adim][:ornek]
    return sonuc


# ------------------------------------------------------ host ve yönlendirme
def host_denetle(url: str) -> dict:
    p = urllib.parse.urlsplit(url)
    ciplak = p.netloc.lower().removeprefix("www.")
    varyantlar = [f"http://{ciplak}/", f"http://www.{ciplak}/", f"https://{ciplak}/", f"https://www.{ciplak}/"]
    sonuc: dict = {"varyantlar": [], "bulgular": []}
    b = sonuc["bulgular"]
    sonlar = set()
    for v in varyantlar:
        y = ag.getir(v)
        kayit = {"url": v, "son_url": y.get("son_url"), "adim": y.get("adim_sayisi"),
                 "durum": y.get("durum"), "hata": y.get("hata"),
                 "zincir": [(a["url"], a.get("durum")) for a in y.get("zincir", [])]}
        sonuc["varyantlar"].append(kayit)
        if y.get("hata"):
            b.append(("B05", "orta", "varyant_erisilemedi", f"{v} erişilemedi: {y['hata']}"))
            continue
        sonlar.add(y["son_url"])
        if y["adim_sayisi"] >= 2:
            b.append(("B06.2" if v.startswith("http://") else "B05.2", "orta", "cok_adimli_birlestirme",
                      f"{v} hedefe {y['adim_sayisi']} adımda gidiyor: {[a['url'] for a in y['zincir']]}"))
        if v.startswith("http://") and y["son_url"].startswith("http://"):
            b.append(("C01.1", "kritik", "https_zorunlu_degil", f"{v} https'e yönlenmiyor"))
        for a in y.get("zincir", []):
            if a.get("konum") and a.get("durum") in (302, 307):
                b.append(("D05.2", "orta", "gecici_yonlendirme",
                          f"{a['url']} geçici yönlendirme ({a['durum']}) kullanıyor"))
    if len(sonlar) > 1:
        b.append(("B05.1", "yuksek", "tek_adrese_toplanmamis",
                  f"Varyantlar farklı adreslerde bitiyor: {sorted(sonlar)}"))
    sonuc["tercih_edilen"] = sorted(sonlar)[0] if len(sonlar) == 1 else None
    return sonuc


# ---------------------------------------------------------------------- TLS
def tls_denetle(host: str) -> dict:
    sonuc: dict = {"host": host, "bulgular": [], "surumler": {}}
    b = sonuc["bulgular"]
    try:
        baglam = ssl.create_default_context()
        baglam.set_alpn_protocols(["h2", "http/1.1"])
        with socket.create_connection((host, 443), timeout=10) as ham:
            with baglam.wrap_socket(ham, server_hostname=host) as s:
                sertifika = s.getpeercert()
                sonuc["protokol"] = s.version()
                sonuc["alpn"] = s.selected_alpn_protocol()
    except ssl.SSLCertVerificationError as e:
        b.append(("C02", "kritik", "sertifika_gecersiz", f"Sertifika doğrulanamadı: {e.verify_message}"))
        return sonuc
    except OSError as e:
        sonuc["hata"] = f"{type(e).__name__}: {e}"
        return sonuc
    bitis = dt.datetime.strptime(sertifika["notAfter"], "%b %d %H:%M:%S %Y %Z").replace(
        tzinfo=dt.timezone.utc)
    kalan = (bitis - dt.datetime.now(dt.timezone.utc)).days
    adlar = [deger for tur, deger in sertifika.get("subjectAltName", []) if tur == "DNS"]
    sonuc.update({"bitis": bitis.date().isoformat(), "kalan_gun": kalan, "adlar": adlar,
                  "veren": dict(x[0] for x in sertifika.get("issuer", [])).get("organizationName")})
    if kalan < 14:
        b.append(("C03.1", "yuksek", "sertifika_bitiyor", f"Sertifika {kalan} gün sonra bitiyor"))
    elif kalan < 30:
        b.append(("C03.2", "orta", "sertifika_bitiyor", f"Sertifika {kalan} gün sonra bitiyor"))
    ciplak = host.removeprefix("www.")

    def kapsar(ad: str) -> bool:
        return any(a == ad or (a.startswith("*.") and ad.endswith(a[1:]) and ad.count(".") == a.count("."))
                   for a in adlar)
    eksik = [ad for ad in (ciplak, "www." + ciplak) if not kapsar(ad)]
    if eksik:
        b.append(("C04", "yuksek", "sertifika_kapsam", f"Sertifika şu adları kapsamıyor: {eksik}"))
    if sonuc.get("alpn") != "h2":
        b.append(("F09.1", "orta", "http2_yok", "HTTP/2 desteklenmiyor"))
    for ad, surum in (("TLS 1.0", ssl.TLSVersion.TLSv1), ("TLS 1.1", ssl.TLSVersion.TLSv1_1),
                      ("TLS 1.2", ssl.TLSVersion.TLSv1_2), ("TLS 1.3", ssl.TLSVersion.TLSv1_3)):
        try:
            c = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            c.check_hostname = False
            c.verify_mode = ssl.CERT_NONE
            c.minimum_version = c.maximum_version = surum
            if surum in (ssl.TLSVersion.TLSv1, ssl.TLSVersion.TLSv1_1):
                c.set_ciphers("DEFAULT:@SECLEVEL=0")
            with socket.create_connection((host, 443), timeout=8) as ham:
                with c.wrap_socket(ham, server_hostname=host):
                    sonuc["surumler"][ad] = "kabul edildi"
        except ssl.SSLError as e:
            neden = str(e).lower()
            yerel_kisit = "no protocols available" in neden or "unsupported protocol" in neden \
                and "alert" not in neden
            sonuc["surumler"][ad] = "ölçülemedi (yerel OpenSSL desteklemiyor)" if yerel_kisit \
                else "reddedildi"
        except (OSError, ValueError) as e:
            sonuc["surumler"][ad] = f"ölçülemedi ({type(e).__name__})"
    eski = [ad for ad in ("TLS 1.0", "TLS 1.1") if sonuc["surumler"].get(ad) == "kabul edildi"]
    if eski:
        b.append(("C05.1", "yuksek", "eski_tls", f"Eski TLS sürümleri açık: {eski}"))
    return sonuc


# -------------------------------------------------------- güvenlik başlıkları
def basliklari_denetle(basliklar: dict, cerezler: list[str]) -> list[tuple]:
    b: list[tuple] = []
    hsts = basliklar.get("strict-transport-security")
    if not hsts:
        b.append(("C07.1", "orta", "hsts_yok", "HSTS başlığı yok"))
    else:
        try:
            sure = int(hsts.lower().split("max-age=")[1].split(";")[0].strip())
        except (IndexError, ValueError):
            sure = 0
        if sure < 31536000:
            b.append(("C07.2", "dusuk", "hsts_kisa", f"HSTS max-age 1 yıldan kısa ({sure})"))
    csp = basliklar.get("content-security-policy")
    if not csp:
        b.append(("C08.1", "dusuk", "csp_yok", "Content-Security-Policy yok"))
    elif "'unsafe-inline'" in csp or "'unsafe-eval'" in csp:
        b.append(("C08.3", "dusuk", "csp_zayif", "CSP içinde unsafe-inline / unsafe-eval"))
    if not basliklar.get("x-frame-options") and "frame-ancestors" not in (csp or ""):
        b.append(("C09.1", "dusuk", "cerceve_korumasi_yok", "X-Frame-Options / frame-ancestors yok"))
    if basliklar.get("x-content-type-options", "").lower() != "nosniff":
        b.append(("C10.1", "dusuk", "nosniff_yok", "X-Content-Type-Options: nosniff yok"))
    if not basliklar.get("referrer-policy"):
        b.append(("C11.1", "dusuk", "referrer_policy_yok", "Referrer-Policy yok"))
    if not basliklar.get("permissions-policy"):
        b.append(("C12.1", "dusuk", "permissions_policy_yok", "Permissions-Policy yok"))
    for c in cerezler:
        ad = c.split("=", 1)[0]
        kucuk = c.lower()
        eksik = [bayrak for bayrak in ("secure", "httponly", "samesite") if bayrak not in kucuk]
        if eksik:
            b.append(("C13", "dusuk", "cerez_bayragi", f"Çerez {ad}: eksik bayrak {eksik}"))
    gucu = basliklar.get("x-powered-by")
    if gucu:
        b.append(("C15.1", "dusuk", "surum_ifsasi", f"X-Powered-By sürüm ifşa ediyor: {gucu}"))
    return b


# ----------------------------------------------------------------- 404 testi
def hata_sayfasi_denetle(kok: str) -> dict:
    rastgele = "seo-crew-yok-" + secrets.token_hex(5)
    yollar = [f"/{rastgele}", f"/{rastgele}/{rastgele}", f"/.well-known/{rastgele}"]
    sonuc: dict = {"denemeler": [], "bulgular": []}
    for yol in yollar:
        y = ag.getir(kok + yol)
        sonuc["denemeler"].append({"yol": yol, "durum": y.get("durum"), "son_url": y.get("son_url"),
                                   "adim": y.get("adim_sayisi"), "hata": y.get("hata")})
    durumlar = [d["durum"] for d in sonuc["denemeler"]]
    if any(d is None or d in (429, 503, 403) for d in durumlar):
        sonuc["bulgular"].append(("B13.5", "bilgi", "404_testi_belirsiz",
                                  f"404 testi belirsiz (durumlar: {durumlar}); tekrarlanmalı"))
    elif any(d == 200 for d in durumlar):
        yonlenen = [d for d in sonuc["denemeler"] if d["durum"] == 200 and d["adim"]]
        mesaj = "Olmayan adres ana sayfaya / başka sayfaya yönlenip 200 dönüyor" if yonlenen \
            else "Olmayan adres 200 dönüyor (yumuşak 404)"
        sonuc["bulgular"].append(("B13.1", "yuksek", "yumusak_404", f"{mesaj}: {durumlar}"))
    return sonuc


# ------------------------------------------------------------ DNS / alt alan
def dns_denetle(host: str) -> dict:
    ciplak = host.removeprefix("www.")
    sonuc: dict = {"a_kayitlari": [], "test_alt_alanlari": [], "bulgular": []}
    try:
        sonuc["a_kayitlari"] = sorted({a[4][0] for a in socket.getaddrinfo(host, 443, proto=socket.IPPROTO_TCP)})
    except socket.gaierror as e:
        sonuc["bulgular"].append(("F09.7", "kritik", "dns_cozulmuyor", f"{host} çözülemiyor: {e}"))
    for on_ek in TEST_ALT_ALANLARI:
        aday = f"{on_ek}.{ciplak}"
        try:
            socket.getaddrinfo(aday, 443, proto=socket.IPPROTO_TCP)
        except socket.gaierror:
            continue
        y = ag.getir(f"https://{aday}/")
        kayit = {"host": aday, "durum": y.get("durum"), "hata": y.get("hata"),
                 "x_robots": (y.get("basliklar") or {}).get("x-robots-tag"),
                 "kimlik_gerekli": y.get("durum") in (401, 403)}
        sonuc["test_alt_alanlari"].append(kayit)
        if y.get("durum") == 200 and "noindex" not in (kayit["x_robots"] or "").lower():
            sonuc["bulgular"].append(("B15.1", "kritik", "test_ortami_acik",
                                      f"{aday} herkese açık (200) ve şifre / noindex başlığı yok; içeriği incelenmeli"))
    return sonuc


def denetle(url: str, *, azami_alt_sitemap: int = 30) -> dict:
    """Site geneli denetimi çalıştırır."""
    ana = ag.getir(url)
    if ana.get("hata"):
        return {"istenen_url": url, "hata": ana["hata"], "olculmeyen": ["Site erişilemedi"]}
    kok, host = _kok(ana["son_url"])
    sonuc: dict = {"istenen_url": url, "son_url": ana["son_url"], "kok": kok, "bulgular": []}
    ornek_yollar = ["/", urllib.parse.urlsplit(ana["son_url"]).path or "/"]
    r = robots_denetle(kok, list(dict.fromkeys(ornek_yollar)))
    s = sitemap_denetle(kok, (r.get("ayrik") or {}).get("sitemapler", []), azami_alt=azami_alt_sitemap)
    # sitemap örnek yolları için matrisi genişlet
    if r.get("ayrik") and s["ornek_urller"]:
        yollar = [urllib.parse.urlsplit(u).path or "/" for u in s["ornek_urller"][:10]]
        ek = robots.matris(r["ayrik"], yollar, {"Googlebot": "arama", "Yandex": "arama"})
        engelli = [(x["yol"], x["bot"], x["kural"]) for x in ek if not x["izinli"]]
        if engelli:
            r["bulgular"].append(("I10.4", "yuksek", "sitemap_url_robots_engelli",
                                  f"Sitemap'teki URL'ler robots.txt ile engelli: {engelli[:8]}"))
    h = host_denetle(ana["son_url"])
    t = tls_denetle(host) if kok.startswith("https://") else {"bulgular": [("C01", "kritik", "https_yok", "Site https kullanmıyor")]}
    baslik_bulgulari = basliklari_denetle(ana["basliklar"], ana.get("cerezler", []))
    e = hata_sayfasi_denetle(kok)
    d = dns_denetle(host)
    llms = ag.getir(kok + "/llms.txt")
    r.pop("ayrik", None)
    s_ozet = {k: v for k, v in s.items() if k != "tum_urller"}
    sonuc.update({
        "robots": r, "sitemap": s_ozet, "host": h, "tls": t, "hata_sayfalari": e, "dns": d,
        "guvenlik_basliklari": {k: ana["basliklar"].get(k) for k in (
            "strict-transport-security", "content-security-policy", "x-frame-options",
            "x-content-type-options", "referrer-policy", "permissions-policy", "server",
            "x-powered-by", "content-encoding", "cache-control", "vary")},
        "llms_txt": {"durum": llms.get("durum"), "icerik_tipi": (llms.get("basliklar") or {}).get("content-type")},
        "sitemap_urlleri": s.get("tum_urller", [])[:5000],
    })
    for kaynak in (r, s, h, t, e, d):
        for kontrol, onem, kod, mesaj in kaynak.get("bulgular", []):
            sonuc["bulgular"].append({"kontrol": kontrol, "onem": onem, "kod": kod, "mesaj": mesaj})
        kaynak.pop("bulgular", None)
    for kontrol, onem, kod, mesaj in baslik_bulgulari:
        sonuc["bulgular"].append({"kontrol": kontrol, "onem": onem, "kod": kod, "mesaj": mesaj})
    sonuc["ozet"] = {onem: sum(1 for x in sonuc["bulgular"] if x["onem"] == onem)
                     for onem in ("kritik", "yuksek", "orta", "dusuk", "bilgi")}
    return sonuc
