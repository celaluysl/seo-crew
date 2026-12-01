"""Taslak denetimi: yazarın teslim ettiği HTML taslağı biçim, brife uyum ve üslup açısından ölçer.

Girdi yerel bir `.html` dosyasıdır (taslağın asıl, ölçülen hâli). İsteğe bağlı olarak brif
(`brif-*.md`), kardeş taslaklar ve sitenin adres listesi verilir. Bulgular seo-yazar kural
listesindeki kimliklere (ör. C11, K07, F09) bağlıdır ve yalnızca işarettir: hüküm yazarındır.
Araç "yayına hazır" dese bile bu bir yayın kararı değildir; yalnızca araç denetiminden geçtiğini söyler.
"""
from __future__ import annotations

import difflib
import json
import os
import re
import urllib.parse
from html.parser import HTMLParser

from . import metin

IZINLI = {"h1", "h2", "h3", "p", "ul", "ol", "li", "strong", "em", "table", "thead", "tbody",
          "tr", "th", "td", "caption", "a", "blockquote", "cite"}
BLOK = {"h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "td", "th", "caption", "blockquote"}
KORUNAN_OZNITELIK = "data-korunan"      # aynen korunan metin: üslup ve yazım denetimine girmez
BASLIK = {"h1": 1, "h2": 2, "h3": 3, "h4": 4, "h5": 5, "h6": 6}
YER_TUTUCU = re.compile(r"\[\s*B[İI]LG[İI]\s+GEREK[İI]YOR[^\]]*\]", re.I)
GORUNMEZ = re.compile("[​‌‍‎‏⁠﻿­]")

RESMI_DIL = ["söz konusu", "bu bağlamda", "bu doğrultuda", "hususunda", "hususu", "gerçekleştirilmektedir",
             "gerçekleştirilmekte", "yapılmaktadır", "sunulmaktadır", "sağlanmaktadır", "bulunmaktadır",
             "tarafımızca", "mevcuttur", "ifa edil", "akabinde", "müteakiben", "işbu"]
CEVIRI_KOKUSU = ["keşfedin", "keşfet", "deneyimleyin", "deneyimle", "hayalinizdeki", "hayalindeki",
                 "için buradayız", "bir sonraki seviyeye", "bir üst seviyeye", "fark yaratın", "fark yarat",
                 "çözüm ortağınız", "çözüm ortağı", "kusursuz deneyim", "eşsiz deneyim", "ile tanışın",
                 "yolculuğunuz", "dünyasına adım atın", "kilidini açın", "güçlendirin", "potansiyelinizi",
                 "oyunun kurallarını", "sorunsuz bir şekilde", "son teknoloji"]
GENEL_BAGLANTI = {"tıklayın", "tıklayınız", "tıkla", "buraya", "burada", "buradan", "devamı", "devamını oku",
                  "daha fazla", "daha fazlası", "detaylar", "detaylı bilgi", "incele", "inceleyin", "link",
                  "bu sayfa", "şuradan", "bkz", "tıklayarak"}
# E13: metnin kendisi hakkında konuşma (üst dil). Konu olarak "anahtar kelime" demek bu değildir.
UST_DIL = [
    r"bu (?:yazı|içerik|metin|makale|sayfa)\w* [^.]{0,60}anahtar (?:kelime|sözcük)",
    r"anahtar (?:kelime|sözcük)\w* olarak (?:seç|belirle|kullan|hedefle)",
    r"(?:hedef|odak) (?:ifade|kelime|anahtar)\w*", r"arama hacmi", r"aranma hacmi",
    r"seo (?:uyumlu|dostu) (?:içerik|metin|yazı|makale)", r"yakında eklenecek", r"çok yakında",
    r"yapay zek[âa] (?:tarafından|ile) (?:yazıl|üretil|hazırlan|oluşturul)",
    r"bu (?:yazı|içerik|metin|makale)\w* (?:seo|arama motor\w*) için",
]
KONU_SOZU = ["anahtar kelime", "anahtar sözcük", "seo uyumlu", "seo dostu"]
# K08: teslim dosyalarında araç, uzman ya da kural kimliği geçmez
ARAC_ADLARI = re.compile(r"seo-crew|seo-(?:yazar|icerik|teknik|strateji|yerel|ai-arama)|(?<![\w/])/seo(?![\w/-])|"
                         r"\b(?:metin|taslak)\.py\b", re.I)
KURAL_KIMLIGI = re.compile(r"(?<![\w-])[A-M](?:0[1-9]|1[0-5])(?![\w-])")
SORU_CAGRISI = re.compile(r"(hazır mısınız|hazır mısın|ne bekliyorsunuz|ne bekliyorsun|neden beklesin|"
                          r"denemeye ne dersiniz|tanışmaya hazır)", re.I)
KENDI_SORUSU = re.compile(r"(?:^|[.!?]\s)(Sonuç|Peki|Neden|Nasıl mı|Çözüm|Cevap|Yanıt)\?\s", re.U)
YORUM_KUYRUGU = re.compile(r",\s+[^,.]*?\b(sağlayarak|sunarak|vurgulayarak|güçlendirerek|artırarak|"
                           r"pekiştirerek|destekleyerek|öne çıkararak|katkı sağlayarak)\b[^.]*\.", re.I)
DEGIL_KARSITLIGI = re.compile(r"\b(yalnızca|sadece)?\s*[\wçğıöşüâîû ]{2,40} değil,\s", re.I)
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⬀-⯿]")

# ---- hitap (E12): sezgiseldir, her bulgu "elle doğrula" ile gelir
SIZ_ZAMIR = {"siz", "size", "sizi", "sizin", "sizden", "sizinle", "sizlere", "sizler", "sizde", "sizce"}
SEN_ZAMIR = {"sen", "sana", "seni", "senin", "senden", "seninle", "sende", "sence"}
# -nız / -niz ile biten ama ikinci çoğul kişi olmayan kökler
SIZ_BENZERI = ("deniz", "yalnız", "beniz", "geniz", "kanız")
SIZ_EKI = re.compile(r"^[\wçğıöşüâîû]{2,}n[ıiuü]z(?:a|e|ı|i|u|ü|da|de|dan|den|la|le|ın|in|un|ün|daki|deki|ca|ce)?$")
# çoğul / kibar emir: cümle sonunda ya da virgülden önce "-ın / -in / -un / -ün" ("arayın", "doldurun")
EMIR_COGUL = re.compile(r"^[\wçğıöşüâîû]{2,}[ıiuü]n$")
EMIR_BENZERI = {"için", "neden", "niçin", "zaman", "gün", "bugün", "dün", "yarın", "son", "yakın", "derin",
                "zengin", "sakin", "emin", "serin", "engin", "keskin", "etkin", "seçkin", "yetkin",
                "belirgin", "yaygın", "uygun", "yoğun", "olgun", "dolgun", "uzun", "üstün", "düzgün",
                "özgün", "bütün", "altın", "kadın", "kalın", "yalın", "akın", "satın", "bilgin", "ilgin",
                "geçkin", "ürün", "üzgün", "ölçün", "yayın", "tasarın", "sorun", "oyun", "koyun", "boyun",
                "burun", "karın", "erkin", "özerkin", "hakkın", "birin", "ikin", "hepsin", "adın", "türün"}
SEN_EKI = re.compile(r"^[\wçğıöşüâîû]{2,}(?:abilirsin|ebilirsin|malısın|melisin|acaksın|eceksin|"
                     r"[ıiuü]yorsun|[ae]rs[ıi]n|[ıiuü]rs[ıiuü]n)$")
# yalın emir: cümle sonunda ya da virgülden önce (çağrı fiilleri)
YALIN_EMIR = {"ara", "yaz", "gel", "al", "bak", "tıkla", "incele", "dene", "başla", "seç", "öğren", "keşfet",
              "doldur", "gönder", "iste", "sor", "oku", "izle", "indir", "kaydol", "ulaş", "bul", "kullan",
              "ver", "karşılaştır", "paylaş", "et", "yap", "git", "gör", "bırak", "ekle", "kaçırma",
              "unutma", "bekleme", "kaçma", "üzülme", "düşünme", "tanış", "katıl", "edin", "hesapla"}
# ünlüyle biten ada gelen ikinci tekil iyelik: "kargon", "siten"
SEN_IYELIK = {k + "n" for k in ("kargo", "site", "marka", "işletme", "bütçe", "araba", "randevu", "para",
                                "proje", "firma", "sayfa", "mağaza", "kampanya", "fatura", "kasa", "tema")}

ILLER = {"adana", "adıyaman", "afyonkarahisar", "afyon", "ağrı", "aksaray", "amasya", "ankara", "antalya",
         "ardahan", "artvin", "aydın", "balıkesir", "bartın", "batman", "bayburt", "bilecik", "bingöl",
         "bitlis", "bolu", "burdur", "bursa", "çanakkale", "çankırı", "çorum", "denizli", "diyarbakır",
         "düzce", "edirne", "elazığ", "erzincan", "erzurum", "eskişehir", "gaziantep", "giresun",
         "gümüşhane", "hakkari", "hatay", "ığdır", "ısparta", "istanbul", "izmir", "kahramanmaraş",
         "karabük", "karaman", "kars", "kastamonu", "kayseri", "kilis", "kırıkkale", "kırşehir",
         "kocaeli", "konya", "kütahya", "malatya", "manisa", "mardin", "mersin", "muğla", "muş",
         "nevşehir", "niğde", "ordu", "osmaniye", "rize", "sakarya", "samsun", "şanlıurfa", "siirt",
         "sinop", "sivas", "şırnak", "tekirdağ", "tokat", "trabzon", "tunceli", "uşak", "van", "yalova",
         "yozgat", "zonguldak", "türkiye", "anadolu", "trakya", "kadıköy", "beşiktaş", "üsküdar",
         "pendik", "kartal", "maltepe", "bakırköy", "şişli", "beyoğlu", "bornova", "karşıyaka",
         "çankaya", "keçiören", "nilüfer", "osmangazi", "muratpaşa", "konyaaltı", "bodrum", "alanya",
         "fethiye", "marmaris", "kuşadası", "çeşme", "gebze", "izmit",
         # İstanbul ilçeleri
         "adalar", "arnavutköy", "ataşehir", "avcılar", "bağcılar", "bahçelievler", "başakşehir",
         "bayrampaşa", "beykoz", "beylikdüzü", "büyükçekmece", "çatalca", "çekmeköy", "esenler",
         "esenyurt", "eyüpsultan", "eyüp", "fatih", "gaziosmanpaşa", "güngören", "kağıthane",
         "küçükçekmece", "sancaktepe", "sarıyer", "silivri", "sultanbeyli", "sultangazi", "şile",
         "tuzla", "ümraniye", "zeytinburnu", "kurtköy", "levent", "maslak", "taksim", "bostancı",
         # Ankara merkez ilçeleri
         "altındağ", "etimesgut", "gölbaşı", "mamak", "pursaklar", "sincan", "yenimahalle", "kızılay",
         # İzmir merkez ilçeleri
         "balçova", "bayraklı", "buca", "çiğli", "gaziemir", "güzelbahçe", "karabağlar", "konak",
         "narlıdere", "alsancak", "urla", "menemen", "torbalı"}
KALIN_UNLU, INCE_UNLU = set("aıouâû"), set("eiöüî")
SERT_UNSUZ = set("fstkçşhp")
EK_KALIBI = re.compile(r"\b([A-ZÇĞİÖŞÜ][\wçğıöşüâîû]+)['’]([a-zçğıöşü]{1,6})\b")


def _bulgu(kontrol: str, onem: str, kod: str, mesaj: str, kanit=None, elle: bool = False) -> dict:
    b = {"kontrol": kontrol, "onem": onem, "kod": kod, "mesaj": mesaj}
    if kanit is not None:
        b["kanit"] = kanit
    if elle:
        b["elle_dogrula"] = True
    return b


# ---------------------------------------------------------------- HTML okuma

class _Okuyucu(HTMLParser):
    """Taslağı olay sırasına çevirir: etiketler, metin blokları, yorumlar, bağlantılar."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.etiketler: list[tuple[str, dict]] = []
        self.bloklar: list[dict] = []
        self.yorumlar: list[dict] = []
        self.baglantilar: list[dict] = []
        self._yigin: list[str] = []
        self._blok: dict | None = None
        self._baglanti: dict | None = None
        self._kalin = 0
        self._korunan: list[bool] = []       # yığınla eş uzunlukta

    def _yeni_blok(self, tip: str) -> None:
        self._blok = {"tip": tip, "metin": "", "kalin": 0, "sira": len(self.bloklar),
                      "korunan": any(self._korunan)}
        self.bloklar.append(self._blok)

    def handle_starttag(self, etiket: str, oznitelikler) -> None:
        self.etiketler.append((etiket, dict(oznitelikler)))
        self._yigin.append(etiket)
        self._korunan.append(etiket == "blockquote" or KORUNAN_OZNITELIK in dict(oznitelikler))
        if etiket in BLOK:
            self._yeni_blok(etiket)
        elif etiket == "a":
            self._baglanti = {"href": dict(oznitelikler).get("href") or "", "metin": "",
                              "h1_icinde": "h1" in self._yigin, "blok": len(self.bloklar) - 1,
                              "bolum": None}
            self.baglantilar.append(self._baglanti)
        elif etiket in ("strong", "b") and self._blok is not None:
            self._blok["kalin"] += 1

    def handle_endtag(self, etiket: str) -> None:
        if etiket in self._yigin:
            while self._yigin:
                self._korunan.pop()
                if self._yigin.pop() == etiket:
                    break
        if etiket in BLOK:
            self._blok = None
        elif etiket == "a":
            self._baglanti = None

    def handle_data(self, veri: str) -> None:
        if self._yigin and self._yigin[-1] in ("script", "style"):
            return
        if self._blok is None:
            if not veri.strip():
                return
            self._yeni_blok("ciplak")
            self._blok["metin"] = veri
            if self._baglanti is not None:
                self._baglanti["metin"] += veri
            self._blok = None
            return
        self._blok["metin"] += veri
        if self._baglanti is not None:
            self._baglanti["metin"] += veri

    def handle_comment(self, veri: str) -> None:
        self.yorumlar.append({"metin": veri.strip(), "sonraki_blok": len(self.bloklar)})


def _oku(html: str) -> _Okuyucu:
    o = _Okuyucu()
    o.feed(html)
    o.close()
    for b in o.bloklar:
        b["metin"] = re.sub(r"\s+", " ", b["metin"]).strip()
    for a in o.baglantilar:
        a["metin"] = re.sub(r"\s+", " ", a["metin"]).strip()
    return o


def _gercek(metin_: str) -> str:
    """Yer tutucular çıkarılmış metin."""
    return re.sub(r"\s+", " ", YER_TUTUCU.sub(" ", metin_)).strip()


def _gercek_cumle_var(metin_: str) -> bool:
    """Yer tutucu dışında en az dört kelimelik bir cümle var mı (C11 eşiği)."""
    for parca in re.split(r"\[\s*B[İI]LG[İI]\s+GEREK[İI]YOR[^\]]*\]", metin_, flags=re.I):
        for cumle in metin.cumlelere_bol(parca):
            if len(metin.kelimeler(cumle)) >= 4 and not cumle.rstrip().endswith(":"):
                return True
    return False


def _bolumler(bloklar: list[dict]) -> list[dict]:
    """Her bloğa ait olduğu başlığı yazar; başlık listesini gerçek içerik kelime sayısıyla döndürür.
    Yer tutucuların kelimeleri içerik sayılmaz."""
    basliklar: list[dict] = []
    simdiki = None
    for b in bloklar:
        if b["tip"] in BASLIK:
            simdiki = {"seviye": BASLIK[b["tip"]], "metin": b["metin"], "sira": b["sira"],
                       "icerik_kelime": 0, "icerik_blok": 0, "yer_tutucu": 0, "gercek_cumle": False}
            basliklar.append(simdiki)
            b["bolum"] = b["metin"]
        else:
            b["bolum"] = simdiki["metin"] if simdiki else None
            if simdiki and b["metin"]:
                simdiki["icerik_kelime"] += len(metin.kelimeler(_gercek(b["metin"])))
                simdiki["icerik_blok"] += 1
                simdiki["yer_tutucu"] += len(YER_TUTUCU.findall(b["metin"]))
                simdiki["gercek_cumle"] = simdiki["gercek_cumle"] or _gercek_cumle_var(b["metin"])
    return basliklar


# ---------------------------------------------------------------- brif okuma

def _md_tablolari(md: str) -> list[dict]:
    tablolar, satirlar = [], md.splitlines()
    i = 0
    while i < len(satirlar):
        s = satirlar[i].strip()
        if s.startswith("|") and i + 1 < len(satirlar) and re.match(r"^\|[\s:|-]+\|?$", satirlar[i + 1].strip()):
            baslik = [h.strip() for h in s.strip("|").split("|")]
            govde = []
            i += 2
            while i < len(satirlar) and satirlar[i].strip().startswith("|"):
                govde.append([h.strip() for h in satirlar[i].strip().strip("|").split("|")])
                i += 1
            tablolar.append({"baslik": baslik, "satirlar": govde})
        else:
            i += 1
    return tablolar


def brif_oku(yol: str) -> dict:
    """Brifin yapı tablosunu ve iç bağlantı listesini çıkarır."""
    with open(yol, encoding="utf-8") as dosya:
        md = dosya.read()
    yapi, baglantilar = [], []
    for t in _md_tablolari(md):
        b = [metin.kucult(x) for x in t["baslik"]]
        if b and b[0].startswith("başlık") and any("anlatılacak" in x for x in b):
            for s in t["satirlar"]:
                m = re.match(r"^\**\s*H([1-6])\s*:\s*(.+?)\**$", s[0])
                if m and m.group(2).strip() not in ("…", "..."):
                    yapi.append({"seviye": int(m.group(1)), "metin": m.group(2).strip().strip("*").strip(),
                                 "bicim": s[4] if len(s) > 4 else None, "boyut": s[5] if len(s) > 5 else None})
        elif any(x.startswith("hedef") for x in b) and any("bağlantı metni" in x or "metin" in x for x in b):
            ih = next(k for k, x in enumerate(b) if x.startswith("hedef"))
            im = next((k for k, x in enumerate(b) if "bağlantı metni" in x or x == "metin"), None)
            ib = next((k for k, x in enumerate(b) if x.startswith("bölüm") or x.startswith("nereden")), None)
            for s in t["satirlar"]:
                if len(s) > ih:
                    hedef = s[ih].strip("` ").strip()
                    if hedef and hedef not in ("…", "..."):
                        baglantilar.append({"hedef": hedef,
                                            "metin": s[im].strip() if im is not None and len(s) > im else None,
                                            "bolum": s[ib].strip() if ib is not None and len(s) > ib else None})
    # Başlık ağacının dışında bırakılan bloklar ("metin yazılmaz", "başlık ağacına dahil edilmedi"):
    # bu bloklara ait bağlantı satırları taslaktan beklenmez.
    dis_bloklar = []
    for satir in md.splitlines():
        ks = metin.kucult(satir)
        if re.search(r"metin yazılmaz|başlık ağacına dahil edilme|yazar (?:metin )?yazmaz|blok dışı|ağacın dışında", ks):
            dis_bloklar.append(ks)
    yapi_adlari = {_duz(y["metin"]) for y in yapi}
    for bag in baglantilar:
        bolum = metin.kucult(bag.get("bolum") or "")
        ad = re.sub(r"\b(bölümü|bloğu|kartları|kartlari)\b", "", bolum).strip()
        bag["blok_disi"] = bool(bolum) and _duz(bolum) not in yapi_adlari and any(
            (ad and ad in d) or bolum in d for d in dis_bloklar)
    # Tablonun dışında, düz cümleyle istenen ek bağlantılar: "X bölümü `/hedef/` sayfasına bağlanır"
    ek_istekler = []
    for es in re.finditer(r"([^.\n|]{3,80}?) bölümü `([^`]+)` sayfasına bağlan", md):
        ek_istekler.append({"bolum": " ".join(es.group(1).strip().split()[-2:]), "hedef": es.group(2).strip()})
    return {"yapi": yapi, "baglantilar": baglantilar, "ek_baglanti_istekleri": ek_istekler,
            "anahtar_kelime_konu": bool(re.search(r"[\"“”'‘’]anahtar (?:kelime|sözcük)", metin.kucult(md))),
            "yer_tutucu_sayisi": len(YER_TUTUCU.findall(md))}


def _duz(baslik: str) -> str:
    return re.sub(r"[^a-z0-9 ]+", " ", metin.duzlestir(baslik)).strip()


def _benzer(a: str, b: str) -> float:
    da, db = _duz(a), _duz(b)
    if not da or not db:
        return 0.0
    ka, kb = set(da.split()), set(db.split())
    jaccard = len(ka & kb) / len(ka | kb)
    return max(jaccard, difflib.SequenceMatcher(None, da, db).ratio())


def yapiyi_karsilastir(brif_yapi: list[dict], taslak_basliklar: list[dict], esik: float = 0.72) -> dict:
    """Brifteki başlıklarla taslaktakileri eşler: eksik, fazla, sırası değişen, seviyesi değişen."""
    esler, kullanilan = [], set()
    for i, b in enumerate(brif_yapi):
        en_iyi, puan = None, esik
        for j, t in enumerate(taslak_basliklar):
            if j in kullanilan:
                continue
            p = _benzer(b["metin"], t["metin"])
            if p > puan or (p == puan and en_iyi is None and p >= esik):
                en_iyi, puan = j, p
        if en_iyi is not None:
            kullanilan.add(en_iyi)
            esler.append((i, en_iyi, round(puan, 2)))
    eksik = [brif_yapi[i]["metin"] for i in range(len(brif_yapi)) if i not in {e[0] for e in esler}]
    fazla = [t["metin"] for j, t in enumerate(taslak_basliklar) if j not in kullanilan]
    # sırası bozulanlar: en uzun artan altdizinin dışında kalan eşler
    sirali = sorted(esler)
    uzunluk, onceki = [1] * len(sirali), [-1] * len(sirali)
    for a in range(len(sirali)):
        for c in range(a):
            if sirali[c][1] < sirali[a][1] and uzunluk[c] + 1 > uzunluk[a]:
                uzunluk[a], onceki[a] = uzunluk[c] + 1, c
    korunan = set()
    if sirali:
        k = max(range(len(sirali)), key=lambda x: uzunluk[x])
        while k != -1:
            korunan.add(k)
            k = onceki[k]
    sira = [brif_yapi[e[0]]["metin"] for n, e in enumerate(sirali) if n not in korunan]
    seviye = [{"baslik": brif_yapi[i]["metin"], "brif": brif_yapi[i]["seviye"],
               "taslak": taslak_basliklar[j]["seviye"]}
              for i, j, _ in esler if brif_yapi[i]["seviye"] != taslak_basliklar[j]["seviye"]]
    degisen = [{"brif": brif_yapi[i]["metin"], "taslak": taslak_basliklar[j]["metin"], "benzerlik": p}
               for i, j, p in esler if _duz(brif_yapi[i]["metin"]) != _duz(taslak_basliklar[j]["metin"])]
    return {"eslesen": len(esler), "eksik": eksik, "fazla": fazla, "sirasi_degisen": sira,
            "seviyesi_degisen": seviye, "metni_degisen": degisen}


# ---------------------------------------------------------------- bağlantılar

def _yol(href: str) -> str | None:
    """Karşılaştırma için adresin yolunu döndürür; sayfa içi, e-posta ve telefon bağlantıları None."""
    h = (href or "").strip()
    if not h or h.startswith(("#", "mailto:", "tel:", "javascript:", "whatsapp:")):
        return None
    p = urllib.parse.urlsplit(h)
    yol = urllib.parse.unquote(p.path or "/").lower().rstrip("/") or "/"
    return yol


def _host(href: str) -> str | None:
    p = urllib.parse.urlsplit((href or "").strip())
    return p.netloc.lower().removeprefix("www.") or None


def sitemap_oku(yol: str) -> tuple[set[str], set[str]]:
    """Adres listesi: satır başına bir adres taşıyan metin dosyası ya da `seo-crew site` çıktısı."""
    with open(yol, encoding="utf-8") as dosya:
        ham = dosya.read()
    adresler: list[str] = []
    try:
        veri = json.loads(ham)
    except ValueError:
        veri = None
    if isinstance(veri, dict):
        adresler = list(veri.get("sitemap_urlleri") or [])
        if not adresler and isinstance(veri.get("sitemap"), dict):
            adresler = list(veri["sitemap"].get("ornek_urller") or [])
    elif isinstance(veri, list):
        adresler = [str(x) for x in veri]
    else:
        adresler = [s.strip() for s in ham.splitlines() if s.strip() and not s.startswith("#")]
    return ({y for y in (_yol(a) for a in adresler) if y}, {h for h in (_host(a) for a in adresler) if h})


# ---------------------------------------------------------------- ek uyumu (F09)

def _son_unlu(ad: str) -> str | None:
    for harf in reversed(metin.kucult(ad)):
        if harf in KALIN_UNLU or harf in INCE_UNLU:
            return harf
    return None


def ek_uyumu(ad: str, ek: str) -> dict | None:
    """Kesme işaretiyle ayrılmış ekin ada uyup uymadığını söyler. Tanımadığı ek için None döner."""
    unlu = _son_unlu(ad)
    if unlu is None:
        return None
    kalin = unlu in KALIN_UNLU
    son = metin.kucult(ad)[-1]
    unluyle_biter = son in KALIN_UNLU or son in INCE_UNLU
    sert = son in SERT_UNSUZ
    genis = "a" if kalin else "e"
    dar = {"a": "ı", "ı": "ı", "â": "ı", "o": "u", "u": "u", "û": "u",
           "e": "i", "i": "i", "î": "i", "ö": "ü", "ü": "ü"}[unlu]
    d = "t" if sert else "d"
    beklenen = None
    if re.fullmatch(r"[dt][ae](ki|n|ndir|dir|ymiş)?", ek):          # bulunma / ayrılma
        kuyruk = ek[2:]
        beklenen = d + genis + kuyruk
    elif re.fullmatch(r"y?[ae]", ek):                                # yönelme
        beklenen = ("y" if unluyle_biter else "") + genis
    elif re.fullmatch(r"n?[ıiuü]n", ek):                             # tamlayan
        beklenen = ("n" if unluyle_biter else "") + dar + "n"
    elif re.fullmatch(r"y?[ıiuü]", ek):                              # belirtme
        beklenen = ("y" if unluyle_biter else "") + dar
    elif re.fullmatch(r"y?l[ae]", ek):                               # ile
        beklenen = ("y" if unluyle_biter else "") + "l" + genis
    elif re.fullmatch(r"l[ae]r", ek):
        beklenen = "l" + genis + "r"
    elif re.fullmatch(r"l[ıiuü]", ek):
        beklenen = "l" + dar
    if beklenen is None:
        return None
    return {"ad": ad, "ek": ek, "beklenen": beklenen, "uygun": beklenen == ek}


def ekleri_denetle(metin_: str, yer_adlari: set[str] | None = None) -> dict:
    """Kesme işaretiyle ayrılmış ekleri denetler. Döndürür: {"uygun": [...], "uyumsuz": [...]}.

    Yer adı (il, ilçe ya da `yer_adlari` ile verilen ad) uyumsuzsa kritik sayılır. Diğer özel adlar
    (marka, yabancı ad) okunuşa göre ek alabildiği için düşük önemle, elle doğrulanmak üzere listelenir."""
    yerler = ILLER | {metin.kucult(y) for y in (yer_adlari or set())}
    uygun, uyumsuz = [], []
    for m in EK_KALIBI.finditer(metin_):
        ad, ek = m.group(1), m.group(2)
        if ad.isupper() and len(ad) > 1:         # kısaltma: harf adına göre ek alır, denetlenmez
            continue
        d = ek_uyumu(ad, ek)
        if d is None:
            continue
        d["yer_adi"] = metin.kucult(ad) in yerler
        d["yazilan"] = m.group(0)
        (uygun if d["uygun"] else uyumsuz).append(d)
    return {"uygun": uygun, "uyumsuz": uyumsuz}


# ---------------------------------------------------------------- hitap (E12)

def hitap_isaretleri(cumleler: list[str]) -> dict:
    """'siz' ve 'sen' hitabının işaretlerini kelime kelime listeler. Sezgiseldir; hüküm elle verilir.

    siz: zamirler · -nız / -niz ekli kelimeler (iyelik ve fiil) · cümle sonunda ya da virgülden önce
         çoğul emir ("arayın", "doldurun")
    sen: zamirler · -abilirsin, -malısın, -ıyorsun gibi fiil ekleri · cümle sonunda ya da virgülden
         önce yalın emir ("ara", "yaz") · ünlüyle biten ada gelen ikinci tekil iyelik ("kargon")
    """
    siz, sen = [], []
    for cumle in cumleler:
        parcalar = re.split(r"([,;:.!?…]+)", cumle)
        for i in range(0, len(parcalar), 2):
            kelimeler_ = re.findall(r"[\wçğıöşüâîûÇĞİÖŞÜ'’]+", parcalar[i])
            ayirici = parcalar[i + 1] if i + 1 < len(parcalar) else "."
            cumle_sonu = bool(re.search(r"[.!?…;]", ayirici))
            for sira, ham in enumerate(kelimeler_):
                if "'" in ham or "’" in ham:
                    continue                      # özel ada gelen ek: hitap işareti değil
                k = metin.kucult(ham)
                sonda = sira == len(kelimeler_) - 1
                if k in SIZ_ZAMIR:
                    siz.append(ham)
                elif SIZ_EKI.match(k) and not k.startswith(SIZ_BENZERI):
                    siz.append(ham)
                elif k in SEN_ZAMIR:
                    sen.append(ham)
                elif SEN_EKI.match(k):
                    sen.append(ham)
                elif sonda and cumle_sonu and EMIR_COGUL.match(k) and k not in EMIR_BENZERI and len(k) >= 4 \
                        and not re.search(r"s[ıiuü]n$", k):       # "çıksın": üçüncü kişi, hitap değil
                    siz.append(ham)
                elif k in SEN_IYELIK:
                    sen.append(ham)
                elif sonda and k in YALIN_EMIR and len(kelimeler_) >= 2:
                    sen.append(ham)
    return {"siz": siz, "sen": sen}


# ---------------------------------------------------------------- üslup

def _cumleler(bloklar: list[dict]) -> list[str]:
    cumleler: list[str] = []
    for b in bloklar:
        if b["tip"] in ("p", "li", "td") and b["metin"] and not b.get("korunan"):
            cumleler.extend(metin.cumlelere_bol(_gercek(b["metin"])))
    return cumleler


def _kalip_gecisleri(cumleler: list[str], kaliplar: list[str]) -> list[dict]:
    bulunan = []
    for kalip in kaliplar:
        gecen = [c for c in cumleler if kalip in metin.kucult(c)]
        if gecen:
            bulunan.append({"kalip": kalip, "sayi": len(gecen), "ornek": gecen[0][:200]})
    return bulunan


def _maktadir_zinciri(cumleler: list[str]) -> int:
    en_uzun = simdiki = 0
    for c in cumleler:
        if re.search(r"(maktadır|mektedir|maktadırlar|mektedirler)[.!?\"”’)]*$", metin.kucult(c.strip())):
            simdiki += 1
            en_uzun = max(en_uzun, simdiki)
        else:
            simdiki = 0
    return en_uzun


# ---------------------------------------------------------------- üst bilgi dosyası

ust_bilgi_oku = metin.ust_bilgi_oku     # taslağın yanındaki ust-bilgi-<sayfa>.md (iki araç ortak kullanır)


def _yan_dosyalar(taslak_yolu: str) -> list[str]:
    """Taslağın yanındaki teslim dosyaları: üst bilgi ve notlar."""
    klasor, ad = os.path.split(taslak_yolu)
    if not ad.startswith("taslak-"):
        return []
    sayfa = os.path.splitext(ad)[0][len("taslak-"):]
    adaylar = [os.path.join(klasor, f"{on}-{sayfa}.md") for on in ("ust-bilgi", "notlar", "degisiklikler")]
    return [yol for yol in adaylar if os.path.exists(yol)]


# ---------------------------------------------------------------- ana işlev

def _taslak_olgulari(yol: str) -> dict:
    with open(yol, encoding="utf-8") as dosya:
        ham = dosya.read()
    o = _oku(ham)
    basliklar = _bolumler(o.bloklar)
    duzyazi = " ".join(b["metin"] for b in o.bloklar if b["tip"] == "p")
    paragraflar = [b for b in o.bloklar if b["tip"] == "p" and b["metin"]]
    ilk_cumle = metin.cumlelere_bol(paragraflar[0]["metin"])[0] if paragraflar else None
    sorular = [h["metin"] for h in basliklar if h["metin"].rstrip().endswith("?")]
    return {"ham": ham, "okuyucu": o, "basliklar": basliklar, "duzyazi": duzyazi,
            "ilk_cumle": ilk_cumle, "son_paragraf": paragraflar[-1]["metin"] if paragraflar else None,
            "sorular": sorular,
            "h1": next((h["metin"] for h in basliklar if h["seviye"] == 1), None)}


def denetle(taslak_yolu: str, *, brif: str | None = None, kardesler: list[str] | None = None,
            sitemap: str | None = None, yer_adlari: list[str] | None = None) -> dict:
    """Taslağı denetler. Dönen sözlük: `olgular`, `bulgular`, `olculmeyen`, `ozet` (içinde `durum`)."""
    if not os.path.exists(taslak_yolu):
        return {"hata": f"taslak dosyası bulunamadı: {taslak_yolu}"}
    t = _taslak_olgulari(taslak_yolu)
    ham, o, basliklar = t["ham"], t["okuyucu"], t["basliklar"]
    bulgular: list[dict] = []
    olculmeyen: list[dict] = []
    olgular: dict = {"dosya": taslak_yolu}

    if not o.etiketler:
        return {"hata": "dosyada HTML etiketi yok: taslağın asıl dosyası HTML olmalı (K06)",
                "kaynak": taslak_yolu}

    # --- K07: izinli etiketler, öznitelikler, Markdown kalıntısı
    yabanci = sorted({e for e, _ in o.etiketler if e not in IZINLI})
    if yabanci:
        onem = "kritik" if {"script", "style", "iframe"} & set(yabanci) else "yuksek"
        bulgular.append(_bulgu("K07", onem, "izinsiz_etiket",
                               "İzinli olmayan etiket var: " + ", ".join(yabanci), yabanci))
    oznitelik = sorted({f"{e}[{k}]" for e, oz in o.etiketler for k in oz
                        if not (e == "a" and k == "href") and k != KORUNAN_OZNITELIK})
    korunanlar = [b for b in o.bloklar if b.get("korunan") and b["metin"]]
    olgular["korunan_blok"] = {"sayi": len(korunanlar),
                               "not": "<blockquote> içindeki ve data-korunan taşıyan metin aynen korunur; "
                                      "üslup ve yazım denetimine girmez",
                               "ornekler": [b["metin"][:100] for b in korunanlar[:5]]}
    if oznitelik:
        bulgular.append(_bulgu("K07", "orta", "izinsiz_oznitelik",
                               "Etiketlerde stil / sınıf / başka öznitelik var: " + ", ".join(oznitelik[:12]),
                               oznitelik))
    kalinti = []
    if "```" in ham:
        kalinti.append("kod çiti (```)")
    for b in o.bloklar:
        if re.search(r"\*\*[^*\n]+\*\*", b["metin"]):
            kalinti.append("** ile vurgu: " + b["metin"][:60])
        if re.match(r"^#{1,6}\s", b["metin"]):
            kalinti.append("# ile başlık: " + b["metin"][:60])
        if b["tip"] in ("p", "ciplak") and re.search(r"(^|\s)[-*•]\s+\S+.*\s[-*•]\s+\S", b["metin"]):
            kalinti.append("çizgiyle liste: " + b["metin"][:60])
    if kalinti:
        bulgular.append(_bulgu("K07", "yuksek", "markdown_kalintisi",
                               "Markdown işareti kalmış; vurgu <strong>, liste <ul> / <ol> olmalı", kalinti[:10]))
    ciplak = [b["metin"][:80] for b in o.bloklar if b["tip"] == "ciplak"]
    if ciplak:
        bulgular.append(_bulgu("K07", "orta", "etiketsiz_metin",
                               "Hiçbir blok etiketinin içinde olmayan metin var", ciplak[:5]))

    # --- G01, C12: başlık düzeni
    h1ler = [h for h in basliklar if h["seviye"] == 1]
    h2ler = [h for h in basliklar if h["seviye"] == 2]
    olgular["baslik_agaci"] = [{"seviye": h["seviye"], "metin": h["metin"], "icerik_kelime": h["icerik_kelime"],
                                "yer_tutucu": h["yer_tutucu"], "gercek_cumle": h["gercek_cumle"]}
                               for h in basliklar]
    olgular["h1_sayisi"], olgular["h2_sayisi"] = len(h1ler), len(h2ler)
    if len(h1ler) != 1:
        bulgular.append(_bulgu("G01", "kritik", "h1_sayisi", f"Taslakta {len(h1ler)} H1 var; tam olarak 1 olmalı"))
    ilk = next((b for b in o.bloklar if b["metin"]), None)
    if ilk and ilk["tip"] != "h1":
        bulgular.append(_bulgu("C12", "orta", "h1_ilk_degil", "Metin H1 ile başlamıyor", ilk["metin"][:80]))
    if len(h2ler) > 15:
        bulgular.append(_bulgu("G01", "yuksek", "h2_fazla", f"{len(h2ler)} H2 var; en çok 15"))
    derin = [h["metin"] for h in basliklar if h["seviye"] > 3]
    if derin:
        bulgular.append(_bulgu("K07", "orta", "derin_baslik", "H3'ten derin başlık kullanılmış", derin[:5]))
    onceki = 0
    for h in basliklar:
        if onceki and h["seviye"] > onceki + 1:
            bulgular.append(_bulgu("G01", "yuksek", "seviye_atlandi",
                                   f"Başlık seviyesi atlanmış (H{onceki} → H{h['seviye']})", h["metin"]))
        onceki = h["seviye"]

    # --- C11: boş, yalnızca yer tutucu ve geçiştirilmiş başlıklar (yer tutucu içerik sayılmaz)
    bos, yalniz_tutucu, kisa = [], [], []
    for i, h in enumerate(basliklar):
        sonraki = basliklar[i + 1] if i + 1 < len(basliklar) else None
        if h["seviye"] == 1 or (sonraki is not None and sonraki["seviye"] > h["seviye"]):
            continue                              # alt başlıkları olan başlık: içerik onlardadır
        if h["icerik_blok"] == 0:
            bos.append(h["metin"])
        elif not h["gercek_cumle"] and h["yer_tutucu"] == 1 and re.search(
                r"sık sorulan|sıkça sorulan|\bsss\b|merak edilen", metin.kucult(h["metin"])):
            olgular["soru_cevap_istisnasi"] = {"baslik": h["metin"],
                                               "not": "soru-cevap bölümü tek yer tutucuyla bırakılabilir (C11 istisnası)"}
        elif not h["gercek_cumle"] and h["yer_tutucu"]:
            yalniz_tutucu.append({"baslik": h["metin"], "yer_tutucu": h["yer_tutucu"],
                                  "gercek_kelime": h["icerik_kelime"]})
        elif h["icerik_kelime"] < 12:
            kisa.append({"baslik": h["metin"], "kelime": h["icerik_kelime"]})
    if bos:
        bulgular.append(_bulgu("C11", "kritik", "bos_baslik", "Altında içerik olmayan başlık var", bos))
    if yalniz_tutucu:
        bulgular.append(_bulgu("C11", "orta", "yalnizca_yer_tutucu",
                               "Başlığın altında yer tutucu dışında tam bir cümle yok: başlık çıkarılır ve "
                               "notlara yazılır (tek istisna: brifin istediği soru-cevap bölümü)", yalniz_tutucu))
    if kisa:
        bulgular.append(_bulgu("C11", "orta", "gecistirilmis_baslik",
                               "Başlığın altında 12 kelimeden az gerçek içerik var (tek cümlelik geçiştirme olabilir)",
                               kisa, elle=True))

    # --- K07 / C04: <!--more-->
    more = [y for y in o.yorumlar if y["metin"].lower() == "more"]
    diger_yorum = [y["metin"][:60] for y in o.yorumlar if y["metin"].lower() != "more"]
    ilk_p = next((b for b in o.bloklar if b["tip"] == "p" and b["metin"]), None)
    if not more:
        bulgular.append(_bulgu("K07", "orta", "more_yok", "İlk paragraftan sonra <!--more--> yok"))
    else:
        if len(more) > 1:
            bulgular.append(_bulgu("K07", "orta", "more_cok", f"<!--more--> {len(more)} kez geçiyor"))
        if ilk_p is not None and more[0]["sonraki_blok"] != ilk_p["sira"] + 1:
            bulgular.append(_bulgu("K07", "orta", "more_yeri", "<!--more--> ilk paragrafın hemen ardında değil"))
    if diger_yorum:
        bulgular.append(_bulgu("K08", "orta", "yorum_satiri", "Taslakta yorum satırı (not) kalmış", diger_yorum[:5]))

    # --- K05: yer tutucular
    acik = []
    for b in o.bloklar:
        for m in YER_TUTUCU.finditer(b["metin"]):
            acik.append({"bolum": b.get("bolum"), "yer_tutucu": m.group(0)})
    olgular["yer_tutucular"] = acik
    if acik:
        bulgular.append(_bulgu("K05", "yuksek", "acik_yer_tutucu",
                               f"{len(acik)} açık yer tutucu var: taslak yayına hazır değil", acik[:30]))

    # --- F01: bozuk ve görünmez karakter
    if metin.BOZUK_KARAKTER.search(ham):
        bulgular.append(_bulgu("F01", "kritik", "bozuk_karakter", "Bozuk karakter (yanlış kodlama) var",
                               metin.BOZUK_KARAKTER.findall(ham)[:5]))
    gorunmez = GORUNMEZ.findall(ham)
    if gorunmez:
        bulgular.append(_bulgu("F01", "yuksek", "gorunmez_karakter",
                               f"{len(gorunmez)} görünmez karakter var (sıfır genişlikli boşluk vb.)"))

    # --- başlık kuralları: G03, G04, E15
    etiket = [h["metin"] for h in basliklar if metin.kucult(h["metin"]).strip(" :.") in metin.ETIKET_BASLIKLAR]
    if etiket:
        bulgular.append(_bulgu("G03", "orta", "etiket_baslik", "Etiket başlık var (yanıtı söylemiyor)", etiket))
    gurultu = [h["metin"][:80] for h in basliklar
               if len(metin.kelimeler(h["metin"])) > 20 or metin.TELEFON.match(h["metin"])]
    if gurultu:
        bulgular.append(_bulgu("G04", "orta", "baslik_gurultusu",
                               "Başlık etiketinde başlık olmayan metin var (çok uzun ya da telefon)", gurultu))
    emojili = [h["metin"] for h in basliklar if EMOJI.search(h["metin"])]
    if emojili:
        bulgular.append(_bulgu("E15", "dusuk", "baslikta_emoji", "Başlıkta emoji / simge var", emojili))
    cok_kalin = [b["metin"][:60] for b in o.bloklar if b["tip"] == "p" and b["kalin"] > 1]
    unlem = ham.count("!") - ham.count("<!--")
    olgular["unlem_sayisi"] = max(0, unlem)
    if cok_kalin:
        bulgular.append(_bulgu("E15", "dusuk", "fazla_vurgu",
                               f"{len(cok_kalin)} paragrafta birden çok kalın vurgu var", cok_kalin[:5]))
    if unlem > 2:
        bulgular.append(_bulgu("E15", "dusuk", "fazla_unlem", f"{unlem} ünlem işareti var"))

    # --- bağlantılar: I01, I02
    adresli = [a for a in o.baglantilar if _yol(a["href"])]
    olgular["baglanti_sayisi"] = len(adresli)
    olgular["baglantilar"] = [{"hedef": a["href"], "metin": a["metin"]} for a in adresli]
    genel = [a for a in adresli if metin.kucult(a["metin"]).strip(" .:»>") in GENEL_BAGLANTI or not a["metin"]]
    if genel:
        bulgular.append(_bulgu("I02", "orta", "genel_baglanti_metni",
                               "Bağlantı metni gideceği yeri söylemiyor",
                               [{"hedef": a["href"], "metin": a["metin"]} for a in genel]))
    if any(a["h1_icinde"] for a in o.baglantilar):
        bulgular.append(_bulgu("I02", "orta", "h1de_baglanti", "H1'in içinde bağlantı var"))
    for a in o.baglantilar:
        a["bolum"] = o.bloklar[a["blok"]].get("bolum") if 0 <= a["blok"] < len(o.bloklar) else None
    sayim: dict[str, list] = {}
    for a in adresli:
        anahtar = (_host(a["href"]) or "") + _yol(a["href"])
        sayim.setdefault(anahtar, []).append(a["bolum"])
    olgular["hedef_basina_baglanti"] = {k: len(v) for k, v in sayim.items()}
    ayni_bolumde = {k: v for k, v in sayim.items() if len(v) != len(set(v))}
    cok = {k: len(v) for k, v in sayim.items() if len(v) > 2}
    if ayni_bolumde:
        bulgular.append(_bulgu("I02", "dusuk", "ayni_bolumde_cok_baglanti",
                               "Aynı bölümde aynı hedefe birden çok bağlantı var",
                               {k: len(v) for k, v in ayni_bolumde.items()}))
    if cok:
        bulgular.append(_bulgu("I02", "dusuk", "ayni_hedefe_cok_baglanti",
                               "Aynı hedefe sayfada ikiden çok bağlantı var (ana çağrı için en çok iki)", cok))

    # --- brife uyum: C01, I01, I03
    brif_konu = False
    if brif:
        if not os.path.exists(brif):
            olculmeyen.append({"kontrol": "C01", "neden": f"brif dosyası bulunamadı: {brif}"})
        else:
            b = brif_oku(brif)
            olgular["brif"] = {"dosya": brif, "yapi_satiri": len(b["yapi"]), "baglanti": len(b["baglantilar"]),
                               "brifteki_yer_tutucu": b["yer_tutucu_sayisi"]}
            if not b["yapi"]:
                olculmeyen.append({"kontrol": "C01", "neden": "brifte yapı tablosu okunamadı (başlık ağacı karşılaştırılamadı)"})
            else:
                k = yapiyi_karsilastir(b["yapi"], basliklar)
                olgular["yapi_karsilastirma"] = k
                if k["eksik"]:
                    bulgular.append(_bulgu("C01", "yuksek", "brifteki_baslik_yok",
                                           f"Brifteki {len(k['eksik'])} başlık taslakta yok "
                                           "(çıkarıldıysa gerekçesi notlarda olmalı)", k["eksik"]))
                if k["fazla"]:
                    bulgular.append(_bulgu("C01", "yuksek", "brifte_olmayan_baslik",
                                           f"Taslakta brifte olmayan {len(k['fazla'])} başlık var", k["fazla"]))
                if k["sirasi_degisen"]:
                    bulgular.append(_bulgu("C01", "orta", "baslik_sirasi",
                                           "Başlık sırası briften farklı", k["sirasi_degisen"]))
                if k["seviyesi_degisen"]:
                    bulgular.append(_bulgu("C01", "orta", "baslik_seviyesi",
                                           "Başlık seviyesi briften farklı", k["seviyesi_degisen"]))
            brif_konu = b["anahtar_kelime_konu"]
            if b["baglantilar"]:
                brif_yollari = {_yol(x["hedef"]) for x in b["baglantilar"]} - {None}
                beklenen = {_yol(x["hedef"]) for x in b["baglantilar"] if not x.get("blok_disi")} - {None}
                blok_disi = sorted({_yol(x["hedef"]) for x in b["baglantilar"] if x.get("blok_disi")} - {None})
                ek_yollar = {_yol(x["hedef"]) for x in b["ek_baglanti_istekleri"]} - {None}
                taslak_yollari = {_yol(a["href"]) for a in adresli}
                fazla = sorted(taslak_yollari - brif_yollari - ek_yollar)
                eksik = sorted(beklenen - taslak_yollari)
                # brif aynı hedefi birden çok bölümden istiyor mu
                istek: dict[str, list] = {}
                for x in b["baglantilar"] + b["ek_baglanti_istekleri"]:
                    if _yol(x["hedef"]) and not x.get("blok_disi"):
                        istek.setdefault(_yol(x["hedef"]), []).append(x.get("bolum"))
                taslak_sayim: dict[str, int] = {}
                for a in adresli:
                    taslak_sayim[_yol(a["href"])] = taslak_sayim.get(_yol(a["href"]), 0) + 1
                cok_bolum = [{"hedef": h, "brifte_istenen_bolumler": v, "taslakta": taslak_sayim.get(h, 0)}
                             for h, v in istek.items() if len(v) > 1 and taslak_sayim.get(h, 0) < len(v)]
                olgular["baglanti_karsilastirma"] = {"brifte_olmayan": fazla, "kullanilmayan": eksik,
                                                     "blok_disi_sayilmayan": blok_disi,
                                                     "birden_cok_bolumden_istenen": cok_bolum}
                if fazla:
                    bulgular.append(_bulgu("I01", "yuksek", "brifte_olmayan_hedef",
                                           "Brifte listelenmemiş bağlantı hedefi var (adres uydurulmaz)", fazla,
                                           elle=True))
                if eksik:
                    bulgular.append(_bulgu("I03", "orta", "kullanilmayan_brif_baglantisi",
                                           "Brifteki bağlantı hedeflerinden kullanılmayan var", eksik))
                if cok_bolum:
                    bulgular.append(_bulgu("I03", "dusuk", "brif_ayni_hedefi_cok_bolumden_istiyor",
                                           "Brif aynı hedefi birden çok bölümden istiyor; taslakta daha az bağlantı var "
                                           "(bölüm çıkarıldıysa notlarda yazmalı)", cok_bolum, elle=True))
            else:
                olculmeyen.append({"kontrol": "I01", "neden": "brifte iç bağlantı tablosu okunamadı"})
    else:
        olculmeyen.append({"kontrol": "C01", "neden": "brif verilmedi; başlık ağacı ve bağlantılar karşılaştırılmadı"})
    if sitemap:
        if not os.path.exists(sitemap):
            olculmeyen.append({"kontrol": "I01", "neden": f"adres listesi bulunamadı: {sitemap}"})
        else:
            var_olan, hostlar = sitemap_oku(sitemap)
            # göreli bağlantılar ve sitenin kendi alan adına gidenler denetlenir; dış bağlantılar değil
            ic = [a for a in adresli if not _host(a["href"]) or _host(a["href"]) in hostlar]
            olgular["dis_baglanti"] = [a["href"] for a in adresli if a not in ic]
            yok = sorted({_yol(a["href"]) for a in ic} - var_olan)
            olgular["adres_listesi"] = {"dosya": sitemap, "adres": len(var_olan)}
            if not var_olan:
                olculmeyen.append({"kontrol": "I01", "neden": "adres listesi boş okundu"})
            elif yok:
                bulgular.append(_bulgu("I01", "kritik", "hedef_sitede_yok",
                                       "Bağlantı hedefi sitenin adres listesinde yok", yok))
    else:
        olculmeyen.append({"kontrol": "I01", "neden": "adres listesi verilmedi; hedeflerin sitede var olduğu denetlenmedi"})

    # --- üslup: D03, E04-E07, E12-E14
    cumleler = _cumleler(o.bloklar)
    olgular["cumle_sayisi"] = len(cumleler)
    if ilk_p is not None:
        ertele = [k for k in metin.ERTELEME_KALIPLARI if k in metin.kucult(ilk_p["metin"])]
        if ertele:
            bulgular.append(_bulgu("D03", "orta", "erteleme", "İlk paragrafta erteleme ifadesi var", ertele))
    ustun = _kalip_gecisleri(cumleler + [h["metin"] for h in basliklar], metin.USTUNLUK_IDDIALARI)
    if ustun:
        bulgular.append(_bulgu("E14", "yuksek", "ustunluk_ifadesi",
                               "Üstünlük ifadesi var: kanıtı yanında değilse çıkarılır", ustun, elle=True))
    dolgu = _kalip_gecisleri(cumleler, metin.DOLGU_KALIPLARI)
    if dolgu:
        bulgular.append(_bulgu("E05", "orta", "dolgu_kalibi",
                               f"{len(dolgu)} farklı dolgu kalıbı geçiyor", dolgu))
    resmi = _kalip_gecisleri(cumleler, RESMI_DIL)
    zincir = _maktadir_zinciri(cumleler)
    olgular["maktadir_zinciri"] = zincir
    if resmi or zincir >= 3:
        mesaj = "Resmî yazışma dili işareti"
        if zincir >= 3:
            mesaj += f" (art arda {zincir} cümle -maktadır / -mektedir ile bitiyor)"
        bulgular.append(_bulgu("E04", "orta", "resmi_dil", mesaj, resmi))
    ceviri = _kalip_gecisleri(cumleler + [h["metin"] for h in basliklar], CEVIRI_KOKUSU)
    if ceviri:
        bulgular.append(_bulgu("E06", "orta", "ceviri_kokusu", f"{len(ceviri)} çeviri kokulu ifade geçiyor", ceviri))
    tum = " ".join(cumleler)
    sayilmayan = {metin.kucult(h["metin"]) for h in basliklar}
    sayilmayan |= {metin.kucult(a["metin"]) for a in o.baglantilar if a["metin"]}
    uclu = metin.uclu_siralamalar(cumleler, sayilmayan)
    bicimler = {"uclu_siralama": uclu["sayi"],
                "degil_karsitligi": len(DEGIL_KARSITLIGI.findall(tum)),
                "kendi_sorusunu_yanitlama": len(KENDI_SORUSU.findall(" " + tum)),
                "soru_cagrisi": len(SORU_CAGRISI.findall(tum + " " + " ".join(h["metin"] for h in basliklar))),
                "yorum_kuyrugu": len(YORUM_KUYRUGU.findall(tum))}
    olgular["kalip_cumle_bicimleri"] = bicimler
    olgular["uclu_siralama"] = {"kalip": uclu["kalip"][:15],
                                "sayim_disi": {"sayi": len(uclu["siralama"]),
                                               "not": "özel ad / hizmet / sayı sıralaması; işaret sayılmaz",
                                               "ornekler": [u["ifade"] for u in uclu["siralama"][:10]]}}
    kelime_sayisi = len(metin.kelimeler(tum)) or 1
    uclu_esik = max(2, kelime_sayisi // 200)
    olgular["uclu_siralama"]["esik"] = uclu_esik
    if uclu["sayi"] >= uclu_esik:
        bulgular.append(_bulgu("E07", "orta", "uclu_siralama",
                               f"{uclu['sayi']} sıfat / soyut ad üçlüsü var (eşik {uclu_esik}): alışkanlıksa azaltılır",
                               uclu["kalip"][:10], elle=True))
    isaret = [k for k, v in bicimler.items()
              if (k == "degil_karsitligi" and v >= 3)
              or (k in ("kendi_sorusunu_yanitlama", "soru_cagrisi", "yorum_kuyrugu") and v >= 1)]
    if isaret:
        bulgular.append(_bulgu("E07", "orta", "kalip_cumle", "Kalıp cümle biçimi işareti: " + ", ".join(isaret),
                               {k: bicimler[k] for k in isaret}, elle=True))
    # E13: metnin kendisinden söz etme (üst dil) ile konu olarak "anahtar kelime" ayrıdır
    ust_dil = []
    for c in cumleler:
        kc = metin.kucult(c)
        if any(re.search(desen, kc) for desen in UST_DIL) or ARAC_ADLARI.search(c):
            ust_dil.append(c[:200])
    if ust_dil:
        bulgular.append(_bulgu("E13", "yuksek", "arac_sozu",
                               "Metin kendisinden, anahtar kelime seçiminden, arama hacminden ya da araçtan söz ediyor",
                               ust_dil[:8], elle=True))
    konu_seo = brif_konu or any("seo" in metin.kucult(h["metin"]).split() for h in basliklar)
    konu = [k for k in _kalip_gecisleri(cumleler, KONU_SOZU) if not any(k["ornek"][:200] == u for u in ust_dil)]
    olgular["anahtar_kelime_sozu"] = {"gecen": konu, "konu_sayildi": konu_seo,
                                      "not": "İşletme SEO satıyorsa ya da brif bu ifadeyi yan ifade olarak "
                                             "veriyorsa okura dönük konu sayılır, bulgu çıkmaz"}
    if konu and not konu_seo:
        bulgular.append(_bulgu("E13", "dusuk", "anahtar_kelime_sozu",
                               "'Anahtar kelime' / 'SEO uyumlu' ifadesi geçiyor: okura dönük konu mu, metnin "
                               "kendisi hakkında mı?", konu, elle=True))
    hitap = hitap_isaretleri(cumleler + [h["metin"] for h in basliklar])
    olgular["hitap"] = {"siz_isareti": len(hitap["siz"]), "sen_isareti": len(hitap["sen"]),
                        "siz": hitap["siz"][:40], "sen": hitap["sen"][:40],
                        "not": "sezgisel; korunan metin ve alıntılar sayılmaz"}
    if hitap["siz"] and hitap["sen"]:
        bulgular.append(_bulgu("E12", "orta", "hitap_karisik", "Hem 'siz' hem 'sen' hitabı işareti var",
                               {"siz": hitap["siz"][:10], "sen": hitap["sen"][:10]}, elle=True))

    # --- F05, F09, F10
    tam_metin = " ".join(_gercek(b["metin"]) for b in o.bloklar if not b.get("korunan"))
    ekler = ekleri_denetle(tam_metin, set(yer_adlari or []))
    olgular["ek_uyumu"] = {"denetlenen": len(ekler["uygun"]) + len(ekler["uyumsuz"]),
                           "uygun": sorted({e["yazilan"] for e in ekler["uygun"]}),
                           "uyumsuz": [{"yazilan": e["yazilan"], "beklenen": "'" + e["beklenen"],
                                        "yer_adi": e["yer_adi"]} for e in ekler["uyumsuz"]],
                           "yer_adi_listesi": "81 il, üç büyük şehrin merkez ilçeleri ve verilen ek adlar"}
    yer = [e for e in ekler["uyumsuz"] if e["yer_adi"]]
    diger = [e for e in ekler["uyumsuz"] if not e["yer_adi"]]
    if yer:
        bulgular.append(_bulgu("F09", "kritik", "ek_uyumu",
                               "Yer adına gelen ek uyumsuz", [f"{e['yazilan']} → '{e['beklenen']}" for e in yer]))
    if diger:
        bulgular.append(_bulgu("F09", "dusuk", "ek_uyumu_ozel_ad",
                               "Özel ada gelen ek uyumsuz görünüyor (marka ve yabancı adlar okunuşa göre ek alır; "
                               "listede olmayan yer adı da buraya düşer)",
                               [f"{e['yazilan']} → '{e['beklenen']}" for e in diger][:15], elle=True))
    sayi = []
    sayi += [m.group(0) for m in re.finditer(r"\b\d+(?:[.,]\d+)?\s?%", tam_metin)]
    sayi += [m.group(0) for m in re.finditer(r"\b\d{1,3},\d{3}\b(?![.,]\d)", tam_metin)]
    ondalik = [m.group(0) for m in re.finditer(r"(?<![\d.])\d+\.\d{1,2}(?![\d.])", tam_metin)]
    if sayi:
        bulgular.append(_bulgu("F05", "orta", "sayi_bicimi",
                               "Sayı biçimi: yüzde işareti sayıdan önce (%20), binlik ayracı nokta (1.500)", sayi[:10]))
    if ondalik:
        bulgular.append(_bulgu("F05", "dusuk", "ondalik_nokta",
                               "Ondalık nokta ile yazılmış olabilir (ondalık ayracı virgüldür)", ondalik[:10], elle=True))
    if "TL" in tam_metin and "₺" in tam_metin:
        bulgular.append(_bulgu("F05", "dusuk", "para_birimi_karisik", "Para birimi hem 'TL' hem '₺' ile yazılmış"))
    if "—" in tam_metin or "–" in tam_metin:
        bulgular.append(_bulgu("F10", "dusuk", "uzun_cizgi", "Uzun çizgi kullanılmış"))
    kesme = {"düz (')": len(re.findall(r"\w'\w", tam_metin)), "kıvrık (’)": len(re.findall(r"\w’\w", tam_metin))}
    tirnak = {'düz (")': tam_metin.count('"'), "kıvrık (“ ”)": tam_metin.count("“") + tam_metin.count("”")}
    olgular["isaret_bicimi"] = {"kesme": kesme, "tirnak": tirnak}
    karisik = [ad for ad, sayim_ in (("kesme işareti", kesme), ("tırnak", tirnak)) if all(sayim_.values())]
    if karisik:
        bulgular.append(_bulgu("F10", "dusuk", "isaret_karisik",
                               "İki ayrı biçim birlikte kullanılmış: " + ", ".join(karisik)
                               + " (korunan metin sayılmaz)", {"kesme": kesme, "tirnak": tirnak}))

    # --- K08: teslim dosyalarında kural kimliği, araç ve uzman adı
    izler = []
    for ad, icerik in [(os.path.basename(taslak_yolu), " ".join(b["metin"] for b in o.bloklar))] + [
            (os.path.basename(yol), open(yol, encoding="utf-8").read()) for yol in _yan_dosyalar(taslak_yolu)]:
        bulunan = sorted(set(m.group(0) for m in KURAL_KIMLIGI.finditer(icerik))
                         | {m.group(0) for m in ARAC_ADLARI.finditer(icerik)})
        if bulunan:
            izler.append({"dosya": ad, "bulunan": bulunan[:15]})
    if izler:
        bulgular.append(_bulgu("K08", "orta", "arac_ya_da_kural_adi",
                               "Teslim dosyasında kural kimliği, araç ya da uzman adı geçiyor olabilir",
                               izler, elle=True))
    olculmeyen.append({"kontrol": "F02", "neden": "ayrı yazılan 'de / da / ki / mi' araçla denetlenmez; elle okunur"})

    # --- üst bilgi dosyası: H03
    ust = ust_bilgi_oku(taslak_yolu)
    if ust:
        olgular["ust_bilgi"] = {k: v for k, v in ust.items()}
        d = ust.get("description")
        if d:
            olgular["ust_bilgi"]["description_uzunluk"] = len(d)
            if not 120 <= len(d) <= 160:
                bulgular.append(_bulgu("H03", "orta", "description_uzunlugu",
                                       f"Description {len(d)} karakter (yaklaşık 140-155 beklenir)"))
        if ust.get("h1") and t["h1"] and _duz(ust["h1"]) != _duz(t["h1"]):
            bulgular.append(_bulgu("K06", "orta", "h1_uyusmuyor",
                                   "Üst bilgi dosyasındaki H1 taslaktaki H1 ile aynı değil",
                                   {"ust_bilgi": ust["h1"], "taslak": t["h1"]}))
    else:
        olculmeyen.append({"kontrol": "H03", "neden": "yanında ust-bilgi-<sayfa>.md dosyası yok; title ve description denetlenmedi"})

    # --- kardeş taslaklar: M03, M04
    if kardesler:
        karsilastirma = []
        for yol in kardesler:
            if os.path.abspath(yol) == os.path.abspath(taslak_yolu):
                continue
            if not os.path.exists(yol):
                olculmeyen.append({"kontrol": "M03", "neden": f"kardeş taslak bulunamadı: {yol}"})
                continue
            k = _taslak_olgulari(yol)
            b = metin.benzerlik(t["duzyazi"], k["duzyazi"])
            ortusme = max(b["kapsama_a"], b["kapsama_b"])
            ayni = []
            if t["ilk_cumle"] and k["ilk_cumle"] and _duz(t["ilk_cumle"]) == _duz(k["ilk_cumle"]):
                ayni.append("açılış cümlesi")
            if t["son_paragraf"] and k["son_paragraf"] and _duz(t["son_paragraf"]) == _duz(k["son_paragraf"]):
                ayni.append("kapanış / çağrı paragrafı")
            ortak_soru = sorted({_duz(s) for s in t["sorular"]} & {_duz(s) for s in k["sorular"]})
            if ortak_soru:
                ayni.append(f"{len(ortak_soru)} soru başlığı")
            if t["h1"] and k["h1"] and _duz(t["h1"]) == _duz(k["h1"]):
                ayni.append("H1")
            ust_k = ust_bilgi_oku(yol)
            if ust and ust_k:
                for alan in ("title", "description"):
                    if ust.get(alan) and ust_k.get(alan) and _duz(ust[alan]) == _duz(ust_k[alan]):
                        ayni.append(alan)
            karsilastirma.append({"dosya": yol, "ortusme": ortusme, "oran": b["oran"],
                                  "yalniz_bu": b["yalniz_a"][:15], "yalniz_kardes": b["yalniz_b"][:15],
                                  "birebir_ayni": ayni})
            if ortusme >= 0.6:
                bulgular.append(_bulgu("M03", "kritik", "kardes_ortusmesi",
                                       f"Düzyazının %{round(ortusme * 100)}'i kardeş taslakla örtüşüyor: yazım durur",
                                       {"dosya": yol, "yalniz_bu": b["yalniz_a"][:15]}))
            if ayni:
                bulgular.append(_bulgu("M04", "orta", "kardeste_ayni",
                                       "Kardeş taslakla birebir aynı: " + ", ".join(ayni), {"dosya": yol}))
        olgular["kardesler"] = karsilastirma

    # --- özet ve durum
    kritik = [b for b in bulgular if b["onem"] == "kritik"]
    if kritik:
        durum = "bloke"
    elif acik:
        durum = "yayına hazır değil"
    else:
        durum = "yayına hazır"
    sayilar: dict[str, int] = {}
    for b in bulgular:
        sayilar[b["onem"]] = sayilar.get(b["onem"], 0) + 1
    return {"kaynak": taslak_yolu, "olgular": olgular, "bulgular": bulgular, "olculmeyen": olculmeyen,
            "ozet": {"durum": durum,
                     "durum_notu": "Araç denetiminin sonucudur; yayın kararı değildir. "
                                   "'yayınlanmamalı' etiketi yazarın ve içerik denetiminin hükmüdür.",
                     "bulgu": len(bulgular), "onem": sayilar, "acik_yer_tutucu": len(acik),
                     "h2": len(h2ler), "baglanti": len(adresli), "elle_dogrulanacak":
                         sum(1 for b in bulgular if b.get("elle_dogrula"))}}
