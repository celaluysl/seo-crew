"""Yapay zekâ yanıtlarında görünürlük ölçümü.

İki bölüm:
1. Çözümleme (yalnızca standart kütüphane, her zaman çalışır): bir yanıt metni
   ile gösterilen kaynaklardan sonuç etiketi, konum ve rakip sayımı çıkarır;
   denemeleri soru × motor tablosuna, oranlara ve kaynak listesine toplar.
2. Toplama (Chromium gerekir, elden geldiğince): bir motorun herkese açık
   arayüzüne giriş yapmadan soru sorar. Giriş, kayıt ya da bot denetimi
   isteyen motor için deneme "okunamadı" olarak döner; denetim aşılmaz.
"""
from __future__ import annotations

import csv
import datetime
import json
import os
import re
import time
import urllib.parse
from collections import Counter, defaultdict
from pathlib import Path

ETIKETLER = ("kaynak gösterildi", "anıldı", "yok", "yanıt çıkmadı", "okunamadı")
SORU_TURLERI = ("markasiz", "karsilastirma", "bilgi", "markali")

# ---------------------------------------------------------------- metin

_KATLA = str.maketrans("çğıöşüâîû", "cgiosuaiu")


def tr_kucuk(metin: str) -> str:
    """Türkçe kurala göre küçük harf: I → ı, İ → i."""
    return metin.replace("İ", "i").replace("I", "ı").lower().replace("i̇", "i")


def katla(metin: str) -> str:
    """Karşılaştırma biçimi: Türkçe küçük harf, sonra Türkçe karakterler ASCII karşılığına."""
    return tr_kucuk(metin).translate(_KATLA)


# Kesme işaretsiz yazılan yaygın ekler (katlanmış biçimde): çoğul, hâl, iyelik, ilgi, -ki, -li, -ci
_EK = (r"(?:l[ae]r)?(?:[ns]?[iu]n|[yn]?[iu]|[yn]?[ae]|[dt][ae]n?|[dt][ae]ki|y?l[ae]|"
       r"[iu]?m[iu]z|s[iu]|l[iu]|c[iu])?")
_HARF = "a-z0-9"
GENEL_KELIMELER = {
    "ev", "net", "plus", "star", "moda", "market", "nokta", "bir", "tek", "yeni", "merkez", "grup",
    "group", "home", "life", "pro", "max", "one", "global", "online", "shop", "store", "medya",
    "dijital", "yapi", "insaat", "oto", "tur", "park", "can", "gul", "deniz", "gunes", "ay", "yildiz",
    "elma", "armut", "kale", "koc", "bey", "usta", "ajans", "akademi", "atolye", "vitamin", "fix",
}


def ad_deseni(ad: str) -> re.Pattern:
    """Bir marka adını ekleriyle birlikte yakalayan desen (katlanmış metin üzerinde çalışır)."""
    parcalar = [re.escape(p) for p in re.split(r"[\s\-_.]+", katla(ad).strip()) if p]
    govde = r"[\s\-_.]*".join(parcalar)
    return re.compile(rf"(?<![{_HARF}]){govde}(?:['’`´][{_HARF}]+|{_EK})(?![{_HARF}])")


def elle_dogrulanmali(ad: str) -> bool:
    """Kısa ya da genel kelime olan ad yanlış eşleşme üretir; yanıt okunarak doğrulanmalıdır."""
    k = katla(ad).strip()
    harf = re.sub(rf"[^{_HARF}]", "", k)
    return len(harf) <= 4 or k in GENEL_KELIMELER


# ---------------------------------------------------------------- adresler

_IKI_KATLI = {"com", "org", "net", "gov", "edu", "co", "gen", "web", "av", "dr", "bel", "pol", "k12",
              "biz", "info", "name", "tv", "ac", "mil", "bbs", "tsk", "kep", "nom"}
_KAYNAK_SAYILMAZ = re.compile(
    r"(^|\.)(gstatic\.com|googleusercontent\.com|ggpht\.com|googleapis\.com|cloudfront\.net|"
    r"akamaihd\.net|akamaized\.net|fastly\.net|cdninstagram\.com|fbcdn\.net|twimg\.com|ytimg\.com|"
    r"wp\.com|imgix\.net|cloudinary\.com|mapbox\.com|openstreetmap\.org|w3\.org|schema\.org)$")
_GORSEL = re.compile(r"\.(png|jpe?g|gif|webp|avif|svg|ico|bmp|mp4|webm|css|js|woff2?)$", re.I)
_MOTOR_HOSTLARI = re.compile(
    r"(^|\.)(google\.[a-z.]+|chatgpt\.com|openai\.com|oaistatic\.com|oaiusercontent\.com|perplexity\.ai|"
    r"pplx\.ai|gemini\.google\.com|bing\.com|copilot\.microsoft\.com|microsoft\.com|claude\.ai|"
    r"anthropic\.com|apple\.com|gemini\.google|g\.co)$")


def alan_adi(adres: str) -> str:
    """Adresin kayıtlı alan adı: `www.` ve alt alan adları atılır (blog.ornek.com.tr → ornek.com.tr)."""
    if "//" not in adres:
        adres = "//" + adres
    host = (urllib.parse.urlsplit(adres).hostname or "").lower().rstrip(".")
    p = host.split(".")
    if len(p) <= 2:
        return host
    if len(p[-1]) == 2 and p[-2] in _IKI_KATLI:
        return ".".join(p[-3:])
    return ".".join(p[-2:])


def sayfa_kimligi(adres: str) -> str:
    """Aynı sayfanın çeşitlerini teke indirir: parça, metin vurgusu, izleme parametreleri, sondaki /."""
    p = urllib.parse.urlsplit(adres.strip())
    sorgu = [(k, v) for k, v in urllib.parse.parse_qsl(p.query, keep_blank_values=True)
             if not k.lower().startswith(("utm_", "srsltid", "gclid", "fbclid", "ref", "source"))]
    host = (p.hostname or "").lower()
    host = host[4:] if host.startswith("www.") else host
    yol = p.path.rstrip("/") or "/"
    return urllib.parse.urlunsplit(("https", host, yol, urllib.parse.urlencode(sorgu), ""))


def kaynaklari_temizle(adresler: list[str], motor_hostlari: bool = True) -> list[str]:
    """Kaynak listesi: sırayı korur; görsel, CDN ve motorun kendi adreslerini atar; kopyaları teke indirir."""
    gorulen: set[str] = set()
    cikti: list[str] = []
    for ham in adresler:
        ham = (ham or "").strip()
        if not ham.startswith(("http://", "https://")):
            continue
        p = urllib.parse.urlsplit(ham)
        host = (p.hostname or "").lower()
        if not host or _KAYNAK_SAYILMAZ.search(host) or _GORSEL.search(p.path):
            continue
        if motor_hostlari and _MOTOR_HOSTLARI.search(host) and "youtube" not in host:
            continue
        kimlik = sayfa_kimligi(ham)
        if kimlik not in gorulen:
            gorulen.add(kimlik)
            cikti.append(kimlik)
    return cikti


# ---------------------------------------------------------------- tek deneme

def _marka(m) -> dict:
    """{'ad': .., 'adlar': [..], 'alanlar': [..]} biçimine getirir."""
    if isinstance(m, str):
        m = {"ad": m, "adlar": [m], "alanlar": [m] if "." in m and " " not in m else []}
    adlar = [a for a in (m.get("adlar") or [m.get("ad")]) if a]
    alanlar = [alan_adi(a) for a in (m.get("alanlar") or []) if a]
    # alan adı gibi yazılmış adlar hem ad hem alan sayılır
    for a in list(adlar):
        if re.fullmatch(r"[\w\-]+(\.[\w\-]+)+", a.strip()):
            alanlar.append(alan_adi(a))
    return {"ad": m.get("ad") or adlar[0], "adlar": adlar, "alanlar": sorted(set(alanlar))}


def _alintilari_ayikla(yanit: str, kaynaklar: list[str]) -> str:
    """Ad eşleştirmeden önce bağlantıları ve kaynak etiketlerini metinden çıkarır;
    böylece kaynak bağlantısındaki ad ayrıca 'anılma' sayılmaz."""
    metin = re.sub(r"\[([^\]]*)\]\((https?://[^)]+)\)", r" \1 ", yanit)
    metin = re.sub(r"https?://\S+", " ", metin)
    hostlar = {alan_adi(k) for k in kaynaklar}
    for h in sorted(hostlar, key=len, reverse=True):
        if h:
            metin = re.sub(rf"(?i)(?<![\w.])(?:www\.)?{re.escape(h)}(?:\s*\+\s*\d+)?(?![\w.])", " ", metin)
    return metin


def _konum(yanit: str, desenler: list[re.Pattern]) -> dict | None:
    """Markanın yanıttaki yeri (H04): liste sırası ya da metindeki oransal yer."""
    satirlar = [s for s in yanit.splitlines() if s.strip()]
    madde = re.compile(r"^\s*(?:\d{1,2}[.)]|[-*•–]|#{1,4})\s+\S")
    maddeler = [s for s in satirlar if madde.match(s)]
    if len(maddeler) >= 3:
        for i, s in enumerate(maddeler, 1):
            if any(d.search(katla(s)) for d in desenler):
                return {"tur": "liste", "sira": i, "toplam": len(maddeler)}
    katli = katla(yanit)
    ilk = min((m.start() for d in desenler for m in [d.search(katli)] if m), default=None)
    if ilk is None:
        return None
    oran = ilk / max(len(katli), 1)
    return {"tur": "metin", "yer": "başta" if oran < 0.25 else ("ortada" if oran < 0.7 else "sonda"),
            "oran": round(oran, 2)}


def _iz(yanit: str, kaynaklar: list[str], m: dict) -> dict:
    desenler = [ad_deseni(a) for a in m["adlar"]]
    temiz = katla(_alintilari_ayikla(yanit, kaynaklar))
    eslesen = sorted({e.group(0) for d in desenler for e in d.finditer(temiz)})
    sira, sayfalar = None, []
    for i, k in enumerate(kaynaklar, 1):
        if alan_adi(k) in m["alanlar"]:
            sayfalar.append(k)
            sira = sira or i
    return {"anildi": bool(eslesen), "eslesen": eslesen[:8], "kaynak": bool(sayfalar),
            "kaynak_sirasi": sira, "kaynak_sayfalari": sayfalar,
            "konum": _konum(_alintilari_ayikla(yanit, kaynaklar), desenler) if eslesen else None,
            "elle_dogrula": bool(eslesen) and not sayfalar and any(elle_dogrulanmali(a) for a in m["adlar"])}


def etiketle(yanit: str | None, kaynaklar: list[str] | None, marka, rakipler: list | None = None,
             durum: str | None = None, yanit_baglantilari: list[str] | None = None,
             aramasiz: bool | None = None) -> dict:
    """Bir denemenin sonucu (G09) ve rakip sayımı.

    `kaynaklar`: motorun **kaynak olarak gösterdiği** adresler (kaynak paneli, kaynak çipi).
    `yanit_baglantilari`: yanıtın içinde geçen diğer bağlantılar (ör. önerilen işletmenin
    "web sitesini ziyaret et" bağlantısı). Markanın sitesi yalnızca burada geçiyorsa sonuç
    'kaynak gösterildi' değil, bağlantılı 'anıldı' olur (`baglantili`).
    `durum`: toplayıcının bildirdiği özel durum: 'yanıt çıkmadı' ya da 'okunamadı'.
    Bunlar 'yok' sayılmaz ve oran hesabına girmez.
    `aramasiz`: motorun arama yapmadan yanıtladığı biliniyorsa True, arama izi görüldüyse
    False, bilinmiyorsa None. Kaynak sayısından çıkarılmaz.
    """
    m = _marka(marka)
    kaynaklar = kaynaklari_temizle(kaynaklar or [])
    baglantilar = [b for b in kaynaklari_temizle(yanit_baglantilari or []) if b not in kaynaklar]
    if durum in ("yanıt çıkmadı", "okunamadı"):
        return {"etiket": durum, "kaynak_gosterildi": False, "anildi": False, "baglantili": False,
                "konum": None, "kaynak_sirasi": None, "kaynak_sayfalari": [], "kaynaklar": kaynaklar,
                "yanit_baglantilari": baglantilar, "rakipler": {}, "elle_dogrula": False,
                "aramasiz": None, "anildi_kaynak_baskasi": False}
    yanit = yanit or ""
    if not yanit.strip():
        return etiketle(None, kaynaklar, marka, rakipler, durum="okunamadı")
    hepsi = kaynaklar + baglantilar

    def sonuc(tanim: dict) -> dict:
        iz = _iz(yanit, hepsi, tanim)
        kaynak_sayfalari = [k for k in kaynaklar if alan_adi(k) in tanim["alanlar"]]
        baglantili = not kaynak_sayfalari and any(alan_adi(b) in tanim["alanlar"] for b in baglantilar)
        etiket = "kaynak gösterildi" if kaynak_sayfalari else ("anıldı" if iz["anildi"] or baglantili else "yok")
        konum = iz["konum"]
        if kaynak_sayfalari and not iz["anildi"]:
            konum = {"tur": "yalnızca kaynak listesinde"}
        elif baglantili and not iz["anildi"]:
            konum = {"tur": "yalnızca yanıt içi bağlantı"}
        sira = next((n for n, k in enumerate(kaynaklar, 1) if alan_adi(k) in tanim["alanlar"]), None)
        return {"etiket": etiket, "kaynak": bool(kaynak_sayfalari), "anildi": iz["anildi"] or baglantili,
                "baglantili": baglantili, "eslesen": iz["eslesen"], "konum": konum, "kaynak_sirasi": sira,
                "kaynak_sayfalari": kaynak_sayfalari, "elle_dogrula": iz["elle_dogrula"]}

    s = sonuc(m)
    rakip_sonuc = {}
    for r in rakipler or []:
        rm = _marka(r)
        rs = sonuc(rm)
        rakip_sonuc[rm["ad"]] = {"etiket": rs["etiket"], "baglantili": rs["baglantili"],
                                 "konum": rs["konum"], "kaynak_sirasi": rs["kaynak_sirasi"]}
    return {"etiket": s["etiket"], "kaynak_gosterildi": s["kaynak"], "anildi": s["anildi"],
            "baglantili": s["baglantili"], "eslesen": s["eslesen"], "konum": s["konum"],
            "kaynak_sirasi": s["kaynak_sirasi"], "kaynak_sayfalari": s["kaynak_sayfalari"],
            "kaynaklar": kaynaklar, "yanit_baglantilari": baglantilar, "rakipler": rakip_sonuc,
            "elle_dogrula": s["elle_dogrula"],
            # G07: arama yapılıp yapılmadığı toplayıcının gördüğü izlerden gelir; bilinmiyorsa None
            "aramasiz": aramasiz,
            # H07: marka anılıyor ama kaynak olarak başka siteler gösteriliyor
            "anildi_kaynak_baskasi": s["anildi"] and not s["kaynak"] and bool(kaynaklar)}


# ---------------------------------------------------------------- dosyalar

OLCUM_SUTUNLARI = ["tarih", "motor", "dil", "ulke", "soru_no", "soru_turu", "soru", "deneme", "yol",
                   "etiket", "kaynak_gosterildi", "anildi", "baglantili", "konum", "kaynak_sirasi",
                   "aramasiz", "arama_izi", "elle_dogrula", "anildi_kaynak_baskasi", "rakipler",
                   "kaynak_sayfalari", "kaynaklar", "yanit_baglantilari", "sorgular", "yanit_dosyasi",
                   "ekran", "not"]
_LISTE_SUTUNLARI = ("kaynak_sayfalari", "kaynaklar", "yanit_baglantilari", "sorgular", "arama_izi")
_JSON_SUTUNLARI = ("konum", "rakipler")
_MANTIK_SUTUNLARI = ("kaynak_gosterildi", "anildi", "baglantili", "elle_dogrula", "anildi_kaynak_baskasi")
# `aramasiz` üç değerlidir: evet / hayır / bilinmiyor
_ARAMASIZ_YAZ = {True: "evet", False: "hayır", None: "bilinmiyor"}
_ARAMASIZ_OKU = {"evet": True, "hayır": False}


def satir_olustur(deneme: dict, marka, rakipler: list | None = None) -> dict:
    """Toplanan bir denemeyi (motor, soru, yanit, kaynaklar…) ölçüm satırına çevirir."""
    durum = deneme.get("durum")
    s = etiketle(deneme.get("yanit"), deneme.get("kaynaklar"), marka, rakipler,
                 durum=durum if durum in ("yanıt çıkmadı", "okunamadı") else None,
                 yanit_baglantilari=deneme.get("yanit_baglantilari"), aramasiz=deneme.get("aramasiz"))
    satir = {k: deneme.get(k) for k in ("tarih", "motor", "dil", "ulke", "soru_no", "soru_turu", "soru",
                                        "deneme", "yol", "sorgular", "arama_izi", "yanit_dosyasi",
                                        "ekran", "not")}
    satir["tarih"] = satir["tarih"] or datetime.date.today().isoformat()
    satir["dil"] = satir["dil"] or "tr"
    satir["ulke"] = satir["ulke"] or "TR"
    satir["soru_turu"] = satir["soru_turu"] or "markasiz"
    satir["sorgular"] = satir["sorgular"] or []
    satir["arama_izi"] = satir["arama_izi"] or []
    satir.update({k: s[k] for k in ("etiket", "kaynak_gosterildi", "anildi", "baglantili", "konum",
                                    "kaynak_sirasi", "aramasiz", "elle_dogrula", "anildi_kaynak_baskasi",
                                    "rakipler", "kaynak_sayfalari", "kaynaklar", "yanit_baglantilari")})
    # Toplayıcı kaynak panelini okuyamadıysa ve marka yanıtta görünüyorsa sonuç elle doğrulanır
    if deneme.get("panel_okunamadi") and s["etiket"] in ("anıldı", "yok"):
        satir["elle_dogrula"] = True
    return satir


def _kilitli_ac(yol: str, kip: str):
    """Dosyayı açar ve (destekleyen sistemde) yazma kilidi alır; art arda eklemeler birbirini bozmaz."""
    dosya = open(yol, kip, encoding="utf-8", newline="")
    try:
        import fcntl
        fcntl.flock(dosya.fileno(), fcntl.LOCK_EX)
    except (ImportError, OSError):
        pass
    return dosya


def olcum_yaz(yol: str, satirlar: list[dict], ekle: bool = False) -> None:
    """Denemeleri `olcum.csv` biçiminde yazar (her deneme bir satır)."""
    var = ekle and os.path.exists(yol) and os.path.getsize(yol) > 0
    if var:
        with open(yol, encoding="utf-8", newline="") as eski:
            baslik = next(csv.reader(eski), [])
        if baslik != OLCUM_SUTUNLARI:  # eski sütun düzeni: dosya yeni düzende yeniden yazılır
            satirlar = olcum_oku(yol) + list(satirlar)
            var = False
    with _kilitli_ac(yol, "a" if var else "w") as dosya:
        yazici = csv.DictWriter(dosya, fieldnames=OLCUM_SUTUNLARI, extrasaction="ignore")
        if not var:
            yazici.writeheader()
        for s in satirlar:
            kayit = dict(s)
            for k in _LISTE_SUTUNLARI:
                kayit[k] = " | ".join(kayit.get(k) or [])
            for k in _JSON_SUTUNLARI:
                kayit[k] = json.dumps(kayit.get(k), ensure_ascii=False) if kayit.get(k) else ""
            for k in _MANTIK_SUTUNLARI:
                kayit[k] = "" if kayit.get(k) is None else ("evet" if kayit[k] else "hayır")
            kayit["aramasiz"] = _ARAMASIZ_YAZ.get(kayit.get("aramasiz"), "bilinmiyor")
            yazici.writerow(kayit)


def olcum_oku(yol: str) -> list[dict]:
    with open(yol, encoding="utf-8", newline="") as dosya:
        satirlar = list(csv.DictReader(dosya))
    for s in satirlar:
        for k in _LISTE_SUTUNLARI:
            s[k] = [p.strip() for p in (s.get(k) or "").split("|") if p.strip()]
        for k in _JSON_SUTUNLARI:
            s[k] = json.loads(s[k]) if s.get(k) else None
        for k in _MANTIK_SUTUNLARI:
            s[k] = {"evet": True, "hayır": False}.get(s.get(k) or "")
        s["aramasiz"] = _ARAMASIZ_OKU.get(s.get("aramasiz") or "")
        s["kaynak_sirasi"] = int(s["kaynak_sirasi"]) if s.get("kaynak_sirasi") else None
    return satirlar


# ---------------------------------------------------------------- toplama (H grubu)

def _oran(pay: int, payda: int) -> str:
    return f"{pay}/{payda}" if payda else "ölçülmedi"


def ozetle(satirlar: list[dict], marka, rakipler: list | None = None) -> dict:
    """Denemeleri tablolara toplar: H01 soru × motor, H02 oranlar, H03 rakipler, H05 sayfalarımız,
    H06 diğer kaynaklar, H07, H08 sorgular, H09 sahiplik haritası, H11 yanıt çıkmayanlar."""
    m = _marka(marka)
    rakip_adlari = [_marka(r)["ad"] for r in rakipler or []]
    rakip_alanlari = {a: _marka(r)["ad"] for r in rakipler or [] for a in _marka(r)["alanlar"]}
    motorlar = sorted({s["motor"] for s in satirlar})
    sorular: dict[str, dict] = {}
    for s in satirlar:
        anahtar = s.get("soru_no") or s["soru"]
        sorular.setdefault(anahtar, {"soru_no": s.get("soru_no"), "soru": s["soru"],
                                     "soru_turu": s.get("soru_turu") or "markasiz"})

    def olculen(liste):
        return [s for s in liste if s["etiket"] in ("kaynak gösterildi", "anıldı", "yok")]

    def gorunen(liste):
        return [s for s in liste if s["etiket"] in ("kaynak gösterildi", "anıldı")]

    tablo, harita, yanitsiz = [], {"bizde": [], "çekişmeli": [], "yokuz": [], "ölçülmedi": []}, []
    for anahtar, soru in sorular.items():
        satir = {**soru, "motorlar": {}}
        hepsi = [s for s in satirlar if (s.get("soru_no") or s["soru"]) == anahtar]
        for motor in motorlar:
            ds = [s for s in hepsi if s["motor"] == motor]
            if not ds:
                continue
            ol = olculen(ds)
            sayim = Counter(s["etiket"] for s in ds)
            satir["motorlar"][motor] = {
                "deneme": len(ds), "olculen": len(ol), "gorunen": len(gorunen(ds)),
                "kaynak": sayim["kaynak gösterildi"], "anildi": sayim["anıldı"], "yok": sayim["yok"],
                "yanit_cikmadi": sayim["yanıt çıkmadı"], "okunamadi": sayim["okunamadı"],
                "hucre": (f"{_oran(len(gorunen(ds)), len(ol))}"
                          + (f" ({sayim['kaynak gösterildi']} kaynak, {sayim['anıldı']} anılma)" if gorunen(ds) else "")
                          + (f" · {sayim['yanıt çıkmadı']} yanıt çıkmadı" if sayim["yanıt çıkmadı"] else "")
                          + (f" · {sayim['okunamadı']} okunamadı" if sayim["okunamadı"] else ""))}
            if sayim["yanıt çıkmadı"]:
                yanitsiz.append({"soru": soru["soru"], "motor": motor, "kac": sayim["yanıt çıkmadı"]})
        tablo.append(satir)
        if soru["soru_turu"] != "markali":
            ol = olculen(hepsi)
            if not ol:
                harita["ölçülmedi"].append(soru["soru"])
            else:
                oran = len(gorunen(hepsi)) / len(ol)
                harita["bizde" if oran >= 2 / 3 else ("çekişmeli" if oran > 0 else "yokuz")].append(soru["soru"])

    # H02 / H03: görünürlük oranı yalnızca markasız ve karşılaştırma sorularından hesaplanır;
    # bilgi ve markalı sorular ayrı yazılır; motorlar toplanmaz
    def tur(s):
        return s.get("soru_turu") or "markasiz"

    oranlar, rakip_tablosu = {}, {}
    for motor in motorlar:
        tumu = [s for s in satirlar if s["motor"] == motor]
        ds = [s for s in tumu if tur(s) in ("markasiz", "karsilastirma")]
        ol = olculen(ds)
        oranlar[motor] = {
            "olculen": len(ol), "gorunen": len(gorunen(ds)),
            "kaynak": sum(s["etiket"] == "kaynak gösterildi" for s in ds),
            "anildi": sum(s["etiket"] == "anıldı" for s in ds),
            "baglantili_anilma": sum(bool(s.get("baglantili")) for s in ol),
            "oran": _oran(len(gorunen(ds)), len(ol)),
            "oran_tabani": "markasız + karşılaştırma soruları",
            "bilgi_sorulari": _oran(len(gorunen([s for s in tumu if tur(s) == "bilgi"])),
                                    len(olculen([s for s in tumu if tur(s) == "bilgi"]))),
            "markali_sorular": _oran(len(gorunen([s for s in tumu if tur(s) == "markali"])),
                                     len(olculen([s for s in tumu if tur(s) == "markali"]))),
            "olculmeyen": len(ds) - len(ol),
            "aramasiz": sum(s.get("aramasiz") is True for s in olculen(tumu)),
            "arama_bilinmiyor": sum(s.get("aramasiz") is None for s in olculen(tumu))}
        rakip_tablosu[motor] = {m["ad"]: oranlar[motor]["oran"]}
        for ad in rakip_adlari:
            g = sum(1 for s in ol if ((s.get("rakipler") or {}).get(ad) or {}).get("etiket")
                    in ("kaynak gösterildi", "anıldı"))
            rakip_tablosu[motor][ad] = _oran(g, len(ol))

    # H05 / H06 / kaynaklar.csv
    kaynak_sayim: dict[str, dict] = {}
    for s in satirlar:
        for k in s.get("kaynaklar") or []:
            kayit = kaynak_sayim.setdefault(k, {"sayfa": k, "site": alan_adi(k), "kac_kez": 0,
                                               "motorlar": set(), "sorular": set()})
            kayit["kac_kez"] += 1
            kayit["motorlar"].add(s["motor"])
            kayit["sorular"].add(s.get("soru_no") or s["soru"])
    kaynak_listesi = []
    for k in kaynak_sayim.values():
        kimin = "marka" if k["site"] in m["alanlar"] else rakip_alanlari.get(k["site"], "")
        kaynak_listesi.append({"site": k["site"], "sayfa": k["sayfa"], "kac_kez": k["kac_kez"],
                               "motorlar": sorted(k["motorlar"]), "soru_sayisi": len(k["sorular"]),
                               "kimin": kimin})
    kaynak_listesi.sort(key=lambda k: (-k["kac_kez"], k["sayfa"]))
    site_sayim = Counter()
    for k in kaynak_listesi:
        if k["kimin"] != "marka":
            site_sayim[k["site"]] += k["kac_kez"]
    sorgu_sayim = Counter(q for s in satirlar for q in s.get("sorgular") or [])
    # Yanıt içinde bağlantısı verilen siteler: kaynak değil, çoğu zaman önerilen işletmeler.
    # Rakip verilmediyse rakip adayları buradan ve yanıt metinlerinden seçilir.
    onerilen = Counter()
    for s in satirlar:
        for site in {alan_adi(b) for b in s.get("yanit_baglantilari") or []}:
            if site and site not in m["alanlar"]:
                onerilen[site] += 1
    return {
        "marka": m, "motorlar": motorlar, "deneme_sayisi": len(satirlar),
        "soru_motor_tablosu": tablo,                                             # H01
        "gorunurluk": oranlar,                                                   # H02
        "rakip_karsilastirmasi": rakip_tablosu,                                  # H03
        "rakip_notu": None if rakip_adlari else
        "Rakip verilmedi: H03 ölçülmedi. Adaylar `yanit_icinde_baglantisi_verilen_siteler` ve yanıt "
        "metinlerinden seçilir, kullanıcıya onaylatılır, sonra `--yeniden-etiketle` ile eklenir.",
        "yanit_icinde_baglantisi_verilen_siteler": [{"site": s, "deneme": n} for s, n in onerilen.most_common(15)],
        "sayfalarimiz": [k for k in kaynak_listesi if k["kimin"] == "marka"],    # H05
        "en_cok_gosterilen_siteler": [{"site": s, "kac_kez": n} for s, n in site_sayim.most_common(10)],  # H06
        "anildi_kaynak_baskasi": [{"soru": s["soru"], "motor": s["motor"], "kaynaklar": s["kaynaklar"][:5]}
                                  for s in satirlar if s.get("anildi_kaynak_baskasi")],  # H07
        "motor_sorgulari": [{"sorgu": q, "kac_kez": n} for q, n in sorgu_sayim.most_common(20)],  # H08
        "sahiplik_haritasi": harita,                                             # H09
        "yanit_cikmayanlar": yanitsiz,                                           # H11
        "elle_dogrulanacak": [{"soru": s["soru"], "motor": s["motor"], "deneme": s.get("deneme")}
                              for s in satirlar if s.get("elle_dogrula")],
        "kaynaklar": kaynak_listesi,
        "uyari": "Anlık görünümdür; yanıtlar kişiye, konuma ve zamana göre değişir. Sıralama ölçümü değildir.",
    }


def kaynaklar_yaz(yol: str, ozet: dict) -> None:
    """`kaynaklar.csv`: gösterilen bütün kaynaklar."""
    with open(yol, "w", encoding="utf-8", newline="") as dosya:
        yazici = csv.writer(dosya)
        yazici.writerow(["site", "sayfa", "kac_kez", "soru_sayisi", "motorlar", "kimin", "tur", "marka_aniliyor"])
        for k in ozet["kaynaklar"]:
            # `kimin`: marka / rakibin adı / boş (üçüncü taraf). Tür ve "marka anılıyor mu"
            # sayfa açılarak elle doldurulur (F01, F03)
            yazici.writerow([k["site"], k["sayfa"], k["kac_kez"], k["soru_sayisi"],
                             " | ".join(k["motorlar"]), k["kimin"], "", ""])


def dosyadan_ozetle(olcum_csv: str, marka, rakipler: list | None = None,
                    kaynaklar_csv: str | None = None, yeniden: bool = False) -> dict:
    """`seo-crew yz-ozet` komutunun gövdesi. `yeniden=True` (`--yeniden-etiketle`): önce kayıtlı
    yanıt dosyaları yeni marka / rakip listesiyle yeniden etiketlenir ve `olcum.csv` güncellenir."""
    if yeniden:
        satirlar = yeniden_etiketle(olcum_csv, marka, rakipler)
        olcum_yaz(olcum_csv, satirlar)
    else:
        satirlar = olcum_oku(olcum_csv)
    ozet = ozetle(satirlar, marka, rakipler)
    if yeniden:
        ozet["yeniden_etiketlendi"] = {
            "satir": len(satirlar),
            "yanit_dosyasi_bulunamayan": sum(1 for s in satirlar if s.get("_yanit_yok"))}
    if kaynaklar_csv:
        kaynaklar_yaz(kaynaklar_csv, ozet)
        ozet["kaynaklar_dosyasi"] = kaynaklar_csv
    return ozet


def yeniden_etiketle(olcum_csv: str, marka, rakipler: list | None = None) -> list[dict]:
    """Kayıtlı yanıt dosyalarını yeniden tarar: marka adı listesi değiştiğinde ya da rakipler
    yanıtlar alındıktan sonra belirlendiğinde etiketleri ve rakip sütununu yeniden üretir.
    Yanıt dosyası bulunamayan satırın eski etiketi korunur (rakip sütunu güncellenemez)."""
    satirlar = olcum_oku(olcum_csv)
    kok = Path(olcum_csv).parent
    yeni = []
    for s in satirlar:
        dosya = s.get("yanit_dosyasi")
        yanit = None
        if dosya:
            for aday in ((Path(dosya),) if os.path.isabs(dosya) else (kok / dosya, kok / "kanit" / dosya)):
                if aday.exists():
                    yanit = aday.read_text(encoding="utf-8")
                    break
        durum = s["etiket"] if s["etiket"] in ("yanıt çıkmadı", "okunamadı") else None
        if yanit is None and not durum:
            yeni.append({**s, "_yanit_yok": True})
            continue
        satir = satir_olustur({**s, "yanit": yanit, "durum": durum}, marka, rakipler)
        satir["elle_dogrula"] = bool(satir["elle_dogrula"] or s.get("elle_dogrula"))
        yeni.append(satir)
    return yeni


# ---------------------------------------------------------------- komut satırı yardımcıları

def marka_coz(marka: str, alanlar: list[str] | None = None,
              rakipler: list[str] | None = None) -> tuple[dict, list[dict]]:
    """Komut satırı girdisinden marka ve rakip tanımı.

    `marka` bir `.json` dosyasıysa oradan okunur:
    {"marka": {"ad", "adlar": [..], "alanlar": [..]}, "rakipler": [{..}, ..]}.
    Değilse marka adıdır; `alanlar` alan adları, `rakipler` "Ad" ya da "Ad=alan.com,alan2.com" biçimindedir.
    """
    if marka.lower().endswith(".json"):
        with open(marka, encoding="utf-8") as dosya:
            veri = json.load(dosya)
        m = veri.get("marka", veri)
        return _marka(m), [_marka(r) for r in veri.get("rakipler", [])]
    m = _marka({"ad": marka, "adlar": [marka], "alanlar": alanlar or []})
    rakip_listesi = []
    for r in rakipler or []:
        ad, _, alan = r.partition("=")
        rakip_listesi.append(_marka({"ad": ad.strip(), "adlar": [ad.strip()],
                                     "alanlar": [x.strip() for x in alan.split(",") if x.strip()]}))
    return m, rakip_listesi


def _goreli(yol: str | None, kok: Path) -> str | None:
    """Kanıt dosyası yolunu `olcum.csv`'nin bulunduğu klasöre göre yazar; olmuyorsa mutlak bırakır."""
    if not yol:
        return yol
    try:
        return str(Path(yol).resolve().relative_to(kok.resolve()))
    except ValueError:
        return str(Path(yol).resolve())


def denemeleri_ekle(olcum_csv: str, denemeler: list[dict], marka, rakipler: list | None = None) -> list[dict]:
    """`sor` çıktısındaki denemeleri etiketleyip `olcum.csv` dosyasına ekler."""
    kok = Path(olcum_csv).resolve().parent
    satirlar = []
    for d in denemeler:
        s = satir_olustur(d, marka, rakipler)
        s["yanit_dosyasi"] = _goreli(s.get("yanit_dosyasi"), kok)
        s["ekran"] = _goreli(s.get("ekran"), kok)
        satirlar.append(s)
    olcum_yaz(olcum_csv, satirlar, ekle=True)
    return satirlar


def kayitli_ekle(olcum_csv: str, marka, rakipler: list | None, *, motor: str, soru: str,
                 yanit_dosyasi: str | None = None, kaynak_dosyasi: str | None = None,
                 soru_no: str | None = None, soru_turu: str = "markasiz", deneme: int = 1,
                 yol: str = "kullanıcı", durum: str | None = None, sorgular: list[str] | None = None,
                 aciklama: str | None = None, tarih: str | None = None,
                 aramasiz: bool | None = None) -> dict:
    """Elle toplanmış bir yanıtı (ana oturumdaki tarayıcı ya da kullanıcı) etiketleyip ölçüme ekler.

    `yanit_dosyasi`: yanıtın tam metni. `kaynak_dosyasi`: satır başına bir adres; verilmezse
    yanıt metnindeki adresler kaynak sayılır."""
    yanit = Path(yanit_dosyasi).read_text(encoding="utf-8") if yanit_dosyasi else None
    if kaynak_dosyasi:
        kaynaklar = [s.strip() for s in Path(kaynak_dosyasi).read_text(encoding="utf-8").splitlines()]
    else:
        kaynaklar = re.findall(r"https?://[^\s)\]>\"']+", yanit or "")
    kok = Path(olcum_csv).parent
    goreli = None
    if yanit_dosyasi:
        try:
            goreli = str(Path(yanit_dosyasi).resolve().relative_to(kok.resolve()))
        except ValueError:
            goreli = yanit_dosyasi
    satir = satir_olustur({"tarih": tarih, "motor": motor, "soru": soru, "soru_no": soru_no,
                           "soru_turu": soru_turu, "deneme": deneme, "yol": yol, "durum": durum,
                           "yanit": yanit, "kaynaklar": kaynaklar, "sorgular": sorgular or [],
                           "aramasiz": aramasiz,
                           "yanit_dosyasi": goreli, "not": aciklama}, marka, rakipler)
    olcum_yaz(olcum_csv, [satir], ekle=True)
    return satir


# ---------------------------------------------------------------- toplama (tarayıcı)

ARA_SN = 20          # aynı motora iki deneme arasındaki en az süre (saniye); çağrılar arasında da uygulanır
EN_AZ_YANIT = 80     # arayüz metni ayıklandıktan sonra bundan kısa kalan metin yanıt sayılmaz

MOTORLAR = {
    "chatgpt": {
        "ad": "ChatGPT", "adres": "https://chatgpt.com/?q={soru}", "giris_kutusu": None,
        "durdur": r"Oluşturmayı durdur|Yanıtı durdur|Stop generating|Stop streaming",
        # kaynaklar "Diğer işlemler" menüsündeki bir öğenin açtığı pencerededir
        "kaynak_menusu": (r"^(Diğer işlemler|More actions)$",
                          r"Kaynakları görüntüle|Kaynaklar|View sources|Sources"),
        "harita": "main a[href*='mapbox.com'], main canvas.mapboxgl-canvas",
        "yanit_kok": "main",
    },
    "gemini": {
        "ad": "Gemini", "adres": "https://gemini.google.com/app",
        "giris_kutusu": "div.ql-editor[contenteditable='true']",
        "durdur": r"Yanıtı durdur|Stop response|Stop generating",
        "kaynak_secici": "source-inline-chip",
        "yanit_kok": "model-response",
        "kaydirici": "infinite-scroller.chat-history",
    },
    "perplexity": {"ad": "Perplexity", "adres": "https://www.perplexity.ai/search?q={soru}",
                   "giris_kutusu": None, "yanit_kok": "main"},
    "google-mod": {"ad": "Google Yapay Zekâ Modu",
                   "adres": "https://www.google.com.tr/search?q={soru}&udm=50&hl=tr&gl=tr",
                   "giris_kutusu": None, "yanit_kok": "main"},
    "google-ozet": {"ad": "Google Yapay Zekâ Özetleri",
                    "adres": "https://www.google.com.tr/search?q={soru}&hl=tr&gl=tr",
                    "giris_kutusu": None, "yanit_kok": "main"},
}
# Sayfada görülürse deneme durur; hiçbiri aşılmaz.
_ENGELLER = [
    (r"/sorry/|sıra dışı bir trafik|unusual traffic", "bot denetimi: Google 'sıra dışı trafik' sayfası çıktı"),
    (r"verify you are human|insan olduğunuzu doğrulayın|just a moment|bir dakika lütfen|"
     r"checking your browser|captcha", "bot denetimi: doğrulama / CAPTCHA sayfası çıktı"),
    (r"kaydolun ve isteğinizi tekrar edin|sign up and (?:try|repeat) your request|"
     r"log in to continue|devam etmek için oturum açın|giriş yaparak devam", "giriş / kayıt isteniyor"),
    (r"accounts\.google\.com/|/auth/login|/login\?", "giriş sayfasına yönlendirildi"),
]
_RIZA_DUGMELERI = ("Tümünü reddet", "Reject all", "Reddet", "Hepsini reddet")
_OZET_BASLIKLARI = ("Yapay zeka özeti", "Yapay Zeka Özeti", "AI Overview", "AI özeti")
# Yanıt bitmeden görülen ara durumlar ve motorun kendi hata iletileri
_SURUYOR = re.compile(r"^\s*(web'de aranıyor|aranıyor|düşünüyor|yanıt oluşturuluyor|analiz ediliyor|"
                      r"searching the web|searching|thinking|generating)\s*(…|\.{3})?\s*$", re.I | re.M)
_MOTOR_HATASI = re.compile(r"^\s*(bir hata oluştu|bir şeyler ters gitti|something went wrong|"
                           r"an error occurred|yanıt oluşturulamadı)\s*$", re.I | re.M)
# Yanıt metninde "arama yapıldı" izleri (zayıf iz: tek başına karar verdirmez, yalnızca kaydedilir)
_ARAMA_IFADESI = re.compile(r"yaptığım araştırma|araştırmama göre|web'de ara(dım|ndı)|"
                            r"güncel kaynaklara göre|kaynaklara baktığımda", re.I)
# Yanıta ait olmayan arayüz satırları (tam satır eşleşmesi; katlanmış biçimde karşılaştırılır)
_ARAYUZ_SATIRLARI = {katla(s) for s in (
    "Oturum aç", "Ücretsiz kaydol", "Kaydol", "Kopyala", "Yanıtı kopyala", "Paylaş", "Diğer işlemler",
    "Kaynakları görüntüle", "Kaynaklar", "Görünümü sıfırla", "Haritayı genişlet", "© Mapbox",
    "© OpenStreetMap", "Improve this map", "Gemini şunu dedi:", "Otomatik", "Gemini Hakkında",
    "Abonelikler", "İşletmeler İçin", "Tekrar dene", "Bir hata oluştu", "Web'de aranıyor",
    "ChatGPT şunu dedi:", "Şunu dedin:", "Siz şunu dediniz:")}
_ARAYUZ_DESENLERI = re.compile(
    r"^(sana özel tavsiye ve öneriler için oturum aç\.?|bu sohbeti kaydetmek için oturum aç veya kaydol\.?|chatgpt yapay zekadır ve hata yapabilir\.?.*|"
    r"gemini bir yapay zeka modeli olduğu için hata yapabilir\.?.*|"
    r"google uygulamalarına bağlanmak .* oturum açın\.?|etkinliği kaydetmek için oturum açın\.?|"
    r"siz şunu dediniz:.*|chatgpt can make mistakes\..*|gemini can make mistakes.*)$", re.I)

_BAGLANTI_BETIGI = """
(secici) => { const kokler = Array.from(document.querySelectorAll(secici));
  const kok = kokler.length ? kokler[kokler.length - 1] : (document.querySelector('main') || document.body);
  return Array.from(kok.querySelectorAll('a[href^="http"]')).map(a => a.href); }
"""
_TUM_BAGLANTILAR = "() => Array.from(document.querySelectorAll('a[href^=\"http\"]')).map(a => a.href)"
_DURDUR_BETIGI = """
(desen) => { const d = new RegExp(desen, 'i');
  return Array.from(document.querySelectorAll('button')).some(b =>
    d.test(b.getAttribute('aria-label') || '') && b.offsetParent !== null); }
"""


def arayuzu_ayikla(metin: str) -> str:
    """Yanıt metninden arayüz satırlarını (oturum açma çağrıları, harita düğmeleri, alt bilgi) çıkarır."""
    satirlar = []
    for s in (metin or "").splitlines():
        k = katla(s.strip())
        if k and (k in _ARAYUZ_SATIRLARI or _ARAYUZ_DESENLERI.match(s.strip())):
            continue
        satirlar.append(s.rstrip())
    return re.sub(r"\n{3,}", "\n\n", "\n".join(satirlar)).strip()


def yanit_durumu(ham: str, temiz: str, *, suruyor: bool = False) -> tuple[str | None, str | None]:
    """Kaydedilen metin gerçekten bitmiş bir yanıt mı? Döndürür: (durum, neden).
    Bitmemiş, hata vermiş ya da yalnızca arayüz metni olan deneme 'okunamadı' olur; 'yok' sayılmaz."""
    if suruyor:
        return "okunamadı", "yanıt bekleme süresinde tamamlanmadı (motor hâlâ üretiyordu)"
    if _MOTOR_HATASI.search(ham or ""):
        return "okunamadı", "motor yanıtı tamamlayamadı ('bir hata oluştu' iletisi)"
    if len(temiz) < EN_AZ_YANIT:
        if _SURUYOR.search(ham or ""):
            return "okunamadı", "yanıt yüklenmeden kaydedildi (arama / üretim sürüyordu)"
        return "okunamadı", "yanıt metni bulunamadı ya da yalnızca arayüz metni var"
    if _SURUYOR.search(temiz[-200:]):
        return "okunamadı", "yanıt yüklenmeden kaydedildi (arama / üretim sürüyordu)"
    return None, None


def _ara_bekle(motor: str) -> None:
    """Aynı motora art arda gelen çağrılar arasında en az ARA_SN saniye bırakır (kibar kullanım)."""
    import tempfile
    damga = Path(tempfile.gettempdir()) / f"seo-crew-yz-{motor}.son"
    try:
        gecen = time.time() - damga.stat().st_mtime
        if 0 <= gecen < ARA_SN:
            time.sleep(ARA_SN - gecen)
    except OSError:
        pass


def _ara_damgala(motor: str) -> None:
    import tempfile
    try:
        (Path(tempfile.gettempdir()) / f"seo-crew-yz-{motor}.son").write_text(str(time.time()))
    except OSError:
        pass


def _kaynak_panelleri(sayfa, tanim: dict, PwHata) -> dict:
    """Kaynakları menü ya da çip arkasında tutan arayüzlerde paneli açar ve adresleri toplar.

    Döndürür: {"adresler", "adlar", "ima_edilen", "panel": "okundu" | "yok" | "okunamadı", "neden"}.
    'yok': arayüzde kaynak öğesi yok (motor kaynak göstermedi). 'okunamadı': öğe var ama açılamadı."""
    once = set(sayfa.evaluate(_TUM_BAGLANTILAR))
    s = {"adresler": [], "adlar": [], "ima_edilen": 0, "panel": "yok", "neden": None}

    def yenileri_al() -> int:
        n = 0
        for a in sayfa.evaluate(_TUM_BAGLANTILAR):
            if a not in once and a not in s["adresler"]:
                s["adresler"].append(a)
                n += 1
        return n

    if tanim.get("kaynak_menusu"):
        menu_adi, oge_adi = tanim["kaynak_menusu"]
        try:
            menu = sayfa.get_by_role("button", name=re.compile(menu_adi, re.I))
            if not menu.count():
                # Harita kartlı (yerel) yanıtlarda işlem menüsü ve kaynak penceresi bulunmaz.
                harita = bool(tanim.get("harita")) and sayfa.locator(tanim["harita"]).count() > 0
                if harita:
                    s["neden"] = "harita yanıtı: kaynak menüsü yok"
                else:
                    s["panel"], s["neden"] = "okunamadı", "yanıtın işlem menüsü bulunamadı"
            else:
                menu.last.scroll_into_view_if_needed(timeout=4000)
                menu.last.click(timeout=4000)
                sayfa.wait_for_timeout(1200)
                oge = sayfa.get_by_role("menuitem", name=re.compile(oge_adi, re.I))
                if not oge.count():
                    sayfa.keyboard.press("Escape")   # menüde kaynak öğesi yok: motor kaynak göstermedi
                else:
                    oge.last.click(timeout=4000)
                    sayfa.wait_for_timeout(3500)
                    if yenileri_al():
                        s["panel"] = "okundu"
                    else:
                        s["panel"], s["neden"] = "okunamadı", "kaynak penceresi açıldı ama adres okunamadı"
                    sayfa.keyboard.press("Escape")
                sayfa.wait_for_timeout(500)
        except PwHata as e:
            s["panel"], s["neden"] = "okunamadı", f"kaynak menüsü açılamadı: {str(e).splitlines()[0][:80]}"
    secici = tanim.get("kaynak_secici")
    if secici:
        try:
            cipler = sayfa.locator(secici)
            gorulen: set[str] = set()
            for i in range(min(cipler.count(), 40)):
                etiket = re.sub(r"\s+", " ", cipler.nth(i).inner_text(timeout=2000)).strip()
                if not etiket or etiket in gorulen:
                    continue
                gorulen.add(etiket)
                s["adlar"].append(etiket)
                ek = re.search(r"\+\s*(\d+)\s*$", etiket)   # "Kaynak + 2" çipi 3 kaynağı temsil eder
                s["ima_edilen"] += 1 + (int(ek.group(1)) if ek else 0)
                if len(gorulen) > 12:
                    continue
                try:
                    cipler.nth(i).scroll_into_view_if_needed(timeout=3000)
                    cipler.nth(i).click(timeout=3000)
                    sayfa.wait_for_timeout(1800)
                    yenileri_al()
                    sayfa.keyboard.press("Escape")
                    sayfa.wait_for_timeout(300)
                except PwHata:
                    pass
            if s["adlar"]:
                s["panel"] = "okundu" if s["adresler"] else "okunamadı"
                if not s["adresler"]:
                    s["neden"] = "kaynak çipleri var ama adresleri okunamadı"
        except PwHata as e:
            s["panel"], s["neden"] = "okunamadı", f"kaynak çipleri okunamadı: {str(e).splitlines()[0][:80]}"
    return s


def _engel(adres: str, metin: str) -> str | None:
    hedef = adres + "\n" + metin[:4000]
    for desen, neden in _ENGELLER:
        if re.search(desen, hedef, re.I):
            return neden
    return None


def _yanit_metni(sayfa_metni: str, soru: str) -> str:
    """Sayfa metninden yanıtı ayırır: sorunun son geçtiği yerden sonrası."""
    i = sayfa_metni.rfind(soru)
    if i == -1:
        i = katla(sayfa_metni).rfind(katla(soru))
    return (sayfa_metni[i + len(soru):] if i != -1 else sayfa_metni).strip()


def _tam_ekran_goruntusu(sayfa, tanim: dict, yol: Path, PwHata) -> None:
    """Yanıtın tamamını görüntüler. Yanıt bir iç kaydırıcıdaysa pencere onun boyuna uzatılır."""
    try:
        sayfa.keyboard.press("Escape")  # açık kalmış ipucu / açılır pencere varsa kapat
        kaydirici = tanim.get("kaydirici")
        if kaydirici and sayfa.locator(kaydirici).count():
            boy = sayfa.locator(kaydirici).first.evaluate("e => e.scrollHeight")
            sayfa.set_viewport_size({"width": 1366, "height": int(min(max(boy + 260, 900), 12000))})
            sayfa.wait_for_timeout(800)
            sayfa.locator(kaydirici).first.evaluate("e => e.scrollTo(0, 0)")
            sayfa.wait_for_timeout(300)
    except PwHata:
        pass
    sayfa.screenshot(path=str(yol), full_page=True)


def sor(motor: str, soru: str, *, tekrar: int = 3, klasor: str | None = None,
        bekleme_sn: int = 120, soru_no: str | None = None, soru_turu: str = "markasiz",
        ara_sn: int = ARA_SN) -> dict:
    """Bir motora giriş yapmadan soru sorar; her deneme yeni, temiz bir oturumdur (G06).

    Motora 'internette ara' denmez (G07). Giriş, kayıt ya da bot denetimi çıkarsa deneme
    'okunamadı' olur ve nedeni `olculmeyen` içine yazılır; denetim aşılmaz, hesap açılmaz.
    Yanıt bitmeden kaydedilen, motorun hata verdiği ya da yalnızca arayüz metni içeren deneme
    de 'okunamadı' olur; 'yok' sayılmaz. Denemeler arasında (çağrılar arasında da) en az
    `ara_sn` saniye beklenir. Motorlar sırayla çalıştırılır, aynı anda değil.
    """
    sonuc: dict = {"motor": motor, "soru": soru, "denemeler": [], "olculmeyen": [], "olgular": {}}
    if motor not in MOTORLAR:
        sonuc["hata"] = f"Bilinmeyen motor: {motor}. Seçenekler: {', '.join(MOTORLAR)}"
        return sonuc
    if "PLAYWRIGHT_BROWSERS_PATH" not in os.environ:
        kok = Path(os.environ.get("SEO_CREW_EV", Path(__file__).resolve().parent.parent))
        os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(kok / "tarayicilar")
    try:
        from playwright.sync_api import Error as PwHata, sync_playwright
    except ImportError:
        sonuc["hata"] = "Tarayıcı kurulu değil; `seo-crew kur` çalıştırılmalı"
        sonuc["olculmeyen"].append({"motor": motor, "neden": sonuc["hata"]})
        return sonuc
    from . import ag
    tanim = MOTORLAR[motor]
    hedef = Path(klasor).resolve() if klasor else None
    if hedef:
        hedef.mkdir(parents=True, exist_ok=True)
    bugun = datetime.date.today().isoformat()
    ek = re.sub(r"[^a-z0-9]+", "-", katla(soru_no or soru))[:40].strip("-")
    try:
        with sync_playwright() as pw:
            tarayici = pw.chromium.launch()
            for no in range(1, tekrar + 1):
                if ara_sn:
                    if no > 1:
                        time.sleep(ara_sn)  # kibar kullanım: denemeler arasında bekle
                    else:
                        _ara_bekle(motor)   # önceki çağrıdan bu yana yeterli süre geçmediyse bekle
                deneme = {"tarih": bugun, "motor": motor, "dil": "tr", "ulke": "TR", "soru_no": soru_no,
                          "soru_turu": soru_turu, "soru": soru, "deneme": no, "yol": "araç",
                          "yanit": None, "kaynaklar": [], "yanit_baglantilari": [], "sorgular": [],
                          "arama_izi": [], "aramasiz": None, "durum": None, "not": None}
                baglam = tarayici.new_context(viewport={"width": 1366, "height": 900},
                                              user_agent=ag.TARAYICI_UA, locale="tr-TR",
                                              timezone_id="Europe/Istanbul")
                sayfa = baglam.new_page()
                try:
                    sayfa.goto(tanim["adres"].format(soru=urllib.parse.quote(soru)),
                               wait_until="domcontentloaded", timeout=45000)
                    sayfa.wait_for_timeout(3000)
                    for dugme in _RIZA_DUGMELERI:  # çerez / rıza ekranında en az izin veren seçenek
                        try:
                            d = sayfa.get_by_role("button", name=dugme, exact=True)
                            if d.count():
                                d.first.click(timeout=3000)
                                sayfa.wait_for_timeout(1500)
                                break
                        except PwHata:
                            pass
                    engel = _engel(sayfa.url, sayfa.inner_text("body"))
                    if not engel and tanim["giris_kutusu"]:
                        kutu = sayfa.locator(tanim["giris_kutusu"]).first
                        kutu.click(timeout=10000)
                        sayfa.keyboard.type(soru, delay=15)
                        sayfa.keyboard.press("Enter")
                        sayfa.wait_for_timeout(4000)
                    # Yanıtın bitmesini bekle: "durdur" düğmesi kaybolmuş, ara durum metni yok
                    # ve sayfa metni art arda üç ölçümde değişmemiş olmalı.
                    onceki, sabit, gecen, suruyor, arama_goruldu, hata_goruldu = -1, 0, 0, True, False, False
                    dugme_kapanmadi = False
                    while not engel and gecen < bekleme_sn:
                        sayfa.wait_for_timeout(3000)
                        gecen += 3
                        govde = sayfa.inner_text("body")
                        engel = _engel(sayfa.url, govde)
                        uretiyor = bool(tanim.get("durdur")) and sayfa.evaluate(_DURDUR_BETIGI, tanim["durdur"])
                        # "Aranıyor" yazısı bazı arayüzlerde yanıt bittikten sonra da kalır; "durdur"
                        # düğmesi olan motorda bitişi düğme belirler, olmayanda bu yazıya bakılır.
                        ara_durum = not tanim.get("durdur") and bool(_SURUYOR.search(govde[-1500:]))
                        arama_goruldu = arama_goruldu or bool(re.search(r"web'de aranıyor|searching the web",
                                                                         govde, re.I))
                        sabit = sabit + 1 if len(govde) == onceki else 0
                        onceki = len(govde)
                        if _MOTOR_HATASI.search(govde) and sabit >= 3:
                            hata_goruldu = True
                            break
                        if not uretiyor and not ara_durum and sabit >= 3 and gecen >= 12:
                            suruyor = False
                            break
                        # Bazı arayüzlerde "durdur" düğmesi yanıt bittikten sonra da kalır: metin 30 saniye
                        # hiç değişmediyse ve ara durum / hata iletisi yoksa yanıt tamamlanmış sayılır.
                        if uretiyor and not ara_durum and sabit >= 10 and not _MOTOR_HATASI.search(govde):
                            suruyor, dugme_kapanmadi = False, True
                            break
                    govde = sayfa.inner_text("body")
                    if engel:
                        deneme["durum"], deneme["not"] = "okunamadı", engel
                    else:
                        kok_secici = tanim.get("yanit_kok") or "main"
                        kok_el = sayfa.locator(kok_secici)
                        ham = kok_el.last.inner_text() if kok_el.count() else govde
                        ham = _yanit_metni(ham, soru)
                        if motor == "google-ozet":
                            i = max((ham.find(b) for b in _OZET_BASLIKLARI), default=-1)
                            if i == -1:
                                deneme["durum"] = "yanıt çıkmadı"
                                ham = ""
                            else:
                                ham = ham[i:i + 4000]
                                deneme["not"] = "özet bölümü başlığından sonraki metin alındı; sınırı elle doğrulanmalı"
                        yanit = arayuzu_ayikla(ham)
                        if not deneme["durum"]:
                            deneme["durum"], neden = yanit_durumu(govde if hata_goruldu else ham, yanit,
                                                                  suruyor=suruyor and not hata_goruldu)
                            if neden:
                                deneme["not"] = neden
                        deneme["yanit"] = yanit or None
                        if not deneme["durum"]:
                            deneme["durum"] = "okundu"
                            ic = kaynaklari_temizle(sayfa.evaluate(_BAGLANTI_BETIGI, kok_secici))
                            harita = bool(tanim.get("harita")) and sayfa.locator(tanim["harita"]).count() > 0
                            p = _kaynak_panelleri(sayfa, tanim, PwHata)
                            panel = kaynaklari_temizle(p["adresler"])
                            deneme["kaynaklar"] = panel
                            deneme["yanit_baglantilari"] = [a for a in ic if a not in panel]
                            deneme["kaynak_adlari"] = p["adlar"]
                            deneme["kaynak_paneli"] = p["panel"]
                            deneme["panel_okunamadi"] = p["panel"] == "okunamadı"
                            izler = []
                            if panel:
                                izler.append("kaynak paneli")
                            if p["adlar"]:
                                izler.append("kaynak çipi")
                            if harita:
                                izler.append("harita")
                            if any("utm_source=chatgpt" in a for a in sayfa.evaluate(_BAGLANTI_BETIGI, kok_secici)):
                                izler.append("izleme etiketli bağlantı")
                            if arama_goruldu:
                                izler.append("'aranıyor' durumu görüldü")
                            if _ARAMA_IFADESI.search(yanit):
                                izler.append("yanıt metninde arama ifadesi")
                            deneme["arama_izi"] = izler
                            # Arama izi varsa aramalı; hiç iz yoksa ve kaynak öğesi denetlenebildiyse aramasız;
                            # denetlenemediyse bilinmiyor.
                            deneme["aramasiz"] = (False if izler else
                                                  (None if p["panel"] == "okunamadı" else True))
                            notlar = [deneme["not"],
                                      "durdur düğmesi kapanmadı; metin 30 sn değişmediği için tamamlanmış "
                                      "sayıldı, ekran görüntüsüyle karşılaştır" if dugme_kapanmadi else None,
                                      f"kaynak paneli: {p['panel']}" + (f" ({p['neden']})" if p["neden"] else ""),
                                      f"{len(panel)} kaynak adresi, {len(deneme['yanit_baglantilari'])} yanıt içi bağlantı",
                                      ("kaynak adları: " + ", ".join(p["adlar"][:12])) if p["adlar"] else None]
                            if p["adlar"]:
                                notlar.append(f"{len(p['adlar'])} farklı kaynak çipi (aynı kaynak birkaç çipte "
                                              f"yinelenebilir; \"+ N\" çipleri açılarak {len(panel)} farklı adres okundu)")
                            if p["panel"] == "okunamadı":
                                notlar.append("kaynak paneli okunamadı: ekran görüntüsünden doğrula")
                            if harita:
                                notlar.append("yanıtta harita kartları var; kartların kaynak adresi yoktur")
                            deneme["not"] = "; ".join(filter(None, notlar))
                        if hedef and yanit:
                            dosya = hedef / f"{motor}-{ek}-{no}.txt"
                            dosya.write_text(yanit, encoding="utf-8")
                            deneme["yanit_dosyasi"] = str(dosya)
                    if hedef:
                        ekran = hedef / f"{motor}-{ek}-{no}.png"
                        _tam_ekran_goruntusu(sayfa, tanim, ekran, PwHata)
                        deneme["ekran"] = str(ekran)
                except PwHata as e:
                    deneme["durum"], deneme["not"] = "okunamadı", f"tarayıcı hatası: {str(e).splitlines()[0][:160]}"
                finally:
                    baglam.close()
                    _ara_damgala(motor)
                sonuc["denemeler"].append(deneme)
                if deneme["durum"] == "okunamadı" and re.search(r"bot denetimi|giriş", deneme["not"] or ""):
                    break  # aynı engel tekrar denenmez
            tarayici.close()
    except Exception as e:  # tarayıcı başlatılamadı
        sonuc["hata"] = f"Tarayıcı çalıştırılamadı: {type(e).__name__}: {str(e).splitlines()[0]}"
    okunamayan = [d for d in sonuc["denemeler"] if d["durum"] == "okunamadı"]
    if sonuc.get("hata"):
        sonuc["olculmeyen"].append({"motor": motor, "neden": sonuc["hata"], "deneme": len(okunamayan)})
    for neden, kac in Counter(d["not"] for d in okunamayan).items():
        sonuc["olculmeyen"].append({"motor": motor, "neden": neden, "deneme": kac})
    sonuc["olgular"] = {"istenen_deneme": tekrar, "yapilan_deneme": len(sonuc["denemeler"]),
                        "okunan": sum(d["durum"] == "okundu" for d in sonuc["denemeler"]),
                        "yanit_cikmadi": sum(d["durum"] == "yanıt çıkmadı" for d in sonuc["denemeler"]),
                        "ara_sn": ara_sn, "sorgular_gorunuyor": False}
    sonuc["ozet"] = {"motor": motor, "okunan": sonuc["olgular"]["okunan"],
                     "okunamayan": len(okunamayan),
                     "olculmeyen": sonuc["olculmeyen"][0]["neden"] if sonuc["olculmeyen"] else None}
    return sonuc
