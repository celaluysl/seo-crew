"""Yapay zekâ motorları için erişim kararı.

robots.txt'yi ve verilen sayfaların snippet / indeks denetimlerini okur; her
motor için tek satırlık karar üretir: açık / kapalı / kısmen / bilinmiyor.
Her satıcının botları üç işe ayrı ayrı değerlendirilir: arama dizini, model
eğitimi, kullanıcı isteğiyle çekme. Yalnızca standart kütüphane kullanır.
"""
from __future__ import annotations

import re
import urllib.parse

from . import ag, html_oku, robots

# Satıcıların kendi belgelerinden okunan bot adları. Değişirse yalnızca burası
# ve skill'deki olgu defteri güncellenir.
BOT_TABLOSU = {
    "okundu": "2026-12-01",
    "saticilar": {
        "google": {"arama": ["Googlebot"], "egitim": ["Google-Extended"], "kullanici": ["Google-Agent"]},
        "openai": {"arama": ["OAI-SearchBot"], "egitim": ["GPTBot"], "kullanici": ["ChatGPT-User"]},
        "perplexity": {"arama": ["PerplexityBot"], "egitim": [], "kullanici": ["Perplexity-User"]},
        "anthropic": {"arama": ["Claude-SearchBot"], "egitim": ["ClaudeBot"], "kullanici": ["Claude-User"]},
        "microsoft": {"arama": ["bingbot"], "egitim": [], "kullanici": []},
        "yandex": {"arama": ["Yandex"], "egitim": [], "kullanici": []},
        "meta": {"arama": ["meta-webindexer"], "egitim": ["meta-externalagent"],
                 "kullanici": ["meta-externalfetcher"]},
        "apple": {"arama": ["Applebot"], "egitim": ["Applebot-Extended"], "kullanici": []},
        "amazon": {"arama": ["Amzn-SearchBot"], "egitim": ["Amazonbot"], "kullanici": ["Amzn-User"]},
        "mistral": {"arama": ["MistralAI-Index"], "egitim": ["MistralAI-Training"],
                    "kullanici": ["MistralAI-User"]},
        "duckduckgo": {"arama": ["DuckAssistBot"], "egitim": [], "kullanici": []},
    },
}
# robots.txt'e uymayabileceğini satıcının kendisi söyleyen çekiciler (B13)
ROBOTS_DISI_CEKICILER = ("ChatGPT-User", "Perplexity-User", "Google-Agent", "meta-externalfetcher",
                         "Amzn-User")
YANDEX_YZ_ADLARI = ("yandexadditional", "yandexadditionalbot")
DUSUK_SNIPPET = 160  # karakter; altındaki max-snippet değeri bulgu olarak yazılır
INCE_SAYFA_KELIME = 50  # ham HTML'de ana içerik bu sayının altındaysa sayfa "ince" diye not edilir


def _kok(site: str) -> str:
    if not site.startswith(("http://", "https://")):
        site = "https://" + site
    p = urllib.parse.urlsplit(site)
    return f"{p.scheme}://{p.netloc}"


def _yol(url: str) -> str:
    p = urllib.parse.urlsplit(url)
    return (p.path or "/") + ("?" + p.query if p.query else "")


def _robots_getir(kok: str) -> dict:
    """robots.txt'yi çeker. `durum_sinifi`: tamam / yok / bilinmiyor / sunucu_hatasi."""
    y = ag.getir(kok + "/robots.txt")
    kayit = {"url": kok + "/robots.txt", "durum": y.get("durum"), "hata": y.get("hata"),
             "ayrik": None, "metin": None}
    if y.get("hata"):
        kayit["durum_sinifi"] = "bilinmiyor"
        kayit["neden"] = f"robots.txt alınamadı: {y['hata']}"
        return kayit
    durum = y["durum"]
    if durum >= 500:
        kayit["durum_sinifi"] = "sunucu_hatasi"
        kayit["neden"] = f"robots.txt {durum} döndü; botlar bunu tam engel gibi ele alır"
        return kayit
    if durum == 429:
        kayit["durum_sinifi"] = "bilinmiyor"
        kayit["neden"] = "robots.txt 429 döndü; kurallar okunamadı"
        return kayit
    if durum in (401, 403):
        kayit["durum_sinifi"] = "bilinmiyor"
        kayit["neden"] = (f"robots.txt {durum} döndü; bu isteği güvenlik duvarı kesmiş olabilir, "
                          "botların ne gördüğü bilinmiyor")
        return kayit
    if durum >= 400:
        kayit["durum_sinifi"] = "yok"
        kayit["neden"] = f"robots.txt {durum} döndü; kısıtlama yok sayılır"
        kayit["ayrik"] = robots.ayristir("")
        return kayit
    metin, _ = ag.metne_cevir(y["govde"], y["basliklar"].get("content-type", ""))
    if "<html" in metin[:2000].lower():
        kayit["durum_sinifi"] = "bilinmiyor"
        kayit["neden"] = "robots.txt adresi bir HTML sayfası döndürüyor; kurallar bilinmiyor"
        return kayit
    kayit["durum_sinifi"] = "tamam"
    kayit["metin"] = metin[:20000]
    kayit["ayrik"] = robots.ayristir(metin)
    return kayit


def _bot_durumu(ayrik: dict, bot: str, yollar: list[str]) -> dict:
    """Bir botun verilen yollara erişimi: açık / kapalı / kısmen."""
    sonuclar = [(yol, robots.izin(ayrik, bot, yol)) for yol in yollar]
    izinli = [y for y, s in sonuclar if s["izinli"]]
    engelli = [(y, s["kural"]) for y, s in sonuclar if not s["izinli"]]
    grup = sonuclar[0][1]["grup"]
    if not engelli:
        durum = "açık"
    elif not izinli:
        durum = "kapalı"
    else:
        durum = "kısmen"
    return {"bot": bot, "durum": durum, "grup": grup,
            "kendi_grubu": bool(grup) and grup != ["*"] and "*" not in grup,
            "engelli_yollar": [{"yol": y, "kural": k} for y, k in engelli]}


def _yandex_yz_engeli(ayrik: dict) -> dict | None:
    """Yandex'in yapay zekâ yanıtı botu `*` grubunu okumaz; yalnızca adıyla yazılmış grup geçerlidir."""
    for grup in ayrik["gruplar"]:
        if any(ad in YANDEX_YZ_ADLARI for ad in grup["botlar"]):
            for tur, desen in grup["kurallar"]:
                if tur == "disallow" and desen == "/":
                    return {"grup": grup["botlar"], "kural": "Disallow: /"}
            if any(tur == "disallow" and desen for tur, desen in grup["kurallar"]):
                return {"grup": grup["botlar"], "kural": "kısmi Disallow", "kismi": True}
    return None


def _kaliplar(ayrik: dict, bulgu) -> None:
    """robots.txt yazım kalıpları: B11, B12 ve bot adı yazımı."""
    yildiz = [g for g in ayrik["gruplar"] if "*" in g["botlar"]]
    adli = [g for g in ayrik["gruplar"] if "*" not in g["botlar"]]
    yildiz_tam_engel = any(tur == "disallow" and desen == "/" for g in yildiz for tur, desen in g["kurallar"])
    yildiz_kurallari = [(tur, desen) for g in yildiz for tur, desen in g["kurallar"] if desen]
    if yildiz_tam_engel and adli:
        dusen = []
        for satici in BOT_TABLOSU["saticilar"].values():
            for bot in satici["arama"]:
                s = robots.izin(ayrik, bot, "/")
                if not s["izinli"] and s["grup"] and "*" in s["grup"]:
                    dusen.append(bot)
        if dusen:
            bulgu("B11", "yuksek", "hepsini_yasakla_kalibi",
                  "`User-agent: *` altında `Disallow: /` var ve yalnızca adı sayılan botlara izin verilmiş; "
                  "listede olmayan her arama botu ve yeni çıkan her bot sessizce engellenir",
                  {"engellenen_arama_botlari": dusen})
    if yildiz_kurallari and not yildiz_tam_engel:
        tasimayan = []
        bilinen = {b.lower() for s in BOT_TABLOSU["saticilar"].values() for i in s.values() for b in i}
        for g in adli:
            if not any(ad in bilinen for ad in g["botlar"]):
                continue  # yalnızca izlediğimiz arama / yapay zekâ botları
            kendi = {(tur, desen) for tur, desen in g["kurallar"]}
            eksik = [f"{tur}: {desen}" for tur, desen in yildiz_kurallari
                     if tur == "disallow" and (tur, desen) not in kendi]
            if eksik:
                tasimayan.append({"grup": g["botlar"], "ulasmayan_kurallar": eksik[:8]})
        if tasimayan:
            bulgu("B12", "orta", "yildiz_kurallari_ulasmiyor",
                  "Kendi grubu olan bot `*` grubunu hiç okumaz; aşağıdaki gruplara `*` altındaki "
                  "engeller ulaşmıyor (bilinçli değilse aynı satırlar o gruba da yazılmalı)",
                  tasimayan[:10])
    bozuk = sorted({ad for g in ayrik["gruplar"] for ad in g["botlar"]
                    if ad != "*" and (re.search(r"/\d", ad) or "*" in ad or " " in ad)})
    if bozuk:
        bulgu("B12", "dusuk", "bot_adi_yazimi",
              "Bot adı sürüm numarası, yıldız ya da boşlukla yazılmış; yalın ad kullanılmalı "
              "(ör. `GPTBot`)", bozuk)


def _direktifler(deger: str) -> dict:
    """robots meta / X-Robots-Tag metnini çözer."""
    d = {"noindex": False, "nosnippet": False, "max_snippet": None, "ham": deger}
    for parca in re.split(r"[,\n]", deger.lower()):
        parca = parca.strip()
        if ":" in parca and not parca.startswith(("max-", "unavailable_after")):
            # "googlebot: noindex" biçimi: bot adını at
            parca = parca.split(":", 1)[1].strip()
        if parca in ("noindex", "none"):
            d["noindex"] = True
        if parca in ("nosnippet", "none"):
            d["nosnippet"] = True
        m = re.match(r"max-snippet\s*:\s*(-?\d+)", parca)
        if m:
            d["max_snippet"] = int(m.group(1))
    return d


def sayfa_denetimleri(url: str) -> dict:
    """Bir sayfanın indeks ve snippet denetimleri (C01, C03, C04, C05) ve ham metin miktarı."""
    y = ag.getir(url)
    kayit: dict = {"url": url, "durum": y.get("durum"), "son_url": y.get("son_url"),
                   "hata": y.get("hata"), "bulgular": []}
    if y.get("hata") or not y.get("durum"):
        kayit["sonuc"] = "bilinmiyor"
        return kayit
    if y["durum"] in (401, 403, 429) or y["durum"] >= 500:
        kayit["sonuc"] = "bilinmiyor"
        kayit["hata"] = f"sayfa {y['durum']} döndü; içerik okunamadı"
        return kayit
    if y["durum"] >= 400:
        kayit["sonuc"] = "kapalı"
        kayit["hata"] = f"sayfa {y['durum']} döndü"
        return kayit
    html, _ = ag.metne_cevir(y["govde"], y["basliklar"].get("content-type", ""))
    o = html_oku.oku(html)
    meta_ham = ", ".join(html_oku.meta(o, "robots") + html_oku.meta(o, "googlebot"))
    baslik_ham = y["basliklar"].get("x-robots-tag", "")
    meta_d, baslik_d = _direktifler(meta_ham), _direktifler(baslik_ham)
    noindex = meta_d["noindex"] or baslik_d["noindex"]
    nosnippet = meta_d["nosnippet"] or baslik_d["nosnippet"]
    degerler = [v for v in (meta_d["max_snippet"], baslik_d["max_snippet"]) if v is not None]
    max_snippet = min(degerler) if degerler else None
    veri_nosnippet = len(re.findall(r"<[a-zA-Z][^>]*\sdata-nosnippet(?=[\s=>/])", html))
    kayit["olgular"] = {"meta_robots": meta_ham or None, "x_robots_tag": baslik_ham or None,
                        "noindex": noindex, "nosnippet": nosnippet, "max_snippet": max_snippet,
                        "data_nosnippet_ogesi": veri_nosnippet,
                        "ham_kelime": o.get("kelime_sayisi"), "ham_ana_kelime": o.get("ana_kelime_sayisi")}
    b = kayit["bulgular"]
    kaynak = "X-Robots-Tag başlığı" if (baslik_d["noindex"] or baslik_d["nosnippet"]) else "robots meta"
    if noindex:
        b.append({"kontrol": "C01", "onem": "kritik", "kod": "noindex",
                  "mesaj": f"Sayfa noindex ({kaynak}); Google'ın yapay zekâ özelliklerinde gösterilemez",
                  "kanit": baslik_ham or meta_ham})
    if nosnippet or max_snippet == 0:
        b.append({"kontrol": "C03", "onem": "kritik", "kod": "nosnippet",
                  "mesaj": f"Sayfada nosnippet var ({kaynak}); içerik yapay zekâ yanıtına girdi olmaz",
                  "kanit": baslik_ham or meta_ham})
    elif max_snippet is not None and 0 < max_snippet < DUSUK_SNIPPET:
        b.append({"kontrol": "C04", "onem": "yuksek", "kod": "max_snippet_dusuk",
                  "mesaj": f"max-snippet:{max_snippet}; bu kadar kısa sınır yapay zekâ yanıtına girdiyi de kısar",
                  "kanit": baslik_ham or meta_ham})
    if veri_nosnippet:
        b.append({"kontrol": "C05", "onem": "yuksek", "kod": "data_nosnippet",
                  "mesaj": f"{veri_nosnippet} öğede data-nosnippet var; yanıt veren bölüm (fiyat, tanım, "
                           "adım listesi) bunların içindeyse elle bakılmalı", "kanit": None})
    ana = o.get("ana_kelime_sayisi") or 0
    kayit["olgular"]["ince"] = ana < INCE_SAYFA_KELIME
    # Az metin iki ayrı şey olabilir: sayfa gerçekten boştur ya da içerik JavaScript'le gelir.
    # Hangisi olduğu ancak render ölçümüyle (seo-teknik raporu ya da `seo-crew tarayici`) bilinir.
    kayit["olgular"]["js_bagimli"] = "bilinmiyor" if ana < INCE_SAYFA_KELIME else "hayır (ham HTML'de metin var)"
    if ana < INCE_SAYFA_KELIME:
        b.append({"kontrol": "B16", "onem": "orta", "kod": "sayfa_ince",
                  "mesaj": f"Ham HTML'de ana içerik {ana} kelime (eşik {INCE_SAYFA_KELIME}). Sayfa boş / ince mi, "
                           "yoksa içerik JavaScript'le mi geliyor: bilinmiyor; render ölçümü gerekir "
                           "(seo-teknik raporu ya da `seo-crew tarayici <url>`)", "kanit": {"ham_ana_kelime": ana}})
    if noindex:
        kayit["sonuc"] = "kapalı"
    elif nosnippet or max_snippet == 0:
        kayit["sonuc"] = "kapalı"
    elif any(x["kontrol"].startswith("C") for x in b):
        kayit["sonuc"] = "kısmen"
    else:
        kayit["sonuc"] = "açık"
    return kayit


def _birlestir(*durumlar: str) -> str:
    """Birden çok koşulun ortak kararı: biri kapalıysa kapalı, biri bilinmiyorsa bilinmiyor."""
    if "kapalı" in durumlar:
        return "kapalı"
    if "bilinmiyor" in durumlar:
        return "bilinmiyor"
    if "kısmen" in durumlar:
        return "kısmen"
    return "açık"


def denetle(site: str, sayfalar: list[str] | None = None, js_bagimli: list[str] | None = None,
            render_olculdu: bool = False) -> dict:
    """Motor başına erişim kararı.

    `site`: alan adı ya da adres. `sayfalar`: snippet / indeks denetimi yapılacak
    önemli adresler (boşsa yalnızca ana sayfa).
    `js_bagimli`: render ölçümüyle (seo-teknik raporu ya da `seo-crew tarayici`) içeriğinin
    JavaScript'e bağlı olduğu **ölçülmüş** adresler. Yalnızca bunlar JavaScript çalıştırmayan
    botların kararını 'kısmen'e çeker; ham HTML'de az metin bulunması tek başına çekmez.
    `render_olculdu`: render ölçümü yapıldı ve listelenenler dışında bağımlı sayfa çıkmadı.
    """
    kok = _kok(site)
    sayfalar = [s if s.startswith(("http://", "https://")) else urllib.parse.urljoin(kok + "/", s.lstrip("/"))
                for s in (sayfalar or [kok + "/"])]
    yollar = sorted({"/"} | {_yol(s) for s in sayfalar})
    sonuc: dict = {"site": kok, "bot_tablosu_okundu": BOT_TABLOSU["okundu"], "motorlar": [],
                   "saticilar": {}, "sayfalar": [], "bulgular": [], "olculmeyen": [], "olgular": {}}

    def bulgu(kontrol, onem, kod, mesaj, kanit=None):
        sonuc["bulgular"].append({"kontrol": kontrol, "onem": onem, "kod": kod, "mesaj": mesaj,
                                  "kanit": kanit})

    r = _robots_getir(kok)
    sonuc["olgular"]["robots"] = {k: r.get(k) for k in ("url", "durum", "durum_sinifi", "neden")}
    ayrik = r["ayrik"]
    robots_okunamadi = ayrik is None
    genel = "kapalı" if r["durum_sinifi"] == "sunucu_hatasi" else "bilinmiyor"

    # ---- satıcı × iş tablosu (B09)
    for ad, isler in BOT_TABLOSU["saticilar"].items():
        satir: dict = {}
        for is_adi in ("arama", "egitim", "kullanici"):
            satir[is_adi] = []
            for bot in isler[is_adi]:
                if robots_okunamadi:
                    satir[is_adi].append({"bot": bot, "durum": genel, "grup": None,
                                          "kendi_grubu": False, "engelli_yollar": []})
                else:
                    satir[is_adi].append(_bot_durumu(ayrik, bot, yollar))
        sonuc["saticilar"][ad] = satir

    def durum(satici: str, is_adi: str) -> str:
        kayitlar = sonuc["saticilar"][satici][is_adi]
        if not kayitlar:
            return "bilinmiyor"
        return _birlestir(*[k["durum"] for k in kayitlar])

    def neden_bot(satici: str, is_adi: str) -> str:
        parcalar = []
        for k in sonuc["saticilar"][satici][is_adi]:
            if k["engelli_yollar"]:
                e = k["engelli_yollar"][0]
                parcalar.append(f"`{k['bot']}` engelli ({e['kural']}, grup: {', '.join(k['grup'] or [])})")
            else:
                parcalar.append(f"`{k['bot']}` {k['durum']}")
        return "; ".join(parcalar)

    # ---- sayfa denetimleri (C01, C03-C05, B16)
    for adres in sayfalar:
        kayit = sayfa_denetimleri(adres)
        sonuc["sayfalar"].append(kayit)
        for b in kayit.pop("bulgular"):
            b["mesaj"] = f"{adres}: {b['mesaj']}"
            sonuc["bulgular"].append(b)
    sayfa_karari = _birlestir(*[s["sonuc"] for s in sonuc["sayfalar"]]) if sonuc["sayfalar"] else "bilinmiyor"
    if len(sonuc["sayfalar"]) > 1 and sayfa_karari == "kapalı" and any(
            s["sonuc"] == "açık" for s in sonuc["sayfalar"]):
        sayfa_karari = "kısmen"
    ince = [s["url"] for s in sonuc["sayfalar"] if (s.get("olgular") or {}).get("ince")]
    olculen_js = {_yol(u) for u in (js_bagimli or [])}
    js_sayfalar = [s["url"] for s in sonuc["sayfalar"] if _yol(s["url"]) in olculen_js]
    for s in sonuc["sayfalar"]:
        if s.get("olgular") is not None and (js_bagimli is not None or render_olculdu):
            s["olgular"]["js_bagimli"] = "evet (ölçüldü)" if s["url"] in js_sayfalar else "hayır (ölçüldü)"
    for u in js_sayfalar:
        bulgu("B16", "kritik", "icerik_js_bagimli",
              f"{u}: içerik JavaScript'e bağlı (render ölçümü); JavaScript çalıştırmayan botlar sayfayı boş görür")
    # Karar yalnızca ölçülmüş bağımlılıkla değişir: ana sayfa bağımlıysa ya da denetlenen
    # sayfaların yarısından fazlası bağımlıysa.
    js_etkili = bool(js_sayfalar) and (any(_yol(u) == "/" for u in js_sayfalar)
                                       or len(js_sayfalar) * 2 > len(sonuc["sayfalar"]))

    if robots_okunamadi:
        bulgu("B09", "kritik" if genel == "kapalı" else "yuksek", "robots_okunamadi", r["neden"],
              {"durum": r["durum"]})
    else:
        _kaliplar(ayrik, bulgu)

    def motor(kimlik, ad, kontrol, karar, neden, notlar=None):
        sonuc["motorlar"].append({"motor": kimlik, "ad": ad, "kontrol": kontrol, "karar": karar,
                                  "neden": neden, "notlar": notlar or []})

    def js_notu(karar: str) -> tuple[str, list[str]]:
        """JavaScript çalıştırmayan botlar için: bağımlılık ölçülmüşse karar 'kısmen' olur (B16).
        Yalnızca ince sayfa görüldüyse karar değişmez; not düşülür."""
        notlar = []
        if js_sayfalar:
            notlar.append(f"{len(js_sayfalar)} sayfanın içeriği JavaScript'e bağlı (ölçüldü); bu bot "
                          "JavaScript çalıştırmıyorsa o sayfaları boş görür (B16)")
            if js_etkili and karar == "açık":
                karar = "kısmen"
        elif ince and not (render_olculdu or js_bagimli is not None):
            notlar.append(f"{len(ince)} sayfa ham HTML'de ince ({', '.join(_yol(u) for u in ince[:3])}); "
                          "JavaScript bağımlılığı bilinmiyor, karar değiştirilmedi (B16 ölçülmedi)")
        return karar, notlar

    # B01 Google Yapay Zekâ Özetleri / Modu
    g_arama = durum("google", "arama")
    karar = _birlestir(g_arama, sayfa_karari)
    notlar = ["Search Console'daki üretken yapay zekâ denetimi sahibin verisidir; 'dahil' olduğu "
              "doğrulanmadı (C02)", "Google-Extended bu kararı etkilemez"]
    motor("google-yz", "Google Yapay Zekâ Özetleri ve Yapay Zekâ Modu", "B01", karar,
          f"{neden_bot('google', 'arama')}; sayfa denetimleri: {sayfa_karari}", notlar)

    # B02 Gemini uygulaması
    g_egitim = durum("google", "egitim")
    gem = _birlestir(g_arama, g_egitim)
    motor("gemini", "Gemini uygulaması", "B02", gem,
          f"{neden_bot('google', 'arama')}; {neden_bot('google', 'egitim')}",
          ["Google-Extended engeli Gemini uygulamasındaki kaynak gösterimini kapatır; arama sonuçlarını "
           "ve sıralamayı etkilemez"] if g_egitim != "açık" else [])
    if g_egitim in ("kapalı", "kısmen") and not robots_okunamadi:
        bulgu("B02", "yuksek", "google_extended_engelli",
              "Google-Extended engelli: Gemini uygulamasında kaynak gösterilmez. Google aramasını, "
              "Yapay Zekâ Özetleri'ni ve Yapay Zekâ Modu'nu etkilemez", neden_bot("google", "egitim"))

    # B03 ChatGPT araması
    k, n = js_notu(durum("openai", "arama"))
    motor("chatgpt", "ChatGPT araması", "B03", k, neden_bot("openai", "arama"),
          n + ["`GPTBot` eğitim içindir; arama kararını etkilemez", "robots.txt değişikliği yaklaşık 24 saatte işler"])
    # B04 Perplexity
    k, n = js_notu(durum("perplexity", "arama"))
    motor("perplexity", "Perplexity", "B04", k, neden_bot("perplexity", "arama"), n)
    # B05 Claude
    c_arama, c_kul = durum("anthropic", "arama"), durum("anthropic", "kullanici")
    k = "açık" if c_arama == c_kul == "açık" else ("kapalı" if c_arama == c_kul == "kapalı" else
                                                 ("bilinmiyor" if "bilinmiyor" in (c_arama, c_kul) else "kısmen"))
    k, n = js_notu(k)
    motor("claude", "Claude", "B05", k,
          f"{neden_bot('anthropic', 'arama')}; {neden_bot('anthropic', 'kullanici')}", n)
    # B06 Copilot
    motor("copilot", "Copilot", "B06", durum("microsoft", "arama"), neden_bot("microsoft", "arama"),
          ["Sitenin Bing dizininde olup olmadığı burada ölçülmez (`site:` sorgusu ya da Bing Webmaster Tools)"])
    # B07 Yandex
    y_arama = durum("yandex", "arama")
    y_yz = None if robots_okunamadi else _yandex_yz_engeli(ayrik)
    if y_yz and not y_yz.get("kismi"):
        y_karar, y_neden = "kapalı", f"`YandexAdditional` adıyla engellenmiş ({y_yz['kural']})"
    elif y_yz:
        y_karar, y_neden = _birlestir(y_arama, "kısmen"), "`YandexAdditional` için kısmi engel var"
    else:
        y_karar, y_neden = y_arama, f"{neden_bot('yandex', 'arama')}; `YandexAdditional` engeli yok"
    motor("yandex", "Yandex yapay zekâ yanıtları", "B07", y_karar, y_neden,
          ["`YandexAdditional` `*` grubunu dikkate almaz; değişiklik 2-14 günde işler",
           "Sitenin Yandex dizininde olup olmadığı burada ölçülmez"])
    if y_yz:
        bulgu("B07", "orta", "yandex_yz_engelli", "Yandex yapay zekâ yanıtları için engel yazılmış", y_yz)
    # B08 diğerleri
    for satici, ad in (("meta", "Meta AI"), ("apple", "Apple (Siri, Spotlight)"), ("amazon", "Amazon (Alexa)"),
                       ("mistral", "Mistral"), ("duckduckgo", "DuckDuckGo yapay zekâ yanıtları")):
        motor(satici, ad, "B08", durum(satici, "arama"), neden_bot(satici, "arama"))

    if not robots_okunamadi:
        # B10 niyet ↔ kural ipuçları
        kalip_var = any(x["kod"] == "hepsini_yasakla_kalibi" for x in sonuc["bulgular"])
        dolayli: list[str] = []
        for satici, isler in sonuc["saticilar"].items():
            if not isler["egitim"] or not isler["arama"]:
                continue
            a, e = durum(satici, "arama"), durum(satici, "egitim")
            arama_adli = any(k["kendi_grubu"] for k in isler["arama"])
            if a == "kapalı" and e == "açık":
                bulgu("B10", "kritik", "arama_kapali_egitim_acik",
                      f"{satici}: arama botu engelli, eğitim botu açık. Görünür olmak isteniyorsa ters "
                      "kurulmuş; niyet kullanıcıya sorulmalı",
                      {"arama": neden_bot(satici, "arama"), "egitim": neden_bot(satici, "egitim")})
            elif a == "kapalı" and e == "kapalı" and not arama_adli and not kalip_var:
                dolayli.append(satici)
        if dolayli:
            bulgu("B10", "yuksek", "arama_botu_dolayli_engel",
                  "Eğitim botuyla birlikte arama botu da engelli ve arama botu için ayrı kural "
                  "yazılmamış; eğitimi engellemek isterken arama da kapanmış olabilir. Niyet sorulmalı",
                  {s: neden_bot(s, "arama") for s in dolayli})
        # B13 kullanıcı isteğiyle çekenler
        engelli_cekici = []
        for isler in sonuc["saticilar"].values():
            for k in isler["kullanici"]:
                if k["bot"] in ROBOTS_DISI_CEKICILER and k["durum"] != "açık":
                    engelli_cekici.append(k["bot"])
        bulgu("B13", "bilgi" if not engelli_cekici else "orta", "kullanici_cekicileri",
              "Kullanıcı isteğiyle çeken botlar robots.txt'e uymayabilir; robots.txt erişim denetimi "
              "değildir, gizli sayfa parola ister"
              + (". Şu çekiciler robots.txt'te engelli ama engel bağlayıcı olmayabilir" if engelli_cekici else ""),
              engelli_cekici or None)

    sonuc["olculmeyen"] = [
        {"kontrol": "B14", "neden": "CDN / güvenlik duvarı engeli dışarıdan ölçülemez; panelden ya da "
                                    "sunucu kayıtlarından bakılır (sahibin verisi)"},
        {"kontrol": "B15", "neden": "Bot adı taklit edilerek test yapılmadı; sonuç yalnızca robots.txt "
                                    "kurallarını gösterir"},
        {"kontrol": "C02", "neden": "Search Console üretken yapay zekâ denetimi sahibin verisidir"},
        {"kontrol": "B06", "neden": "Sitenin Bing dizininde olup olmadığı ölçülmedi"},
        {"kontrol": "B07", "neden": "Sitenin Yandex dizininde olup olmadığı ölçülmedi; yalnızca robots.txt "
                                    "kurallarına bakıldı"},
    ]
    if not (render_olculdu or js_bagimli is not None):
        sonuc["olculmeyen"].append({"kontrol": "B16", "neden": "Ham / render farkı ölçülmedi; yalnızca ham "
                                    f"HTML'deki ana içerik kelime sayısına bakıldı (ince sayfa eşiği {INCE_SAYFA_KELIME})"})
    sonuc["olgular"]["ince_sayfa_esigi"] = INCE_SAYFA_KELIME
    sonuc["olgular"]["ince_sayfalar"] = ince
    sonuc["olgular"]["js_bagimli_sayfalar"] = js_sayfalar
    sonuc["ozet"] = {m["motor"]: m["karar"] for m in sonuc["motorlar"]}
    return sonuc


# ---------------------------------------------------------------- olgular sitede mi (D01-D04, E04)

_KATLA = str.maketrans("çğıöşüâîû", "cgiosuaiu")


def _katla(metin: str) -> str:
    return re.sub(r"\s+", " ", metin.replace("İ", "i").replace("I", "ı").lower().translate(_KATLA)).strip()


def _jsonld_dugumleri(bloklar: list[str]) -> list[dict]:
    import json
    dugumler: list[dict] = []

    def gez(v):
        if isinstance(v, dict):
            dugumler.append(v)
            for alt in v.values():
                gez(alt)
        elif isinstance(v, list):
            for alt in v:
                gez(alt)

    for blok in bloklar:
        try:
            gez(json.loads(blok))
        except ValueError:
            continue
    return dugumler


def olgu_ara(adresler: list[str], olgular: list[str] | None = None, sameas_yokla: bool = True) -> dict:
    """Bilgi kartındaki olgular sitenin **ham HTML'inde metin olarak** var mı (D01, D02, D04)
    ve yapılandırılmış verideki profil bağlantıları çalışıyor mu (E04).

    `adresler`: bakılacak sayfalar. `olgular`: aranacak değerler ("2012", "0212 555 12 34",
    "Kadıköy" gibi; kısa ve tam yazılır). Eşleştirme büyük-küçük harf ve Türkçe karakter
    farkını yok sayar; yalnızca rakamdan oluşan olgular (telefon) boşluk ve noktalama
    atılarak da aranır. Bulunamayan olgu 'yok' diye değil, 'bu sayfalarda bulunamadı' diye okunur.
    """
    sonuc: dict = {"sayfalar": [], "olgular": [], "sameas": [], "bulgular": [], "olculmeyen": []}
    metinler: dict[str, str] = {}
    sameas: dict[str, set] = {}
    for adres in adresler:
        y = ag.getir(adres)
        kayit = {"url": adres, "durum": y.get("durum"), "hata": y.get("hata")}
        if y.get("hata") or y.get("durum") != 200:
            sonuc["olculmeyen"].append({"url": adres, "neden": y.get("hata") or f"sayfa {y.get('durum')} döndü"})
            sonuc["sayfalar"].append(kayit)
            continue
        html, _ = ag.metne_cevir(y["govde"], y["basliklar"].get("content-type", ""))
        o = html_oku.oku(html)
        ana = o.get("ana_metin") or ""
        dugumler = _jsonld_dugumleri(o.get("jsonld") or [])
        kimlik = []
        for d in dugumler:
            tip = d.get("@type")
            if d.get("sameAs"):
                for u in ([d["sameAs"]] if isinstance(d["sameAs"], str) else d["sameAs"]):
                    if isinstance(u, str) and u.startswith("http"):
                        sameas.setdefault(u, set()).add(adres)
            if d.get("name") and any(k in d for k in ("address", "telephone", "foundingDate", "sameAs", "logo")):
                kimlik.append({k: d[k] for k in ("@type", "name", "legalName", "foundingDate", "telephone",
                                                 "email", "address", "areaServed", "priceRange") if k in d})
        kayit.update({"ham_ana_kelime": o.get("ana_kelime_sayisi"), "ince": (o.get("ana_kelime_sayisi") or 0)
                      < INCE_SAYFA_KELIME, "ana_metin": ana[:20000], "schema_kimligi": kimlik[:6]})
        metinler[adres] = ana
        sonuc["sayfalar"].append(kayit)
    for olgu in olgular or []:
        aranan = _katla(olgu)
        rakam = re.sub(r"\D", "", olgu)
        yalniz_rakam = len(rakam) >= 7 and not re.search(r"[a-zçğıöşü]", aranan)
        bulundu = []
        for adres, metin in metinler.items():
            k = _katla(metin)
            i = k.find(aranan)
            if i == -1 and yalniz_rakam:
                # telefon gibi değerler: metindeki rakam dizilerinde ara (ülke kodu / baştaki 0 farkını yok say)
                govde = rakam[-10:]
                if govde in re.sub(r"\D", "", metin):
                    i = 0
            if i != -1:
                bulundu.append({"url": adres, "alinti": k[max(0, i - 60):i + len(aranan) + 60] if i else None})
        sonuc["olgular"].append({"olgu": olgu, "bulundu": bool(bulundu), "sayfalar": bulundu})
        if not bulundu and metinler:
            sonuc["bulgular"].append({"kontrol": "D01", "onem": "yuksek", "kod": "olgu_sitede_yok",
                                      "mesaj": f"'{olgu}' bakılan {len(metinler)} sayfanın ham HTML'inde metin "
                                               "olarak bulunamadı (görselde, JavaScript'le yüklenen bölümde "
                                               "ya da başka sayfada olabilir: D02)", "kanit": None})
    for adres_s, kaynak in sorted(sameas.items()):
        kayit = {"url": adres_s, "nerede": sorted(kaynak)}
        if sameas_yokla:
            y = ag.getir(adres_s)
            kayit.update({"durum": y.get("durum"), "son_url": y.get("son_url"), "hata": y.get("hata"),
                          "yonlendirme": bool(y.get("adim_sayisi"))})
            if y.get("hata") or (y.get("durum") or 0) >= 400:
                # Sosyal ağlar otomatik isteği sık sık reddeder; bu "bozuk" demek değildir.
                kayit["not"] = "otomatik istek reddedilmiş olabilir; tarayıcıda elle doğrula"
        sonuc["sameas"].append(kayit)
    sonuc["ozet"] = {"sayfa": len(metinler), "olgu": len(olgular or []),
                     "bulunamayan_olgu": sum(not o["bulundu"] for o in sonuc["olgular"]),
                     "sameas": len(sonuc["sameas"])}
    return sonuc
