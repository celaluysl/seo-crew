"""Ad-adres-telefon tutarlılığı: Türkçe adres ve telefon yazımlarını sadeleştirir,
karşılaştırır; bir sitedeki işletme bilgisini (altbilgi, iletişim sayfası,
JSON-LD, tel: ve WhatsApp bağlantıları) çıkarır ve tutarlılık tablosu kurar.

Yalnızca standart kütüphane kullanır.
"""
from __future__ import annotations

import json
import re
import urllib.parse

from . import ag, html_oku

AYNI, YAZIM, FARK, YOK = "aynı", "yazım farkı", "FARK", "bulunamadı"
ASIL_YOK = "asıl kayıtta yok"      # kaynakta değer var, asıl kayıtta yok: karşılaştırılamadı (FARK değildir)

ILLER = (
    "Adana Adıyaman Afyonkarahisar Ağrı Aksaray Amasya Ankara Antalya Ardahan Artvin Aydın "
    "Balıkesir Bartın Batman Bayburt Bilecik Bingöl Bitlis Bolu Burdur Bursa Çanakkale Çankırı "
    "Çorum Denizli Diyarbakır Düzce Edirne Elazığ Erzincan Erzurum Eskişehir Gaziantep Giresun "
    "Gümüşhane Hakkâri Hatay Iğdır Isparta İstanbul İzmir Kahramanmaraş Karabük Karaman Kars "
    "Kastamonu Kayseri Kilis Kırıkkale Kırklareli Kırşehir Kocaeli Konya Kütahya Malatya Manisa "
    "Mardin Mersin Muğla Muş Nevşehir Niğde Ordu Osmaniye Rize Sakarya Samsun Şanlıurfa Siirt "
    "Sinop Sivas Şırnak Tekirdağ Tokat Trabzon Tunceli Uşak Van Yalova Yozgat Zonguldak"
).split()

_ASCII = str.maketrans("çğıöşüâîû", "cgiosuaiu")


def tr_kucuk(metin: str) -> str:
    """Türkçe kurala göre küçük harfe çevirir (İ → i, I → ı)."""
    return metin.replace("İ", "i").replace("I", "ı").lower().replace("i̇", "i")


def tr_buyuk(metin: str) -> str:
    """Türkçe kurala göre büyük harfe çevirir (i → İ, ı → I)."""
    return metin.replace("i", "İ").replace("ı", "I").upper()


def katla(metin: str) -> str:
    """Yalnızca karşılaştırma için: küçük harf + Türkçe karakterleri ASCII'ye indir."""
    return tr_kucuk(metin).translate(_ASCII)


ILLER_KATLI = {katla(il) for il in ILLER}

# ---------------------------------------------------------------- adres

_KISALTMA = {
    "mah": "mah", "mh": "mah", "mahalle": "mah", "mahallesi": "mah",
    "cad": "cad", "cd": "cad", "cadde": "cad", "caddesi": "cad",
    "sk": "sk", "sok": "sk", "sokak": "sk", "sokagi": "sk",
    "blv": "blv", "bulv": "blv", "bulvar": "blv", "bulvari": "blv",
    "no": "no", "nu": "no", "numara": "numara",
    "kat": "kat", "k": "kat",
    "daire": "d", "d": "d", "da": "d", "dr": "d",
    "apt": "apt", "ap": "apt", "apartman": "apt", "apartmani": "apt",
    "sit": "sit", "sitesi": "sit", "site": "sit",
    "plz": "plaza", "plaza": "plaza", "plazasi": "plaza",
    "blok": "blok", "blk": "blok", "blogu": "blok",
}
_BOS = {"turkiye", "tr", "turkey", "adres", "adresi", "merkez"}
_YOL = ("cad", "sk", "blv")


def _parcala(adres: str) -> list[str]:
    m = katla(adres)
    m = re.sub(r"\bis\s+(merkezi|mrk|merk|mer)\b\.?", " ismrk ", m)
    m = re.sub(r"\b(k|d|no|nu)\s*[:.]\s*(?=\d)", r"\1 ", m)           # K:3  D.5  No:12
    m = re.sub(r"\b(no|nu|kat|daire|k|d)(\d+)\b", r"\1 \2", m)        # no12  k3  d5
    m = re.sub(r"(\d+)\s*/\s*([0-9]{1,4}|[a-z]{1,2})\b", r"\1§\2", m)  # 12/5  23/A korunur
    m = re.sub(r"(\d+)\s*-\s*([a-z])\b", r"\1§\2", m)                 # 23-A
    m = re.sub(r"[^0-9a-z§]+", " ", m)
    return [t for t in m.split() if t]


def adres_coz(adres: str) -> dict:
    """Adresi parçalarına ayırır. Sonuç yalnızca karşılaştırma içindir."""
    cozum = {"mahalle": [], "yollar": [], "kapi": None, "ic": None, "kat": None,
             "posta_kodu": None, "yapilar": [], "kalan": []}
    bekleyen: list[str] = []
    belirtecler = _parcala(adres or "")
    i = 0
    while i < len(belirtecler):
        ham = belirtecler[i]
        t = _KISALTMA.get(ham, ham)
        sonraki = belirtecler[i + 1] if i + 1 < len(belirtecler) else None
        sonraki_sayi = bool(sonraki and re.match(r"^\d", sonraki))
        if t == "mah" and bekleyen:
            cozum["mahalle"] = bekleyen
            bekleyen = []
        elif t in _YOL and bekleyen:
            cozum["yollar"].append((t, bekleyen))
            bekleyen = []
        elif t in ("apt", "sit", "plaza", "ismrk") and bekleyen:
            cozum["yapilar"].append((t, bekleyen))
            bekleyen = []
        elif t == "blok":
            # "B Blok" / "Blok B": blok harfi ilçe / semt adı sanılmasın
            if bekleyen and len(bekleyen[-1]) <= 2:
                cozum["yapilar"].append(("blok", [bekleyen.pop()]))
            elif sonraki and len(sonraki) <= 2 and not sonraki_sayi:
                cozum["yapilar"].append(("blok", [sonraki]))
                i += 1
        elif t == "no" and sonraki_sayi:
            kapi, _, ic = sonraki.partition("§")
            cozum["kapi"] = kapi
            if ic:
                cozum["ic"] = ic
            i += 1
        elif t == "numara" and bekleyen and re.match(r"^\d", bekleyen[-1]) and cozum["kapi"] is None:
            kapi, _, ic = bekleyen.pop().partition("§")
            cozum["kapi"] = kapi
            if ic:
                cozum["ic"] = ic
        elif ham in ("kat", "k") and sonraki_sayi:
            cozum["kat"] = sonraki.split("§")[0]
            i += 1
        elif ham in ("daire", "d", "da", "dr") and sonraki_sayi:
            cozum["ic"] = sonraki.split("§")[0]
            i += 1
        elif re.fullmatch(r"\d{5}", ham) and cozum["posta_kodu"] is None:
            cozum["posta_kodu"] = ham
        elif "§" in ham and cozum["kapi"] is None and cozum["yollar"]:
            kapi, _, ic = ham.partition("§")           # "Bağdat Cad. 23/A"
            cozum["kapi"], cozum["ic"] = kapi, ic
        elif ham in _BOS or ham in ("no", "nu", "numara", "kat", "k", "d", "da", "dr", "daire"):
            pass
        else:
            bekleyen.append(ham)
        i += 1
    # yol adından hemen sonra gelen çıplak sayı kapı numarasıdır: "Moda Cad. 12 Kadıköy"
    if cozum["kapi"] is None and bekleyen and re.fullmatch(r"\d{1,4}[a-z]?", bekleyen[0]) and cozum["yollar"]:
        cozum["kapi"] = bekleyen.pop(0)
    cozum["kalan"] = bekleyen
    return cozum


def _sonek_uzlastir(a: list[str], b: list[str]) -> tuple[bool, list[str], list[str]]:
    """İki parça listesi aynıysa ya da biri diğerinin sonuysa uzlaşır; fazlası döner."""
    if a == b:
        return True, [], []
    if a and b:
        if len(a) > len(b) and a[-len(b):] == b:
            return True, a[:-len(b)], []
        if len(b) > len(a) and b[-len(a):] == a:
            return True, [], b[:-len(a)]
    return False, [], []


def adres_karsilastir(a: str | None, b: str | None) -> dict:
    """İki adresi karşılaştırır: aynı / yazım farkı / FARK / bulunamadı."""
    if not (a or "").strip() or not (b or "").strip():
        return {"karar": YOK, "farklar": [], "notlar": []}
    if re.sub(r"\s+", " ", a).strip() == re.sub(r"\s+", " ", b).strip():
        return {"karar": AYNI, "farklar": [], "notlar": []}
    x, y = adres_coz(a), adres_coz(b)
    farklar: list[str] = []
    notlar: list[str] = []
    kalan_x, kalan_y = list(x["kalan"]), list(y["kalan"])

    yx = {tip: ad for tip, ad in x["yollar"]}
    yy = {tip: ad for tip, ad in y["yollar"]}
    for tip in sorted(set(yx) | set(yy)):
        if tip in yx and tip in yy:
            tamam, fx, fy = _sonek_uzlastir(yx[tip], yy[tip])
            if tamam:
                kalan_x += fx
                kalan_y += fy
            else:
                farklar.append(f"{tip}: {' '.join(yx[tip])} ≠ {' '.join(yy[tip])}")
        else:
            # aynı ad bir tarafta cadde, öbüründe sokak yazılmış olabilir
            diger = yy if tip in yx else yx
            ad = yx.get(tip) or yy.get(tip)
            if any(v == ad for v in diger.values()):
                farklar.append(f"yol türü farklı: {' '.join(ad)}")
            else:
                notlar.append(f"{tip} bir tarafta yazılmamış: {' '.join(ad)}")

    if x["mahalle"] or y["mahalle"]:
        if x["mahalle"] and y["mahalle"]:
            tamam, fx, fy = _sonek_uzlastir(x["mahalle"], y["mahalle"])
            if tamam:
                kalan_x += fx
                kalan_y += fy
            else:
                farklar.append(f"mahalle: {' '.join(x['mahalle'])} ≠ {' '.join(y['mahalle'])}")
        else:
            var, yok_kalan = (x, kalan_y) if x["mahalle"] else (y, kalan_x)
            # mahalle adı karşı tarafta ek olmadan geçiyor olabilir ("Asmalı Mescit, …")
            if all(p in yok_kalan for p in var["mahalle"]):
                for p in var["mahalle"]:
                    yok_kalan.remove(p)
            else:
                notlar.append("mahalle bir tarafta yazılmamış")

    if x["kapi"] and y["kapi"]:
        if x["kapi"] != y["kapi"]:
            farklar.append(f"kapı no: {x['kapi']} ≠ {y['kapi']}")
    elif x["kapi"] or y["kapi"]:
        farklar.append("kapı numarası birincide yok" if y["kapi"] else "kapı numarası ikincide yok")
    if x["ic"] and y["ic"]:
        if x["ic"] != y["ic"]:
            farklar.append(f"iç kapı / daire: {x['ic']} ≠ {y['ic']}")
    elif x["ic"] or y["ic"]:
        notlar.append("iç kapı / daire birincide yazılmamış" if y["ic"] else "iç kapı / daire ikincide yazılmamış")
    if x["kat"] and y["kat"] and x["kat"] != y["kat"]:
        farklar.append(f"kat: {x['kat']} ≠ {y['kat']}")
    if x["posta_kodu"] and y["posta_kodu"]:
        if x["posta_kodu"] != y["posta_kodu"]:
            farklar.append(f"posta kodu: {x['posta_kodu']} ≠ {y['posta_kodu']}")
    elif x["posta_kodu"] or y["posta_kodu"]:
        # eksik posta kodu yazım eksiğidir (D08); FARK yalnızca iki kod birbirinden farklıysa
        notlar.append("posta kodu birincide yok" if y["posta_kodu"] else "posta kodu ikincide yok")

    yap_x = {" ".join(ad) for tip, ad in x["yapilar"] if tip != "blok"}
    yap_y = {" ".join(ad) for tip, ad in y["yapilar"] if tip != "blok"}
    if yap_x != yap_y and (yap_x or yap_y):
        notlar.append("bina / site adı bir tarafta farklı ya da yok")

    kx, ky = set(kalan_x), set(kalan_y)
    if kx != ky:
        fazla = (kx - ky) | (ky - kx)
        if fazla <= ILLER_KATLI:
            notlar.append("il adı bir tarafta yazılmamış")
        elif kx <= ky or ky <= kx:
            notlar.append("bir tarafta ek bilgi var: " + " ".join(sorted(fazla)))
        else:
            farklar.append("ilçe / semt: " + " ".join(sorted(kx - ky)) + " ≠ " + " ".join(sorted(ky - kx)))
    return {"karar": FARK if farklar else YAZIM, "farklar": farklar, "notlar": notlar}


def adres_dolulugu(adres: str | None) -> int:
    """Bir adres adayının ne kadar eksiksiz olduğunu puanlar (asıl kayıt seçimi için)."""
    if not adres:
        return 0
    c = adres_coz(adres)
    kalan = set(c["kalan"])
    return (3 * bool(c["kapi"]) + 2 * bool(c["yollar"]) + 2 * bool(c["mahalle"]) + 2 * bool(kalan & ILLER_KATLI)
            + 2 * bool(kalan - ILLER_KATLI) + bool(c["posta_kodu"]) + bool(c["ic"]) + bool(c["yapilar"]))


def _kapsar(a: str, b: str) -> bool:
    """Bir adres metni diğerinin içinde geçiyorsa (kesik okuma) aynı adres sayılır."""
    x, y = " ".join(_parcala(a)), " ".join(_parcala(b))
    return bool(x and y) and (x in y or y in x)


def adres_bicim_onerisi(adres: str) -> list[str]:
    """D08: önerilen tek yazıma göre eksikleri listeler."""
    c = adres_coz(adres)
    eksik = []
    if not c["posta_kodu"]:
        eksik.append("5 haneli posta kodu yok")
    if not c["kapi"]:
        eksik.append("dış kapı numarası yok")
    if not (set(c["kalan"]) & ILLER_KATLI):
        eksik.append("il adı yok")
    if len([p for p in c["kalan"] if p not in ILLER_KATLI]) == 0:
        eksik.append("ilçe adı yok")
    return eksik


# ---------------------------------------------------------------- telefon

def telefon_coz(ham: str | None) -> dict:
    """Türkiye telefon numarasını çözer.

    sinif: sabit · cep · 444 · 0850 · ucretsiz (0800) · ucretli (0900) · gecersiz
    """
    sonuc = {"ham": ham, "e164": None, "ulusal": None, "sinif": "gecersiz", "gorunen": None}
    if not ham:
        return sonuc
    rakam = re.sub(r"\D", "", ham)
    if rakam.startswith("0090"):
        rakam = rakam[4:]
    elif rakam.startswith("90") and len(rakam) == 12:
        rakam = rakam[2:]
    elif rakam.startswith("0") and len(rakam) == 11:
        rakam = rakam[1:]
    if len(rakam) == 7 and rakam.startswith("444"):
        sonuc.update(ulusal=rakam, sinif="444", gorunen=f"444 {rakam[3]} {rakam[4:]}")
        return sonuc
    if len(rakam) != 10 or rakam[0] not in "2345689":
        return sonuc
    alan = rakam[:3]
    if alan == "850":
        sinif = "0850"
    elif alan == "800":
        sinif = "ucretsiz"
    elif alan.startswith("9") or alan in ("888", "898"):
        sinif = "ucretli"
    elif alan[0] == "5":
        sinif = "cep"
    elif alan[0] in "234":
        sinif = "sabit"
    else:
        sinif = "diger"
    sonuc.update(ulusal=rakam, e164="+90" + rakam, sinif=sinif,
                 gorunen=f"+90 {rakam[:3]} {rakam[3:6]} {rakam[6:8]} {rakam[8:]}")
    return sonuc


def telefon_karsilastir(a: str | None, b: str | None) -> dict:
    if not (a or "").strip() or not (b or "").strip():
        return {"karar": YOK, "farklar": [], "notlar": []}
    x, y = telefon_coz(a), telefon_coz(b)
    if not x["ulusal"] or not y["ulusal"]:
        return {"karar": FARK if re.sub(r"\D", "", a) != re.sub(r"\D", "", b) else YAZIM,
                "farklar": ["numara çözülemedi"], "notlar": []}
    if x["ulusal"] != y["ulusal"]:
        return {"karar": FARK, "farklar": [f"{x['gorunen']} ≠ {y['gorunen']}"], "notlar": []}
    return {"karar": AYNI if a.strip() == b.strip() else YAZIM, "farklar": [], "notlar": []}


# ---------------------------------------------------------------- ad

_UNVAN = {"ltd", "sti", "limited", "sirketi", "sirket", "as", "a", "s", "anonim", "tic", "ticaret",
          "san", "sanayi", "ve", "ins", "insaat", "tur", "turizm", "hiz", "hizmetleri", "paz",
          "pazarlama", "ith", "ihr", "ithalat", "ihracat"}


def _ad_parcalari(ad: str) -> list[str]:
    return [p for p in re.sub(r"[^0-9a-z]+", " ", katla(ad)).split() if p]


def ad_karsilastir(a: str | None, b: str | None) -> dict:
    """İşletme adlarını karşılaştırır; fazladan eklenmiş kelimeleri ayrıca bildirir."""
    if not (a or "").strip() or not (b or "").strip():
        return {"karar": YOK, "farklar": [], "notlar": []}
    if a.strip() == b.strip():
        return {"karar": AYNI, "farklar": [], "notlar": []}
    x, y = _ad_parcalari(a), _ad_parcalari(b)
    if x == y:
        return {"karar": YAZIM, "farklar": [], "notlar": ["büyük-küçük harf / noktalama / karakter"]}
    xs = [p for p in x if p not in _UNVAN]
    ys = [p for p in y if p not in _UNVAN]
    if xs == ys:
        return {"karar": YAZIM, "farklar": [], "notlar": ["yalnızca şirket türü eki farklı"]}
    if "".join(xs) == "".join(ys):
        return {"karar": YAZIM, "farklar": [], "notlar": ["bitişik / ayrı yazım"]}
    fazla_b = [p for p in ys if p not in xs]
    fazla_a = [p for p in xs if p not in ys]
    farklar = []
    if fazla_b and not fazla_a:
        farklar.append("ikincide ek kelimeler: " + " ".join(fazla_b))
    elif fazla_a and not fazla_b:
        farklar.append("birincide ek kelimeler: " + " ".join(fazla_a))
    else:
        farklar.append(f"{a.strip()} ≠ {b.strip()}")
    return {"karar": FARK, "farklar": farklar, "notlar": []}


def site_karsilastir(a: str | None, b: str | None) -> dict:
    if not (a or "").strip() or not (b or "").strip():
        return {"karar": YOK, "farklar": [], "notlar": []}

    def sade(u: str) -> tuple[str, str]:
        p = urllib.parse.urlsplit(u if "//" in u else "//" + u)
        return (p.hostname or "").lower().removeprefix("www."), (p.path or "/").rstrip("/") or "/"
    (ha, ya), (hb, yb) = sade(a), sade(b)
    if ha != hb:
        return {"karar": FARK, "farklar": [f"{ha} ≠ {hb}"], "notlar": []}
    if ya != yb:
        return {"karar": YAZIM, "farklar": [], "notlar": [f"aynı site, farklı sayfa: {ya} / {yb}"]}
    return {"karar": AYNI if a.strip() == b.strip() else YAZIM, "farklar": [], "notlar": []}


# ---------------------------------------------------------------- saatler

GUNLER = ["pazartesi", "sali", "carsamba", "persembe", "cuma", "cumartesi", "pazar"]
_GUN_EN = {"monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3, "friday": 4,
           "saturday": 5, "sunday": 6, "mo": 0, "tu": 1, "we": 2, "th": 3, "fr": 4, "sa": 5, "su": 6}


def saatler_jsonld(belirtim) -> dict:
    """openingHoursSpecification → {gün: "09:00-18:00"}."""
    sonuc: dict = {}
    if isinstance(belirtim, dict):
        belirtim = [belirtim]
    for b in belirtim or []:
        if not isinstance(b, dict):
            continue
        gunler = b.get("dayOfWeek") or []
        if isinstance(gunler, str):
            gunler = [gunler]
        ac, kapa = str(b.get("opens", ""))[:5], str(b.get("closes", ""))[:5]
        for g in gunler:
            ad = str(g).rsplit("/", 1)[-1].lower()
            if ad in _GUN_EN and ac and kapa:
                sonuc[GUNLER[_GUN_EN[ad]]] = f"{ac}-{kapa}"
    return sonuc


def saatler_metin(satirlar: list[str]) -> dict:
    """["Salı,10:00 - 19:00", "Pazartesi,Kapalı"] → {gün: "10:00-19:00" | "kapalı"}."""
    sonuc: dict = {}
    for satir in satirlar:
        gun, _, kalan = satir.partition(",")
        gun = katla(gun.strip())
        if gun not in GUNLER:
            continue
        kalan = tr_kucuk(kalan)
        if "24 saat" in kalan:
            sonuc[gun] = "00:00-23:59"
        elif "kapalı" in kalan:
            sonuc[gun] = "kapalı"
        else:
            araliklar = re.findall(r"(\d{1,2})[:.](\d{2})\s*[-–]\s*(\d{1,2})[:.](\d{2})", kalan)
            if araliklar:
                sonuc[gun] = ", ".join(f"{int(a):02d}:{b}-{int(c):02d}:{d}" for a, b, c, d in araliklar)
    return sonuc


def saat_karsilastir(a: dict | None, b: dict | None) -> dict:
    if not a or not b:
        return {"karar": YOK, "farklar": [], "notlar": []}
    farklar = []
    for gun in GUNLER:
        x, y = a.get(gun, "kapalı"), b.get(gun, "kapalı")
        if x.replace("00:00-23:59", "00:00-00:00") != y.replace("00:00-23:59", "00:00-00:00"):
            farklar.append(f"{gun}: {x} ≠ {y}")
    return {"karar": FARK if farklar else AYNI, "farklar": farklar, "notlar": []}


# ---------------------------------------------------------------- sayfadan çıkarma

_TEL_METIN = re.compile(
    r"(?<![\d/.-])(?:\+\s?90|0090|0)?[\s.(-]{0,2}(?:[2345]\d{2}|850|800)[\s.)-]{0,2}\d{3}[\s.-]?\d{2}[\s.-]?\d{2}(?!\d)"
    r"|(?<!\d)444[\s.-]?\d[\s.-]?\d{3}(?!\d)")
_ADRES_BELIRTEC = re.compile(
    r"\b(?:Mah\.|Mh\.|Mahallesi|Mah\b|Cad\.|Cd\.|Caddesi|Sok\.|Sk\.|Sokak|Sokağı|Blv\.|Bulvarı)", re.I)
_ISLETME_TIPI = re.compile(r"(Business|Organization|Store|Restaurant|Hotel|Clinic|Dentist|Physician|"
                           r"Attorney|LegalService|AutoRental|AutoRepair|AutoDealer|Agency|Salon|"
                           r"Hospital|Pharmacy|School|Corporation|NGO|Place|LodgingBusiness)$")
_HARITA_BAG = re.compile(r"(google\.[a-z.]+/maps|maps\.google\.|maps\.app\.goo\.gl|goo\.gl/maps|g\.page/|"
                         r"g\.co/kgs|yandex\.[a-z.]+/(?:harita|maps)|maps\.apple\.com)", re.I)
_SOSYAL = re.compile(r"(instagram\.com|facebook\.com|linkedin\.com|youtube\.com|x\.com|twitter\.com|tiktok\.com)/", re.I)


def _jsonld_dugumleri(bloklar: list[str]) -> tuple[list[dict], int]:
    dugumler, bozuk = [], 0

    def gez(n):
        if isinstance(n, list):
            for e in n:
                gez(e)
        elif isinstance(n, dict):
            dugumler.append(n)
            for v in n.values():
                if isinstance(v, (dict, list)):
                    gez(v)
    for blok in bloklar:
        try:
            gez(json.loads(blok))
        except (ValueError, TypeError):
            bozuk += 1
    return dugumler, bozuk


def _adres_metni(adres) -> str | None:
    if isinstance(adres, str):
        return adres.strip() or None
    if isinstance(adres, list) and adres:
        adres = adres[0]
    if not isinstance(adres, dict):
        return None
    sokak = str(adres.get("streetAddress", "")).strip()
    kod = str(adres.get("postalCode", "")).strip()
    ilce = str(adres.get("addressLocality", "")).strip()
    il = str(adres.get("addressRegion", "")).strip()
    yer = "/".join(p for p in (ilce, il) if p)
    return " ".join(p for p in (sokak, kod, yer) if p) or None


def jsonld_isletmeler(bloklar: list[str]) -> tuple[list[dict], int]:
    """JSON-LD içindeki işletme düğümlerini sadeleştirerek döndürür."""
    dugumler, bozuk = _jsonld_dugumleri(bloklar)
    sonuc = []
    for d in dugumler:
        tipler = d.get("@type")
        tipler = tipler if isinstance(tipler, list) else [tipler]
        tipler = [str(t) for t in tipler if t]
        if not any(_ISLETME_TIPI.search(t) for t in tipler):
            continue
        if not (d.get("address") or d.get("telephone")):
            continue
        geo = d.get("geo") if isinstance(d.get("geo"), dict) else {}
        ayni = d.get("sameAs") or []
        ayni = [ayni] if isinstance(ayni, str) else [str(u) for u in ayni]
        adres = d.get("address")
        sonuc.append({
            "tipler": tipler, "kimlik": d.get("@id"), "ad": d.get("name"),
            "adres": _adres_metni(adres),
            "adres_alanlari": {k: adres.get(k) for k in ("streetAddress", "addressLocality", "addressRegion",
                                                        "postalCode", "addressCountry")}
            if isinstance(adres, dict) else None,
            "telefon": d.get("telephone"), "url": d.get("url"),
            "enlem": geo.get("latitude"), "boylam": geo.get("longitude"),
            "saatler": saatler_jsonld(d.get("openingHoursSpecification")),
            "ayni": ayni, "kendi_puani": bool(d.get("aggregateRating") or d.get("review")),
            "ust_kurulus": bool(d.get("parentOrganization")),
        })
    return sonuc, bozuk


_YOL_ADI_DEVAMI = re.compile(
    r"\s*(?:Cad\b|Cd\b|Caddesi|Sok\b|Sk\b|Sokak|Sokağı|Blv\b|Bulv|Bulvarı|Yolu|Asfaltı|Mah\b|Mh\b|Mahallesi|"
    r"Çevre\s?yolu|Karayolu|Otoyolu)", re.I)

_BOS_PROFIL_YOLU = {"", "admin", "username", "user", "kullanici", "yourpage", "your-page", "profile.php", "#"}


def jsonld_kuruluslar(bloklar: list[str]) -> list[dict]:
    """Adres ya da telefon taşımayan kuruluş düğümleri (ör. yalnızca ad + sameAs içeren Organization)."""
    dugumler, _ = _jsonld_dugumleri(bloklar)
    sonuc = []
    for d in dugumler:
        tipler = d.get("@type")
        tipler = [str(x) for x in (tipler if isinstance(tipler, list) else [tipler]) if x]
        if not any(_ISLETME_TIPI.search(x) for x in tipler) or d.get("address") or d.get("telephone"):
            continue
        if not d.get("name"):
            continue
        ayni = d.get("sameAs") or []
        ayni = [ayni] if isinstance(ayni, str) else [str(u) for u in ayni]
        kayit = {"tipler": tipler, "kimlik": d.get("@id"), "ad": d.get("name"), "url": d.get("url"), "ayni": ayni}
        if kayit not in sonuc:
            sonuc.append(kayit)
    return sonuc


_YER_TUTUCU_AD = re.compile(r"\b(?:John|Jane)\s+Doe\b|\bLorem\s+ipsum\b|\bAd[ıi]\s+Soyad[ıi]\b|\bİsim\s+Soyisim\b|"
                            r"\bMüşteri\s+Ad[ıi]\b|\bClient\s+Name\b|\bYour\s+Name\b", re.I)
_VITRIN_BASLIK = re.compile(r"müşteri(?:lerimiz)?\s+(?:yorum|görüş|ne\s+diyor)|hakkımızda\s+ne(?:ler)?\s+(?:söyl|diyor)|"
                            r"müşteri\s+memnuniyet|referans\s+yorum|hasta\s+yorum|danışan\s+yorum|bizi\s+tercih\s+edenler|"
                            r"testimonial|what\s+(?:our\s+)?(?:clients|customers)\s+say", re.I)
_VITRIN_SINIF = re.compile(r"class\s*=\s*[\"'][^\"']*(?:testimonial|review|yorum|rating)[^\"']*[\"']", re.I)
_TARIH_IZI = re.compile(r"\b\d{1,2}[./]\d{1,2}[./]\d{2,4}\b|\b(?:Ocak|Şubat|Mart|Nisan|Mayıs|Haziran|Temmuz|Ağustos|Eylül|Ekim|"
                        r"Kasım|Aralık)\s+20\d{2}\b|\b\d+\s+(?:gün|hafta|ay|yıl)\s+önce\b", re.I)


def yorum_vitrini(html: str, gorunur_metin: str) -> dict:
    """Sitedeki müşteri yorumu vitrininin kaba işareti (E17, J01-J02). Karar değildir; elle doğrulanır."""
    baslik = _VITRIN_BASLIK.search(gorunur_metin)
    sinif = len(_VITRIN_SINIF.findall(html))
    dolu_yildiz = len(re.findall(r"fa-star(?![-\w])|★|icon-star(?![-\w])|star-full|star-fill", html))
    bos_yildiz = len(re.findall(r"fa-star-o\b|fa-star-half|far\s+fa-star|☆|star-empty|star-half|star-outline", html))
    yer_tutucu = sorted({m.group(0) for m in _YER_TUTUCU_AD.finditer(gorunur_metin)})
    tarih = None
    if baslik:
        tarih = bool(_TARIH_IZI.search(gorunur_metin[baslik.start():baslik.start() + 2500]))
    var = bool(baslik) or (sinif >= 2 and dolu_yildiz >= 5)
    return {"var": var, "baslik": baslik.group(0) if baslik else None, "sinif_izi": sinif,
            "dolu_yildiz_simgesi": dolu_yildiz, "bos_yildiz_simgesi": bos_yildiz,
            "hepsi_tam_puan_gorunuyor": bool(var and dolu_yildiz >= 5 and bos_yildiz == 0 and dolu_yildiz % 5 == 0),
            "yer_tutucu_adlar": yer_tutucu, "tarih_izi": tarih}


_ETIKET_KELIME = {"iletisim", "bilgileri", "bilgilerimiz", "konum", "adres", "adresimiz", "adresi", "ulasin",
                  "merkez", "sube", "ofis", "ofisimiz", "klinigi", "yer", "nerede", "biz", "bize"}


def _adres_adaylari(metin: str) -> list[str]:
    adaylar: list[str] = []
    son = -1
    for m in _ADRES_BELIRTEC.finditer(metin):
        if m.start() < son:
            continue
        geri = metin[max(0, m.start() - 60):m.start()]
        # belirteçten önceki en çok dört kelime (mahalle / cadde adı)
        on_uzunluk = 0
        for kelime in reversed(re.findall(r"\S+\s+", geri)[-4:]):
            cekirdek = kelime.strip()
            if cekirdek[-1:] in ".:;|•!?" or katla(cekirdek.strip(",")) in _ETIKET_KELIME \
                    or not re.match(r"^[0-9A-ZÇĞİÖŞÜ]", cekirdek):
                break
            on_uzunluk += len(kelime)
        bas = m.start() - on_uzunluk
        pencere = metin[bas:m.start() + 200]
        bitis = None
        for il in ILLER:
            for k in re.finditer(r"\b" + re.escape(il) + r"\b", pencere, re.I):
                if k.end() <= (m.start() - bas):
                    continue
                # "Ankara Caddesi", "İstanbul Yolu", "İzmir Bulvarı": il adı burada yol / mahalle adıdır
                if _YOL_ADI_DEVAMI.match(pencere[k.end():k.end() + 14]):
                    continue
                if bitis is None or k.end() < bitis:
                    bitis = k.end()
                break
        if bitis is None:
            kod = re.search(r"\b\d{5}\b", pencere)
            bitis = kod.end() if kod else None
        if bitis is None:
            continue                       # il ya da posta kodu yoksa adres sayılmaz
        aday = re.sub(r"^(?:Adres(?:imiz)?|Merkez|Şube)\s*[:\-]?\s*", "", pencere[:bitis].strip(" ,;:-"), flags=re.I)
        if len(aday) >= 15 and aday not in adaylar:
            adaylar.append(aday)
        son = bas + bitis
    return adaylar[:12]


def sayfadan_cikar(html: str, url: str = "") -> dict:
    """Bir sayfanın HTML'inden işletme bilgisini çıkarır."""
    o = html_oku.oku(html)
    metin, ana = o["gorunur_metin"], o["ana_metin"]
    tel_bag, wa, eposta, harita, sosyal = [], [], [], [], []
    for b in o["baglantilar"]:
        h = (b["href"] or "").strip()
        k = h.lower()
        if k.startswith("tel:"):
            ham = urllib.parse.unquote(h[4:])
            tel_bag.append({"ham": ham, "metin": b["metin"], "cercevede": b["cercevede"],
                            "arti90": re.sub(r"[\s()-]", "", ham).startswith("+90"), **{
                                k2: v for k2, v in telefon_coz(ham).items() if k2 in ("e164", "ulusal", "sinif")}})
        elif "wa.me/" in k or "whatsapp.com/send" in k:
            no = re.search(r"wa\.me/\+?(\d+)", h) or re.search(r"phone=\+?(\d+)", h)
            if no:
                wa.append({"ham": no.group(1), **{k2: v for k2, v in telefon_coz(no.group(1)).items()
                                                  if k2 in ("e164", "ulusal", "sinif")}})
        elif k.startswith("mailto:"):
            eposta.append(h[7:].split("?")[0])
        elif _HARITA_BAG.search(h):
            harita.append(h)
        elif _SOSYAL.search(h) and "/share" not in k and "sharer" not in k:
            sosyal.append(h)
    harita_cerceve = [s for s in o["iframeler"] if _HARITA_BAG.search(s or "") or "maps/embed" in (s or "")]
    tel_metin = []
    for m in _TEL_METIN.finditer(metin):
        c = telefon_coz(m.group(0))
        if c["ulusal"] and not any(t["ulusal"] == c["ulusal"] for t in tel_metin):
            tel_metin.append({"ham": m.group(0).strip(), "ulusal": c["ulusal"], "e164": c["e164"],
                              "sinif": c["sinif"], "ana_metinde": m.group(0).strip() in ana})
    isletmeler, bozuk = jsonld_isletmeler(o["jsonld"])
    kuruluslar = jsonld_kuruluslar(o["jsonld"])
    kunye = {
        "mersis": bool(re.search(r"mers[iİ]s", metin, re.I)),
        "vergi": bool(re.search(r"vergi\s+(?:kimlik\s+)?(?:no|numaras)", metin, re.I)),
        "kep": bool(re.search(r"\bKEP\b|@hs\d\d\.kep\.tr", metin)),
        "ticaret_sicil": bool(re.search(r"ticaret\s+sicil", metin, re.I)),
    }
    yanlis_buyuk = []
    for il in ILLER:
        dogru_buyuk, katli = tr_buyuk(il), katla(il)
        ascii_buyuk = katli.upper()
        if ascii_buyuk != dogru_buyuk and re.search(r"\b" + ascii_buyuk + r"\b", metin):
            yanlis_buyuk.append(ascii_buyuk)
    saat_metni = re.findall(
        r"(?:Pazartesi|Salı|Çarşamba|Perşembe|Cuma|Cumartesi|Pazar|Hafta\s?içi|Hafta\s?sonu|Her\s?gün)"
        r"[^.|]{0,40}?\d{1,2}[:.]\d{2}\s*[-–]\s*\d{1,2}[:.]\d{2}", metin)
    return {
        "url": url, "title": o["titlelar"][0]["metin"] if o["titlelar"] else None,
        "site_adi": (html_oku.meta(o, "og:site_name") or [None])[0],
        "h1": next((h["metin"] for h in o["basliklar"] if h["seviye"] == 1), None),
        "tel_baglantilari": tel_bag, "whatsapp": wa, "eposta": sorted(set(eposta)),
        "telefon_metinleri": tel_metin, "adres_adaylari": _adres_adaylari(metin),
        "saat_metinleri": saat_metni[:10], "harita_baglantilari": sorted(set(harita))[:10],
        "harita_cercevesi": harita_cerceve[:3], "sosyal_baglantilar": sorted(set(sosyal))[:15],
        "jsonld_isletmeler": isletmeler, "jsonld_kuruluslar": kuruluslar, "jsonld_bozuk": bozuk, "kunye": kunye,
        "yorum_vitrini": yorum_vitrini(html, metin),
        "yanlis_buyuk_harf": yanlis_buyuk,
        "baglantilar": [{"href": b["href"], "metin": b["metin"]} for b in o["baglantilar"] if b["href"]],
    }


# ---------------------------------------------------------------- tablo (D14)

ALANLAR = ("ad", "adres", "telefon", "site", "saatler")
_KARSILASTIR = {"ad": ad_karsilastir, "adres": adres_karsilastir, "telefon": telefon_karsilastir,
                "site": site_karsilastir, "saatler": saat_karsilastir}


def _yon(metin: str) -> str:
    """Karşılaştırma notundaki "birincide / ikincide" sözünü tablonun diline çevirir."""
    return metin.replace("birincide", "asıl kayıtta").replace("ikincide", "kaynakta")


def tablo(asil: dict, kaynaklar: dict[str, dict]) -> list[dict]:
    """Tutarlılık tablosu: her kaynak asıl kayıtla alan alan karşılaştırılır.

    asil ve her kaynak: {"ad", "adres", "telefon", "site", "saatler"} (eksik alan olabilir).
    Bir kaynağın alanı liste ise (ör. sitede birden çok telefon) en iyi eşleşen alınır.
    """
    sira = {AYNI: 0, YAZIM: 1, FARK: 2, YOK: 3, ASIL_YOK: 3}
    satirlar = []
    for ad, kayit in kaynaklar.items():
        satir = {"kaynak": ad}
        for alan in ALANLAR:
            deger = (kayit or {}).get(alan)
            adaylar = deger if isinstance(deger, list) else [deger]
            sonuclar = [(_KARSILASTIR[alan](asil.get(alan), d), d) for d in adaylar] or \
                       [({"karar": YOK, "farklar": [], "notlar": []}, None)]
            en_iyi, secilen = min(sonuclar, key=lambda s: sira[s[0]["karar"]])
            karar, notlar = en_iyi["karar"], list(en_iyi["notlar"])
            asil_bos = asil.get(alan) in (None, "", [], {})
            if karar == YOK and asil_bos and secilen not in (None, "", [], {}):
                # kaynakta değer var, asıl kayıtta yok: kaynağın hatası değildir
                karar = ASIL_YOK
                notlar.append("asıl kayıtta bu alan yok; karşılaştırılamadı")
            satir[alan] = {"karar": karar, "deger": secilen,
                           "farklar": [_yon(f) for f in en_iyi["farklar"]], "notlar": [_yon(n) for n in notlar]}
        satirlar.append(satir)
    return satirlar


def tablo_csv(satirlar: list[dict]) -> str:
    def h(s: str) -> str:
        return '"' + s.replace('"', '""') + '"'
    cikti = ["kaynak," + ",".join(ALANLAR) + ",ayrinti"]
    for s in satirlar:
        ayrinti = "; ".join(f"{a}: {', '.join(s[a]['farklar'] + s[a]['notlar'])}" for a in ALANLAR
                            if s[a]["farklar"] or s[a]["notlar"])
        cikti.append(",".join([h(s["kaynak"])] + [h(s[a]["karar"]) for a in ALANLAR] + [h(ayrinti)]))
    return "\n".join(cikti) + "\n"


# ---------------------------------------------------------------- site denetimi

_SAYFA_ARA = {
    "iletisim": re.compile(r"ileti[sş]im|contact|bize-?\s?ula[sş]|ula[sş][iı]m", re.I),
    "hakkimizda": re.compile(r"hakk[iı]m[iı]zda|hakk[iı]nda|about|kurumsal|biz-?\s?kimiz", re.I),
    "subeler": re.compile(r"[sş]ube|ma[gğ]azalar|lokasyon|ofislerimiz|bayiler|klinikler", re.I),
}


def _sayfa_getir(url: str) -> tuple[dict | None, str | None]:
    yanit = ag.getir(url)
    if yanit.get("hata") or not yanit.get("govde"):
        return None, yanit.get("hata") or f"boş yanıt ({yanit.get('durum')})"
    if yanit.get("durum") != 200:
        return None, f"durum {yanit.get('durum')}"
    html, _ = ag.metne_cevir(yanit["govde"], yanit["basliklar"].get("content-type", ""))
    return sayfadan_cikar(html, yanit.get("son_url") or url), None


def _ozet(kayit: dict) -> dict:
    """Bir sayfa kaydını tablo satırına uygun biçime indirir."""
    telefonlar = [t["ham"] for t in kayit["tel_baglantilari"]] + [t["ham"] for t in kayit["telefon_metinleri"]]
    adaylar = sorted(kayit["adres_adaylari"], key=adres_dolulugu, reverse=True)
    return {"ad": kayit.get("site_adi"), "adres": adaylar or None, "telefon": telefonlar or None,
            "site": kayit.get("url") or None}


def denetle(url: str, *, asil: dict | None = None, ek_kaynaklar: dict[str, dict] | None = None) -> dict:
    """Sitedeki işletme bilgisini çıkarır, kendi içinde ve asıl kayıtla karşılaştırır.

    asil: {"ad", "adres", "telefon", "site", "saatler"}; verilmezse iletişim sayfasından türetilir
    ve sonuçta `asil_kaynagi` alanında bu yazılır.
    ek_kaynaklar: {"Google": {...}, "Yandex": {...}} tabloya eklenecek dış kaynaklar.
    """
    sonuc: dict = {"istenen_url": url, "olgular": {}, "bulgular": [], "olculmeyen": []}
    try:
        ag.hedefi_dogrula(url)
    except ag.HedefReddedildi as e:
        sonuc["hata"] = str(e)
        return sonuc
    b = sonuc["bulgular"]

    def ekle(kontrol, onem, kod, mesaj, kanit=None):
        b.append({"kontrol": kontrol, "onem": onem, "kod": kod, "mesaj": mesaj, "kanit": kanit})

    ana, hata = _sayfa_getir(url)
    if not ana:
        sonuc["hata"] = f"Ana sayfa çekilemedi: {hata}"
        return sonuc
    sayfalar = {"ana-sayfa": ana}
    kok = urllib.parse.urlsplit(ana["url"] or url)
    for ad, desen in _SAYFA_ARA.items():
        yol_adaylari, metin_adaylari = [], []
        for bag in ana["baglantilar"]:
            tam = urllib.parse.urljoin(ana["url"] or url, bag["href"]).split("#")[0]
            p = urllib.parse.urlsplit(tam)
            if p.scheme not in ("http", "https") or (p.hostname or "").removeprefix("www.") != \
                    (kok.hostname or "").removeprefix("www.") or p.path in ("", "/"):
                continue
            if desen.search(urllib.parse.unquote(p.path)):
                yol_adaylari.append(tam)
            elif len(bag["metin"] or "") <= 30 and desen.search(bag["metin"] or ""):
                metin_adaylari.append(tam)
        adaylar = sorted(yol_adaylari, key=len) or metin_adaylari
        hedef = adaylar[0] if adaylar else None
        if not hedef and ad == "iletisim":
            for yol in ("/iletisim", "/iletisim/", "/contact", "/bize-ulasin"):
                deneme = ag.getir(f"{kok.scheme}://{kok.netloc}{yol}")
                if deneme.get("durum") == 200 and not deneme.get("hata"):
                    hedef = deneme.get("son_url") or f"{kok.scheme}://{kok.netloc}{yol}"
                    break
        if not hedef:
            sonuc["olculmeyen"].append(f"{ad} sayfası ana sayfadaki bağlantılardan bulunamadı")
            continue
        try:
            ag.hedefi_dogrula(hedef)
        except ag.HedefReddedildi:
            continue
        kayit, hata = _sayfa_getir(hedef)
        if kayit:
            sayfalar[ad] = kayit
        else:
            sonuc["olculmeyen"].append(f"{ad} sayfası çekilemedi ({hedef}): {hata}")
    for kayit in sayfalar.values():
        kayit.pop("baglantilar", None)
    sonuc["olgular"]["sayfalar"] = sayfalar

    iletisim = sayfalar.get("iletisim")
    semalar = [dict(i, sayfa=ad) for ad, s in sayfalar.items() for i in s["jsonld_isletmeler"]]
    sonuc["olgular"]["sema_isletmeleri"] = semalar
    kuruluslar: list[dict] = []
    for ad, s in sayfalar.items():
        for k in s["jsonld_kuruluslar"]:
            if not any(k["ad"] == m["ad"] and k["ayni"] == m["ayni"] for m in kuruluslar):
                kuruluslar.append(dict(k, sayfa=ad))
    sonuc["olgular"]["sema_kuruluslari"] = kuruluslar

    # ---- asıl kayıt
    if asil:
        onayli = asil.get("onay", True) is not False
        asil = {alan: asil.get(alan) for alan in ALANLAR}
        sonuc["asil_onayli"] = onayli
        sonuc["asil_kaynagi"] = ("kullanıcı (onaylı)" if onayli else
                                 "siteden okundu, ajan düzeltti; kullanıcı onaylamadı (D01)")
    else:
        sirali = [(ad, sayfalar[ad]) for ad in ("iletisim", "ana-sayfa", "hakkimizda", "subeler") if ad in sayfalar]
        kaynak_adi, kaynak = next(((ad, s) for ad, s in sirali if s["adres_adaylari"] or s["tel_baglantilari"]
                                   or s["telefon_metinleri"]), sirali[0])
        sema = next((s for s in semalar if s["adres"]), None)
        tel = (kaynak["tel_baglantilari"] or kaynak["telefon_metinleri"] or [{}])[0].get("ham")
        kurulus_adi = (kuruluslar[0]["ad"] if kuruluslar else None)
        en_dolu = max(kaynak["adres_adaylari"], key=adres_dolulugu, default=None)
        asil = {"ad": (sema or {}).get("ad") or ana.get("site_adi") or kurulus_adi, "adres": en_dolu,
                "telefon": tel, "site": f"{kok.scheme}://{kok.hostname}/",
                "saatler": (sema or {}).get("saatler") or None}
        sonuc["asil_onayli"] = False
        sonuc["asil_kaynagi"] = f"sitenin {kaynak_adi} sayfası (kullanıcı onaylamadı; D01)"
    sonuc["asil"] = asil

    # ---- G01 iletişim sayfası
    if not iletisim:
        ekle("G01", "kritik", "iletisim_sayfasi_yok", "İletişim sayfası bulunamadı ya da çekilemedi")
    else:
        eksik = []
        if not iletisim["adres_adaylari"]:
            eksik.append("açık adres (metin olarak)")
        if not (iletisim["telefon_metinleri"] or iletisim["tel_baglantilari"]):
            eksik.append("telefon")
        if not iletisim["eposta"] and "@" not in json.dumps(iletisim["title"] or ""):
            eksik.append("e-posta bağlantısı")
        if not iletisim["saat_metinleri"]:
            eksik.append("çalışma saatleri")
        if eksik:
            ekle("G01", "kritik" if eksik[0].startswith(("açık", "telefon")) else "yuksek",
                 "iletisim_eksik", "İletişim sayfasında metin olarak bulunamayanlar: " + ", ".join(eksik),
                 iletisim["url"])
        if not (iletisim["harita_cercevesi"] or iletisim["harita_baglantilari"]):
            ekle("G04", "orta", "harita_yok", "İletişim sayfasında gömülü harita ya da yol tarifi bağlantısı yok",
                 iletisim["url"])

    # ---- G02 altbilgi
    cerceve_tel = [t for t in ana["tel_baglantilari"] if t["cercevede"]] or \
                  [t for t in ana["telefon_metinleri"] if not t["ana_metinde"]]
    if not cerceve_tel and not ana["telefon_metinleri"] and not ana["tel_baglantilari"]:
        ekle("G02", "yuksek", "anasayfada_telefon_yok", "Ana sayfada (üst / altbilgi dahil) telefon bulunamadı")
    if not ana["adres_adaylari"]:
        ekle("G02", "orta", "anasayfada_adres_yok",
             "Ana sayfada (altbilgi dahil) metin olarak adres bulunamadı; çok şubede şubeler sayfasına bağlantı aranır")

    # ---- G03 / D09 tel: bağlantıları
    tum_tel_bag = [t for s in sayfalar.values() for t in s["tel_baglantilari"]]
    tum_tel_metin = [t for s in sayfalar.values() for t in s["telefon_metinleri"]]
    bagli = {t["ulusal"] for t in tum_tel_bag if t["ulusal"]}
    baglantisiz = sorted({t["ham"] for t in tum_tel_metin if t["ulusal"] not in bagli})
    if tum_tel_metin and not tum_tel_bag:
        ekle("G03", "yuksek", "tel_baglantisi_yok", "Telefon yazılı ama hiçbiri tıklanabilir (tel:) değil", baglantisiz[:5])
    elif baglantisiz:
        ekle("G03", "dusuk", "tel_baglantisi_eksik", "Bazı telefonlar tıklanabilir değil", baglantisiz[:5])
    arti_yok = sorted({t["ham"] for t in tum_tel_bag if not t["arti90"] and t["sinif"] != "444"})
    if arti_yok:
        ekle("D09", "orta", "tel_arti90_yok", "tel: bağlantısında +90 yok", arti_yok[:5])
    gecersiz = sorted({t["ham"] for t in tum_tel_bag if t["sinif"] == "gecersiz"})
    if gecersiz:
        ekle("D09", "orta", "tel_cozulemedi", "tel: bağlantısındaki numara geçerli bir Türkiye numarası gibi çözülemedi", gecersiz[:5])
    yazimlar = sorted({t["ham"] for t in tum_tel_metin})
    bicimler = {re.sub(r"\d", "9", y) for y in yazimlar}
    if len(bicimler) > 1:
        ekle("D09", "dusuk", "tel_karisik_yazim", "Telefon sitede birden çok biçimde yazılmış", yazimlar[:6])
    ucretli = sorted({t["ham"] for t in tum_tel_bag + tum_tel_metin if t["sinif"] == "ucretli"})
    if ucretli:
        ekle("C06", "yuksek", "ucretli_numara", "Ücretli (0900 türü) numara kullanılıyor; profilde kabul edilmez", ucretli)

    # ---- D10 WhatsApp
    asil_tel = telefon_coz(asil.get("telefon"))["ulusal"]
    wa = sorted({w["ulusal"] for s in sayfalar.values() for w in s["whatsapp"] if w["ulusal"]})
    if wa and asil_tel and asil_tel not in wa:
        ekle("D10", "orta", "whatsapp_farkli", "WhatsApp bağlantısındaki numara asıl telefondan farklı; bilinçli mi?",
             {"whatsapp": wa, "asil": asil_tel})

    # ---- D02 site içi tutarlılık
    site_telefonlari = sorted({t["ulusal"] for t in tum_tel_bag + tum_tel_metin if t["ulusal"]})
    sonuc["olgular"]["site_telefonlari"] = site_telefonlari
    if len(site_telefonlari) > 1:
        ekle("D02", "yuksek", "birden_cok_telefon",
             f"Sitede {len(site_telefonlari)} farklı telefon var; şube / ayrı hat değilse tutarsızlık", site_telefonlari[:8])
    adresler: list[str] = []
    tum_adaylar = sorted((a for s in sayfalar.values() for a in s["adres_adaylari"]), key=adres_dolulugu, reverse=True)
    for a in tum_adaylar:
        # kesik okunmuş aday (daha dolu bir adayın parçası) ayrı adres sayılmaz
        if not any(adres_karsilastir(a, m)["karar"] in (AYNI, YAZIM) or _kapsar(a, m) for m in adresler):
            adresler.append(a)
    sonuc["olgular"]["site_adresleri"] = adresler
    if len(adresler) > 1:
        ekle("D02", "yuksek", "birden_cok_adres",
             f"Sitede {len(adresler)} farklı adres var; şube değilse tutarsızlık", adresler[:6])

    # ---- G06 / G07 / D04 schema
    if not semalar and kuruluslar:
        ekle("G06", "yuksek", "sema_adres_telefon_yok",
             "Kuruluş schema'sı var ama adres ve telefon içermiyor; işletme olarak tanımlanmamış",
             [{"tipler": k["tipler"], "ad": k["ad"], "sayfa": k["sayfa"]} for k in kuruluslar[:3]])
    elif not semalar:
        ekle("G06", "yuksek", "isletme_semasi_yok",
             "Ana sayfa, iletişim ve hakkımızda sayfalarında adres ya da telefon içeren işletme schema'sı yok")
    for k in kuruluslar:
        supheli = [u for u in k["ayni"] if (urllib.parse.urlsplit(u).path or "/").strip("/").lower() in _BOS_PROFIL_YOLU]
        if supheli:
            ekle("G05", "orta", "sameas_supheli", f"Schema'daki sameAs bağlantısı gerçek bir profile gitmiyor gibi ({k['sayfa']}); elle doğrula",
                 supheli[:5])
    for s in semalar:
        eksik = [alan for alan, var in (("name", s["ad"]), ("address", s["adres"]), ("telephone", s["telefon"]),
                                        ("geo", s["enlem"] is not None), ("url", s["url"]),
                                        ("openingHoursSpecification", s["saatler"])) if not var]
        zorunlu = [e for e in eksik if e in ("name", "address")]
        if zorunlu:
            ekle("G06", "yuksek", "sema_zorunlu_eksik", f"İşletme schema'sında zorunlu alan eksik ({s['sayfa']})", zorunlu)
        elif eksik:
            ekle("G06", "dusuk", "sema_onerilen_eksik", f"İşletme schema'sında önerilen alan eksik ({s['sayfa']})", eksik)
        for ad, deger in (("latitude", s["enlem"]), ("longitude", s["boylam"])):
            if deger is not None and len(str(deger).partition(".")[2]) < 5:
                ekle("G06", "dusuk", "geo_az_ondalik", f"geo.{ad} 5 ondalıktan az ({s['sayfa']})", deger)
        if set(s["tipler"]) <= {"LocalBusiness", "Organization"}:
            ekle("G06", "dusuk", "sema_genel_tip", f"İşletme schema'sı genel tipte; en özel alt tip önerilir ({s['sayfa']})", s["tipler"])
        if s["kendi_puani"]:
            ekle("G07", "orta", "kendi_puan_semasi",
                 f"İşletme kendi sayfasında kendisi için puan / yorum schema'sı kullanıyor ({s['sayfa']})")
        if s["telefon"] and not str(s["telefon"]).replace(" ", "").startswith("+90"):
            ekle("D09", "dusuk", "sema_tel_bicim", f"Schema'daki telefon +90 ile başlamıyor ({s['sayfa']})", s["telefon"])
        al = s.get("adres_alanlari") or {}
        if al and str(al.get("addressCountry") or "").upper() not in ("TR", ""):
            ekle("D04", "dusuk", "sema_ulke", f"addressCountry 'TR' değil ({s['sayfa']})", al.get("addressCountry"))
        if al.get("postalCode") and not re.fullmatch(r"\d{5}", str(al["postalCode"]).strip()):
            ekle("D08", "orta", "sema_posta_kodu", f"Schema'daki posta kodu 5 hane değil ({s['sayfa']})", al["postalCode"])
        if not any(_HARITA_BAG.search(u) for u in s["ayni"]):
            ekle("G05", "orta", "sameas_profil_yok", f"Schema'da sameAs içinde harita profili bağlantısı yok ({s['sayfa']})")
    if not any(s["harita_baglantilari"] for s in sayfalar.values()):
        ekle("G05", "orta", "sitede_profil_baglantisi_yok", "Sitede harita profiline giden bağlantı bulunamadı")

    # ---- D08 adres biçimi
    if asil.get("adres"):
        eksik = adres_bicim_onerisi(asil["adres"])
        if eksik:
            ekle("D08", "orta", "adres_bicimi", "Asıl adreste önerilen yazıma göre eksikler", eksik)

    # ---- D11 büyük harf
    yanlis = sorted({y for s in sayfalar.values() for y in s["yanlis_buyuk_harf"]})
    if yanlis:
        ekle("D11", "dusuk", "yanlis_buyuk_harf", "Türkçe karaktersiz büyük harfle yazılmış il adı", yanlis)

    # ---- G08 künye
    kunye = {k: any(s["kunye"][k] for s in sayfalar.values()) for k in ("mersis", "vergi", "kep", "ticaret_sicil")}
    sonuc["olgular"]["kunye"] = kunye
    if not any(kunye.values()):
        ekle("G08", "orta", "kunye_yok",
             "Bakılan sayfalarda ticaret unvanı / MERSİS numarası / KEP adresi görülmedi (yasal sayfalar ayrıca bakılmalı; "
             "e-ticaret sitesinde zorunlu, diğerlerinde güven işareti)")

    # ---- E17 / J01-J02 sitedeki yorum vitrini (işaret; elle doğrulanır)
    vitrinler = {ad: s["yorum_vitrini"] for ad, s in sayfalar.items() if s["yorum_vitrini"]["var"]}
    sonuc["olgular"]["yorum_vitrini"] = vitrinler
    if vitrinler:
        ad, v = next(iter(vitrinler.items()))
        ekle("E17", "kritik", "yorum_vitrini_isareti",
             f"Sitede müşteri yorumu vitrini görünüyor ({ad}); yorum yönetmeliğine göre elle doğrula (J01-J03)", v)
        isaretler = []
        if any(x["yer_tutucu_adlar"] for x in vitrinler.values()):
            isaretler.append("yer tutucu ad (şablondan kalmış olabilir)")
        if any(x["hepsi_tam_puan_gorunuyor"] for x in vitrinler.values()):
            isaretler.append("bütün kartlar tam puan görünüyor")
        if any(x["tarih_izi"] is False for x in vitrinler.values()):
            isaretler.append("yorumlarda tarih izi yok")
        if isaretler:
            ekle("J02", "kritik", "yorum_vitrini_secilmis", "Yorum vitrininde seçilmiş / doğrulanmamış yorum işaretleri: "
                 + "; ".join(isaretler) + ". Elle doğrula",
                 {a: {"yer_tutucu_adlar": x["yer_tutucu_adlar"], "tarih_izi": x["tarih_izi"]} for a, x in vitrinler.items()})

    # ---- tablo (D14)
    kaynaklar: dict[str, dict] = {}
    for ad, s in sayfalar.items():
        kaynaklar[f"site: {ad}"] = _ozet(s)
    for i, s in enumerate(semalar, 1):
        kaynaklar[f"schema {i} ({s['sayfa']})"] = {"ad": s["ad"], "adres": s["adres"], "telefon": s["telefon"],
                                                  "site": s["url"], "saatler": s["saatler"] or None}
    for i, k in enumerate(kuruluslar, 1):
        kaynaklar[f"schema kuruluş {i} ({k['sayfa']})"] = {"ad": k["ad"], "site": k["url"]}
    kaynaklar.update(ek_kaynaklar or {})
    satirlar = tablo(asil, kaynaklar)
    sonuc["tablo"] = satirlar
    onem = {"ad": "kritik", "adres": "yuksek", "telefon": "yuksek", "site": "orta", "saatler": "orta"}
    for satir in satirlar:
        site_ici = satir["kaynak"].startswith("site:")
        sema = satir["kaynak"].startswith("schema")
        for alan in ALANLAR:
            h = satir[alan]
            if h["karar"] == FARK:
                kontrol = "D02" if site_ici else "D04" if sema else "D03"
                agirlik = "yuksek" if sema and onem[alan] == "kritik" else onem[alan]   # D04 en çok 🟠
                ekle(kontrol, agirlik, f"{alan}_farki", f"{satir['kaynak']}: {alan} asıl kayıttan farklı",
                     {"deger": h["deger"], "farklar": h["farklar"]})
            elif h["karar"] == YAZIM and alan in ("ad", "adres", "telefon"):
                ekle("D07", "bilgi", f"{alan}_yazim_farki", f"{satir['kaynak']}: {alan} yalnızca yazım olarak farklı",
                     {"deger": h["deger"], "notlar": h["notlar"]})
    asilda_olmayan = sorted({alan for satir in satirlar for alan in ALANLAR if satir[alan]["karar"] == ASIL_YOK})
    if asilda_olmayan:
        sonuc["olculmeyen"].append("Asıl kayıtta bulunmadığı için karşılaştırılamayan alanlar: " + ", ".join(asilda_olmayan))
    sonuc["ozet"] = {"sayfa": list(sayfalar), "sema_isletmesi": len(semalar), "sema_kurulusu": len(kuruluslar),
                     "bulgu": len(b), "kritik": sum(1 for x in b if x["onem"] == "kritik")}
    return sonuc


def dosyadan_kaynaklar(yol: str) -> dict[str, dict]:
    """Ek kaynakları JSON dosyasından okur.

    Dosya ya `seo-crew harita` çıktısıdır (içindeki `kaynak_kayitlari` alınır) ya da
    doğrudan {"Kaynak adı": {"ad", "adres", "telefon", "site", "saatler"}} biçimindedir.
    """
    with open(yol, encoding="utf-8") as f:
        veri = json.load(f)
    if isinstance(veri, dict) and isinstance(veri.get("kaynak_kayitlari"), dict):
        return veri["kaynak_kayitlari"]
    return {ad: kayit for ad, kayit in veri.items() if isinstance(kayit, dict)} if isinstance(veri, dict) else {}


def dosyadan_asil(yol: str) -> dict:
    """Asıl kaydı JSON dosyasından okur: {"ad", "adres", "telefon", "site", "saatler", "onay"}.

    "onay": false → kayıt kullanıcı tarafından onaylanmamıştır (ör. ajanın siteden okuyup düzelttiği kayıt);
    çıktıda `asil_kaynagi` bunu yazar. Alan yoksa kayıt onaylı sayılır.
    """
    with open(yol, encoding="utf-8") as f:
        veri = json.load(f)
    return {**{alan: veri.get(alan) for alan in ALANLAR}, "onay": veri.get("onay", True)}
