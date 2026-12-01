"""Search Console dışa aktarımlarını okur ve planlama için gereken hesapları yapar.

Girdi: Search Console "Performans" raporundan indirilen CSV dosyaları
(Sorgular, Sayfalar; Türkçe ya da İngilizce başlıklı; tek dönem ya da
karşılaştırmalı) ve isteğe bağlı bir sorgu × sayfa tablosu.

Hesaplar: fırsat aralıkları (konum 4-10 ve 11-20), sitenin kendi eğrisine göre
düşük tıklama oranı, iki dönem farkı ve teşhisi, aynı sorguya birden çok
sayfanın çıkması, sayfa kararı için ön girdiler. Ayrıca arama sonuçlarındaki
ortak adres sayısına göre ifade kümeleme.

Araç yalnızca verilen dosyayı okur; ağa çıkmaz, tahmin üretmez.
"""
from __future__ import annotations

import csv
import io
import json
import statistics
import urllib.parse

# Başlık eşleştirme: küçük harfe ve ASCII'ye indirilmiş başlıkta aranan parçalar.
_SORGU = ("sorgu", "quer", "anahtar", "keyword")
_SAYFA = ("sayfa", "page", "url", "adres")
_TIKLAMA = ("tiklama", "click")
_GOSTERIM = ("gosterim", "impression")
_ORAN = ("ctr", "tiklama orani", "to")
_KONUM = ("konum", "position", "pozisyon")
_ONCEKI = ("onceki", "previous", "prior", "gecen")
_FARK = ("fark", "difference", "degisim", "change")

HER_YERDE_CIKAN = ("wikipedia.org", "youtube.com")
# İfadelerin %80'inde görülen alanların otomatik sayım dışı kalması için gereken en az ifade sayısı.
EN_AZ_IFADE_OTOMATIK_HARIC = 5


def tr_kucuk(metin: str) -> str:
    """Türkçe kurala göre küçük harfe çevirir (İ → i, I → ı)."""
    return metin.replace("İ", "i").replace("I", "ı").lower()


def _ascii(metin: str) -> str:
    cevrim = str.maketrans("çğıöşüâîû", "cgiosuaiu")
    return tr_kucuk(metin).translate(cevrim).strip()


def _iceriyor(baslik: str, parcalar: tuple[str, ...]) -> bool:
    if parcalar is _ORAN:
        kelimeler = baslik.replace("(", " ").replace(")", " ").split()
        return "ctr" in kelimeler or "to" in kelimeler or "tiklama orani" in baslik
    return any(p in baslik for p in parcalar)


def _tamsayi(deger: str) -> int | None:
    temiz = "".join(k for k in deger if k.isdigit() or k == "-")
    if temiz in ("", "-"):
        return None
    return int(temiz)


def _ondalik(deger: str) -> float | None:
    temiz = deger.strip().replace("%", "").replace(" ", "").replace(" ", "")
    if temiz in ("", "-", "~"):
        return None
    if "," in temiz and "." in temiz:
        # Son görülen ayraç ondalık ayracıdır.
        if temiz.rfind(",") > temiz.rfind("."):
            temiz = temiz.replace(".", "").replace(",", ".")
        else:
            temiz = temiz.replace(",", "")
    else:
        temiz = temiz.replace(",", ".")
    try:
        return float(temiz)
    except ValueError:
        return None


def _oran(deger: str) -> float | None:
    """Tıklama oranını yüzde olarak döndürür (3,4 → %3,4)."""
    sayi = _ondalik(deger)
    if sayi is None:
        return None
    if "%" not in deger and sayi <= 1:
        return round(sayi * 100, 2)
    return round(sayi, 2)


def _ayrac(ilk_satir: str) -> str:
    sayim = {a: ilk_satir.count(a) for a in (",", ";", "\t")}
    return max(sayim, key=sayim.get) if any(sayim.values()) else ","


def metin_oku(metin: str) -> dict:
    """CSV metnini satırlara çevirir. Dönüş: tur, satirlar, karsilastirmali, uyarilar."""
    uyarilar: list[str] = []
    metin = metin.lstrip("﻿")
    satirlar_ham = [s for s in metin.splitlines() if s.strip()]
    if not satirlar_ham:
        return {"hata": "dosya boş"}
    okuyucu = csv.reader(io.StringIO("\n".join(satirlar_ham)), delimiter=_ayrac(satirlar_ham[0]))
    tablo = list(okuyucu)
    basliklar = [_ascii(b) for b in tablo[0]]

    sutun: dict[str, int] = {}
    for i, b in enumerate(basliklar):
        onceki = _iceriyor(b, _ONCEKI)
        if _iceriyor(b, _FARK):
            continue
        if _iceriyor(b, _TIKLAMA) and not _iceriyor(b, _ORAN):
            ad = "tiklama"
        elif _iceriyor(b, _GOSTERIM):
            ad = "gosterim"
        elif _iceriyor(b, _ORAN):
            ad = "to"
        elif _iceriyor(b, _KONUM):
            ad = "konum"
        elif _iceriyor(b, _SORGU):
            ad, onceki = "sorgu", False
        elif _iceriyor(b, _SAYFA):
            ad, onceki = "sayfa", False
        else:
            continue
        if ad in ("sorgu", "sayfa"):
            sutun.setdefault(ad, i)
            continue
        if onceki:
            sutun.setdefault("onceki_" + ad, i)
        elif ad in sutun:
            # Aynı ölçünün ikinci sütunu: karşılaştırmalı dışa aktarımda önceki dönem.
            sutun.setdefault("onceki_" + ad, i)
        else:
            sutun[ad] = i

    if "sorgu" not in sutun and "sayfa" not in sutun:
        return {"hata": "sorgu ya da sayfa sütunu bulunamadı", "basliklar": tablo[0]}
    eksik = [a for a in ("tiklama", "gosterim") if a not in sutun]
    if eksik:
        return {"hata": "eksik sütun: " + ", ".join(eksik), "basliklar": tablo[0]}
    for ad in ("to", "konum"):
        if ad not in sutun:
            uyarilar.append(f"'{ad}' sütunu yok; ona bağlı hesaplar yapılmadı")

    tur = "sorgu-sayfa" if "sorgu" in sutun and "sayfa" in sutun else ("sorgu" if "sorgu" in sutun else "sayfa")
    karsilastirmali = "onceki_tiklama" in sutun

    def al(satir: list[str], ad: str) -> str:
        i = sutun.get(ad)
        return satir[i].strip() if i is not None and i < len(satir) else ""

    satirlar: list[dict] = []
    atlanan = 0
    for ham in tablo[1:]:
        kayit: dict = {}
        if "sorgu" in sutun:
            kayit["sorgu"] = al(ham, "sorgu")
        if "sayfa" in sutun:
            kayit["sayfa"] = al(ham, "sayfa")
        kayit["tiklama"] = _tamsayi(al(ham, "tiklama"))
        kayit["gosterim"] = _tamsayi(al(ham, "gosterim"))
        if kayit["tiklama"] is None or kayit["gosterim"] is None:
            atlanan += 1
            continue
        kayit["to"] = _oran(al(ham, "to")) if "to" in sutun else None
        if kayit["to"] is None and kayit["gosterim"]:
            kayit["to"] = round(kayit["tiklama"] / kayit["gosterim"] * 100, 2)
        kayit["konum"] = _ondalik(al(ham, "konum")) if "konum" in sutun else None
        if karsilastirmali:
            kayit["onceki"] = {
                "tiklama": _tamsayi(al(ham, "onceki_tiklama")),
                "gosterim": _tamsayi(al(ham, "onceki_gosterim")),
                "to": _oran(al(ham, "onceki_to")) if "onceki_to" in sutun else None,
                "konum": _ondalik(al(ham, "onceki_konum")) if "onceki_konum" in sutun else None,
            }
        satirlar.append(kayit)
    if atlanan:
        uyarilar.append(f"{atlanan} satır sayıya çevrilemedi ve atlandı")
    if len(satirlar) >= 1000:
        uyarilar.append("dosya 1.000 satır sınırında: Search Console tablosu kesilmiş olabilir")
    return {"tur": tur, "satirlar": satirlar, "karsilastirmali": karsilastirmali, "uyarilar": uyarilar}


def oku(yol: str) -> dict:
    """CSV dosyasını okur (UTF-8, UTF-16 ya da Windows-1254)."""
    with open(yol, "rb") as dosya:
        ham = dosya.read()
    for kodlama in ("utf-8-sig", "utf-16", "cp1254"):
        try:
            metin = ham.decode(kodlama)
            break
        except UnicodeError:
            continue
    else:
        return {"hata": "dosya kodlaması çözülemedi", "dosya": yol}
    sonuc = metin_oku(metin)
    sonuc["dosya"] = yol
    return sonuc


def _anahtar(kayit: dict) -> str:
    return kayit.get("sorgu") if "sorgu" in kayit else kayit.get("sayfa", "")


def _esleme(kayit: dict) -> str:
    """Dönemleri ve tabloları eşlemek için anahtar: sorguda yazım katlanır, sayfada adres aynen."""
    if "sorgu" in kayit:
        return _katla(kayit.get("sorgu") or "")
    return kayit.get("sayfa", "")


def _katla(sorgu: str) -> str:
    """Türkçe karaktersiz yazımı ve boşluk / büyük-küçük harf farkını tek anahtara indirir."""
    return " ".join(_ascii(sorgu).split())


def _agirlikli_konum(parcalar: list[dict]) -> float | None:
    olan = [(p["konum"], p.get("gosterim") or 0) for p in parcalar if p.get("konum") is not None]
    if not olan:
        return None
    agirlik = sum(g for _, g in olan)
    if not agirlik:
        return round(sum(k for k, _ in olan) / len(olan), 1)
    return round(sum(k * g for k, g in olan) / agirlik, 1)


def _topla(parcalar: list[dict]) -> dict:
    tiklama = sum(p.get("tiklama") or 0 for p in parcalar)
    gosterim = sum(p.get("gosterim") or 0 for p in parcalar)
    return {"tiklama": tiklama, "gosterim": gosterim,
            "to": round(tiklama / gosterim * 100, 2) if gosterim else None,
            "konum": _agirlikli_konum(parcalar)}


def yazim_varyantlarini_birlestir(satirlar: list[dict]) -> tuple[list[dict], int]:
    """Aynı sorgunun Türkçe karakterli ve karaktersiz yazımlarını tek satıra indirir.

    "seo ajansı" ile "seo ajansi" tek ifadedir: tıklama ve gösterim toplanır, konum
    gösterimle ağırlıklı ortalamadır, tıklama oranı toplamdan yeniden hesaplanır.
    Görünen yazım en çok gösterim alan yazımdır; diğerleri `varyantlar` listesinde
    kendi sayılarıyla durur. Sorgu × sayfa tablosunda birleştirme sayfa başınadır.
    Dönüş: (satırlar, birleştirilen grup sayısı).
    """
    gruplar: dict[tuple[str, str], list[dict]] = {}
    for s in satirlar:
        if "sorgu" not in s:
            return satirlar, 0
        gruplar.setdefault((_katla(s.get("sorgu") or ""), s.get("sayfa", "")), []).append(s)
    cikti, birlesen = [], 0
    for parcalar in gruplar.values():
        yazimlar = {p.get("sorgu") for p in parcalar}
        if len(parcalar) == 1:
            cikti.append(parcalar[0])
            continue
        parcalar = sorted(parcalar, key=lambda p: -(p.get("gosterim") or 0))
        kayit = {"sorgu": parcalar[0].get("sorgu")}
        if "sayfa" in parcalar[0]:
            kayit["sayfa"] = parcalar[0]["sayfa"]
        kayit.update(_topla(parcalar))
        eskiler = [p["onceki"] for p in parcalar if p.get("onceki") and p["onceki"].get("tiklama") is not None]
        if any("onceki" in p for p in parcalar):
            kayit["onceki"] = _topla(eskiler) if eskiler else {"tiklama": None, "gosterim": None, "to": None, "konum": None}
        if len(yazimlar) > 1:
            birlesen += 1
            kayit["varyantlar"] = [{"yazim": p.get("sorgu"), "tiklama": p.get("tiklama"),
                                    "gosterim": p.get("gosterim"), "konum": p.get("konum")} for p in parcalar]
        cikti.append(kayit)
    return cikti, birlesen


def _marka_mi(sorgu: str, marka: list[str]) -> bool:
    s = _ascii(sorgu)
    return any(_ascii(m) in s for m in marka if m.strip())


def gosterim_esigi(toplam_gosterim: int) -> int:
    """En az gösterim eşiği: toplamın on binde ikisi, en az 10, en çok 100."""
    return int(min(100, max(10, round(toplam_gosterim * 0.0002))))


def firsatlar(satirlar: list[dict], *, esik: int | None = None) -> dict:
    """Konum 4-10 (başlık fırsatı) ve 11-20 (içerik fırsatı) listeleri."""
    toplam = sum(s["gosterim"] for s in satirlar)
    esik = gosterim_esigi(toplam) if esik is None else esik
    baslik, icerik = [], []
    for s in satirlar:
        k = s.get("konum")
        if k is None or s["gosterim"] < esik:
            continue
        ozet = {"anahtar": _anahtar(s), "gosterim": s["gosterim"], "tiklama": s["tiklama"],
                "to": s.get("to"), "konum": k}
        if s.get("varyantlar"):
            ozet["varyantlar"] = [v["yazim"] for v in s["varyantlar"]]
        if 4 <= k < 11:
            baslik.append(ozet)
        elif 11 <= k <= 20:
            carpan = min(1.0, max(0.1, (21 - k) / 10))
            icerik.append({**ozet, "sira_puani": round(s["gosterim"] * carpan, 1)})
    baslik.sort(key=lambda o: -o["gosterim"])
    icerik.sort(key=lambda o: -o["sira_puani"])
    return {"esik": esik, "baslik_firsatlari": baslik, "icerik_firsatlari": icerik}


def kendi_egrisi(satirlar: list[dict], *, esik: int, en_az_satir: int = 5) -> dict:
    """Konuma göre sitenin kendi ortanca tıklama oranı (konum 1-20)."""
    kovalar: dict[int, list[float]] = {}
    for s in satirlar:
        k, oran = s.get("konum"), s.get("to")
        if k is None or oran is None or s["gosterim"] < esik:
            continue
        sira = int(round(k))
        if 1 <= sira <= 20:
            kovalar.setdefault(sira, []).append(oran)
    egri = {sira: round(statistics.median(d), 2) for sira, d in kovalar.items() if len(d) >= en_az_satir}
    return egri


def dusuk_tiklama_orani(satirlar: list[dict], *, esik: int, en_az_konum: int = 4) -> dict:
    """Tıklama oranı, sitenin kendi eğrisindeki beklenenin %60'ından düşük olanlar."""
    egri = kendi_egrisi(satirlar, esik=esik)
    if len(egri) < en_az_konum:
        return {"durum": "veri yetersiz",
                "neden": f"kendi eğrisi yalnızca {len(egri)} konum için kurulabildi (en az {en_az_konum} gerekir)",
                "egri": egri, "liste": []}
    liste = []
    for s in satirlar:
        k, oran = s.get("konum"), s.get("to")
        if k is None or oran is None or s["gosterim"] < esik:
            continue
        beklenen = egri.get(int(round(k)))
        if beklenen and oran < beklenen * 0.6:
            liste.append({"anahtar": _anahtar(s), "gosterim": s["gosterim"], "konum": k,
                          "to": oran, "beklenen_to": beklenen})
    liste.sort(key=lambda o: -o["gosterim"])
    return {"durum": "ölçüldü", "egri": egri, "liste": liste}


def _teshis(simdi: dict, onceki: dict) -> str:
    k1, k0 = simdi.get("konum"), onceki.get("konum")
    g1, g0 = simdi.get("gosterim") or 0, onceki.get("gosterim") or 0
    o1, o0 = simdi.get("to"), onceki.get("to")
    if k1 is not None and k0 is not None and k1 - k0 > 1:
        return "konum kaybı"
    if g0 and g1 < g0 * 0.9:
        return "talep / gösterim kaybı"
    if g0 and g1 >= g0 * 0.9 and o1 is not None and o0 and o1 < o0 * 0.8:
        return "tıklama oranı kaybı"
    return "belirsiz"


def donem_farki(simdi: list[dict], onceki: list[dict] | None = None, *, en_az_onceki_tiklama: int = 10) -> dict:
    """İki eşit dönemi karşılaştırır: tıklaması %20 ve üzeri düşenler ve teşhisi."""
    onceki_harita = {_esleme(s): s for s in (onceki or [])}
    zayiflayan, yeni, kaybolan = [], [], []
    gorulen = set()
    for s in simdi:
        ad = _anahtar(s)
        gorulen.add(_esleme(s))
        eski = s.get("onceki") or onceki_harita.get(_esleme(s))
        if not eski or eski.get("tiklama") is None:
            if onceki_harita or s.get("onceki"):
                yeni.append({"anahtar": ad, "tiklama": s["tiklama"], "gosterim": s["gosterim"]})
            continue
        t0, t1 = eski["tiklama"], s["tiklama"]
        if t0 < en_az_onceki_tiklama:
            continue
        degisim = round((t1 - t0) / t0 * 100, 1)
        if degisim <= -20:
            zayiflayan.append({
                "anahtar": ad, "tiklama": t1, "onceki_tiklama": t0, "degisim_yuzde": degisim,
                "gosterim": s["gosterim"], "onceki_gosterim": eski.get("gosterim"),
                "konum": s.get("konum"), "onceki_konum": eski.get("konum"),
                "to": s.get("to"), "onceki_to": eski.get("to"),
                "teshis": _teshis(s, eski),
            })
    for anahtar, eski in onceki_harita.items():
        if anahtar not in gorulen and (eski.get("tiklama") or 0) >= en_az_onceki_tiklama:
            kaybolan.append({"anahtar": _anahtar(eski), "onceki_tiklama": eski["tiklama"],
                             "onceki_gosterim": eski.get("gosterim")})
    zayiflayan.sort(key=lambda o: o["tiklama"] - o["onceki_tiklama"])
    kaybolan.sort(key=lambda o: -o["onceki_tiklama"])
    return {"zayiflayan": zayiflayan, "yeni": yeni, "kaybolan": kaybolan,
            "en_az_onceki_tiklama": en_az_onceki_tiklama}


def ayni_sorguya_cok_sayfa(sorgu_sayfa: list[dict], *, marka: list[str] | None = None) -> list[dict]:
    """Aynı sorguda birden çok sayfa.

    Kural: sorgu en az 50 gösterim ve marka dışı; en az 2 sayfa, her biri en az
    10 gösterim ve en az %10 pay; en büyük sayfanın payı en çok %80.
    """
    marka = marka or []
    gruplar: dict[str, list[dict]] = {}
    for s in sorgu_sayfa:
        if s.get("sorgu") and s.get("sayfa"):
            gruplar.setdefault(_katla(s["sorgu"]), []).append(s)
    sonuc = []
    for satirlar in gruplar.values():
        sorgu = max(satirlar, key=lambda s: s["gosterim"])["sorgu"]
        toplam = sum(s["gosterim"] for s in satirlar)
        if toplam < 50 or _marka_mi(sorgu, marka):
            continue
        adaylar = [s for s in satirlar if s["gosterim"] >= 10 and s["gosterim"] / toplam >= 0.10]
        if len(adaylar) < 2:
            continue
        adaylar.sort(key=lambda s: -s["gosterim"])
        en_buyuk_pay = adaylar[0]["gosterim"] / toplam
        if en_buyuk_pay > 0.80:
            continue
        sonuc.append({
            "sorgu": sorgu, "toplam_gosterim": toplam,
            "sayfalar": [{"sayfa": s["sayfa"], "gosterim": s["gosterim"], "tiklama": s["tiklama"],
                          "pay_yuzde": round(s["gosterim"] / toplam * 100, 1), "konum": s.get("konum")}
                         for s in adaylar],
        })
    sonuc.sort(key=lambda g: -g["toplam_gosterim"])
    return sonuc


def sayfa_karar_girdileri(sayfalar: list[dict], fark: dict | None, cok_sayfa: list[dict] | None) -> list[dict]:
    """Her sayfa için KORU / YENİLE / BİRLEŞTİR / KALDIR kararının veriyle görülen kısmı.

    Son karar burada verilmez: KALDIR için dönemin 12 ay olması, sayfaya iç
    bağlantı gelmemesi ve içeriğin kurtarılamaması; BİRLEŞTİR için niyetin aynı
    olması ayrıca kontrol edilir.
    """
    dusenler = {z["anahtar"]: z for z in (fark or {}).get("zayiflayan", [])}
    ortak: dict[str, list[str]] = {}
    for grup in cok_sayfa or []:
        for s in grup["sayfalar"]:
            ortak.setdefault(s["sayfa"], []).append(grup["sorgu"])
    cikti = []
    for s in sayfalar:
        ad = s.get("sayfa", "")
        isaretler, on_karar = [], "KORU"
        if s["tiklama"] == 0:
            isaretler.append("bu dönemde tıklama yok")
            on_karar = "KALDIR adayı (koşullu)"
        if ad in dusenler:
            isaretler.append(f"tıklama %{abs(dusenler[ad]['degisim_yuzde'])} düştü: {dusenler[ad]['teshis']}")
            on_karar = "YENİLE"
        if ad in ortak:
            isaretler.append("aynı sorguda başka sayfayla birlikte çıkıyor: " + "; ".join(ortak[ad][:5]))
            on_karar = "BİRLEŞTİR adayı (niyet incelenecek)"
        cikti.append({"sayfa": ad, "tiklama": s["tiklama"], "gosterim": s["gosterim"],
                      "konum": s.get("konum"), "on_karar": on_karar, "isaretler": isaretler})
    cikti.sort(key=lambda o: (o["on_karar"] == "KORU", -o["gosterim"]))
    return cikti


def denetle(sorgular: str | None = None, *, sayfalar: str | None = None, onceki: str | None = None,
            onceki_sayfalar: str | None = None, sorgu_sayfa: str | None = None,
            marka: list[str] | None = None) -> dict:
    """Verilen dışa aktarımları okur ve planlama girdilerini üretir."""
    marka = marka or []
    olgular: dict = {}
    bulgular: list[dict] = []
    olculmeyen: list[dict] = []
    uyarilar: list[str] = []

    def yukle(yol: str | None, beklenen: tuple[str, ...]) -> dict | None:
        if not yol:
            return None
        veri = oku(yol)
        if veri.get("hata"):
            olculmeyen.append({"dosya": yol, "neden": veri["hata"]})
            return None
        if veri["tur"] not in beklenen:
            olculmeyen.append({"dosya": yol, "neden": f"beklenen tablo türü {' / '.join(beklenen)}, gelen {veri['tur']}"})
            return None
        uyarilar.extend(f"{yol}: {u}" for u in veri["uyarilar"])
        if veri["tur"] in ("sorgu", "sorgu-sayfa"):
            veri["satirlar"], birlesen = yazim_varyantlarini_birlestir(veri["satirlar"])
            veri["birlesen_yazim"] = birlesen
        return veri

    # İlk dosya sayfalar tablosuysa ve ayrıca sayfalar verilmediyse öyle kullanılır.
    if sorgular and not sayfalar:
        on = oku(sorgular)
        if not on.get("hata") and on["tur"] == "sayfa":
            sorgular, sayfalar = None, sorgular
            if onceki and not onceki_sayfalar:
                onceki, onceki_sayfalar = None, onceki
    s_veri = yukle(sorgular, ("sorgu", "sorgu-sayfa"))
    p_veri = yukle(sayfalar, ("sayfa",))
    so_veri = yukle(onceki, ("sorgu", "sorgu-sayfa"))
    po_veri = yukle(onceki_sayfalar, ("sayfa",))
    ss_veri = yukle(sorgu_sayfa, ("sorgu-sayfa",))
    if s_veri and s_veri["tur"] == "sorgu-sayfa" and not ss_veri:
        ss_veri = s_veri

    def ekle(kontrol: str, onem: str, kod: str, mesaj: str, kanit) -> None:
        bulgular.append({"kontrol": kontrol, "onem": onem, "kod": kod, "mesaj": mesaj, "kanit": kanit})

    if s_veri and s_veri["tur"] == "sorgu":
        tum = s_veri["satirlar"]
        marka_disi = [s for s in tum if not _marka_mi(s.get("sorgu", ""), marka)]
        olgular["sorgular"] = {
            "satir": len(tum), "marka_disi_satir": len(marka_disi),
            "toplam_tiklama": sum(s["tiklama"] for s in tum),
            "toplam_gosterim": sum(s["gosterim"] for s in tum),
            "marka_disi_tiklama": sum(s["tiklama"] for s in marka_disi),
            "marka_disi_gosterim": sum(s["gosterim"] for s in marka_disi),
            "marka_filtresi": marka or "verilmedi (marka sorguları ayrılmadı)",
            "karsilastirmali": s_veri["karsilastirmali"],
            "birlestirilen_yazim_grubu": s_veri.get("birlesen_yazim", 0),
            "yazim_notu": ("Türkçe karakterli ve karaktersiz yazımlar tek satırda birleştirildi: tıklama ve "
                           "gösterim toplandı, konum gösterimle ağırlıklı ortalamadır; ayrı yazımlar "
                           "`varyantlar` içindedir. `satir` birleştirme sonrası sayıdır."),
        }
        f = firsatlar(marka_disi)
        olgular["sorgu_firsatlari"] = f
        if f["baslik_firsatlari"]:
            ekle("H01", "orta", "baslik_firsati", f"{len(f['baslik_firsatlari'])} sorgu konum 4-10 aralığında",
                 f["baslik_firsatlari"][:20])
        if f["icerik_firsatlari"]:
            ekle("H02", "orta", "icerik_firsati", f"{len(f['icerik_firsatlari'])} sorgu konum 11-20 aralığında",
                 f["icerik_firsatlari"][:20])
        if s_veri["karsilastirmali"] or so_veri:
            fark = donem_farki(marka_disi, so_veri["satirlar"] if so_veri else None)
            olgular["sorgu_farki"] = fark
            if fark["zayiflayan"]:
                ekle("H05", "yuksek", "zayiflayan_sorgu",
                     f"{len(fark['zayiflayan'])} sorguda tıklama %20 ve üzeri düştü", fark["zayiflayan"][:20])
        else:
            olculmeyen.append({"kontrol": "H05", "neden": "önceki dönem verisi yok (sorgular)"})
    elif not s_veri and sorgular is None:
        olculmeyen.append({"kontrol": "H01-H02", "neden": "sorgular dosyası verilmedi"})

    fark_sayfa = None
    if p_veri:
        tum = p_veri["satirlar"]
        toplam_g = sum(s["gosterim"] for s in tum)
        esik = gosterim_esigi(toplam_g)
        olgular["sayfalar"] = {"satir": len(tum), "toplam_tiklama": sum(s["tiklama"] for s in tum),
                               "toplam_gosterim": toplam_g, "gosterim_esigi": esik,
                               "karsilastirmali": p_veri["karsilastirmali"]}
        oran = dusuk_tiklama_orani(tum, esik=esik)
        olgular["dusuk_tiklama_orani"] = oran
        if oran["durum"] == "veri yetersiz":
            olculmeyen.append({"kontrol": "H04", "neden": "veri yetersiz: " + oran["neden"]})
        elif oran["liste"]:
            ekle("H04", "orta", "dusuk_tiklama_orani",
                 f"{len(oran['liste'])} sayfanın tıklama oranı sitenin kendi eğrisinin %60'ının altında",
                 oran["liste"][:20])
        if p_veri["karsilastirmali"] or po_veri:
            fark_sayfa = donem_farki(tum, po_veri["satirlar"] if po_veri else None)
            olgular["sayfa_farki"] = fark_sayfa
            if fark_sayfa["zayiflayan"]:
                ekle("H05", "yuksek", "zayiflayan_sayfa",
                     f"{len(fark_sayfa['zayiflayan'])} sayfada tıklama %20 ve üzeri düştü",
                     fark_sayfa["zayiflayan"][:20])
        else:
            olculmeyen.append({"kontrol": "H05", "neden": "önceki dönem verisi yok (sayfalar)"})
    else:
        if sayfalar is None:
            olculmeyen.append({"kontrol": "H04, G02", "neden": "sayfalar dosyası verilmedi"})

    cok_sayfa = None
    if ss_veri:
        cok_sayfa = ayni_sorguya_cok_sayfa(ss_veri["satirlar"], marka=marka)
        olgular["ayni_sorguya_cok_sayfa"] = cok_sayfa
        if cok_sayfa:
            ekle("G03", "yuksek", "ayni_sorguya_cok_sayfa",
                 f"{len(cok_sayfa)} sorguda birden çok sayfa gösterim paylaşıyor", cok_sayfa[:20])
    else:
        olculmeyen.append({"kontrol": "G03", "neden": "sorgu × sayfa tablosu verilmedi (standart dışa aktarımda bulunmaz)"})

    if p_veri:
        olgular["sayfa_karar_girdileri"] = sayfa_karar_girdileri(p_veri["satirlar"], fark_sayfa, cok_sayfa)
        olgular["sayfa_karar_notu"] = ("Ön karardır. KALDIR için dönem 12 ay olmalı, sayfaya iç bağlantı "
                                       "gelmemeli ve içerik kurtarılamaz olmalı; BİRLEŞTİR için niyet aynı olmalı.")

    if not any((s_veri, p_veri, ss_veri)):
        return {"hata": "okunabilen dosya yok", "olculmeyen": olculmeyen}
    ozet = {
        "bulgu": len(bulgular), "olculmeyen": len(olculmeyen),
        "baslik_firsati": len(olgular.get("sorgu_firsatlari", {}).get("baslik_firsatlari", [])),
        "icerik_firsati": len(olgular.get("sorgu_firsatlari", {}).get("icerik_firsatlari", [])),
    }
    return {"olgular": olgular, "bulgular": bulgular, "olculmeyen": olculmeyen, "uyarilar": uyarilar, "ozet": ozet}


# --- Arama sonucu örtüşmesiyle kümeleme -------------------------------------------------

def _adres(url: str) -> tuple[str, str]:
    """Karşılaştırma için sadeleştirilmiş (adres, alan adı)."""
    p = urllib.parse.urlsplit(url.strip() if "://" in url else "https://" + url.strip())
    alan = p.netloc.lower()
    alan = alan[4:] if alan.startswith("www.") else alan
    yol = p.path.rstrip("/") or ""
    return alan + yol.lower(), alan


def _iliski(ortak: int) -> str:
    if ortak >= 7:
        return "aynı sayfa"
    if ortak >= 4:
        return "aynı küme"
    if ortak >= 2:
        return "komşu (çapraz bağlantı)"
    return "ayrı"


def kumele(sonuclar: dict[str, list[str]], *, haric: list[str] | None = None, otomatik_haric: bool = True) -> dict:
    """İfadeleri ilk 10 organik sonuçtaki ortak adres sayısına göre gruplar.

    `sonuclar`: ifade → organik sonuç adresleri (sırayla; reklam, öne çıkan kutu
    ve soru kutuları dahil edilmemiş olmalı). Eşikler: 7-10 aynı sayfa, 4-6 aynı
    küme, 2-3 komşu, 0-1 ayrı.
    """
    haric_alanlar = set(a.lower() for a in (haric or [])) | set(HER_YERDE_CIKAN)
    otomatik_eklenen: list[str] = []
    hazir: dict[str, list[tuple[str, str]]] = {}
    uyarilar: list[str] = []
    for ifade, adresler in sonuclar.items():
        gorulen, liste = set(), []
        for a in adresler[:10]:
            ad, alan = _adres(a)
            if ad not in gorulen:
                gorulen.add(ad)
                liste.append((ad, alan))
        if len(adresler) < 8:
            uyarilar.append(f"'{ifade}': yalnızca {len(adresler)} sonuç verildi; örtüşme sayısı düşük çıkabilir")
        hazir[ifade] = liste

    if otomatik_haric and len(hazir) >= EN_AZ_IFADE_OTOMATIK_HARIC:
        sayim: dict[str, int] = {}
        for liste in hazir.values():
            for alan in {alan for _, alan in liste}:
                sayim[alan] = sayim.get(alan, 0) + 1
        for alan, adet in sayim.items():
            if adet / len(hazir) >= 0.8:
                if alan not in haric_alanlar:
                    otomatik_eklenen.append(alan)
                haric_alanlar.add(alan)

    def disarida(alan: str) -> bool:
        return any(alan == h or alan.endswith("." + h) for h in haric_alanlar)

    temiz = {i: [(ad, alan) for ad, alan in l if not disarida(alan)] for i, l in hazir.items()}
    gorulen_haric = sorted({alan for l in hazir.values() for _, alan in l if disarida(alan)})
    ifadeler = list(temiz)
    ciftler = []
    for x in range(len(ifadeler)):
        for y in range(x + 1, len(ifadeler)):
            a, b = ifadeler[x], ifadeler[y]
            ortak = len({ad for ad, _ in temiz[a]} & {ad for ad, _ in temiz[b]})
            alan_ortak = len({al for _, al in temiz[a]} & {al for _, al in temiz[b]})
            kayit = {"a": a, "b": b, "ortak_adres": ortak, "ortak_alan": alan_ortak, "iliski": _iliski(ortak)}
            if ortak in (3, 4):
                kayit["sinirda"] = True
            ciftler.append(kayit)

    def grupla(en_az: int) -> list[list[str]]:
        ust = {i: i for i in ifadeler}

        def bul(i: str) -> str:
            while ust[i] != i:
                ust[i] = ust[ust[i]]
                i = ust[i]
            return i

        for c in ciftler:
            if c["ortak_adres"] >= en_az:
                ust[bul(c["a"])] = bul(c["b"])
        gruplar: dict[str, list[str]] = {}
        for i in ifadeler:
            gruplar.setdefault(bul(i), []).append(i)
        return sorted(gruplar.values(), key=lambda g: (-len(g), g[0]))

    sayfa_gruplari = grupla(7)
    kumeler = []
    for kume in grupla(4):
        ic = [g for g in sayfa_gruplari if g[0] in kume]
        kumeler.append({"ifadeler": kume, "sayfalar": ic})
    ciftler.sort(key=lambda c: -c["ortak_adres"])
    return {
        "olgular": {
            "ifade_sayisi": len(ifadeler), "kumeler": kumeler,
            "ciftler": [c for c in ciftler if c["ortak_adres"] >= 2],
            "ciftler_notu": "Yalnızca 2 ve üzeri ortak adresi olan çiftler listelenir; 0-1 ortak adresli çiftler 'ayrı'dır ve sayısı `ayri_cift_sayisi` içindedir.",
            "cift_sayisi": len(ciftler),
            "ayri_cift_sayisi": sum(1 for c in ciftler if c["ortak_adres"] < 2),
            "sinirdaki_ciftler": [c for c in ciftler if c.get("sinirda")],
            "sayim_disi_alanlar": gorulen_haric,
            "otomatik_sayim_disi": sorted(otomatik_eklenen),
            "sayim_disi_kurali": ("Verilen `haric` listesi, ansiklopedi ve video sitesi her zaman sayım dışıdır. "
                                  f"İfadelerin %80'inde görülen alanlar yalnızca en az {EN_AZ_IFADE_OTOMATIK_HARIC} ifade "
                                  "verildiğinde otomatik sayım dışı kalır. Listede yalnızca girdide gerçekten "
                                  "görülen alanlar yer alır."),
        },
        "bulgular": [],
        "olculmeyen": [],
        "uyarilar": uyarilar,
        "ozet": {"ifade": len(ifadeler), "kume": len(kumeler),
                 "sayfa": sum(len(k["sayfalar"]) for k in kumeler)},
        "not": "Örtüşme yalnızca adaydır: farklı niyetler aynı kümeye konmaz; sınırdaki çiftlere niyet ve alan adı örtüşmesiyle karar verilir.",
    }


def kume_dosyadan(yol: str) -> dict:
    """JSON dosyasından kümeleme. Biçim: {"ifade": ["url", …], …} ya da
    {"sonuclar": {…}, "haric": ["alan.com"]}."""
    try:
        with open(yol, encoding="utf-8") as dosya:
            veri = json.load(dosya)
    except (OSError, ValueError) as hata:
        return {"hata": f"dosya okunamadı: {hata}"}
    if isinstance(veri, dict) and isinstance(veri.get("sonuclar"), dict):
        return kumele(veri["sonuclar"], haric=veri.get("haric"))
    if isinstance(veri, dict) and all(isinstance(v, list) for v in veri.values()):
        return kumele(veri)
    return {"hata": 'beklenen biçim: {"ifade": ["url", …]} ya da {"sonuclar": {…}, "haric": […]}'}
