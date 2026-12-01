"""Türkçe metin ölçümü: ana içeriği bloklara ayırır, sayar, işaretleri çıkarır.

Girdi bir adres, yerel bir HTML dosyası ya da düz metin / Markdown dosyası olabilir.
Bulgular seo-icerik kontrol listesindeki kimliklere (ör. F06, D04) bağlıdır ve
yalnızca işarettir: hüküm ajanındır. Önem dereceleri varsayılandır.
"""
from __future__ import annotations

import datetime
import os
import re
import statistics
import urllib.parse
from html.parser import HTMLParser

from . import ag, html_oku

KELIME = html_oku.KELIME
UNLULER = set("aeıioöuüâîûAEIİOÖUÜÂÎÛ")
TR_OZEL = set("çğıöşüÇĞİÖŞÜ")
BLOK = {"p", "li", "blockquote", "td", "th", "dt", "dd", "figcaption", "summary",
        "h1", "h2", "h3", "h4", "h5", "h6"}
KAP = {"div", "section", "article", "main", "ul", "ol", "table", "tr", "tbody", "thead",
       "dl", "figure", "details", "form", "body"}
BASLIK = {"h1", "h2", "h3", "h4", "h5", "h6"}

# Nokta ile biten ama cümleyi bitirmeyen kısaltmalar (küçük harf, noktasız).
KISALTMALAR = {
    "dr", "prof", "doç", "yrd", "uzm", "op", "av", "sn", "bkz", "vb", "vs", "vd", "örn", "yak",
    "no", "tel", "mah", "cad", "sk", "sok", "blv", "apt", "ltd", "şti", "a.ş", "tic", "san",
    "st", "mr", "mrs", "inc", "co", "tc", "t.c", "m.ö", "m.s", "s", "sf", "c", "min", "maks",
}

DOLGU_KALIPLARI = [
    "günümüzde", "sonuç olarak", "unutulmamalıdır ki", "unutmamak gerekir ki",
    "önemli bir rol oynamaktadır", "önemli bir rol oynar", "büyük önem taşımaktadır",
    "büyük önem taşır", "bilindiği üzere", "bilindiği gibi", "hiç şüphesiz", "kuşkusuz",
    "özetle", "kısacası", "bu bağlamda", "bu doğrultuda", "söz konusu", "göz önünde bulundur",
    "dikkat edilmesi gereken", "vazgeçilmez", "olmazsa olmaz", "her geçen gün",
    "hayatımızın bir parçası", "bu yazıda", "bu yazımızda", "bu makalede", "bu rehberde",
    "sizler için", "merak ediyorsanız", "doğru adrestesiniz", "hadi başlayalım",
    "gelin birlikte", "derinlemesine", "kapsamlı bir şekilde", "önemli bir husustur",
]
ERTELEME_KALIPLARI = [
    "aşağıda göreceğiz", "aşağıda bulabilirsiniz", "yazının devamında", "yazımızın devamında",
    "birazdan", "ilerleyen bölümlerde", "bu yazıda ele alacağız", "detayları aşağıda",
    "okumaya devam edin", "gelin inceleyelim",
]
USTUNLUK_IDDIALARI = [
    "en iyi", "en ucuz", "en hızlı", "en kaliteli", "en uygun", "en güvenilir", "en büyük",
    "1 numara", "bir numara", "lider", "rakipsiz", "eşsiz", "benzersiz", "garantili",
    "garanti ediyoruz", "kesin sonuç", "%100", "yüzde yüz", "bedava", "tamamen ücretsiz",
    "türkiye'nin en", "sektörün en", "mükemmel",
]
ETIKET_BASLIKLAR = {
    "giriş", "genel bakış", "genel bilgi", "genel bilgiler", "sonuç", "özet", "hakkında",
    "detaylar", "ayrıntılar", "bilmeniz gereken her şey", "bilmeniz gerekenler", "diğer",
    "ek bilgiler", "açıklama", "son söz", "kapanış",
}
ZAMIR_ACILIS = ("bu", "bunlar", "bunun", "buna", "bunu", "o", "onlar", "onun", "şu", "şunlar",
                "yukarıda", "yukarıdaki", "aşağıda", "aşağıdaki", "burada", "böylece")
ETKISIZ = {
    "ve", "ile", "bir", "bu", "da", "de", "için", "en", "çok", "daha", "gibi", "olan", "olarak",
    "ya", "veya", "ki", "mi", "mı", "mu", "mü", "ne", "o", "şu", "her", "ise", "ama", "ancak",
    "hem", "kadar", "sonra", "önce", "göre", "var", "yok", "değil", "the", "of", "and", "ta", "te",
}
BOZUK_KARAKTER = re.compile(r"Ã¼|Ã¶|Ã§|ÅŸ|ÄŸ|Ä±|Ä°|Ã‡|Ã–|Ãœ|â€™|â€œ|�")
YIL = re.compile(r"(?<![\d.,/])((?:19|20)\d{2})(?![\d])")
# Çerez / izin bandı ve yazı kartı (özet kutusu) kapsayıcıları: sınıf ya da kimlik adından tanınır.
CEREZ_SINIFI = re.compile(
    r"cookie|consent|gdpr|[cç]erez|onetrust|cookiebot|cc-(?:window|banner|dialog)|cmp-|"
    r"kvkk-(?:bar|banner|popup|modal|uyari)", re.I)
KART_SINIFI = re.compile(
    r"(?:^|[\s_-])(?:blog|posts?|haber(?:ler)?|news|yaz[iı](?:lar)?|makale(?:ler)?|excerpt|"
    r"teaser|hentry)(?:$|[\s_-])", re.I)
SAHTE_BASLIK = re.compile(
    r"<(strong|b|span|div|p)\b[^>]*\bclass\s*=\s*[\"'][^\"']*(?:title|ba[sş]l[iı]k|heading|headline)"
    r"[^\"']*[\"'][^>]*>(.{3,160}?)</\1>", re.I | re.S)
TELEFON = re.compile(r"^[\s+()\d./-]{7,}$")

# Dil sezgisi: yalnızca Türkçe / İngilizce ayrımı için sık geçen işlev kelimeleri.
EN_ISLEV = {"the", "of", "and", "is", "to", "in", "that", "it", "for", "with", "as", "was", "on",
            "are", "be", "this", "have", "has", "an", "by", "at", "or", "from", "will", "its",
            "you", "your", "we", "our", "not", "but", "can", "their", "there", "when", "which"}
TR_ISLEV = {"ve", "bir", "bu", "için", "ile", "de", "da", "çok", "daha", "gibi", "olarak", "en",
            "ne", "mi", "mı", "veya", "ya", "ama", "her", "şu", "ki", "olan", "sonra", "kadar",
            "değil", "var", "yok", "ise", "hem", "göre", "tüm", "biz", "siz"}
LOREM = {"lorem", "ipsum", "dolor", "amet", "consectetur", "adipiscing", "elit", "eiusmod",
         "tempor", "incididunt", "labore", "aliqua"}
YER_TUTUCU_KALIPLARI = [
    "it is a long established fact", "there are many variations of passages",
    "contrary to popular belief", "the quick brown fox", "sed ut perspiciatis",
    "your text here", "sample text", "dummy text", "placeholder text", "text goes here",
    "add your text", "click here to edit", "edit this text",
    "örnek metin", "buraya metin", "metin buraya", "başlık buraya", "açıklama buraya",
    "metin gelecek", "içerik gelecek", "deneme yazısı", "deneme içerik", "test içerik",
]
ORNEK_ADLAR = re.compile(
    r"(?<!\w)(?:john\s+doe|jane\s+doe|john\s+smith|ad[ıi]\s+soyad[ıi]|isim\s+soyisim|"
    r"name\s+surname|firstname\s+lastname)(?!\w)", re.I)
ADIM_ISARETLERI = re.compile(
    r"(?<!\w)(?:ilk olarak|öncelikle|ilk adım|ikinci olarak|ikinci adım|üçüncü olarak|üçüncü adım|"
    r"ardından|daha sonra|son olarak|son adım|\d+\.\s*adım|adım\s*\d+|birinci aşama|ikinci aşama|"
    r"son aşama)(?!\w)", re.I)
OLCULU_SAYI = re.compile(
    r"\d[\d.,]*\s*(?:₺|tl\b|lira|%|gün|saat|dakika|dk\b|km\b|kg\b|adet|ay\b|yıl\b|m²|m2\b|kişi)|%\s*\d", re.I)

# Yazarın bıraktığı açık yer tutucular: ölçüme girmez, ayrı sayılır.
ACIK_YER_TUTUCU = re.compile(
    r"\[\s*(?:B[İI]LG[İI]\s+GEREK[İI]YOR|G[ÖO]RSEL\s+BEKLEN[İI]YOR|YERLE[ŞS][İI]M)\b[^\]]*\]", re.I)
UCLU_KALIBI = re.compile(r"(?<![\w'’-])([\w'’-]+), ([\w'’-]+) ve ([\w'’-]+)(?![\w'’-])")
HAL_EKI = re.compile(r"(?:[ae]|[dt][ae]n?|l[ae]r\w*|[ıiuü]n[ıiuü]|s[ıiuü])$")

TARIH_ETIKETI = re.compile(
    r"(yayınlanma|yayımlanma|yayınlandı|yayımlandı|güncellendi|güncelleme|son güncelleme|"
    r"yayın tarihi|güncelleme tarihi)(?: tarihi)?\s*:?\s*"
    r"(\d{1,2}[./-]\d{1,2}[./-]\d{2,4}|\d{1,2} [A-Za-zÇĞİÖŞÜçğıöşü]+ \d{4}|[A-Za-zÇĞİÖŞÜçğıöşü]+ \d{4})",
    re.I)


def kucult(metin: str) -> str:
    """Türkçe kurala göre küçük harfe çevirir (I→ı, İ→i)."""
    return metin.replace("I", "ı").replace("İ", "i").lower()


def duzlestir(metin: str) -> str:
    """Türkçe karakterleri ASCII karşılıklarına indirir (karşılaştırma için)."""
    return kucult(metin).translate(str.maketrans("çğıöşüâîû", "cgiosuaiu"))


def hece_say(kelime: str) -> int:
    """Türkçede hece sayısı ünlü sayısına eşittir."""
    return sum(1 for harf in kelime if harf in UNLULER)


def _temiz(metin: str) -> str:
    return re.sub(r"\s+", " ", metin).strip()


def cumlelere_bol(metin: str) -> list[str]:
    """Metni cümlelere böler; kısaltma, ondalık sayı ve sıra sayılarını cümle sonu saymaz."""
    metin = _temiz(metin)
    if not metin:
        return []
    cumleler, bas = [], 0
    for es in re.finditer(r"[.!?…]+[\"'”’)\]]*\s+", metin):
        son = es.end()
        onceki = metin[bas:es.start()]
        isaret = es.group().strip()
        sonraki = metin[son:son + 1]
        if isaret.startswith("."):
            son_kelime = re.findall(r"[\w.]+$", onceki)
            sk = kucult(son_kelime[-1]) if son_kelime else ""
            if sk in KISALTMALAR or sk.rstrip(".") in KISALTMALAR:
                continue
            if len(sk) == 1 and sk.isalpha():          # tek harfli kısaltma: A. Yılmaz
                continue
            if sk.isdigit() and sonraki and (sonraki.islower() or sonraki.isdigit()):
                continue                               # sıra sayısı: 3. kat, 12. madde
        if sonraki and sonraki.islower():
            continue
        parca = metin[bas:son].strip()
        if parca:
            cumleler.append(parca)
        bas = son
    kalan = metin[bas:].strip()
    if kalan:
        cumleler.append(kalan)
    return cumleler


def kelimeler(metin: str) -> list[str]:
    return KELIME.findall(metin)


def uclu_siralamalar(cumleler: list[str], sayilmayan: set[str] | None = None) -> dict:
    """Tek kelimelik "x, y ve z" üçlülerini bulur ve ikiye ayırır.

    kalip     sıfat ya da soyut ad üçlüsü ("hızlı, güvenli ve kolay"): üslup işareti
    siralama  özel ad, hizmet, adım ya da sayı sıralaması ("Instagram, Facebook ve Twitter"): bilgi

    Bir üçlü şu durumlarda sıralama sayılır: öğelerinden en az ikisi büyük harfle başlıyor, sayı
    içeriyor ya da `sayilmayan` kümesinde (başlıklar ve bağlantı metinleri) geçiyor · dört ve daha çok
    öğeli bir listenin sonu · iki noktadan sonra geliyor · ilk iki öğesi hâl ya da çoğul eki taşıyor
    ("sınıfına, mevsime ve …"). Çok kelimeli öğeler ("kurumsal siteler, e-ticaret siteleri ve …")
    hiç sayılmaz. Sezgiseldir: sonuç cümleleriyle listelenir ve elle doğrulanır.
    İki araç da (metin, taslak) bu işlevi kullanır; sayıları aynıdır.
    """
    sayilmayan = sayilmayan or set()
    kalip, siralama = [], []
    for cumle in cumleler:
        for es in UCLU_KALIBI.finditer(cumle):
            ogeler = [es.group(1), es.group(2), es.group(3)]
            ad_gibi = 0
            for sira, oge in enumerate(ogeler):
                bas = es.start() == 0 and sira == 0       # cümle başındaki büyük harf sayılmaz
                if (oge[:1].isupper() and not bas) or any(h.isdigit() for h in oge) \
                        or kucult(oge) in sayilmayan:
                    ad_gibi += 1
            oncesi = cumle[:es.start()].rstrip()
            cekimli = all(len(o) > 4 and HAL_EKI.search(kucult(o)) for o in ogeler[:2])
            liste = ad_gibi >= 2 or oncesi.endswith(",") or ":" in oncesi[-80:] or cekimli
            kayit = {"ifade": es.group(0), "cumle": cumle[:240]}
            (siralama if liste else kalip).append(kayit)
    return {"sayi": len(kalip), "kalip": kalip, "siralama": siralama}


def ust_bilgi_oku(taslak_yolu: str) -> dict | None:
    """Yerel bir taslağın (`taslak-<sayfa>.html`) yanındaki `ust-bilgi-<sayfa>.md` dosyasından
    title, description ve H1'i okur. Dosya yoksa None."""
    klasor, ad = os.path.split(taslak_yolu)
    if not ad.startswith("taslak-"):
        return None
    yol = os.path.join(klasor, "ust-bilgi-" + os.path.splitext(ad)[0][len("taslak-"):] + ".md")
    if not os.path.exists(yol):
        return None
    with open(yol, encoding="utf-8") as dosya:
        md = dosya.read()
    sonuc: dict = {"dosya": yol}
    for alan in ("title", "description", "h1"):
        es = re.search(rf"^\s*[-*|]?\s*\**{alan}\**\s*(?::\**|\|)\s*(.+)$", md, re.I | re.M)
        if es:
            deger = es.group(1).strip().strip("|").strip().strip("`*").strip()
            if deger and not re.fullmatch(r"[-: |]+", deger):
                sonuc[alan] = deger
    return sonuc


class _BlokOkuyucu(HTMLParser):
    """Gövdeyi sırayla bloklara ayırır: başlık, paragraf, liste maddesi, hücre, diğer."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.yigin: list[str] = []
        self.bayrak: list[str] = []     # yığınla eş uzunlukta: "", "cerez", "kart"
        self.bloklar: list[dict] = []
        self._tampon: list[str] = []
        self._bag_uzunluk = 0
        self._kalin_uzunluk = 0
        self.gorseller: list[dict] = []
        self.sayac = {"liste": 0, "sirali_liste": 0, "tablo": 0, "gorsel": 0, "video": 0,
                      "iframe": 0}
        self.ana_var = False

    def _icinde(self, kume) -> bool:
        return any(e in kume for e in self.yigin)

    def _ana(self) -> bool:
        return self._icinde(("main", "article"))

    def _bosalt(self) -> None:
        metin = _temiz("".join(self._tampon))
        self._tampon = []
        bag, self._bag_uzunluk = self._bag_uzunluk, 0
        kalin, self._kalin_uzunluk = self._kalin_uzunluk, 0
        if not metin:
            return
        tip = next((e for e in reversed(self.yigin) if e in BLOK), "diger")
        self.bloklar.append({
            "tip": tip, "metin": metin, "ana": self._ana(),
            "cercevede": self._icinde(html_oku.CERCEVE),
            "cerez": "cerez" in self.bayrak, "kart": "kart" in self.bayrak,
            "bag_orani": round(min(bag, len(metin)) / len(metin), 2),
            "kalin_orani": round(min(kalin, len(metin)) / len(metin), 2)})

    def handle_starttag(self, etiket: str, oz: list) -> None:
        if etiket in BLOK or etiket in KAP or etiket == "br" and self.yigin[-1:] != ["p"]:
            self._bosalt()
        if etiket in ("main", "article"):
            self.ana_var = True
        if not self._icinde(html_oku.CERCEVE) and not self._icinde(html_oku.METIN_DISI):
            if etiket == "ul":
                self.sayac["liste"] += 1
            elif etiket == "ol":
                self.sayac["sirali_liste"] += 1
            elif etiket == "table":
                self.sayac["tablo"] += 1
            elif etiket == "img":
                self.sayac["gorsel"] += 1
                o = dict(oz)
                kaynak = o.get("src") or o.get("data-src") or o.get("data-lazy-src") or ""
                self.gorseller.append({
                    "sonraki_blok": len(self.bloklar) + (1 if "".join(self._tampon).strip() else 0),
                    "alt": o.get("alt"), "dosya": os.path.basename(urllib.parse.urlsplit(kaynak).path),
                    "ana": self._ana()})
            elif etiket == "video":
                self.sayac["video"] += 1
            elif etiket == "iframe":
                self.sayac["iframe"] += 1
        if etiket == "br":
            self._tampon.append(" ")
        if etiket not in html_oku.BOS_ETIKETLER:
            ad = " ".join(d for a, d in oz if a in ("class", "id") and d)
            bayrak = ""
            if ad and etiket not in ("body", "html"):
                if CEREZ_SINIFI.search(ad):
                    bayrak = "cerez"
                elif KART_SINIFI.search(ad):
                    bayrak = "kart"
            self.yigin.append(etiket)
            self.bayrak.append(bayrak)

    def handle_startendtag(self, etiket: str, oz: list) -> None:
        self.handle_starttag(etiket, oz)
        if etiket not in html_oku.BOS_ETIKETLER and self.yigin and self.yigin[-1] == etiket:
            self.yigin.pop()
            self.bayrak.pop()

    def handle_endtag(self, etiket: str) -> None:
        if etiket in BLOK or etiket in KAP:
            self._bosalt()
        if etiket in self.yigin:
            while self.yigin:
                self.bayrak.pop()
                if self.yigin.pop() == etiket:
                    break

    def handle_data(self, veri: str) -> None:
        if self._icinde(html_oku.METIN_DISI) or "head" in self.yigin or "title" in self.yigin:
            return
        self._tampon.append(veri)
        if "a" in self.yigin:
            self._bag_uzunluk += len(veri.strip())
        if "strong" in self.yigin or "b" in self.yigin:
            self._kalin_uzunluk += len(veri.strip())


def _html_bloklari(html: str) -> tuple[list[dict], dict, bool]:
    okuyucu = _BlokOkuyucu()
    try:
        okuyucu.feed(html)
        okuyucu.close()
        okuyucu._bosalt()
    except Exception:
        pass
    for sira, b in enumerate(okuyucu.bloklar):
        b["_sira"] = sira
    bloklar = [b for b in okuyucu.bloklar if not b["cercevede"]]
    # Çerez / izin bandı: sınıf adından ya da metninden tanınır; ana içerik sayılmaz.
    for i, b in enumerate(bloklar):
        if not b["cerez"] and (i < 4 or i >= len(bloklar) - 4) and _cerez_metni(b["metin"]):
            b["cerez"] = True
    haric = {"cerez_blok": sum(1 for b in bloklar if b["cerez"]),
             "cerez_kelime": sum(len(kelimeler(b["metin"])) for b in bloklar if b["cerez"])}
    bloklar = [b for b in bloklar if not b["cerez"]]
    ana = [b for b in bloklar if b["ana"]]
    ana_etiket = False
    # <main> / <article> varsa ve metnin anlamlı kısmını taşıyorsa yalnızca onu al
    if ana and sum(len(b["metin"]) for b in ana) >= 0.4 * sum(len(b["metin"]) for b in bloklar):
        bloklar, ana_etiket = ana, True
    # Yazı kartları (blog özeti, haber kutusu) sayfanın kendi düzyazısı değildir. Sayfanın
    # kendisi bir yazıysa (metnin yarısından fazlası "kart" görünüyorsa) işaret kaldırılır.
    toplam = sum(len(b["metin"]) for b in bloklar) or 1
    if sum(len(b["metin"]) for b in bloklar if b["kart"]) > 0.5 * toplam:
        for b in bloklar:
            b["kart"] = False
    okuyucu.sayac["_haric"] = haric
    okuyucu.sayac["_gorseller"] = [g for g in okuyucu.gorseller if g["ana"] or not ana_etiket]
    return bloklar, okuyucu.sayac, ana_etiket


def _cerez_metni(metin: str) -> bool:
    k = kucult(metin)
    if len(kelimeler(metin)) > 90:
        return False
    return bool(re.search(r"çerez|cookie", k)) and bool(
        re.search(r"kabul|onay|tercih|politika|deneyim|izin|accept|consent|kullan[ıi]yor|faydalan", k))


def blok_dili(metin: str) -> str | None:
    """Bloğun dili: "tr", "en", "lorem" ya da karar verilemiyorsa None (6 kelimeden kısa)."""
    ks = [k.lower() for k in kelimeler(metin)]
    n = len(ks)
    if len(LOREM & set(ks)) >= 3:
        return "lorem"
    if n < 6:
        return None
    en = sum(1 for k in ks if k in EN_ISLEV)
    tr = sum(1 for k in ks if kucult(k) in TR_ISLEV)
    ozel = sum(1 for h in metin if h in TR_OZEL)
    if en >= 3 and en / n >= 0.12 and ozel <= 1 and tr * 3 <= en:
        return "en"
    if tr >= 1 or ozel >= 2:
        return "tr"
    return None


def yer_tutucu_nedeni(metin: str) -> str | None:
    """Blok yer tutucu / şablon metni gibi görünüyorsa nedenini döndürür."""
    k = kucult(metin)
    duz = metin.lower()
    if len(LOREM & {x.lower() for x in kelimeler(metin)}) >= 3:
        return "lorem ipsum"
    for kalip in YER_TUTUCU_KALIPLARI:
        if kalip in k or kalip in duz:
            return f"şablon metni: \"{kalip}\""
    ad = ORNEK_ADLAR.search(metin)
    if ad:
        return f"örnek ad: \"{ad.group(0)}\""
    return None


def _metin_bloklari(metin: str) -> list[dict]:
    """Düz metin / Markdown: boş satır paragraf ayırır, # başlık, - / * / 1. liste maddesi."""
    bloklar: list[dict] = []
    for parca in re.split(r"\n\s*\n", metin):
        satirlar = [s.rstrip() for s in parca.strip().splitlines() if s.strip()]
        tampon: list[str] = []

        def paragraf() -> None:
            if tampon:
                bloklar.append({"tip": "p", "metin": _temiz(" ".join(tampon)), "bag_orani": 0.0})
                tampon.clear()
        for satir in satirlar:
            bas = re.match(r"^(#{1,6})\s+(.*)$", satir)
            madde = re.match(r"^\s*(?:[-*+]|\d+[.)])\s+(.*)$", satir)
            if bas:
                paragraf()
                bloklar.append({"tip": f"h{len(bas.group(1))}",
                                "metin": _temiz(bas.group(2).strip("# ")), "bag_orani": 0.0})
            elif madde:
                paragraf()
                bloklar.append({"tip": "li", "metin": _temiz(madde.group(1)), "bag_orani": 0.0})
            else:
                tampon.append(satir)
        paragraf()
    for b in bloklar:   # Markdown vurgusu ve bağlantı sözdizimi sayımı bozmasın
        b["kart"] = b["cerez"] = False
        b["metin"] = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", b["metin"])
        b["metin"] = re.sub(r"[*_`]{1,3}", "", b["metin"])
    return bloklar


def _duzyazi_mi(blok: dict) -> bool:
    """Ürün ızgarası, menü, yazı kartı ve kısa etiketleri düzyazıdan ayırır."""
    if blok["tip"] in BASLIK or blok["bag_orani"] > 0.6 or blok.get("kart"):
        return False
    n = len(kelimeler(blok["metin"]))
    if blok["tip"] in ("p", "blockquote", "dd"):
        return n >= 4
    return n >= 12 and bool(re.search(r"[.!?…]", blok["metin"]))


def atesman(hece: int, kelime: int, cumle: int) -> float | None:
    if not kelime or not cumle:
        return None
    return round(198.825 - 40.175 * (hece / kelime) - 2.610 * (kelime / cumle), 1)


def atesman_bandi(puan: float | None) -> str | None:
    if puan is None:
        return None
    for alt, ad in ((90, "çok kolay"), (70, "kolay"), (50, "orta"), (30, "zor")):
        if puan >= alt:
            return ad
    return "çok zor"


def cetinkaya_uzun(hece: int, kelime: int, cumle: int) -> float | None:
    if not kelime or not cumle:
        return None
    return round(118.823 - 25.987 * (hece / kelime) - 0.971 * (kelime / cumle), 1)


def cetinkaya_bandi(puan: float | None) -> str | None:
    if puan is None:
        return None
    if puan >= 51:
        return "bağımsız okuma (5-7. sınıf düzeyi)"
    if puan >= 35:
        return "eğitsel okuma (8-9. sınıf düzeyi)"
    return "zor okuma (10-12. sınıf düzeyi)"


def _kokler(ifade: str) -> list[tuple[str, ...]]:
    """İfadenin her kelimesi için ek varyantlarını yakalayan kök adayları."""
    sonuc = []
    for k in kelimeler(kucult(ifade)):
        kok = k if len(k) <= 4 else k[:max(4, len(k) - 3)]
        adaylar = {kok}
        yumusama = {"p": "b", "ç": "c", "t": "d", "k": "ğ"}
        if kok[-1] in yumusama:
            adaylar.add(kok[:-1] + yumusama[kok[-1]])
        sonuc.append(tuple(sorted(adaylar)))
    return sonuc


def ifade_say(metin: str, ifade: str) -> dict:
    """İfadeyi metinde arar: birebir, ek varyantı ve Türkçe karaktersiz yazım ayrı sayılır."""
    k_metin, k_ifade = kucult(metin), _temiz(kucult(ifade))
    birebir = len(re.findall(r"(?<!\w)" + re.escape(k_ifade) + r"(?!\w)", k_metin))
    belirtecler = [kucult(k) for k in kelimeler(metin)]
    kokler = _kokler(ifade)
    varyant, ornekler = 0, []
    n = len(kokler)
    for i in range(len(belirtecler) - n + 1):
        if all(any(belirtecler[i + j].startswith(a) for a in kokler[j]) for j in range(n)):
            varyant += 1
            parca = " ".join(belirtecler[i:i + n])
            if parca != k_ifade and parca not in ornekler and len(ornekler) < 8:
                ornekler.append(parca)
    duz_ifade = duzlestir(ifade)
    karaktersiz = 0
    if duz_ifade != k_ifade:
        karaktersiz = len(re.findall(r"(?<!\w)" + re.escape(duz_ifade) + r"(?!\w)", k_metin))
    return {"birebir": birebir, "ek_varyantiyla": varyant, "varyant_ornekleri": ornekler,
            "karaktersiz_yazim": karaktersiz}


def benzerlik(metin_a: str, metin_b: str, n: int = 5) -> dict:
    """İki metnin n kelimelik dizilerle örtüşmesi ve yalnızca birinde geçen kelimeler."""
    a = [kucult(k) for k in kelimeler(metin_a)]
    b = [kucult(k) for k in kelimeler(metin_b)]

    def diziler(liste: list[str]) -> set:
        return {tuple(liste[i:i + n]) for i in range(max(0, len(liste) - n + 1))}
    da, db = diziler(a), diziler(b)
    ortak = len(da & db)
    birlesim = len(da | db) or 1
    sa, sb = set(a), set(b)
    return {"oran": round(ortak / birlesim, 3),
            "kapsama_a": round(ortak / (len(da) or 1), 3),
            "kapsama_b": round(ortak / (len(db) or 1), 3),
            "yalniz_a": sorted(sa - sb)[:40], "yalniz_b": sorted(sb - sa)[:40],
            "kelime_a": len(a), "kelime_b": len(b)}


def _kaynagi_oku(kaynak: str) -> dict:
    """Adres, HTML dosyası ya da metin dosyasını okur."""
    if kaynak.startswith(("http://", "https://")):
        yanit = ag.getir(kaynak)
        if yanit.get("hata") or yanit.get("durum") is None:
            return {"hata": f"Sayfa çekilemedi: {yanit.get('hata')}", "tur": "url"}
        metin, _ = ag.metne_cevir(yanit["govde"], yanit["basliklar"].get("content-type", ""))
        return {"tur": "url", "html": metin, "durum": yanit.get("durum"),
                "son_url": yanit.get("son_url")}
    if not os.path.isfile(kaynak):
        return {"hata": f"Dosya bulunamadı: {kaynak}", "tur": "dosya"}
    with open(kaynak, "rb") as dosya:
        ham = dosya.read()
    metin, _ = ag.metne_cevir(ham, "")
    uzanti = os.path.splitext(kaynak)[1].lower()
    if uzanti in (".html", ".htm") or re.search(r"<(html|body|article|h1|p)\b", metin[:4000], re.I):
        return {"tur": "html-dosya", "html": metin}
    return {"tur": "metin-dosya", "metin": metin}


class _Bulgular:
    def __init__(self) -> None:
        self.liste: list[dict] = []

    def ekle(self, kontrol: str, onem: str, kod: str, mesaj: str, kanit=None) -> None:
        self.liste.append({"kontrol": kontrol, "liste": "icerik", "onem": onem, "kod": kod,
                           "mesaj": mesaj, "kanit": kanit})


def _kalip_say(k_metin: str, kaliplar: list[str]) -> dict:
    sonuc = {}
    for kalip in kaliplar:
        adet = len(re.findall(r"(?<!\w)" + re.escape(kalip), k_metin))
        if adet:
            sonuc[kalip] = adet
    return dict(sorted(sonuc.items(), key=lambda x: -x[1]))


def _tekrarlar(belirtecler: list[str], n: int, esik: int) -> list[dict]:
    sayac: dict[tuple, int] = {}
    for i in range(len(belirtecler) - n + 1):
        dizi = tuple(belirtecler[i:i + n])
        if dizi[0] in ETKISIZ or dizi[-1] in ETKISIZ or any(len(k) < 2 or k.isdigit() for k in dizi):
            continue
        sayac[dizi] = sayac.get(dizi, 0) + 1
    liste = [{"ifade": " ".join(d), "adet": a} for d, a in sayac.items() if a >= esik]
    return sorted(liste, key=lambda x: -x["adet"])[:15]


def _yer_durumu(metin: str | None, ifade: str) -> str:
    """İfadenin bir yerdeki durumu: "tam" (bitişik; ek varyantı dahil) ·
    "tum_kelimeler_var_bitisik_degil" · "yok"."""
    if not metin:
        return "yok"
    if ifade_say(metin, ifade)["ek_varyantiyla"] > 0:
        return "tam"
    belirtecler = [kucult(k) for k in kelimeler(metin)]
    kokler = [k for k in _kokler(ifade) if not all(a in ETKISIZ for a in k)]
    if kokler and all(any(b.startswith(a) for b in belirtecler for a in adaylar) for adaylar in kokler):
        return "tum_kelimeler_var_bitisik_degil"
    return "yok"


def _satirlara_bol(metin: str, genislik: int = 320) -> list[str]:
    """Uzun bloğu kelime sınırlarından satırlara böler; hiçbir yeri kesmez, hiçbir şeyi atmaz."""
    satirlar, simdiki = [], ""
    for kelime in metin.split(" "):
        if simdiki and len(simdiki) + 1 + len(kelime) > genislik:
            satirlar.append(simdiki)
            simdiki = kelime
        else:
            simdiki = f"{simdiki} {kelime}" if simdiki else kelime
    if simdiki:
        satirlar.append(simdiki)
    return satirlar


def _metin_dosyasi_yaz(yol: str, kaynak: str, bloklar: list[dict], haric: dict,
                       gorseller: list[dict] | None = None) -> None:
    """Ana içeriği blok blok düz metin olarak yazar: ajan sayfayı buradan okur ve alıntılar.

    Blok hiçbir zaman kesilmez; 320 karakteri aşan blok kelime sınırından alt satıra geçer ve
    devam satırları dört boşlukla başlar. Görseller metindeki yerlerinde `[gorsel]` satırı olarak yazılır."""
    gorseller = sorted(gorseller or [], key=lambda g: g["sonraki_blok"])
    satirlar = [f"# kaynak: {kaynak}", f"# tarih: {datetime.date.today().isoformat()}",
                f"# blok: {len(bloklar)} (çerez bandı hariç tutulan blok: {haric.get('cerez_blok', 0)})"
                f" · görsel: {len(gorseller)}",
                "# Her blok [tip · işaretler] ile başlar; uzun blok alt satırlara dört boşlukla devam eder (kesilmez).",
                "# İşaretler: kart = yazı kartı / özet kutusu · en / lorem = sayfa dilinden farklı blok ·",
                "# yer tutucu = şablon metni işareti · açık yer tutucu = yazarın [BİLGİ GEREKİYOR] notu ·",
                "# başlık görünümlü = başlık etiketi olmayan ama başlık gibi biçimlenmiş kısa blok.",
                "# [gorsel] satırları görselin alt metnini ve dosya adını verir (logo ve referans adları buradadır).", ""]

    def gorsel_satiri(g: dict) -> str:
        alt = "yok" if g["alt"] is None else f'"{g["alt"]}"'
        return f'[gorsel] alt={alt} dosya="{g["dosya"]}"'
    g_sira = 0
    for blok in bloklar:
        while g_sira < len(gorseller) and gorseller[g_sira]["sonraki_blok"] <= blok.get("_sira", 0):
            satirlar.append(gorsel_satiri(gorseller[g_sira]))
            g_sira += 1
        isaret = [blok["tip"]]
        if blok.get("kart"):
            isaret.append("kart")
        if blok.get("yabanci"):
            isaret.append(blok.get("dil") or "yabancı dil")
        if blok.get("yer_tutucu"):
            isaret.append("yer tutucu")
        if blok.get("acik_yer_tutucu"):
            isaret.append("açık yer tutucu")
        if blok.get("baslik_gorunumlu"):
            isaret.append("başlık görünümlü")
        if blok["tip"] in BASLIK or blok.get("baslik_gorunumlu"):
            satirlar.append("")
        parcalar = _satirlara_bol(blok.get("ham_metin") or blok["metin"])
        satirlar.append(f"[{' · '.join(isaret)}] {parcalar[0] if parcalar else ''}")
        satirlar.extend("    " + parca for parca in parcalar[1:])
    satirlar.extend(gorsel_satiri(g) for g in gorseller[g_sira:])
    with open(yol, "w", encoding="utf-8") as dosya:
        dosya.write("\n".join(satirlar) + "\n")


def olc(kaynak: str, *, ifade: str | None = None, karsilastir: str | None = None,
        metin_dosyasi: str | None = None) -> dict:
    """Bir sayfanın ya da metnin ana içeriğini ölçer. JSON'a çevrilebilir sözlük döndürür.

    kaynak         adres, .html dosyası ya da .txt / .md dosyası
    ifade          hedef ifade; verilirse title, H1, ilk paragraf ve başlıklardaki yeri sayılır
    karsilastir    ikinci bir adres / dosya; verilirse iki metnin örtüşmesi hesaplanır
    metin_dosyasi  verilirse ana içerik blok blok bu dosyaya düz metin olarak yazılır
    """
    sonuc: dict = {"kaynak": kaynak, "olgular": {}, "bulgular": [], "olculmeyen": [], "uyarilar": [],
                   "kural_listesi": "icerik: bulgulardaki `kontrol` kimlikleri içerik kontrol listesine "
                                    "aittir (her bulguda `liste: icerik`). Yazım kural listesindeki aynı "
                                    "harfli kimliklerle aynı şey değildir."}
    okunan = _kaynagi_oku(kaynak)
    sonuc["kaynak_turu"] = okunan.get("tur")
    if okunan.get("hata"):
        sonuc["hata"] = okunan["hata"]
        sonuc["olculmeyen"].append("Kaynak okunamadı; metin ölçülmedi")
        return sonuc
    o = sonuc["olgular"]
    b = _Bulgular()
    sayfa: dict = {}
    if "html" in okunan:
        sonuc["durum"], sonuc["son_url"] = okunan.get("durum"), okunan.get("son_url")
        if okunan.get("durum") not in (None, 200):
            sonuc["hata"] = (f"Sayfa {okunan['durum']} döndü; görülen metin hata ya da engel "
                             "sayfası olabilir, içerik ölçülmedi")
            sonuc["olculmeyen"].append("Sayfa 200 dönmedi; metin ölçülmedi")
            return sonuc
        sayfa = html_oku.oku(okunan["html"])
        bloklar, sayac, ana_etiket = _html_bloklari(okunan["html"])
        haric = sayac.pop("_haric", {})
        gorsel_listesi = sayac.pop("_gorseller", [])
        o["ana_icerik_kaynagi"] = "<main> / <article>" if ana_etiket else "gövde (menü, üst ve alt bilgi hariç)"
        o["bicim"] = sayac
        o["title"] = sayfa["titlelar"][0]["metin"] if sayfa["titlelar"] else None
        aciklama = html_oku.meta(sayfa, "description")
        o["description"] = _temiz(aciklama[0]) if aciklama else None
        o["html_lang"] = sayfa.get("html_lang")
        # Yerel taslak: title ve description yanındaki üst bilgi dosyasındadır.
        if okunan["tur"] == "html-dosya" and not o["title"]:
            ust = ust_bilgi_oku(kaynak)
            if ust:
                o["title"] = ust.get("title")
                o["description"] = o["description"] or ust.get("description")
                o["ust_bilgi_dosyasi"] = ust["dosya"]
            else:
                sonuc["olculmeyen"].append(
                    "Yerel HTML dosyasında <title> yok ve yanında ust-bilgi-<sayfa>.md bulunamadı: "
                    "title ve description ölçülmedi")
    else:
        bloklar = _metin_bloklari(okunan["metin"])
        haric = {}
        gorsel_listesi = []
        o["ana_icerik_kaynagi"] = "metin dosyası"
        o["bicim"] = {"liste": 0, "sirali_liste": 0, "tablo": 0, "gorsel": 0, "video": 0, "iframe": 0}
        sonuc["olculmeyen"].append("Metin dosyası: title, description, görsel ve bağlantı ölçülmedi")

    # ---- açık yer tutucular ([BİLGİ GEREKİYOR: …]): sayılır, kelimeleri hiçbir ölçüme girmez
    acik_tutucular: list[str] = []
    for blok in bloklar:
        bulunan = ACIK_YER_TUTUCU.findall(blok["metin"])
        if not bulunan:
            continue
        acik_tutucular.extend(b_[:160] for b_ in bulunan)
        blok["ham_metin"] = blok["metin"]
        blok["acik_yer_tutucu"] = len(bulunan)
        ayiklanmis = _temiz(re.sub(r"\s+([.,;:!?])", r"\1", ACIK_YER_TUTUCU.sub(" ", blok["metin"])))
        ayiklanmis = re.sub(r"[\s:;,–-]+$", "", ayiklanmis) if not re.search(r"[.!?…]$", ayiklanmis) else ayiklanmis
        blok["metin"] = ayiklanmis if (ayiklanmis or blok["tip"] not in BASLIK) else blok["metin"]
    o["acik_yer_tutucu"] = {"sayi": len(acik_tutucular), "ornekler": acik_tutucular[:40]}
    if acik_tutucular:
        sonuc["uyarilar"].append(
            f"{len(acik_tutucular)} açık yer tutucu var; kelimeleri sayımlara, tekrar listesine ve "
            "okunabilirliğe katılmadı")
    bloklar_tum = bloklar
    bloklar = [blok for blok in bloklar if blok["metin"]]

    # ---- başlık ağacı ve bölümler
    bolumler: list[dict] = []
    gecerli = {"seviye": 0, "baslik": None, "bloklar": []}
    for blok in bloklar:
        if blok["tip"] in BASLIK:
            bolumler.append(gecerli)
            gecerli = {"seviye": int(blok["tip"][1]), "baslik": blok["metin"], "bloklar": []}
        else:
            gecerli["bloklar"].append(blok)
    bolumler.append(gecerli)

    # ---- blok işaretleri: dil, yer tutucu, tekrarlanan blok
    for blk in bloklar:
        blk["dil"] = blok_dili(blk["metin"])
        blk["yer_tutucu"] = yer_tutucu_nedeni(blk["metin"])
    dil_agirlik: dict[str, int] = {}
    for blk in bloklar:
        if blk["dil"] in ("tr", "en"):
            dil_agirlik[blk["dil"]] = dil_agirlik.get(blk["dil"], 0) + len(kelimeler(blk["metin"]))
    beyan = (o.get("html_lang") or "").lower()[:2]
    cogunluk = max(dil_agirlik, key=dil_agirlik.get) if dil_agirlik else "tr"
    sayfa_dili = beyan if beyan in ("tr", "en") else cogunluk
    dil_uyusmazligi = False
    if sayfa_dili != cogunluk and dil_agirlik.get(cogunluk, 0) >= 50 \
            and dil_agirlik.get(cogunluk, 0) >= 3 * dil_agirlik.get(sayfa_dili, 0):
        # Beyan içerikle uyuşmuyor (ör. Türkçe sayfada lang="en"): içeriğin dili esas alınır.
        dil_uyusmazligi, sayfa_dili = True, cogunluk
    o["sayfa_dili"] = {"beyan": o.get("html_lang"), "kullanilan": sayfa_dili,
                       "blok_kelimeleri": dil_agirlik, "beyan_icerikle_uyusmuyor": dil_uyusmazligi}
    for blk in bloklar:
        blk["yabanci"] = blk["dil"] == "lorem" or (blk["dil"] in ("tr", "en") and blk["dil"] != sayfa_dili)
    ayni: dict[str, int] = {}
    for blk in bloklar:
        if blk["tip"] not in BASLIK and len(kelimeler(blk["metin"])) >= 8:
            anahtar = kucult(blk["metin"])
            ayni[anahtar] = ayni.get(anahtar, 0) + 1
    for blk in bloklar:
        if not blk["yer_tutucu"] and ayni.get(kucult(blk["metin"]), 0) >= 3:
            blk["yer_tutucu"] = f"aynı blok {ayni[kucult(blk['metin'])]} kez yinelenmiş"

    # Başlık etiketi olmayan ama başlık gibi biçimlenmiş kısa bloklar (metin dosyasında işaretlenir)
    sahte_baslik = set()
    if "html" in okunan:
        for _, ic in SAHTE_BASLIK.findall(okunan["html"]):
            duz = _temiz(re.sub(r"<[^>]+>", " ", ic))
            if duz and len(kelimeler(duz)) <= 12:
                sahte_baslik.add(duz)
    for blk in bloklar:
        n = len(kelimeler(blk["metin"]))
        blk["baslik_gorunumlu"] = blk["tip"] not in BASLIK and 0 < n <= 12 and (
            blk["metin"] in sahte_baslik
            or (blk.get("kalin_orani", 0) >= 0.9 and not re.search(r"[.!?…:]$", blk["metin"])))

    # Düzyazı: sayfanın kendi dilindeki, kendi paragrafları. Yazı kartları ve yabancı dil /
    # lorem ipsum blokları ölçüme (okunabilirlik, tekrar, üslup) girmez; ayrı sayılır.
    duzyazi_hepsi = [blk for blk in bloklar if _duzyazi_mi(blk)]
    duzyazi = [blk for blk in duzyazi_hepsi if not blk["yabanci"]]
    paragraflar = [blk for blk in duzyazi if blk["tip"] in ("p", "blockquote", "dd", "diger")]
    tum_metin = " ".join(blk["metin"] for blk in bloklar)
    duz_metin = " ".join(blk["metin"] for blk in duzyazi)
    k_duz = kucult(duz_metin)
    tum_kelime = kelimeler(tum_metin)
    duz_kelime = kelimeler(duz_metin)

    agac = []
    for i, bol in enumerate(bolumler):
        if bol["baslik"] is None:
            continue
        yazi = [blk for blk in bol["bloklar"] if _duzyazi_mi(blk)]
        dogrudan = sum(len(kelimeler(blk["metin"])) for blk in bol["bloklar"])
        toplam = dogrudan
        for sonraki in bolumler[i + 1:]:
            if sonraki["seviye"] <= bol["seviye"]:
                break
            toplam += sum(len(kelimeler(blk["metin"])) for blk in sonraki["bloklar"])
        ilk = cumlelere_bol(yazi[0]["metin"])[0] if yazi else None
        ilk_kelime = kucult(kelimeler(ilk)[0]) if ilk and kelimeler(ilk) else None
        agac.append({
            "seviye": bol["seviye"], "baslik": bol["baslik"], "kelime": dogrudan,
            "alt_basliklarla_kelime": toplam, "ilk_cumle": ilk,
            "zamirle_basliyor": ilk_kelime in ZAMIR_ACILIS if ilk_kelime else False,
            "soru": bol["baslik"].rstrip().endswith("?"),
            "etiket_baslik": kucult(bol["baslik"]).strip(" :.-") in ETIKET_BASLIKLAR,
            "bicimler": sorted({blk["tip"] for blk in bol["bloklar"] if blk["tip"] in ("li", "td", "th")}),
            "gurultu": None})
    # Başlık etiketiyle işaretlenmiş ama başlık olmayan metinler silinmez, işaretlenir.
    for i, a in enumerate(agac):
        metin_b = a["baslik"].strip()
        if TELEFON.match(metin_b) or re.fullmatch(r"[\W\d_]+", metin_b):
            a["gurultu"] = "telefon / yalnızca sayı ya da işaret"
        elif len(kelimeler(metin_b)) > 20:
            a["gurultu"] = "20 kelimeden uzun (başlık değil, metin)"
        elif i and agac[i - 1]["seviye"] == a["seviye"] and agac[i - 1]["kelime"] == 0 \
                and metin_b[:1].islower() and not agac[i - 1]["baslik"].rstrip().endswith((".", "?", "!", ":")):
            a["gurultu"] = agac[i - 1]["gurultu"] = "iki etikete bölünmüş tek başlık"
    o["baslik_agaci"] = agac
    o["h1"] = [a["baslik"] for a in agac if a["seviye"] == 1]
    if not o["h1"] and sayfa:   # H1 <main> dışında kalmış olabilir
        o["h1"] = [h["metin"] for h in sayfa["basliklar"] if h["seviye"] == 1 and not h["cercevede"]]
    o["baslik_sayisi"] = {f"h{s}": sum(1 for a in agac if a["seviye"] == s) for s in range(1, 7)}
    if not agac:
        ipucu = ""
        if "html" in okunan:
            sahte = []
            for _, ic in SAHTE_BASLIK.findall(okunan["html"]):
                duz = _temiz(re.sub(r"<[^>]+>", " ", ic))
                if duz and len(kelimeler(duz)) <= 12 and duz not in sahte:
                    sahte.append(duz)
            o["baslik_gorunumlu"] = sahte[:12]
            if sahte:
                ipucu = (f"; başlık gibi biçimlenmiş ama başlık etiketi olmayan {len(sahte)} öğe var "
                         f"(ör. \"{sahte[0][:60]}\")")
        sonuc["olculmeyen"].append(
            "Ana içerikte başlık etiketi (h1-h6) yok; başlık ağacı ve bölüm ölçümleri "
            "(bölüm boyutu, etiket başlık, zamirle başlayan bölüm) yapılamadı" + ipucu)
    o["giris_kelime"] = sum(len(kelimeler(blk["metin"])) for blk in bolumler[0]["bloklar"])

    # ---- sayımlar
    yabanci_kelime = sum(len(kelimeler(blk["metin"])) for blk in duzyazi_hepsi if blk["yabanci"])
    kart_kelime = sum(len(kelimeler(blk["metin"])) for blk in bloklar if blk.get("kart"))
    o["kelime"] = {"ana_icerik": len(tum_kelime), "duzyazi": len(duz_kelime),
                   "paragraf_sayisi": len(paragraflar), "blok_sayisi": len(bloklar),
                   "kart_ozeti": kart_kelime, "yabanci_dil": yabanci_kelime,
                   "cerez_bandi_haric": haric.get("cerez_kelime", 0),
                   "not": "ana_icerik: çerez bandı dışındaki bütün bloklar (başlıklar, listeler, yazı "
                          "kartları dahil). duzyazi: sayfanın kendi dilindeki paragraf niteliğindeki "
                          "bloklar; yazı kartları ve yabancı dil / lorem ipsum blokları dışarıda."}
    if yabanci_kelime:
        sonuc["olculmeyen"].append(
            f"Sayfa dilinden ({sayfa_dili}) farklı {yabanci_kelime} kelimelik düzyazı okunabilirlik, "
            "tekrar ve üslup ölçümlerine katılmadı")
    if dil_uyusmazligi:
        sonuc["uyarilar"].append(
            f"html lang beyanı (\"{o.get('html_lang')}\") içerikle uyuşmuyor; ölçümde içeriğin dili "
            f"({sayfa_dili}) esas alındı. Beyanın düzeltilmesi teknik denetimin konusudur")
    if sayfa_dili != "tr":
        sonuc["olculmeyen"].append(
            "Sayfa Türkçe değil: Ateşman / Çetinkaya-Uzun ve Türkçe kalıp listeleri bu metne uygulanamaz; "
            "okunabilirlik ve üslup işaretleri dikkate alınmamalı")
    if kart_kelime:
        sonuc["uyarilar"] += [f"{kart_kelime} kelime yazı kartı / özet kutusu olarak işaretlendi ve düzyazı "
                             "sayılmadı; sayfanın kendi metni değilse doğru, öyleyse metin dosyasından kontrol edin"]

    # ---- blok dökümü (ajan sayfayı buradan okur)
    duz_kimlik = {id(blk) for blk in duzyazi}
    o["bloklar"] = [{"sira": i + 1, "tip": blk["tip"], "kelime": len(kelimeler(blk["metin"])),
                     "duzyazi": id(blk) in duz_kimlik, "kart": bool(blk.get("kart")), "dil": blk["dil"],
                     "yabanci": blk["yabanci"], "yer_tutucu": blk["yer_tutucu"],
                     "acik_yer_tutucu": blk.get("acik_yer_tutucu", 0),
                     "baslik_gorunumlu": blk.get("baslik_gorunumlu", False),
                     "baslangic": (blk.get("ham_metin") or blk["metin"])[:200]}
                    for i, blk in enumerate(bloklar[:400])]
    if len(bloklar) > 400:
        o["bloklar_kesildi"] = len(bloklar)
    if metin_dosyasi:
        try:
            _metin_dosyasi_yaz(metin_dosyasi, sonuc.get("son_url") or kaynak, bloklar_tum, haric,
                               gorsel_listesi)
            sonuc["metin_dosyasi"] = metin_dosyasi
        except OSError as hata:
            sonuc["olculmeyen"].append(f"Metin dosyası yazılamadı: {hata}")

    # ---- yer tutucu ve yabancı dil işaretleri
    tutucular = [blk for blk in bloklar if blk["yer_tutucu"]]
    yabancilar = [blk for blk in bloklar if blk["yabanci"] and not blk["yer_tutucu"]
                  and len(kelimeler(blk["metin"])) >= 8]
    o["yer_tutucu"] = {"blok": len(tutucular),
                       "ornekler": [{"neden": blk["yer_tutucu"], "tip": blk["tip"],
                                     "metin": blk["metin"][:200]} for blk in tutucular[:10]]}
    o["yabanci_dil_blogu"] = {"blok": len(yabancilar),
                              "ornekler": [{"dil": blk["dil"], "metin": blk["metin"][:200]}
                                           for blk in yabancilar[:10]]}
    if tutucular:
        b.ekle("B07", "kritik", "yer_tutucu",
               f"{len(tutucular)} blokta yer tutucu / şablon metni işareti var (lorem ipsum, örnek ad, "
               "şablon cümlesi ya da yinelenen blok). Yayındaysa kaldırılmalı; elle doğrulayın",
               o["yer_tutucu"]["ornekler"][:5])
    if yabancilar:
        b.ekle("G01", "orta", "yabanci_dil_blogu",
               f"{len(yabancilar)} blok sayfa dilinden ({sayfa_dili}) farklı bir dilde; çevrilmemiş ya da "
               "şablondan kalmış olabilir", o["yabanci_dil_blogu"]["ornekler"][:5])
    cumleler = [c for blk in duzyazi for c in cumlelere_bol(blk["metin"])]
    cumle_uz = [len(kelimeler(c)) for c in cumleler]
    cumle_uz = [u for u in cumle_uz if u]
    sozcukler = [k for k in duz_kelime if not k.isdigit()]
    hece = sum(hece_say(k) for k in sozcukler)
    sozcuk_cumle = max(1, len(cumle_uz))
    if len(sozcukler) >= 100 and cumle_uz:
        a_puan = atesman(hece, len(sozcukler), sozcuk_cumle)
        c_puan = cetinkaya_uzun(hece, len(sozcukler), sozcuk_cumle)
        o["okunabilirlik"] = {
            "atesman": a_puan, "atesman_bandi": atesman_bandi(a_puan),
            "cetinkaya_uzun": c_puan, "cetinkaya_uzun_bandi": cetinkaya_bandi(c_puan),
            "hece_bolu_kelime": round(hece / len(sozcukler), 2),
            "kelime_bolu_cumle": round(len(sozcukler) / sozcuk_cumle, 1),
            "not": "Yalnızca düzyazı blokları; rakamla yazılmış sayılar hece hesabına girmez. "
                   "Sıralama etkeni değildir, bilgi notudur."}
        if a_puan is not None and a_puan < 50:
            b.ekle("F06", "bilgi", "okunabilirlik_zor",
                   f"Ateşman puanı {a_puan} ({atesman_bandi(a_puan)}); genel kitle için 50 ve üzeri önerilir",
                   {"hece/kelime": o["okunabilirlik"]["hece_bolu_kelime"],
                    "kelime/cümle": o["okunabilirlik"]["kelime_bolu_cumle"]})
        en_buyuk = max((len(kelimeler(blk["metin"])) for blk in duzyazi), default=0)
        if en_buyuk > 250 and en_buyuk > 0.5 * len(duz_kelime):
            o["okunabilirlik"]["guvenilirlik"] = "düşük"
            sonuc["olculmeyen"].append(
                f"Okunabilirlik güvenilmez: düzyazının yarısından fazlası tek blokta ({en_buyuk} kelime); "
                "sayfada paragraf / başlık işaretlemesi zayıf, başlıklar cümlelere karışmış olabilir")
    else:
        sonuc["olculmeyen"].append(
            f"Okunabilirlik: ölçülen düzyazı {len(sozcukler)} kelime (100'ün altı), puan hesaplanmadı")

    if cumle_uz:
        uzunlar = sorted(((len(kelimeler(c)), c) for c in cumleler), reverse=True)[:5]
        o["cumle"] = {
            "sayi": len(cumle_uz), "ortalama_kelime": round(statistics.mean(cumle_uz), 1),
            "ortanca_kelime": statistics.median(cumle_uz),
            "yirmiden_uzun_orani": round(sum(1 for u in cumle_uz if u > 20) / len(cumle_uz), 2),
            "otuzdan_uzun": sum(1 for u in cumle_uz if u > 30),
            "en_uzunlar": [{"kelime": u, "cumle": c[:300]} for u, c in uzunlar if u > 20]}
        if o["cumle"]["yirmiden_uzun_orani"] > 0.25:
            b.ekle("F07", "dusuk", "uzun_cumle_orani",
                   f"Cümlelerin %{round(o['cumle']['yirmiden_uzun_orani'] * 100)}'i 20 kelimeden uzun",
                   o["cumle"]["en_uzunlar"][:3])
    if paragraflar:
        p_cumle = [len(cumlelere_bol(blk["metin"])) for blk in paragraflar]
        p_kelime = [len(kelimeler(blk["metin"])) for blk in paragraflar]
        uzun_p = [{"kelime": k, "cumle": c, "baslangic": blk["metin"][:120]}
                  for blk, k, c in zip(paragraflar, p_kelime, p_cumle) if c > 5 or k > 120]
        o["paragraf"] = {
            "sayi": len(paragraflar), "ortalama_cumle": round(statistics.mean(p_cumle), 1),
            "ortalama_kelime": round(statistics.mean(p_kelime), 1),
            "iki_dort_cumle_orani": round(sum(1 for c in p_cumle if 2 <= c <= 4) / len(p_cumle), 2),
            "tek_cumle": sum(1 for c in p_cumle if c == 1), "uzunlar": uzun_p[:8]}
        if uzun_p:
            b.ekle("F04", "dusuk", "uzun_paragraf",
                   f"{len(uzun_p)} paragraf 5 cümleden ya da 120 kelimeden uzun", uzun_p[:3])

    # ---- ince içerik
    if "html" in okunan:
        if o["kelime"]["ana_icerik"] < 100 and okunan["tur"] == "url":
            b.ekle("D04", "orta", "icerik_okunamadi",
                   f"Ana içerikte yalnızca {o['kelime']['ana_icerik']} kelime okunabildi; içerik "
                   "JavaScript ile yükleniyor olabilir. Tahmin yürütülmez; render sonrası metinle "
                   "yeniden ölçülmelidir")
        elif o["kelime"]["ana_icerik"] < 150:
            b.ekle("D04", "orta", "ince_icerik",
                   f"Ana içerik {o['kelime']['ana_icerik']} kelime (150'nin altı)")

    # ---- ilk paragraf
    ilk_p = paragraflar[0]["metin"] if paragraflar else None
    o["ilk_paragraf"] = ilk_p[:600] if ilk_p else None
    if ilk_p:
        erteleme = _kalip_say(kucult(ilk_p), ERTELEME_KALIPLARI)
        if erteleme:
            b.ekle("F02", "yuksek", "cevap_erteleniyor",
                   "İlk paragraf cevabı vermek yerine erteliyor", {"kaliplar": erteleme})

    # ---- başlıklar
    etiketler = [a["baslik"] for a in agac if a["etiket_baslik"]]
    if etiketler:
        b.ekle("F01", "orta", "etiket_baslik",
               "İçeriği söylemeyen etiket başlıklar var", etiketler[:10])
    zamirli = [{"baslik": a["baslik"], "ilk_cumle": (a["ilk_cumle"] or "")[:160]}
               for a in agac if a["zamirle_basliyor"] and a["seviye"] >= 2]
    if zamirli:
        b.ekle("I01", "orta", "bolum_zamirle_basliyor",
               f"{len(zamirli)} bölüm konuyu adıyla anmadan (\"Bu\", \"O\", \"Yukarıda\" vb.) başlıyor",
               zamirli[:6])
    sorular = [a["baslik"] for a in agac if a["soru"]]
    o["soru_basliklari"] = sorular
    if len(o["h1"]) != 1 and "html" in okunan:
        b.ekle("H03", "orta", "h1_sayisi", f"Ana içerikte {len(o['h1'])} H1 var", o["h1"][:5])
    adim = sorted({kucult(e) for e in ADIM_ISARETLERI.findall(duz_metin)})
    olculu = [c[:160] for blk in duzyazi for c in cumlelere_bol(blk["metin"]) if OLCULU_SAYI.search(c)]
    o["bicim_isaretleri"] = {"adim_ifadeleri": adim, "olculu_sayi_gecen_cumle": len(olculu),
                             "esik": "adım: 3+ farklı ifade ve numaralı liste yok · tablo: ölçülü sayı "
                                     "geçen 5+ cümle ve tablo yok · genel: 1.200+ kelime düzyazı ve "
                                     "hiç liste / tablo yok"}
    if "html" in okunan:
        bicim = o["bicim"]
        nedenler = []
        if len(adim) >= 3 and bicim["sirali_liste"] == 0:
            nedenler.append(f"adım anlatan {len(adim)} ifade var ({', '.join(adim[:5])}) ama numaralı liste yok")
        if len(olculu) >= 5 and bicim["tablo"] == 0:
            nedenler.append(f"ölçülü sayı (fiyat, süre, oran) geçen {len(olculu)} cümle var ama tablo yok")
        if len(duz_kelime) > 1200 and bicim["liste"] + bicim["sirali_liste"] + bicim["tablo"] == 0:
            nedenler.append(f"{len(duz_kelime)} kelimelik düzyazıda hiç liste ya da tablo yok")
        if nedenler:
            b.ekle("F03", "orta", "bicim_yok", "Biçim işareti: " + "; ".join(nedenler),
                   {"adim_ifadeleri": adim[:8], "olculu_cumleler": olculu[:4]})

    # ---- dil ve üslup işaretleri
    dolgu = _kalip_say(k_duz, DOLGU_KALIPLARI)
    maktadir = [bool(re.search(r"m[ae]ktad[ıi]r[\"'”’)]*[.!?…]*$", kucult(c.strip()))) for c in cumleler]
    en_uzun_dizi = dizi = 0
    for deger in maktadir:
        dizi = dizi + 1 if deger else 0
        en_uzun_dizi = max(en_uzun_dizi, dizi)
    sayilmayan = {kucult(a["baslik"]) for a in agac}
    for bag in (sayfa.get("baglantilar") or []) if sayfa else []:
        if bag.get("metin"):
            sayilmayan.add(kucult(_temiz(bag["metin"])))
    uclu_dokum = uclu_siralamalar(cumleler, sayilmayan)
    uclu = uclu_dokum["sayi"]
    o["uslup"] = {
        "dolgu_kaliplari": dolgu, "dolgu_toplam": sum(dolgu.values()),
        "maktadir_cumle_orani": round(sum(maktadir) / len(maktadir), 2) if maktadir else 0,
        "art_arda_maktadir": en_uzun_dizi, "uclu_siralama": uclu,
        "uclu_ornekler": uclu_dokum["kalip"][:10],
        "uclu_sayim_disi": {"sayi": len(uclu_dokum["siralama"]),
                            "not": "özel ad / hizmet / sayı sıralaması; üslup işareti sayılmaz",
                            "ornekler": [u["ifade"] for u in uclu_dokum["siralama"][:10]]},
        "bin_kelimede_dolgu": round(sum(dolgu.values()) * 1000 / max(1, len(duz_kelime)), 1)}
    kume = (len(dolgu) >= 4) + (en_uzun_dizi >= 3) + (o["uslup"]["bin_kelimede_dolgu"] >= 6) \
        + (len(duz_kelime) >= 300 and uclu * 1000 / len(duz_kelime) >= 8)
    if kume >= 2:
        b.ekle("G04", "orta", "kalip_kumelenmesi",
               "Kalıp ifadeler kümeleniyor (dolgu / özensizlik işareti). Raporda \"yapay zekâ "
               "yazmış\" denmez; kalıplar örnekleriyle gösterilir", o["uslup"])
    iddialar = []
    for c in cumleler:
        kc = kucult(c)
        bulunan = [k for k in USTUNLUK_IDDIALARI if re.search(r"(?<!\w)" + re.escape(k), kc)]
        if bulunan:
            iddialar.append({"ifadeler": bulunan, "cumle": c[:240]})
    baslik_iddia = []
    for alan, deger in (("title", o.get("title")), ("h1", " ".join(o["h1"]))):
        kd = kucult(deger or "")
        bulunan = [k for k in USTUNLUK_IDDIALARI if re.search(r"(?<!\w)" + re.escape(k), kd)]
        if bulunan:
            baslik_iddia.append({"alan": alan, "ifadeler": bulunan, "metin": deger})
    o["ustunluk_iddialari"] = {"cumle_sayisi": len(iddialar), "ornekler": iddialar[:12],
                               "baslikta": baslik_iddia}
    if iddialar:
        b.ekle("G02", "yuksek", "ustunluk_iddiasi",
               f"{len(iddialar)} cümlede üstünlük / garanti ifadesi var; kanıtı sayfada aranmalı "
               "(mevzuat: P01, P02)", iddialar[:5])
    if baslik_iddia:
        b.ekle("G03", "yuksek", "baslikta_iddia",
               "Title ya da H1'de üstünlük ifadesi var", baslik_iddia)
    if BOZUK_KARAKTER.search(tum_metin):
        b.ekle("G01", "orta", "bozuk_karakter", "Metinde bozuk Türkçe karakter (kodlama hatası) var",
               BOZUK_KARAKTER.findall(tum_metin)[:5])
    ozel = sum(1 for h in duz_metin if h in TR_OZEL)
    o["turkce_karakter"] = {"ozel_harf": ozel, "harf": sum(1 for h in duz_metin if h.isalpha())}
    if len(duz_kelime) >= 100 and ozel == 0 and sayfa_dili == "tr":
        b.ekle("E04", "orta", "turkce_karakter_yok",
               "Düzyazıda hiç Türkçe özel harf (ç, ğ, ı, ö, ş, ü) yok; metin karaktersiz yazılmış "
               "ya da Türkçe olmayabilir")

    # ---- tekrar ve ifade kullanımı
    belirtecler = [kucult(k) for k in duz_kelime]
    esik = max(4, len(belirtecler) // 150)
    o["tekrarlar"] = {"ikili": _tekrarlar(belirtecler, 2, esik),
                      "uclu": _tekrarlar(belirtecler, 3, max(3, esik - 1))}
    if ifade:
        h2ler = [a["baslik"] for a in agac if a["seviye"] == 2]

        def var(metin: str | None) -> bool:
            return bool(metin) and ifade_say(metin, ifade)["ek_varyantiyla"] > 0
        govde = ifade_say(duz_metin, ifade)
        h2_gecen = [h for h in h2ler if var(h)]
        o["ifade"] = {
            "ifade": ifade, "title": _yer_durumu(o.get("title"), ifade),
            "h1": _yer_durumu(" · ".join(o["h1"]), ifade),
            "description": _yer_durumu(o.get("description"), ifade),
            "ilk_paragraf": _yer_durumu(ilk_p, ifade),
            "h2_gecen": len(h2_gecen), "h2_toplam": len(h2ler), "govde": govde,
            "not": "Her yer için: tam (kelimeler bitişik; ek varyantı dahil) · "
                   "tum_kelimeler_var_bitisik_degil · yok. Birebir eşleşme şart değildir. "
                   "Yoğunluk yüzdesi hesaplanmaz; hedef yoktur."}
        eksik = [alan for alan in ("title", "h1", "ilk_paragraf")
                 if o["ifade"][alan] == "yok"
                 and (alan != "title" or ("html" in okunan and (o.get("title") or okunan["tur"] == "url")))
                 and not (alan == "h1" and not o["h1"])]
        if eksik:
            b.ekle("E01", "orta", "ifade_yeri",
                   f"Hedef ifadenin kelimeleri şu yerlerde hiç geçmiyor: {', '.join(eksik)}",
                   {alan: o["ifade"][alan] for alan in ("title", "h1", "description", "ilk_paragraf")})
        if len(h2ler) >= 4 and len(h2_gecen) / len(h2ler) >= 0.7:
            b.ekle("E02", "yuksek", "baslik_doldurma",
                   f"{len(h2ler)} H2'nin {len(h2_gecen)}'inde hedef ifade geçiyor (başlık doldurma işareti)",
                   h2_gecen[:8])
        if govde["karaktersiz_yazim"]:
            b.ekle("E04", "orta", "karaktersiz_ifade",
                   f"Hedef ifade metinde {govde['karaktersiz_yazim']} kez Türkçe karaktersiz yazılmış")

    # ---- tarih ve güncellik
    bu_yil = datetime.date.today().year
    yillar: dict[str, int] = {}
    kendi_metin = " ".join(blk["metin"] for blk in bloklar if not blk.get("kart"))
    for y in YIL.findall(kendi_metin):      # yazı kartlarındaki yıllar sayfanın kendi bilgisi değildir
        if 1990 <= int(y) <= bu_yil + 1:
            yillar[y] = yillar.get(y, 0) + 1
    etiketli = [_temiz(" ".join(e)) for e in TARIH_ETIKETI.findall(kendi_metin)][:5]
    o["tarih"] = {"gecen_yillar": dict(sorted(yillar.items())), "tarih_etiketleri": etiketli,
                  "itibariyla": len(re.findall(r"itibar[ıi]yla|itibariyle", kucult(tum_metin)))}
    eski = {y: a for y, a in yillar.items() if int(y) <= bu_yil - 3}
    if eski:
        b.ekle("J03", "bilgi", "eski_yil",
               "Metinde 3 yıl ve daha eski yıllar geçiyor; istatistik ya da fiyatsa güncelliği "
               "elle kontrol edilmeli", eski)

    # ---- sayfa olguları (yalnızca HTML)
    if sayfa:
        ana_gorseller = [g for g in sayfa["gorseller"] if not g["cercevede"]]
        o["gorseller"] = {"sayi": len(ana_gorseller),
                          "alt_metinler": [g["alt"] for g in ana_gorseller if g["alt"]][:40],
                          "alt_yok": sum(1 for g in ana_gorseller if g["alt"] is None)}
        taban = sonuc.get("son_url") or (kaynak if kaynak.startswith("http") else "")
        host = urllib.parse.urlsplit(taban).netloc.lower().removeprefix("www.")
        ic, dis = [], {}
        for bag in sayfa["baglantilar"]:
            if bag["cercevede"] or not bag["href"] or bag["href"].startswith(("#", "mailto:", "tel:", "javascript:")):
                continue
            hedef = urllib.parse.urljoin(taban, bag["href"]) if taban else bag["href"]
            h = urllib.parse.urlsplit(hedef).netloc.lower().removeprefix("www.")
            if not h or h == host:
                ic.append({"url": hedef, "metin": bag["metin"][:80]})
            else:
                dis[h] = dis.get(h, 0) + 1
        o["baglantilar"] = {"ic_sayi": len(ic), "ic_ornek": ic[:25], "dis_alanlar": dis}
        yazar = html_oku.meta(sayfa, "author")
        yazar_bag = [bag["metin"] for bag in sayfa["baglantilar"] if "author" in bag["rel"]]
        yazar_ld = re.findall(r'"author"\s*:\s*(?:\[\s*)?\{[^{}]*?"name"\s*:\s*"([^"]+)"',
                              " ".join(sayfa["jsonld"]))
        metinde = re.findall(r"(?:Yazar|Yazan|Hazırlayan|İnceleyen|Editör)\s*:\s*([^\n|·]{3,60})",
                             tum_metin)
        o["yazar_isaretleri"] = {"meta": yazar, "rel_author": yazar_bag, "jsonld": yazar_ld,
                                 "metinde": [_temiz(m) for m in metinde][:3]}
        kimliksiz = [y for y in yazar + yazar_ld if kucult(y).strip() in ("admin", "yönetici", "editor", "editör", "user")]
        if kimliksiz:
            b.ekle("C01", "yuksek", "kimliksiz_yazar", "Yazar alanı kimliksiz bir ad taşıyor", kimliksiz)

    # ---- karşılaştırma
    if karsilastir:
        diger = _kaynagi_oku(karsilastir)
        if diger.get("hata"):
            sonuc["olculmeyen"].append(f"Karşılaştırma yapılamadı: {diger['hata']}")
        else:
            d_blok = _html_bloklari(diger["html"])[0] if "html" in diger else _metin_bloklari(diger["metin"])
            d_metin = " ".join(blk["metin"] for blk in d_blok if _duzyazi_mi(blk))  # yazı kartları hariç
            o["karsilastirma"] = {"diger": karsilastir, **benzerlik(duz_metin, d_metin)}
            if o["karsilastirma"]["oran"] >= 0.6:
                b.ekle("K01", "kritik", "sayfalar_cok_benzer",
                       f"İki sayfanın düzyazısı %{round(o['karsilastirma']['oran'] * 100)} oranında aynı; "
                       "yalnızca birinde geçen kelimelere bakılmalı (şehir / ilçe adı mı değişiyor)",
                       {"yalniz_a": o["karsilastirma"]["yalniz_a"][:15],
                        "yalniz_b": o["karsilastirma"]["yalniz_b"][:15]})

    sonuc["bulgular"] = b.liste
    sonuc["ozet"] = {
        "kelime_ana_icerik": o["kelime"]["ana_icerik"], "kelime_duzyazi": o["kelime"]["duzyazi"],
        "atesman": o.get("okunabilirlik", {}).get("atesman"),
        "ortalama_cumle": o.get("cumle", {}).get("ortalama_kelime"),
        "baslik": sum(o["baslik_sayisi"].values()), "bulgu": len(b.liste),
        "yer_tutucu_blok": o["yer_tutucu"]["blok"], "acik_yer_tutucu": o["acik_yer_tutucu"]["sayi"],
        "olculmeyen": len(sonuc["olculmeyen"])}
    return sonuc
