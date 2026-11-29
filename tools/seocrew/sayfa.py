"""Tek sayfa denetimi: sayfayı çeker, olguları çıkarır, bulguları üretir.

Her bulgu seo-teknik kontrol listesindeki bir kimliğe (ör. B01.3) bağlıdır.
Önem dereceleri varsayılandır; ajan sayfa bağlamına göre değiştirebilir.
"""
from __future__ import annotations

import json
import re
import urllib.parse

from . import ag, html_oku

GENEL_BAGLANTI_METNI = {
    "tıklayın", "tıklayınız", "buraya tıklayın", "buraya", "burada", "devamı", "devamını oku",
    "devam", "detay", "detaylar", "detaylı bilgi", "incele", "inceleyin", "daha fazla",
    "daha fazlası", "tümü", "tümünü gör", "git", "bak", "link",
    "click here", "here", "read more", "more", "learn more", "details",
}
YER_TUTUCU = re.compile(
    r"lorem ipsum|dolor sit amet|buraya (yazı|metin|içerik) gelecek|örnek metin|\bTODO\b|"
    r"\[(şirket|firma|işletme) adı\]|your (company|text) here", re.I)
BOZUK_KARAKTER = re.compile(r"Ã¼|Ã¶|Ã§|ÅŸ|ÄŸ|Ä±|Ä°|Ã‡|Ã–|Ãœ|â€™|â€œ|�")
# Köşeli parantezli yer tutucu: [Şirket Adı] gibi; JSON dizileri (tırnak içerir) eşleşmez.
JSONLD_YER_TUTUCU = re.compile(
    r"\[[A-Za-zÇĞİÖŞÜçğıöşü][A-Za-zÇĞİÖŞÜçğıöşü ]{2,40}\]|example\.com|lorem ipsum|"
    r"\bTODO\b|\bREPLACE_?ME\b|\bINSERT_[A-Z]+\b")


def _baglantilari_yokla(adresler: list[str], azami: int) -> list[dict]:
    """İç bağlantıların durum kodunu yoklar: önce HEAD, desteklenmiyorsa GET."""
    sonuclar = []
    for adres in adresler[:azami]:
        y = ag.getir(adres, yontem="HEAD", azami_adim=5)
        if y.get("durum") in (405, 501) or (y.get("hata") and "HEAD" not in str(y.get("hata"))):
            y = ag.getir(adres, azami_adim=5)
        sonuclar.append({"url": adres, "durum": y.get("durum"), "son_url": y.get("son_url"),
                         "adim": y.get("adim_sayisi"), "hata": y.get("hata")})
    return sonuclar


class Bulgular:
    def __init__(self) -> None:
        self.liste: list[dict] = []

    def ekle(self, kontrol: str, onem: str, kod: str, mesaj: str, kanit=None) -> None:
        self.liste.append({"kontrol": kontrol, "onem": onem, "kod": kod, "mesaj": mesaj,
                           "kanit": kanit})


def _ayni_sayfa(a: str, b: str) -> bool:
    def norm(u: str) -> str:
        p = urllib.parse.urlsplit(u)
        return f"{p.scheme}://{p.netloc.lower()}{p.path or '/'}" + (f"?{p.query}" if p.query else "")
    return norm(a) == norm(b)


def denetle(url: str, *, googlebot: bool = False, baglanti_yokla: int = 60) -> dict:
    """Sayfayı çeker ve denetler. JSON'a çevrilebilir bir sözlük döndürür."""
    yanit = ag.getir(url, ua=ag.GOOGLEBOT_UA if googlebot else ag.TARAYICI_UA)
    sonuc: dict = {
        "istenen_url": url, "son_url": yanit.get("son_url"), "durum": yanit.get("durum"),
        "zincir": yanit.get("zincir"), "sure_ms": yanit.get("sure_ms"),
        "hata": yanit.get("hata"), "kullanici_ajani": "googlebot" if googlebot else "tarayıcı",
        "olgular": {}, "bulgular": [], "olculmeyen": [],
    }
    if yanit.get("hata") or yanit.get("durum") is None:
        sonuc["olculmeyen"].append("Sayfa çekilemedi; sayfa kontrolleri ölçülmedi")
        return sonuc
    b = Bulgular()
    basliklar = yanit["basliklar"]
    son_url = sonuc["son_url"]
    tip = basliklar.get("content-type", "")
    html, kodlama = ag.metne_cevir(yanit["govde"], tip)
    o = html_oku.oku(html)
    ham_bayt = len(yanit["govde"])

    # ---------- yanıt düzeyi
    if yanit["durum"] >= 400:
        b.ekle("B14", "kritik" if yanit["durum"] >= 500 else "yuksek", "durum_kodu",
               f"Sayfa {yanit['durum']} döndü", yanit["durum"])
    if yanit["adim_sayisi"] >= 2:
        b.ekle("D04.1", "orta" if yanit["adim_sayisi"] == 2 else "yuksek", "yonlendirme_zinciri",
               f"Hedefe {yanit['adim_sayisi']} yönlendirme adımıyla ulaşılıyor",
               [a["url"] for a in yanit["zincir"]])
    semalar = {urllib.parse.urlsplit(a["url"]).scheme for a in yanit["zincir"]}
    if yanit["adim_sayisi"] >= 2 and urllib.parse.urlsplit(yanit["zincir"][0]["url"]).scheme == "https" \
            and "http" in semalar:
        b.ekle("D04.4", "yuksek", "protokol_dususu", "Yönlendirme zincirinde https'ten http'ye düşüş var",
               [a["url"] for a in yanit["zincir"]])
    for a in yanit["zincir"]:
        if a.get("konum") and a["durum"] in (302, 307):
            b.ekle("D05.2", "orta", "gecici_yonlendirme",
                   f"Geçici yönlendirme ({a['durum']}): kalıcı taşıma ise 301 / 308 olmalı", a["url"])
    if "text/html" not in tip.lower():
        sonuc["olculmeyen"].append(f"İçerik tipi HTML değil ({tip}); HTML kontrolleri ölçülmedi")
    x_robots = basliklar.get("x-robots-tag", "")
    if "noindex" in x_robots.lower() or "none" in x_robots.lower().split(","):
        b.ekle("A05.3", "kritik", "noindex_baslik", "X-Robots-Tag başlığında noindex var", x_robots)
    kodlama_basligi = basliklar.get("content-encoding", "")
    if ham_bayt > 4096 and not kodlama_basligi:
        b.ekle("A07.4", "orta", "sikistirma_yok", "HTML yanıtı sıkıştırılmadan gönderiliyor",
               f"{ham_bayt} bayt")
    if yanit["sure_ms"] and yanit["sure_ms"] > 2000:
        b.ekle("F05.5", "bilgi", "yavas_yanit",
               f"Sayfa {yanit['sure_ms']} ms'de yanıt verdi; tek ölçümdür, tekrar ölçülmeli",
               yanit["sure_ms"])

    # ---------- belge temelleri
    if not o["doctype"]:
        b.ekle("N08.1", "orta", "doctype_yok", "<!DOCTYPE html> yok")
    charset_meta = [m for m in o["metalar"] if m["charset"] or
                    (m["ad"] == "content-type" and "charset" in m["icerik"].lower())]
    if not charset_meta and "charset" not in tip.lower():
        b.ekle("N08.2", "orta", "charset_yok", "Karakter kodlaması tanımlı değil")
    if not o["html_lang"]:
        b.ekle("N08.4", "yuksek", "lang_yok", "<html lang> özniteliği yok")
    if o["eski_etiketler"]:
        b.ekle("N08.6", "dusuk", "eski_etiket", "Eski HTML etiketleri kullanılmış",
               sorted(set(o["eski_etiketler"])))
    m = YER_TUTUCU.search(o["gorunur_metin"])
    if m:
        b.ekle("N08.7", "kritik", "yer_tutucu_metin", "Sayfada yer tutucu metin kalmış", m.group(0))
    if ham_bayt > 2 * 1024 * 1024:
        b.ekle("A07.1", "yuksek", "html_2mb", "HTML 2MB'ı aşıyor; Googlebot fazlasını okumaz",
               f"{ham_bayt} bayt")
    if o["base64_bayt"] > 100_000:
        b.ekle("A08.1", "orta", "base64_gorsel", "Satır içi base64 görseller HTML'i şişiriyor",
               f"{o['base64_bayt']} bayt")
    if o["dugum_sayisi"] > 1500:
        b.ekle("A08.4", "dusuk", "buyuk_dom", "DOM düğüm sayısı 1.500'ü aşıyor", o["dugum_sayisi"])

    # ---------- title / description
    titlelar = [t for t in o["titlelar"]]
    title = titlelar[0]["metin"] if titlelar else ""
    if not titlelar or not title:
        b.ekle("N02.1", "kritik", "title_yok", "Title yok ya da boş")
    else:
        if len(titlelar) > 1:
            b.ekle("N05.1", "yuksek", "cok_title", f"{len(titlelar)} title etiketi var",
                   [t["metin"] for t in titlelar])
        if len(title) < 30:
            b.ekle("N02.4", "orta", "title_kisa", f"Title {len(title)} karakter", title)
        elif len(title) > 60:
            b.ekle("N02.4", "orta", "title_uzun",
                   f"Title {len(title)} karakter; sonuçlarda kesilebilir", title)
        if BOZUK_KARAKTER.search(title):
            b.ekle("N02.8", "yuksek", "title_bozuk_karakter", "Title'da bozuk Türkçe karakter", title)
        if re.fullmatch(r"\W*[|\-–:]\s*\S.*", title):
            b.ekle("N02.11", "orta", "title_yari_bos", "Title yarı boş (yalnızca ayraç ve marka)", title)
    aciklamalar = html_oku.meta(o, "description")
    aciklama = aciklamalar[0].strip() if aciklamalar else ""
    if not aciklama:
        b.ekle("N03.1", "orta", "description_yok", "Meta description yok ya da boş")
    else:
        if len(aciklamalar) > 1:
            b.ekle("N05.1", "yuksek", "cok_description", f"{len(aciklamalar)} meta description var")
        if len(aciklama) > 160:
            b.ekle("N03.3", "dusuk", "description_uzun",
                   f"Description {len(aciklama)} karakter; kesilebilir (Google'da sınır yok)", aciklama)
        if title and aciklama.lower().startswith(title.lower()[:40]) and len(title) >= 25:
            b.ekle("N03.4", "orta", "description_title_tekrari",
                   "Description title'ı tekrar ederek başlıyor", aciklama)
        if BOZUK_KARAKTER.search(aciklama):
            b.ekle("N03.6", "orta", "description_bozuk_karakter", "Description'da bozuk karakter", aciklama)

    # ---------- başlıklar
    h1ler = [h for h in o["basliklar"] if h["seviye"] == 1]
    if not h1ler:
        b.ekle("N06.1", "yuksek", "h1_yok", "Sayfada H1 yok",
               {"toplam_baslik": len(o["basliklar"])})
    else:
        if len(h1ler) > 1:
            b.ekle("N06.2", "dusuk", "cok_h1", f"{len(h1ler)} H1 var", [h["metin"] for h in h1ler])
        if any(not h["metin"] for h in h1ler):
            b.ekle("N06.3", "yuksek", "h1_bos", "H1 boş (metin yok)")
    onceki = 0
    for h in (x for x in o["basliklar"] if not x["cercevede"]):
        if onceki and h["seviye"] > onceki + 1:
            b.ekle("N07.1", "orta", "baslik_atlama",
                   f"Başlık seviyesi H{onceki}'den H{h['seviye']}'e atlıyor", h["metin"])
            break
        onceki = h["seviye"]

    # ---------- canonical / robots
    canonicallar = html_oku.rel(o, "canonical")
    if not canonicallar:
        b.ekle("B01.1", "orta", "canonical_yok", "Canonical etiketi yok")
    else:
        hedefler = {urllib.parse.urljoin(son_url, c["href"]) for c in canonicallar if c["href"]}
        if len(hedefler) > 1:
            b.ekle("B01.3", "kritik", "cok_canonical", "Birbiriyle çelişen birden çok canonical",
                   sorted(hedefler))
        if any(not c["basta"] for c in canonicallar):
            b.ekle("B01.2", "kritik", "canonical_govdede",
                   "Canonical <head> dışında; Google yok sayar")
        ilk = canonicallar[0]["href"]
        if ilk and not ilk.startswith(("http://", "https://")):
            b.ekle("B04.1", "yuksek", "canonical_goreli", "Canonical göreli URL", ilk)
        hedef = urllib.parse.urljoin(son_url, ilk)
        if ilk and not _ayni_sayfa(hedef, son_url):
            b.ekle("B02.2", "yuksek", "canonical_baska_sayfa",
                   "Canonical başka bir sayfayı gösteriyor", hedef)
            if urllib.parse.urlsplit(hedef).netloc.lower() != urllib.parse.urlsplit(son_url).netloc.lower():
                b.ekle("B04.9", "yuksek", "canonical_baska_host", "Canonical başka bir host'u gösteriyor",
                       hedef)
    robots_meta = ", ".join(html_oku.meta(o, "robots") + html_oku.meta(o, "googlebot")).lower()
    direktifler = {d.strip() for d in robots_meta.split(",") if d.strip()}
    if "noindex" in direktifler or "none" in direktifler:
        b.ekle("A05.1", "kritik", "noindex_meta", "Meta robots noindex", robots_meta)
        if canonicallar:
            b.ekle("B03.1", "kritik", "canonical_noindex", "Canonical ve noindex aynı sayfada")
    if "nofollow" in direktifler:
        b.ekle("A05.4", "yuksek", "nofollow_meta", "Meta robots nofollow", robots_meta)
    if "nosnippet" in direktifler or "max-snippet:0" in direktifler:
        b.ekle("A05.5", "orta", "snippet_kisiti",
               "Snippet kısıtlanmış; AI özetlerine girdiyi de keser", robots_meta)
    onizleme = next((d for d in direktifler if d.startswith("max-image-preview:")), None)
    if onizleme and not onizleme.endswith("large"):
        b.ekle("A05.9", "orta", "gorsel_onizleme_kisiti", "Görsel önizlemesi kısıtlı", onizleme)
    if any(m["ad"] == "refresh" for m in o["metalar"]):
        b.ekle("D05.3", "orta", "meta_refresh", "Meta refresh yönlendirmesi var",
               html_oku.meta(o, "refresh"))

    # ---------- mobil temel
    gorunum = ", ".join(html_oku.meta(o, "viewport")).lower()
    if not gorunum:
        b.ekle("E01.1", "kritik", "viewport_yok", "Viewport meta etiketi yok")
    else:
        if "width=device-width" not in gorunum.replace(" ", ""):
            b.ekle("E01.2", "yuksek", "viewport_genislik", "Viewport'ta width=device-width yok", gorunum)
        if "user-scalable=no" in gorunum.replace(" ", "") or "maximum-scale=1" in gorunum.replace(" ", ""):
            b.ekle("E01.3", "orta", "yakinlastirma_engeli", "Yakınlaştırma engellenmiş", gorunum)

    # ---------- görseller
    icerik_gorselleri = [g for g in o["gorseller"] if not g["dekoratif"]]
    altsiz = [g["src"] or g["tembel_veri"] for g in icerik_gorselleri if g["alt"] is None]
    bos_alt = [g["src"] or g["tembel_veri"] for g in icerik_gorselleri
               if g["alt"] is not None and not g["alt"].strip() and not g["cercevede"]]
    if altsiz:
        b.ekle("J01.1", "yuksek", "alt_yok", f"{len(altsiz)} görselde alt özniteliği yok", altsiz[:10])
    if bos_alt:
        b.ekle("J01.2", "orta", "alt_bos",
               f"{len(bos_alt)} içerik görselinde alt boş (dekoratif mi kontrol edilmeli)", bos_alt[:10])
    boyutsuz = [g["src"] for g in icerik_gorselleri if not (g["width"] and g["height"])]
    if boyutsuz:
        b.ekle("J10.1", "orta", "boyut_yok", f"{len(boyutsuz)} görselde width / height yok",
               boyutsuz[:10])
    if icerik_gorselleri and (icerik_gorselleri[0]["loading"] or "").lower() == "lazy":
        b.ekle("J07.1", "yuksek", "ilk_gorsel_lazy", "İlk görsel lazy-load; LCP'yi geciktirebilir",
               icerik_gorselleri[0]["src"])
    yer_tutuculu = [g["tembel_veri"] for g in o["gorseller"]
                    if g["tembel_veri"] and (not g["src"] or g["src"].startswith("data:"))]
    if yer_tutuculu and "<noscript" not in html.lower():
        b.ekle("J08.3", "yuksek", "js_lazy_noscript_yok",
               f"{len(yer_tutuculu)} görsel yalnızca JavaScript ile yükleniyor ve <noscript> yok",
               yer_tutuculu[:10])

    # ---------- bağlantılar
    site_host = urllib.parse.urlsplit(son_url).netloc.lower()
    ic, dis, metinsiz, genel, http_baglanti, noopener_yok = [], [], [], [], [], []
    for bag in o["baglantilar"]:
        href = (bag["href"] or "").strip()
        if not href or href.startswith(("#", "javascript:", "mailto:", "tel:", "whatsapp:")):
            continue
        tam = urllib.parse.urljoin(son_url, href)
        host = urllib.parse.urlsplit(tam).netloc.lower()
        (ic if host == site_host else dis).append(tam)
        gorunen = bag["metin"] or bag["aria"] or (bag["gorsel_alt"] or "")
        if not gorunen.strip():
            metinsiz.append(tam)
        elif bag["metin"].strip().lower() in GENEL_BAGLANTI_METNI:
            genel.append(f"{bag['metin']} → {tam}")
        if tam.startswith("http://") and son_url.startswith("https://"):
            http_baglanti.append(tam)
        if bag["hedef"] == "_blank" and host != site_host and \
                not ({"noopener", "noreferrer"} & set(bag["rel"])):
            noopener_yok.append(tam)
    if metinsiz:
        b.ekle("N11.1", "orta", "metinsiz_baglanti", f"{len(metinsiz)} bağlantının metni yok",
               metinsiz[:10])
    if genel:
        b.ekle("N11.2", "orta", "genel_baglanti_metni",
               f"{len(genel)} bağlantıda genel metin kullanılmış", genel[:10])
    if http_baglanti:
        b.ekle("N11.3", "orta", "http_baglanti", f"{len(http_baglanti)} bağlantı http'ye gidiyor",
               http_baglanti[:10])
    if noopener_yok:
        b.ekle("N11.7", "dusuk", "noopener_yok",
               f"{len(noopener_yok)} dış bağlantıda rel=noopener yok", noopener_yok[:10])
    if len(set(ic)) > 100:
        b.ekle("A06.8", "dusuk", "cok_ic_baglanti", f"Sayfada {len(set(ic))} iç bağlantı var")
    yoklama: list[dict] = []
    if baglanti_yokla:
        benzersiz_ic = [u for u in dict.fromkeys(u.split("#")[0] for u in ic) if not _ayni_sayfa(u, son_url)]
        yoklama = _baglantilari_yokla(benzersiz_ic, baglanti_yokla)
        kirik = [f"{y['url']} → {y['durum']}" for y in yoklama if y["durum"] and y["durum"] >= 400
                 and y["durum"] not in (401, 403, 429)]
        yonlenen = [f"{y['url']} → {y['son_url']}" for y in yoklama
                    if y["adim"] and y["durum"] and y["durum"] < 400]
        if kirik:
            b.ekle("A06.6", "yuksek", "kirik_ic_baglanti", f"{len(kirik)} iç bağlantı kırık", kirik[:15])
        if yonlenen:
            b.ekle("A06.7", "orta", "yonlenen_ic_baglanti",
                   f"{len(yonlenen)} iç bağlantı yönlendirmeye gidiyor", yonlenen[:15])
        if len(benzersiz_ic) > baglanti_yokla:
            sonuc["olculmeyen"].append(
                f"{len(benzersiz_ic)} iç bağlantıdan ilk {baglanti_yokla}'ı yoklandı")

    # ---------- karışık içerik
    if son_url.startswith("https://"):
        aktif = [s["src"] for s in o["script_src"] if s["src"].startswith("http://")] + \
                [s for s in o["stil_dosyalari"] if s.startswith("http://")] + \
                [s for s in o["iframeler"] if s.startswith("http://")]
        pasif = [g["src"] for g in o["gorseller"] if g["src"].startswith("http://")]
        if aktif:
            b.ekle("C06.1", "kritik", "karisik_icerik_aktif",
                   "https sayfada http script / stil / iframe", aktif[:10])
        if pasif:
            b.ekle("C06.2", "orta", "karisik_icerik_pasif", "https sayfada http görsel", pasif[:10])

    # ---------- Open Graph / kart
    og = {m["ad"]: m["icerik"] for m in o["metalar"] if m["ad"].startswith("og:")}
    eksik_og = [ad for ad in ("og:title", "og:description", "og:image", "og:url", "og:type")
                if not og.get(ad)]
    if eksik_og:
        b.ekle("N09", "orta", "og_eksik", "Open Graph etiketleri eksik", eksik_og)
    if og.get("og:url") and canonicallar and canonicallar[0]["href"] and not _ayni_sayfa(
            urllib.parse.urljoin(son_url, og["og:url"]),
            urllib.parse.urljoin(son_url, canonicallar[0]["href"])):
        b.ekle("N09.5", "orta", "og_url_canonical_farkli", "og:url canonical ile aynı değil", og["og:url"])
    kart = html_oku.meta(o, "twitter:card")
    if kart and kart[0] not in ("summary", "summary_large_image", "app", "player"):
        b.ekle("N10.3", "dusuk", "twitter_card_gecersiz", "twitter:card değeri geçersiz", kart[0])

    # ---------- favicon
    ikonlar = [bag for bag in o["linkler_rel"] if "icon" in bag["rel"] or "apple-touch-icon" in bag["rel"]]
    if not ikonlar:
        b.ekle("N13.1", "dusuk", "favicon_yok", "Favicon bağlantısı yok")
    elif all((i["href"] or "").lower().split("?")[0].endswith((".svg", ".webp")) for i in ikonlar):
        b.ekle("N13.2", "orta", "favicon_bicim",
               "Favicon yalnızca SVG / WebP; Google'ın desteklediği biçimlerde değil",
               [i["href"] for i in ikonlar])

    # ---------- yapısal veri
    tipler: list[str] = []
    for i, ham in enumerate(o["jsonld"], 1):
        try:
            veri = json.loads(ham)
        except json.JSONDecodeError as e:
            b.ekle("L03.1", "kritik", "jsonld_bozuk", f"{i}. JSON-LD bloğu ayrıştırılamıyor",
                   f"{e.msg} (satır {e.lineno})")
            continue
        dugumler = veri if isinstance(veri, list) else [veri]
        for d in dugumler:
            if not isinstance(d, dict):
                continue
            baglam = d.get("@context")
            if baglam is None:
                b.ekle("L04.1", "kritik", "context_yok", f"{i}. JSON-LD bloğunda @context yok")
            elif isinstance(baglam, str) and baglam.rstrip("/") != "https://schema.org":
                b.ekle("L04.3", "orta", "context_bicim",
                       "@context tam olarak https://schema.org değil", baglam)
            for oge in d.get("@graph", [d]) if isinstance(d.get("@graph", [d]), list) else [d]:
                if isinstance(oge, dict):
                    t = oge.get("@type")
                    if t is None:
                        b.ekle("L04.2", "kritik", "type_yok", f"{i}. JSON-LD bloğunda @type'sız varlık")
                    else:
                        tipler.extend(t if isinstance(t, list) else [t])
        m = JSONLD_YER_TUTUCU.search(ham)
        if m:
            b.ekle("L07.1", "kritik", "jsonld_yer_tutucu", "JSON-LD içinde yer tutucu kalmış", m.group(0))
    if not o["jsonld"]:
        b.ekle("L01.1", "yuksek", "yapisal_veri_yok", "Sayfada JSON-LD yok")
    kaldirilan = {"HowTo", "VehicleListing", "SpecialAnnouncement", "ClaimReview", "EstimatedSalary"} \
        & set(tipler)
    if kaldirilan:
        b.ekle("L10", "orta", "kaldirilmis_tip", "Zengin sonucu kaldırılmış schema tipi", sorted(kaldirilan))

    # ---------- URL
    p = urllib.parse.urlsplit(son_url)
    if len(son_url) > 100:
        b.ekle("D06.1", "dusuk", "url_uzun", f"URL {len(son_url)} karakter", son_url)
    if p.path != p.path.lower():
        b.ekle("D01.1", "dusuk", "url_buyuk_harf", "URL'de büyük harf var", p.path)
    if "_" in p.path:
        b.ekle("D01.2", "dusuk", "url_alt_cizgi", "URL'de alt çizgi var", p.path)
    if "%CC%87" in p.path.upper():
        b.ekle("D03.5", "orta", "url_noktali_i", "URL'de bozuk noktalı İ (%CC%87)", p.path)
    if "//" in p.path:
        b.ekle("D09.1", "dusuk", "url_cift_egik", "URL'de çift // var", p.path)
    if p.query:
        b.ekle("D02.1", "orta", "url_parametre", "İçerik URL'sinde sorgu parametresi", p.query)

    # ---------- hreflang
    alternatifler = [bag for bag in o["linkler_rel"] if "alternate" in bag["rel"] and bag["hreflang"]]
    if alternatifler:
        kendisi = [a for a in alternatifler if _ayni_sayfa(urllib.parse.urljoin(son_url, a["href"]), son_url)]
        if not kendisi:
            b.ekle("K02.1", "kritik", "hreflang_kendisi_yok", "Hreflang setinde sayfanın kendisi yok",
                   [a["hreflang"] for a in alternatifler])
        kodlar = [a["hreflang"] for a in alternatifler]
        hatali = [k for k in kodlar if "_" in k or k.lower() in ("jp", "iw", "in", "en-uk", "tur", "eng")]
        if hatali:
            b.ekle("K05", "yuksek", "hreflang_kod", "Hatalı hreflang kodu", hatali)

    # ---------- içerik ve formlar
    if o["ana_kelime_sayisi"] < 150:
        b.ekle("N12.1", "orta", "ince_icerik",
               f"Ana içerik {o['ana_kelime_sayisi']} kelime (menü ve alt bilgi hariç)")
    etiketli = set(o["label_for"])
    etiketsiz = [f for f in o["form_alanlari"]
                 if not (f["label_icinde"] or f["aria"] or (f["id"] and f["id"] in etiketli))]
    if etiketsiz:
        b.ekle("E11.1", "orta", "etiketsiz_form_alani", f"{len(etiketsiz)} form alanının etiketi yok",
               [f.get("ad") or f.get("yer_tutucu") or f["tip"] for f in etiketsiz][:10])
    if not o["main_var"]:
        b.ekle("E12.1", "bilgi", "main_yok", "<main> alanı yok")

    # ---------- doğrulama ve izleme kodları (C19, H02-H05)
    izleme = sorted(set(re.findall(r"\b(G-[A-Z0-9]{6,12}|GTM-[A-Z0-9]{4,10}|UA-\d{4,12}-\d+)\b", html)))
    metrica = sorted(set(re.findall(r"ym\(\s*(\d{5,10})", html)))

    sonuc["olgular"] = {
        "icerik_tipi": tip, "kodlama": kodlama, "html_bayt": ham_bayt,
        "sikistirma": kodlama_basligi or None, "sunucu": basliklar.get("server"),
        "x_powered_by": basliklar.get("x-powered-by"), "x_robots_tag": x_robots or None,
        "lang": o["html_lang"], "title": title, "title_uzunluk": len(title),
        "description": aciklama, "description_uzunluk": len(aciklama),
        "h1": [h["metin"] for h in h1ler],
        "baslik_sayilari": {f"h{n}": sum(1 for h in o["basliklar"] if h["seviye"] == n)
                            for n in range(1, 7)},
        "basliklar": [f"H{h['seviye']}: {h['metin']}" for h in o["basliklar"]][:60],
        "canonical": [c["href"] for c in canonicallar], "meta_robots": robots_meta or None,
        "viewport": gorunum or None, "kelime_sayisi": o["kelime_sayisi"],
        "ana_kelime_sayisi": o["ana_kelime_sayisi"],
        "gorsel_sayisi": len(o["gorseller"]), "ic_baglanti": len(set(ic)),
        "dis_baglanti": len(set(dis)), "ic_baglantilar": sorted(set(ic))[:300],
        "dis_baglantilar": sorted(set(dis))[:100], "ic_baglanti_yoklamasi": yoklama,
        "open_graph": og, "jsonld_blok": len(o["jsonld"]), "schema_tipleri": sorted(set(map(str, tipler))),
        "hreflang": [{"kod": a["hreflang"], "href": a["href"]} for a in alternatifler],
        "script_sayisi": len(o["script_src"]), "stil_dosyasi_sayisi": len(o["stil_dosyalari"]),
        "render_engelleyen_script": [s["src"] for s in o["script_src"]
                                     if s["basta"] and not (s["async"] or s["defer"] or s["modul"])],
        "satir_ici_script_bayt": o["satir_ici_script_bayt"],
        "satir_ici_stil_bayt": o["satir_ici_stil_bayt"], "dugum_sayisi": o["dugum_sayisi"],
        "dogrulama_etiketleri": {ad: html_oku.meta(o, ad) for ad in
                                 ("google-site-verification", "yandex-verification", "msvalidate.01")
                                 if html_oku.meta(o, ad)},
        "izleme_kimlikleri": izleme, "metrica_kimlikleri": metrica,
        "amp": [a["href"] for a in html_oku.rel(o, "amphtml")],
    }
    sonuc["bulgular"] = b.liste
    sonuc["ozet"] = {onem: sum(1 for x in b.liste if x["onem"] == onem)
                     for onem in ("kritik", "yuksek", "orta", "dusuk", "bilgi")}
    return sonuc
