"""Herkese açık harita sayfasından işletme profili okuma (Chromium ile).

Oturum açmaz, hesap kullanmaz, bot denetimini aşmaya çalışmaz. Engel çıkarsa
ölçümü bırakır ve nedenini `olculmeyen` içinde bildirir. Harita sayfası kişiye,
konuma ve zamana göre değişir; her sonuç erişim tarihi ve okunan örneklem
sayısıyla birlikte döner. Yorumcu adları ve profil fotoğrafları kaydedilmez:
çıktıya alınmaz, yorum ekran görüntüsünde maskelenir (maskelenemezse görüntü
kaydedilmez).

Eşleşme kuralı (`eslesme`): aranan ifade ile bulunan adın en az bir ortak
kelimesi (3+ harf) olmalı ve ya adın kelimelerinin %60'ı aramada geçmeli
(`ad_orani`) ya da aramanın kelimelerinin %60'ı ad + adreste geçmeli
(`sorgu_orani`). Uzun adlarda `ad_orani` düşük kalır; `sorgu_orani` bunu dengeler.
"""
from __future__ import annotations

import datetime
import re
import urllib.parse
from pathlib import Path

from . import ag, nap
from .tarayici import _tarayici_yolu

ARAMA_ADRESI = "https://www.google.com/maps/search/?api=1&hl=tr&gl=tr&query="
IZINLI_HOSTLAR = re.compile(r"(^|\.)google\.[a-z.]+$|^maps\.app\.goo\.gl$|^goo\.gl$|^g\.page$|^g\.co$")
ARAC_HOSTLARI = re.compile(
    r"(instagram\.com|facebook\.com|linktr\.ee|bio\.link|wa\.me|whatsapp\.com|t\.me|tiktok\.com|"
    r"youtube\.com|x\.com|twitter\.com|linkedin\.com|beacons\.ai|taplink\.cc|bit\.ly|tinyurl\.com)$", re.I)

PROFIL_OKU = r"""
() => {
  const ana = document.querySelector('[role=main]') || document.body;
  const oz = (sec, ad) => { const e = ana.querySelector(sec); return e ? e.getAttribute(ad) : null; };
  const metin = sec => { const e = ana.querySelector(sec); return e ? e.innerText.trim() : null; };
  const hepsi = (sec, f) => [...ana.querySelectorAll(sec)].map(f).filter(Boolean);
  const h1 = ana.querySelector('h1');
  const site = ana.querySelector("a[data-item-id='authority']");
  const tel = ana.querySelector("[data-item-id^='phone:tel:']");
  const gunler = /^(Pazartesi|Salı|Çarşamba|Perşembe|Cuma|Cumartesi|Pazar),/;
  const govde = ana.innerText || '';
  const sahip = hepsi("[data-item-id*='merchant'], a[href*='business.google.com'], button, a", e => {
    const t = ((e.getAttribute('aria-label') || '') + ' ' + (e.innerText || '')).trim();
    return /sahibi misiniz|işletmeyi sahiplen|sahiplenin|Own this business|Claim this business/i.test(t) ? t.slice(0, 80) : null; });
  return {
    ad: h1 ? h1.innerText.trim() : null,
    ana_etiketi: ana.getAttribute('aria-label'),
    puan: oz("span[role=img][aria-label*='yıldız']", 'aria-label'),
    yorum_sayisi: oz("span[role=img][aria-label$='yorum'], span[aria-label$=' yorum']", 'aria-label'),
    kategori: metin("button[jsaction*='category']"),
    adres: oz("[data-item-id='address']", 'aria-label'),
    telefon_kimligi: tel ? tel.getAttribute('data-item-id') : null,
    telefon_etiketi: tel ? tel.getAttribute('aria-label') : null,
    site_href: site ? site.href : null,
    site_etiketi: site ? site.getAttribute('aria-label') : null,
    arti_kod: oz("[data-item-id='oloc']", 'aria-label'),
    saat_satirlari: hepsi('button[aria-label], td[aria-label], tr[aria-label]', e => {
      const a = e.getAttribute('aria-label'); return gunler.test(a) ? a : null; }),
    saat_ozeti: hepsi("[aria-label*='saatleri'], [data-item-id='oh']", e => e.innerText.trim().slice(0, 120))[0] || null,
    sekmeler: hepsi('button[role=tab]', e => e.innerText.trim()),
    oge_kimlikleri: hepsi('[data-item-id]', e => e.getAttribute('data-item-id').slice(0, 60)),
    ozellikler: hepsi('span[role=img][data-tooltip]', e => e.getAttribute('data-tooltip')).slice(0, 12),
    sahiplenme_baglantisi: sahip.slice(0, 3),
    kalici_kapali: /Kalıcı olarak kapalı|Permanently closed/i.test(govde),
    gecici_kapali: /Geçici olarak kapalı|Temporarily closed/i.test(govde),
    uyari_metinleri: (govde.match(/[^\n]*(yorum[^\n]{0,60}(devre dışı|kapatıl|duraklat|kaldırıldı|kabul edilmiyor)|sahte yorum|şüpheli yorum)[^\n]*/gi) || []).slice(0, 4),
    fotograf_etiketleri: hepsi('button[aria-label], a[aria-label]', e => {
      const a = e.getAttribute('aria-label'); return /\d[\d.]*\s+fotoğraf|Tüm fotoğraf|Fotoğrafları gör/i.test(a) && !/kullanıcının/.test(a) ? a.slice(0, 80) : null; }).slice(0, 5),
    fotograf_sayaci: (govde.split('\n').map(s => s.trim()).find(s => /^\d[\d.]*\s+fotoğraf$/i.test(s)) || null),
    isletmeden: (govde.match(/(?:İşletmeden|İşletme sahibinden)[\s\S]{0,900}/) || [null])[0],
    guncelleme_izi: (govde.match(/[^\n]*[Gg]üncelleme[^\n]*\n[^\n]{0,160}/g) || []).slice(0, 3),
    hizmet_bolgesi: (govde.match(/Hizmet bölge[^\n]*\n?[^\n]{0,200}/) || [null])[0],
    oturum_istegi: /Oturum açın/.test(document.body.innerText || ''),
    sinirli_gorunum: /sınırlı görünüm/i.test(document.body.innerText || ''),
    metin_uzunlugu: govde.length,
  };
}
"""

YORUM_OKU = r"""
() => {
  const gorulen = new Set();
  const sonuc = [];
  for (const k of document.querySelectorAll('div[data-review-id]')) {
    const kimlik = k.getAttribute('data-review-id');
    if (gorulen.has(kimlik) || !k.getAttribute('aria-label')) continue;
    gorulen.add(kimlik);
    const yildiz = k.querySelector("span[role=img][aria-label*='yıldız']");
    // simge yazı tipindeki özel karakterler (beğen, paylaş simgeleri) metinden ayıklanır
    const satirlar = (k.innerText || '').split('\n').map(s => s.replace(/[\uE000-\uF8FF]/g, ' ').replace(/\s+/g, ' ').trim()).filter(Boolean);
    const tarih = satirlar.find(s => /(önce|dün|bugün)$/i.test(s) && s.length < 40) || null;
    const iTarih = tarih ? satirlar.indexOf(tarih) : 1;
    const yanitBas = satirlar.findIndex(s => /^(Sahibinden yanıt|İşletme sahibinin yanıtı|Sahibin yanıtı|Yanıt:)/i.test(s) || /sahibinden yanıt/i.test(s));
    const cop = /^(Beğen|Paylaş|Diğer|Daha fazla göster|YENİ|\+\d+|\d+:\d+|Orijinali göster.*|Google tarafından çevrildi.*)$/i;
    const govdeSatirlari = satirlar.slice(iTarih + 1, yanitBas === -1 ? undefined : yanitBas).filter(s => !cop.test(s));
    // sondaki çıplak sayı beğeni sayacıdır, yorumun parçası değildir
    while (govdeSatirlari.length && /^\d{1,5}$/.test(govdeSatirlari[govdeSatirlari.length - 1])) govdeSatirlari.pop();
    const govde = govdeSatirlari.join(' ').replace(/…\s*Diğer$/, '…').trim();
    const yanit = yanitBas === -1 ? null : satirlar.slice(yanitBas + 1).filter(s => !cop.test(s)).join(' ');
    sonuc.push({
      yildiz: yildiz ? parseInt(yildiz.getAttribute('aria-label')) : null,
      tarih_metni: tarih,
      metin: govde.slice(0, 600), metin_uzunlugu: govde.length, kirpilmis: /…$/.test(govde),
      yanit_var: yanitBas !== -1,
      yanit_tarihi: yanitBas === -1 ? null : ((satirlar[yanitBas].match(/(\d+\s+\S+\s+önce|bir\s+\S+\s+önce)/i) || [null])[0]
        || (satirlar[yanitBas + 1] && /önce$/.test(satirlar[yanitBas + 1]) ? satirlar[yanitBas + 1] : null)),
      yanit_metni: yanit ? yanit.slice(0, 400) : null,
    });
  }
  return sonuc;
}
"""

LISTE_OKU = r"""
() => {
  const besleme = document.querySelector('[role=feed]');
  if (!besleme) return null;
  return [...besleme.querySelectorAll('[role=article]')].map(k => {
    const bag = k.querySelector("a[href*='/maps/place/']");
    const satirlar = (k.innerText || '').split('\n').map(s => s.trim()).filter(Boolean);
    const puan = satirlar.find(s => /^\d[,.]\d\s*\(/.test(s)) || null;
    const iPuan = puan ? satirlar.indexOf(puan) : -1;
    const site = k.querySelector("a[data-value='Web sitesi'], a[aria-label*='web sitesi' i]");
    return {
      ad: (bag && bag.getAttribute('aria-label')) || k.getAttribute('aria-label') || satirlar[0] || null,
      baglanti: bag ? bag.href : null,
      sponsorlu: satirlar.includes('Sponsorlu'),
      puan_satiri: puan,
      satirlar: satirlar.slice(0, 10),
      yorumsuz: satirlar.includes('Yorum yok'),
      site: site ? site.href : null,
    };
  });
}
"""


def _sayi(metin: str | None) -> int | None:
    m = re.search(r"\d[\d.]*", metin or "")
    return int(m.group(0).replace(".", "")) if m else None


def _puan(metin: str | None) -> float | None:
    m = re.search(r"(\d)[,.](\d)", metin or "")
    return float(f"{m.group(1)}.{m.group(2)}") if m else None


def _gun_once(metin: str | None) -> int | None:
    """"3 ay önce" → yaklaşık gün sayısı. Harita göreli tarih gösterir; sonuç yaklaşıktır."""
    if not metin:
        return None
    m = nap.tr_kucuk(metin)
    if "bugün" in m:
        return 0
    if "dün" in m:
        return 1
    k = re.search(r"(\d+|bir)\s+(dakika|saat|gün|hafta|ay|yıl)", m)
    if not k:
        return None
    adet = 1 if k.group(1) == "bir" else int(k.group(1))
    return round(adet * {"dakika": 0, "saat": 0, "gün": 1, "hafta": 7, "ay": 30, "yıl": 365}[k.group(2)])


def _site_coz(href: str | None) -> str | None:
    if not href:
        return None
    p = urllib.parse.urlsplit(href)
    if (p.hostname or "").endswith("google.com") and p.path == "/url":
        q = urllib.parse.parse_qs(p.query).get("q")
        return q[0] if q else href
    return href


def _hedef_adresi(hedef: str) -> tuple[str | None, str | None]:
    """Bağlantıysa yalnızca harita hostlarına izin verir; değilse arama adresi kurar."""
    if re.match(r"^https?://", hedef, re.I):
        host = (urllib.parse.urlsplit(hedef).hostname or "").lower()
        if not IZINLI_HOSTLAR.search(host):
            return None, f"Bu bağlantı bir harita profili bağlantısı değil: {host}"
        return hedef, None
    return ARAMA_ADRESI + urllib.parse.quote(hedef), None


def _engel(sayfa) -> str | None:
    """Bot denetimi ya da oturum zorunluluğu varsa nedenini döndürür; aşmaya çalışmaz."""
    adres = sayfa.url
    if "/sorry/" in adres or "recaptcha" in adres:
        return "Harita servisi bot denetimi gösterdi; ölçüm bırakıldı"
    if "accounts.google." in adres:
        return "Harita servisi oturum açma sayfasına yönlendirdi; oturum açılmaz"
    try:
        if sayfa.locator("iframe[src*='recaptcha'], #captcha-form").count():
            return "Sayfada doğrulama (CAPTCHA) çıktı; ölçüm bırakıldı"
    except Exception:
        pass
    return None


def _cerez_reddet(sayfa) -> bool:
    """Çerez onayı ekranında reddetme seçeneğini seçer."""
    if "consent." not in sayfa.url:
        return False
    for ad in ("Tümünü reddet", "Reject all", "Alle ablehnen"):
        try:
            dugme = sayfa.get_by_role("button", name=ad)
            if dugme.count():
                dugme.first.click()
                sayfa.wait_for_timeout(4000)
                return True
        except Exception:
            continue
    return False


def _ac(sayfa, adres: str) -> str | None:
    sayfa.goto(adres, wait_until="domcontentloaded", timeout=45000)
    sayfa.wait_for_timeout(3500)
    _cerez_reddet(sayfa)
    engel = _engel(sayfa)
    if engel:
        return engel
    try:
        sayfa.wait_for_selector("[role=main] h1, [role=feed]", timeout=15000)
    except Exception:
        pass
    sayfa.wait_for_timeout(2000)
    return _engel(sayfa)


_ADRES_GIBI = re.compile(r"\d|\b(?:Cd|Cad|Sk|Sok|Mah|Mh|Blv|Bulv|No|Kat|Plaza|Blok|Apt|Sit)\b\.?", re.I)
_DURUM_SATIRI = re.compile(r"Açık|Kapalı|Kapanış|Açılış|24 saat|Yakında", re.I)
_LISTE_COPU = {"Sponsorlu", "Yorum yok", "Web sitesi", "Yol tarifi", "Yol Tarifi", "Paylaş", "Kaydet", "Ara"}


def _liste_satiri(k: dict) -> dict:
    """Arama sonucundaki bir kartın satırlarını alanlara ayırır.

    Kart düzeni değişkendir: puan satırı olmayabilir, kategori yazılmamış olabilir. Bu yüzden
    alanlar satır sırasına göre değil içeriğine göre atanır.
    """
    satirlar = [s for s in (k.get("satirlar") or []) if s and s != k.get("ad") and s not in _LISTE_COPU
                and s != k.get("puan_satiri")]
    kategori = adres = durum = telefon = None
    for s in satirlar:
        for parca in (p.strip() for p in re.split(r"[·⋅]", s)):
            if not parca:
                continue
            tel = nap.telefon_coz(parca) if re.fullmatch(r"[\d\s()+-]{7,}", parca) else None
            if tel and tel["ulusal"]:
                telefon = telefon or parca
            elif _DURUM_SATIRI.search(parca):
                durum = durum or parca
            elif _ADRES_GIBI.search(parca):
                adres = adres or parca
            elif re.fullmatch(r"[₺$€]{1,4}|\d[,.]\d", parca):
                continue
            elif kategori is None and adres is None and durum is None and len(parca) <= 60:
                kategori = parca
    return {"kategori": kategori, "adres_ozeti": adres, "durum": durum, "telefon": telefon}


def _liste(sayfa, azami: int) -> list[dict] | None:
    ham = sayfa.evaluate(LISTE_OKU)
    if ham is None:
        return None
    sonuc = []
    for k in ham:
        alanlar = _liste_satiri(k)
        sayim = re.search(r"\(([\d.]+)\)", k["puan_satiri"] or "")
        adres_kaydi = bool(re.search(r"\b(?:No|Cd|Cad|Sk|Sok|Mah|Blv)\b[.:]?", k["ad"] or "") and re.search(r"\d", k["ad"] or ""))
        if adres_kaydi:
            # sonuç bir işletme değil, adres kaydıdır: adı adresin kendisidir
            alanlar = {**alanlar, "kategori": None,
                       "adres_ozeti": ", ".join(p for p in (k["ad"], alanlar["kategori"], alanlar["adres_ozeti"]) if p)}
        sonuc.append({
            "adres_kaydi": adres_kaydi,
            "sira": len(sonuc) + 1, "ad": k["ad"], "sponsorlu": k["sponsorlu"],
            "puan": _puan(k["puan_satiri"]), "yorum_sayisi": _sayi(sayim.group(1)) if sayim else (0 if k["yorumsuz"] else None),
            "kategori": alanlar["kategori"], "adres_ozeti": alanlar["adres_ozeti"],
            "durum": alanlar["durum"], "telefon": alanlar["telefon"],
            "site": _site_coz(k["site"]), "baglanti": k["baglanti"],
        })
        if len(sonuc) >= azami:
            break
    return sonuc


def _kisa_ad(metin: str | None) -> str:
    """Dosya adı için kısa, güvenli ad (ekran görüntüleri birbirinin üzerine yazmasın diye)."""
    if metin and re.match(r"^https?://", metin, re.I):
        p = urllib.parse.urlsplit(metin)
        metin = urllib.parse.unquote(p.path.split("/place/")[-1].split("/")[0] or p.netloc)
    return re.sub(r"[^0-9a-z]+", "-", nap.katla(metin or "kayit")).strip("-")[:40] or "kayit"


def _sorgu_turu(hedef: str) -> str:
    """Aramanın neyle yapıldığını ayırır: baglanti / telefon / adres / ad."""
    if re.match(r"^https?://", hedef, re.I):
        return "baglanti"
    rakam = re.sub(r"\D", "", hedef)
    harf = re.sub(r"[^A-Za-zÇĞİÖŞÜçğıöşü]", "", hedef)
    if len(rakam) >= 7 and len(harf) <= 3:
        return "telefon"
    if re.search(r"\bNo\s*[:.]?\s*\d|\b\d{5}\b", hedef, re.I) or \
            (nap._ADRES_BELIRTEC.search(hedef) and re.search(r"\d", hedef)):
        return "adres"
    return "ad"


# Oturum açmamış ziyaretçiye çoğu zaman gösterilmeyen alanlar: boş gelmeleri "girilmemiş" demek değildir.
SINIRLI_ALANLAR = ("isletmeden", "fotograf_etiketleri", "ozellikler", "guncelleme_izi", "hizmet_bolgesi")
ANA_ALANLAR = ("ad", "kategori", "adres", "telefon", "site", "saatler", "puan", "yorum_sayisi")

# Yorum ekran görüntüsünde maskelenen öğeler: yorumcunun adı, profil bağlantısı ve fotoğrafı.
YORUMCU_MASKESI = ("button[data-href*='/contrib/'], a[href*='/contrib/'], [data-review-id] img, "
                   "[data-review-id] button[aria-label*='fotoğraf' i]")


def _aday_oku(sayfa) -> dict:
    """Arama doğrudan tek bir kayıt açtıysa o kaydı aday satırı olarak okur (profil bulgusu üretmez)."""
    ham = sayfa.evaluate(PROFIL_OKU)
    return {"sira": 1, "ad": ham["ad"], "sponsorlu": False, "puan": _puan(ham["puan"]),
            "yorum_sayisi": _sayi(ham["yorum_sayisi"]), "kategori": ham["kategori"],
            "adres_ozeti": re.sub(r"^Adres:\s*", "", ham["adres"] or "").strip() or None, "durum": None,
            "telefon": re.sub(r"^Telefon:\s*", "", ham["telefon_etiketi"] or "").strip() or None,
            "site": _site_coz(ham["site_href"]), "baglanti": sayfa.url.split("?")[0], "tek_sonuc": True}


def _profil_oku(sayfa, sonuc: dict, klasor: Path | None, yorum: bool, ek: str = "kayit") -> None:
    b = sonuc["bulgular"]

    def ekle(kontrol, onem, kod, mesaj, kanit=None):
        b.append({"kontrol": kontrol, "onem": onem, "kod": kod, "mesaj": mesaj, "kanit": kanit})

    ham = sayfa.evaluate(PROFIL_OKU)
    adres = re.sub(r"^Adres:\s*", "", ham["adres"] or "").strip() or None
    tel_ham = (ham["telefon_kimligi"] or "").split("tel:")[-1] or None
    tel = nap.telefon_coz(tel_ham)
    site = _site_coz(ham["site_href"])
    saatler = nap.saatler_metin(ham["saat_satirlari"])
    konum = re.search(r"!3d(-?\d+\.\d+)!4d(-?\d+\.\d+)", sayfa.url)
    kimlik = re.search(r"!1s(0x[0-9a-f]+:0x[0-9a-f]+)", sayfa.url)
    ad = ham["ad"]
    harfler = re.sub(r"[^A-Za-zÇĞİÖŞÜçğıöşü]", "", ad or "")
    tel_gorunen = re.sub(r"^Telefon:\s*", "", ham["telefon_etiketi"] or "").strip() or None
    o = {
        "ad": ad, "kategori": ham["kategori"], "adres": adres,
        # "telefon": profilde yazıldığı gibi; "telefon_duzenli": tek biçime indirilmiş hâli
        "telefon": tel_gorunen or tel["gorunen"], "telefon_duzenli": tel["gorunen"],
        "telefon_e164": tel["e164"], "telefon_sinifi": tel["sinif"] if tel_ham else None,
        "site": site, "saatler": saatler or None, "saat_ozeti": ham["saat_ozeti"],
        "puan": _puan(ham["puan"]), "yorum_sayisi": _sayi(ham["yorum_sayisi"]),
        "arti_kod": re.sub(r"^Plus code:\s*", "", ham["arti_kod"] or "") or None,
        "enlem": float(konum.group(1)) if konum else None, "boylam": float(konum.group(2)) if konum else None,
        "yer_kimligi": kimlik.group(1) if kimlik else None, "profil_adresi": sayfa.url.split("?")[0],
        "sekmeler": ham["sekmeler"], "ozellikler": ham["ozellikler"],
        "sahiplenme_baglantisi": ham["sahiplenme_baglantisi"],
        "kalici_kapali": ham["kalici_kapali"], "gecici_kapali": ham["gecici_kapali"],
        "uyari_metinleri": ham["uyari_metinleri"],
        "fotograf_etiketleri": ham["fotograf_etiketleri"] or ([ham["fotograf_sayaci"]] if ham["fotograf_sayaci"] else []),
        "isletmeden": ham["isletmeden"], "guncelleme_izi": ham["guncelleme_izi"],
        "hizmet_bolgesi": ham["hizmet_bolgesi"],
        "ad_isaretleri": {
            "tamami_buyuk_harf": bool(len(harfler) > 6 and harfler == nap.tr_buyuk(harfler)),
            "ayrac_var": bool(re.search(r"[|•–—:]| - |, ", ad or "")),
            "ayractan_sonrasi": (re.split(r"\s*[|•–—:]\s*|\s+-\s+|,\s+", ad or "", maxsplit=1) + [None])[1],
            "telefon_ya_da_adres_var": bool(re.search(r"\d{3}\s?\d{2}\s?\d{2}|www\.|\.com", ad or "")),
            "kelime_sayisi": len((ad or "").split()),
        },
    }
    sonuc["olgular"]["profil"] = o
    bos = lambda d: d in (None, [], {}, "")
    panel_okundu = bool(ad) and bool(ham["oge_kimlikleri"])
    sinirli = bool(ham["sinirli_gorunum"])
    # alan_durumu: "okundu" · "görünmüyor" (panel okundu, alan yok: girilmemiş olabilir) ·
    #              "okunamadı" (panel ya da bu alan okunamadı) · "belirsiz" (oturumsuz görünümde gösterilmiyor olabilir)
    durum = {alan: "okundu" if not bos(o[alan]) else ("görünmüyor" if panel_okundu else "okunamadı") for alan in ANA_ALANLAR}
    for alan in SINIRLI_ALANLAR:
        durum[alan] = "okundu" if not bos(o[alan]) else ("okunamadı" if sinirli or not panel_okundu else "belirsiz")
    sonuc["alan_durumu"] = durum
    okunamayan = [alan for alan in ANA_ALANLAR if bos(o[alan])]       # aşağıdaki bulgular için: değeri gelmeyen ana alanlar
    sonuc["okunamayan_alanlar"] = [alan for alan, d in durum.items() if d == "okunamadı"]
    sonuc["belirsiz_alanlar"] = [alan for alan, d in durum.items() if d == "belirsiz"]
    sonuc["sinirli_gorunum"] = sinirli
    if klasor:
        # panel kendi içinde kayar; sahiplenme bağlantısı gibi alttaki öğeler de görünsün diye pencere uzatılır
        yol = klasor / f"harita-{ek}-profil.png"
        try:
            sayfa.set_viewport_size({"width": 1366, "height": 2600})
            sayfa.wait_for_timeout(1200)
            # genel bakışta da yorum kartı görünebilir: yorumcu adı ve fotoğrafı burada da maskelenir
            yorum_karti = sayfa.locator("[data-review-id]").count()
            maske = sayfa.locator(YORUMCU_MASKESI)
            if yorum_karti and not maske.count():
                sonuc["olculmeyen"].append("Profil ekran görüntüsü kaydedilmedi: yorumcu adları maskelenemedi")
            else:
                sayfa.screenshot(path=str(yol), mask=[maske], mask_color="#808080")
                sonuc["ekran_goruntuleri"].append(str(yol))
        except Exception as e:
            sonuc["olculmeyen"].append(f"Profil ekran görüntüsü alınamadı: {type(e).__name__}")
        finally:
            sayfa.set_viewport_size({"width": 1366, "height": 900})
            sayfa.wait_for_timeout(400)

    # ---- profil bulguları (alan okunamadıysa "yok" değil "okunamadı / girilmemiş olabilir" denir)
    if o["sahiplenme_baglantisi"]:
        ekle("B02", "kritik", "sahiplenilmemis", "Profilde sahiplenme bağlantısı görünüyor: profil sahiplenilmemiş",
             o["sahiplenme_baglantisi"])
    if o["kalici_kapali"]:
        ekle("B10", "kritik", "kalici_kapali", "Profil 'kalıcı olarak kapalı' görünüyor")
    if o["gecici_kapali"]:
        ekle("B10", "kritik", "gecici_kapali", "Profil 'geçici olarak kapalı' görünüyor")
    if o["uyari_metinleri"]:
        ekle("E15", "kritik", "yorum_kisitlamasi_izi", "Profilde yorumlarla ilgili uyarı metni var; elle doğrulanmalı",
             o["uyari_metinleri"])
    isaret = o["ad_isaretleri"]
    if isaret["tamami_buyuk_harf"] or isaret["ayrac_var"] or isaret["telefon_ya_da_adres_var"]:
        ekle("B04", "yuksek", "ad_kurali_isareti",
             "Profil adında kural dışı olabilecek biçim var (tamamı büyük harf / ayraçla eklenmiş ifade / iletişim bilgisi); "
             "tabela ve siteyle karşılaştırılmalı. Tek başına çalışan uzmanda 'Marka: Ad Soyad' biçimi kurala uygundur (B13)",
             {"ad": ad, **isaret})
    if "kategori" in okunamayan:
        sonuc["olculmeyen"].append("Ana kategori okunamadı")
    if "saatler" in okunamayan:
        ekle("C03", "yuksek", "saat_gorunmuyor",
             "Profilde çalışma saatleri görünmüyor (girilmemiş olabilir; yalnızca randevuyla çalışan işletmede olağandır)")
    if "telefon" in okunamayan:
        ekle("C06", "yuksek", "telefon_gorunmuyor", "Profilde telefon görünmüyor")
    elif o["telefon_sinifi"] == "ucretli":
        ekle("C06", "yuksek", "ucretli_numara", "Profildeki numara ücretli hat", o["telefon"])
    elif o["telefon_sinifi"] in ("444", "0850"):
        ekle("C06", "yuksek", "merkezi_numara",
             "Birincil numara 444 / 0850; yerel sabit ya da cep hattı birincil, bu numara ek numara olmalı", o["telefon"])
    if "site" in okunamayan:
        ekle("C07", "yuksek", "site_baglantisi_yok", "Profilde web sitesi bağlantısı görünmüyor")
    else:
        host = (urllib.parse.urlsplit(site).hostname or "").lower().removeprefix("www.")
        if host.endswith("business.site"):
            ekle("C08", "yuksek", "eski_google_sitesi", "Web sitesi bağlantısı kapatılmış business.site adresine gidiyor", site)
        elif ARAC_HOSTLARI.search(host):
            ekle("C07", "yuksek", "site_sosyal_medya",
                 "Web sitesi bağlantısı işletmenin kendi sitesine değil, sosyal medya / bağlantı toplama sayfasına gidiyor", site)
        if "utm_" not in site:
            ekle("C09", "orta", "utm_yok", "Web sitesi bağlantısında kaynak etiketi (UTM) yok", site)
        try:
            ag.hedefi_dogrula(site)
            yanit = ag.getir(site)
            o["site_durumu"] = {"durum": yanit.get("durum"), "son_url": yanit.get("son_url"),
                                "adim": yanit.get("adim_sayisi"), "hata": yanit.get("hata")}
            if yanit.get("hata") or (yanit.get("durum") or 0) >= 400:
                ekle("C07", "yuksek", "site_baglantisi_bozuk", "Profildeki web sitesi bağlantısı açılmıyor",
                     o["site_durumu"])
            elif (yanit.get("adim_sayisi") or 0) >= 1 and yanit.get("son_url"):
                ekle("C07", "dusuk", "site_baglantisi_yonleniyor",
                     f"Profildeki web sitesi bağlantısı {yanit.get('adim_sayisi')} yönlendirmeyle açılıyor; "
                     "profile sitenin son adresi yazılmalı", {"profildeki": site, "son_adres": yanit.get("son_url")})
        except ag.HedefReddedildi as e:
            o["site_durumu"] = {"hata": str(e)}
    if o["yorum_sayisi"] is None and o["puan"] is None:
        sonuc["olculmeyen"].append("Puan ve yorum sayısı okunamadı (hiç yorum olmayabilir)")

    # ---- "Hakkında" sekmesi: açıklama ve özellikler
    try:
        hakkinda = sayfa.locator("button[role=tab][aria-label*='hakkında' i]")
        if hakkinda.count():
            hakkinda.first.click()
            sayfa.wait_for_timeout(2500)
            metin = sayfa.evaluate("() => { const a = document.querySelector('[role=main]'); return a ? a.innerText : ''; }")
            ilk = metin.find("Hakkında")
            o["hakkinda_metni"] = re.sub(r"\n{2,}", "\n", metin[ilk if ilk > -1 else 0:])[:3000]
            if re.search(r"sınırlı görünüm", metin, re.I) and not sonuc["sinirli_gorunum"]:
                sonuc["sinirli_gorunum"] = True
                for alan in SINIRLI_ALANLAR:
                    if sonuc["alan_durumu"][alan] == "belirsiz":
                        sonuc["alan_durumu"][alan] = "okunamadı"
                sonuc["okunamayan_alanlar"] = [a for a, d in sonuc["alan_durumu"].items() if d == "okunamadı"]
                sonuc["belirsiz_alanlar"] = [a for a, d in sonuc["alan_durumu"].items() if d == "belirsiz"]
            if sonuc["sinirli_gorunum"]:
                sonuc["sinirli_gorunum_notu"] = ("Harita servisi oturum açmamış ziyaretçiye sınırlı görünüm sunuyor; "
                                                 "özellikler, fotoğraflar ve yorumların tamamı görünmez")
    except Exception:
        sonuc["olculmeyen"].append("'Hakkında' sekmesi okunamadı")
    if not yorum:
        return
    # ---- yorumlar (oturum açmadan görülebilen örneklem)
    try:
        sekme = sayfa.locator("button[role=tab][aria-label*='yorum' i]")
        if not sekme.count():
            sonuc["olculmeyen"].append("Yorumlar sekmesi bulunamadı; yorum örneklemi okunmadı")
            return
        sekme.first.click()
        sayfa.wait_for_timeout(3500)
        onceki = -1
        for _ in range(6):
            sayi = sayfa.locator("div[data-review-id][aria-label]").count()
            if sayi == onceki:
                break
            onceki = sayi
            sayfa.evaluate("() => { const k = document.querySelectorAll('div[data-review-id]'); if (k.length) k[k.length - 1].scrollIntoView(); }")
            sayfa.wait_for_timeout(1500)
        for dugme in sayfa.locator("button[aria-label='Daha fazla göster'], button[jsaction*='expandReview']").all()[:20]:
            try:
                dugme.click(timeout=1500)
            except Exception:
                pass
        sayfa.wait_for_timeout(600)
        yorumlar = sayfa.evaluate(YORUM_OKU)
    except Exception as e:
        sonuc["olculmeyen"].append(f"Yorum örneklemi okunamadı: {type(e).__name__}")
        return
    for y in yorumlar:
        y["yaklasik_gun"] = _gun_once(y["tarih_metni"])
    okunan = len(yorumlar)
    if klasor and okunan:
        # yorumcu adı ve fotoğrafı maskelenir; maskelenecek öğe bulunamazsa görüntü hiç kaydedilmez
        maske = sayfa.locator(YORUMCU_MASKESI)
        try:
            adet = maske.count()
        except Exception:
            adet = 0
        if adet >= okunan:
            yol = klasor / f"harita-{ek}-yorumlar.png"
            sayfa.screenshot(path=str(yol), mask=[maske], mask_color="#808080")
            sonuc["ekran_goruntuleri"].append(str(yol))
            sonuc["yorum_goruntusu"] = f"yorumcu adı ve fotoğrafı maskelendi ({adet} öğe)"
        else:
            sonuc["yorum_goruntusu"] = "kaydedilmedi: yorumcu adları maskelenemedi"
    yanitli = sum(1 for y in yorumlar if y["yanit_var"])
    olumsuz = [y for y in yorumlar if (y["yildiz"] or 5) <= 3]
    gunler = [y["yaklasik_gun"] for y in yorumlar if y["yaklasik_gun"] is not None]
    sonuc["olgular"]["yorumlar"] = {
        "toplam": o["yorum_sayisi"], "okunan": okunan,
        "not": "Oturum açmadan görülebilen örneklem; sıralama harita servisinin varsayılanıdır (en yeni değil, 'en alakalı')",
        "oturum_duvari": bool(o["yorum_sayisi"] and okunan < min(o["yorum_sayisi"], 20)),
        "yanitlanan": yanitli, "olumsuz": len(olumsuz), "olumsuz_yanitlanan": sum(1 for y in olumsuz if y["yanit_var"]),
        "yildiz_dagilimi": {str(n): sum(1 for y in yorumlar if y["yildiz"] == n) for n in range(5, 0, -1)},
        "en_yeni_yaklasik_gun": min(gunler) if gunler else None,
        "metinsiz": sum(1 for y in yorumlar if not y["metin_uzunlugu"]),
        "ornek": yorumlar,
    }
    if okunan == 0 and (o["yorum_sayisi"] or 0) > 0:
        sonuc["olculmeyen"].append("Yorumlar okunamadı (oturum istenmiş ya da sayfa yapısı değişmiş olabilir)")
    elif okunan:
        if yanitli == 0:
            ekle("E04", "yuksek", "yanit_yok", f"Okunan {okunan} yorumun hiçbirinde sahip yanıtı yok",
                 {"okunan": okunan, "toplam": o["yorum_sayisi"]})
        elif yanitli < okunan:
            ekle("E04", "bilgi", "yanit_orani", f"Okunan {okunan} yorumun {yanitli} tanesi yanıtlanmış",
                 {"okunan": okunan, "toplam": o["yorum_sayisi"]})
        if gunler and min(gunler) > 90:
            ekle("E03", "yuksek", "yorum_bayat",
                 f"Okunan örneklemdeki en yeni yorum yaklaşık {min(gunler)} gün önce; örneklem en yeniye göre sıralı olmadığından elle doğrulanmalı",
                 {"okunan": okunan})


def _eslesme(sorgu: str, ad: str | None, ek: str | None = "") -> dict:
    """Aranan ifade ile bulunan işletme adının ne kadar örtüştüğünü ölçer."""
    parca = lambda m: {p for p in re.sub(r"[^0-9a-z]+", " ", nap.katla(m or "")).split() if len(p) >= 3}
    s, a, e = parca(sorgu), parca(ad), parca(ek)
    ad_orani = len(a & s) / len(a) if a else 0.0
    sorgu_orani = len(s & (a | e)) / len(s) if s else 0.0
    return {"ad_orani": round(ad_orani, 2), "sorgu_orani": round(sorgu_orani, 2),
            "uygun": bool(a & s) and (ad_orani >= 0.6 or sorgu_orani >= 0.6),
            "kural": "en az bir ortak kelime ve (ad_orani ≥ 0,6 ya da sorgu_orani ≥ 0,6)"}


YANDEX_OKU = r"""
() => {
  const m = ad => { const e = document.querySelector(`[itemprop='${ad}']`); return e ? (e.getAttribute('content') || e.innerText || '').trim() : null; };
  const h1 = document.querySelector('h1');
  const site = document.querySelector("a.business-urls-view__link, [class*='business-urls-view'] a[href^='http']");
  const sahip = document.querySelector("[class*='business-ownership']");
  const govde = document.body.innerText || '';
  return {
    ad: h1 ? h1.innerText.trim() : null, adres: m('address'), telefon: m('telephone'),
    puan: m('ratingValue'), puan_sayisi: m('ratingCount'), yorum_sayisi: m('reviewCount'),
    saatler: [...document.querySelectorAll("[itemprop='openingHours']")].map(e => e.getAttribute('content')).filter(Boolean),
    kategoriler: [...document.querySelectorAll("[class*='business-categories-view__category']")].map(e => e.innerText.trim()).slice(0, 5),
    site: site ? site.href : null,
    sahiplik_metni: sahip ? sahip.innerText.trim().slice(0, 80) : null,
    dogrulanmis_rozet: !!document.querySelector("[class*='verified']"),
    kapali: /Artık çalışmıyor|Kalıcı olarak kapalı|Geçici olarak kapalı/i.test(govde),
    yorum_yok: /Henüz hiç yorum yok|Henüz yorum yok/i.test(govde),
    saat_yok: /Çalışma saatleri belirtilmedi/i.test(govde),
    telefon_gizli: /Telefonu göster/i.test(govde),
    liste: [...document.querySelectorAll("[class*='search-snippet-view__body'], li[class*='search-snippet']")].slice(0, 8)
      .map(e => (e.innerText || '').split('\n').filter(Boolean).slice(0, 3).join(' · ')),
  };
}
"""

APPLE_OKU = r"""
() => {
  const tel = document.querySelector("a[href^='tel:']");
  const dis = [...document.querySelectorAll("a[href^='http']")].map(a => a.href)
    .filter(u => !/apple\.com|mzstatic|tripadvisor|foursquare|wikipedia|yelp\.|apple-mapkit/i.test(u));
  const adres = document.querySelector("[class*='place-address'], [class*='sc-address']");
  return { baslik: document.title, telefon: tel ? tel.getAttribute('href').slice(4) : null, site: dis[0] || null,
           adres_metni: adres ? adres.innerText.replace(/\s+/g, ' ').trim() : null };
}
"""


def _diger_platformlar(baglam, sorgu: str, klasor: Path | None, ek: str = "kayit") -> tuple[dict, list[str]]:
    """Aynı aramayı Yandex ve Apple haritalarının açık sayfalarında yapar (F01, F02)."""
    sonuc: dict = {}
    olculmeyen: list[str] = []
    sayfa = baglam.new_page()
    # ---- Yandex
    try:
        sayfa.goto("https://yandex.com.tr/harita/?text=" + urllib.parse.quote(sorgu), wait_until="domcontentloaded", timeout=45000)
        sayfa.wait_for_timeout(7000)
        if "captcha" in sayfa.url.lower():
            olculmeyen.append("Yandex Haritalar doğrulama (CAPTCHA) gösterdi; ölçüm bırakıldı")
        elif "/org/" in sayfa.url:
            y = sayfa.evaluate(YANDEX_OKU)
            tel = nap.telefon_coz(y["telefon"])
            eslesme = _eslesme(sorgu, y["ad"], y["adres"])
            yorum_sayisi = _sayi(y["yorum_sayisi"])
            sonuc["yandex"] = {
                "bulundu": eslesme["uygun"], "acilan_kayit": None if eslesme["uygun"] else y["ad"],
                "ad": y["ad"], "adres": y["adres"], "telefon": y["telefon"], "telefon_duzenli": tel["gorunen"],
                "telefon_gizli": y["telefon_gizli"],
                "site": y["site"], "puan": _puan(y["puan"]), "puan_sayisi": _sayi(y["puan_sayisi"]),
                "yorum_sayisi": 0 if (yorum_sayisi is None and y["yorum_yok"]) else yorum_sayisi,
                "kategoriler": y["kategoriler"], "saatler_ham": y["saatler"], "saat_girilmemis": bool(y["saat_yok"] or not y["saatler"]),
                "sahiplik_metni": y["sahiplik_metni"], "dogrulanmis_rozet": y["dogrulanmis_rozet"], "kapali": y["kapali"],
                "kayit_adresi": sayfa.url.split("?")[0], "eslesme": eslesme,
            }
            if klasor:
                sayfa.screenshot(path=str(klasor / f"harita-{ek}-yandex.png"))
        else:
            y = sayfa.evaluate(YANDEX_OKU)
            sonuc["yandex"] = {"bulundu": False, "adaylar": y["liste"],
                               "not": "Tek bir kayıt açılmadı; adaylar elle kontrol edilmeli"}
    except Exception as e:
        olculmeyen.append(f"Yandex Haritalar okunamadı: {type(e).__name__}")
    # ---- Apple
    try:
        sayfa.goto("https://maps.apple.com/search?query=" + urllib.parse.quote(sorgu), wait_until="domcontentloaded", timeout=45000)
        sayfa.wait_for_timeout(7000)
        p = urllib.parse.urlsplit(sayfa.url)
        if p.path.startswith("/place"):
            a = sayfa.evaluate(APPLE_OKU)
            q = urllib.parse.parse_qs(p.query)
            ad = (q.get("name") or [a["baslik"].split(",")[0]])[0].strip()
            adres = (q.get("address") or [a["adres_metni"]])[0]
            tel = nap.telefon_coz(a["telefon"])
            eslesme = _eslesme(sorgu, ad, adres)
            sonuc["apple"] = {"bulundu": eslesme["uygun"], "acilan_kayit": None if eslesme["uygun"] else ad,
                              "ad": ad, "adres": adres, "telefon": a["telefon"], "telefon_duzenli": tel["gorunen"],
                              "site": a["site"], "koordinat": (q.get("coordinate") or [None])[0],
                              "kayit_adresi": sayfa.url, "eslesme": eslesme}
            if klasor:
                sayfa.screenshot(path=str(klasor / f"harita-{ek}-apple.png"))
        else:
            sonuc["apple"] = {"bulundu": False, "not": "Tek bir kayıt açılmadı; elle kontrol edilmeli",
                              "sayfa_basligi": sayfa.title()[:120]}
    except Exception as e:
        olculmeyen.append(f"Apple Haritalar okunamadı: {type(e).__name__}")
    sayfa.close()
    return sonuc, olculmeyen


def _platform_bulgulari(diger: dict, bulgular: list) -> None:
    """Yandex (F01) ve Apple (F02) kayıtları için bulgu üretir. Hepsi elle doğrulanır."""
    def ekle(kontrol, onem, kod, mesaj, kanit=None):
        bulgular.append({"kontrol": kontrol, "onem": onem, "kod": kod, "mesaj": mesaj, "kanit": kanit})

    y = diger.get("yandex")
    if y and not y.get("bulundu"):
        ekle("F01", "yuksek", "yandex_kaydi_bulunamadi",
             "Yandex Haritalar'da adı örtüşen kayıt bulunamadı; elle doğrula",
             {"acilan_kayit": y.get("acilan_kayit"), "adaylar": y.get("adaylar")})
    elif y:
        if re.search(r"sahibi misiniz|sizin mi|size mi ait", y.get("sahiplik_metni") or "", re.I):
            ekle("F01", "yuksek", "yandex_sahiplenilmemis",
                 "Yandex kaydında sahiplenme bağlantısı görünüyor: kayıt sahiplenilmemiş olabilir; elle doğrula",
                 y.get("sahiplik_metni"))
        if y.get("saat_girilmemis"):
            ekle("F01", "orta", "yandex_saat_yok", "Yandex kaydında çalışma saatleri girilmemiş")
        if y.get("kapali"):
            ekle("F01", "yuksek", "yandex_kapali", "Yandex kaydı kapalı görünüyor")
    a = diger.get("apple")
    if a and not a.get("bulundu"):
        ekle("F02", "yuksek", "apple_kaydi_bulunamadi",
             "Apple Haritalar'da adı örtüşen kayıt bulunamadı; elle doğrula",
             {"acilan_kayit": a.get("acilan_kayit"), "sayfa_basligi": a.get("sayfa_basligi")})


def _baslat():
    _tarayici_yolu()
    from playwright.sync_api import sync_playwright
    return sync_playwright


def denetle(hedef: str | None = None, *, aramalar: list[str] | None = None, cikti_klasoru: str | None = None,
            yorum: bool = True, azami_sonuc: int = 10, platformlar: bool = False) -> dict:
    """Bir işletmenin açık harita profilini ve / veya arama sonuçlarının anlık görünümünü okur.

    hedef: "işletme adı + ilçe" araması ya da profil bağlantısı (verilmezse yalnızca aramalar çalışır).
    aramalar: harita kutusu anlık görünümü alınacak sorgular ("hizmet + ilçe").
    platformlar: True ise aynı işletme Yandex ve Apple haritalarının açık sayfalarında da aranır.
    """
    simdi = datetime.datetime.now().astimezone()
    sonuc: dict = {
        "hedef": hedef, "erisim_tarihi": simdi.strftime("%Y-%m-%d %H:%M %z"),
        "yontem": "Herkese açık harita sayfası, oturum açılmadan, Türkçe arayüz",
        "olgular": {}, "bulgular": [], "olculmeyen": [], "ekran_goruntuleri": [],
        "not": "Harita sonuçları arayanın konumuna, cihazına ve zamana göre değişir. Bu bir anlık görünümdür, "
               "sıralama ölçümü değildir.",
    }
    klasor = Path(cikti_klasoru) if cikti_klasoru else None
    if klasor:
        klasor.mkdir(parents=True, exist_ok=True)
    try:
        sync_playwright = _baslat()
    except ImportError:
        sonuc["hata"] = "Tarayıcı kurulu değil; `seo-crew kur` çalıştırılmalı"
        sonuc["olculmeyen"] = ["harita profili", "harita araması"]
        return sonuc
    try:
        with sync_playwright() as pw:
            tarayici = pw.chromium.launch()
            baglam = tarayici.new_context(viewport={"width": 1366, "height": 900}, user_agent=ag.TARAYICI_UA,
                                          locale="tr-TR", timezone_id="Europe/Istanbul")
            sayfa = baglam.new_page()
            tur = _sorgu_turu(hedef) if hedef else None
            ek = _kisa_ad(hedef)
            if hedef:
                sonuc["sorgu_turu"] = tur
                sonuc["olgular"]["adaylar"] = []
                adres, hata = _hedef_adresi(hedef)
                if hata:
                    sonuc["hata"] = hata
                else:
                    engel = _ac(sayfa, adres)
                    if engel:
                        sonuc["olculmeyen"].append(engel)
                    elif tur in ("telefon", "adres"):
                        # Telefon ya da adresle arama kopya / eski kayıt taraması içindir (B09, B10, D13):
                        # yalnızca aday listesi döner; açılan kayıt hedef işletme sayılmaz, profil bulgusu üretilmez.
                        adaylar = _liste(sayfa, azami_sonuc)
                        if adaylar is None and sayfa.locator("[role=main] h1").count():
                            adaylar = [_aday_oku(sayfa)]
                        sonuc["olgular"]["adaylar"] = adaylar or []
                        sonuc["secim"] = (f"{tur.capitalize()} araması: yalnızca aday listesi döndürüldü. Açılan kayıt hedef "
                                          "işletme olmayabilir (ör. adres aramasında bina kaydı); profil bulgusu üretilmedi.")
                        if klasor:
                            yol = klasor / f"harita-{ek}-adaylar.png"
                            sayfa.screenshot(path=str(yol))
                            sonuc["ekran_goruntuleri"].append(str(yol))
                    else:
                        adaylar = _liste(sayfa, azami_sonuc)
                        if adaylar is not None:
                            organik = [a for a in adaylar if not a["sponsorlu"] and a["baglanti"]
                                       and _eslesme(hedef, a["ad"], a["adres_ozeti"])["uygun"]]
                            sonuc["olgular"]["adaylar"] = adaylar
                            if not organik:
                                sonuc["bulgular"].append({"kontrol": "B01", "onem": "kritik", "kod": "profil_bulunamadi",
                                                          "mesaj": "Bu aramayla adı örtüşen bir harita profili bulunamadı; dönen sonuçlar 'adaylar' listesinde",
                                                          "kanit": hedef})
                            else:
                                sonuc["secim"] = ("Arama birden çok sonuç döndürdü; adı örtüşen ilk reklamsız sonuç açıldı. "
                                                  "Doğru işletme olduğu adaylar listesinden doğrulanmalı (B09: kopya profil olabilir).")
                                engel = _ac(sayfa, organik[0]["baglanti"])
                                if engel:
                                    sonuc["olculmeyen"].append(engel)
                                else:
                                    _profil_oku(sayfa, sonuc, klasor, yorum, ek)
                        elif sayfa.locator("[role=main] h1").count():
                            aday = _aday_oku(sayfa)
                            if tur == "ad" and not _eslesme(hedef, aday["ad"], aday["adres_ozeti"])["uygun"]:
                                # arama, adı örtüşmeyen tek bir kayıt açtı: hedef işletme sayılmaz, profil okunmaz
                                sonuc["olgular"]["adaylar"] = [aday]
                                sonuc["secim"] = "Arama adı örtüşmeyen tek bir kayıt açtı; hedef işletme sayılmadı."
                                sonuc["bulgular"].append({"kontrol": "B01", "onem": "kritik", "kod": "profil_bulunamadi",
                                                          "mesaj": "Bu aramayla adı örtüşen bir harita profili bulunamadı; açılan kayıt 'adaylar' listesinde",
                                                          "kanit": {"aranan": hedef, "acilan": aday["ad"]}})
                            else:
                                sonuc["secim"] = ("Bağlantı doğrudan bu profili açtı." if tur == "baglanti" else
                                                  "Arama tek sonuç döndürdü; doğrudan o profil açıldı.")
                                _profil_oku(sayfa, sonuc, klasor, yorum, ek)
                        else:
                            sonuc["bulgular"].append({"kontrol": "B01", "onem": "kritik", "kod": "profil_bulunamadi",
                                                      "mesaj": "Bu aramayla harita profili bulunamadı ya da sayfa okunamadı",
                                                      "kanit": hedef})
            if platformlar and hedef and tur in ("ad", "baglanti"):
                pr = sonuc["olgular"].get("profil")
                sorgu = hedef if tur == "ad" else (pr or {}).get("ad")
                if sorgu:
                    diger, eksik = _diger_platformlar(baglam, sorgu, klasor, ek)
                    sonuc["olgular"]["diger_platformlar"] = diger
                    sonuc["olculmeyen"] += eksik
                    _platform_bulgulari(diger, sonuc["bulgular"])
                else:
                    sonuc["olculmeyen"].append("Diğer harita platformları aranmadı: işletme adı okunamadı")
            elif platformlar and hedef:
                sonuc["olculmeyen"].append("Diğer harita platformları aranmadı: telefon / adres araması yalnızca aday listesi verir")
            if aramalar:
                sonuc["olgular"]["aramalar"] = []
                for i, sorgu in enumerate(aramalar[:5], 1):
                    kayit: dict = {"sorgu": sorgu}
                    engel = _ac(sayfa, ARAMA_ADRESI + urllib.parse.quote(sorgu))
                    if engel:
                        kayit["olculmedi"] = engel
                        sonuc["olculmeyen"].append(f"Arama okunamadı ({sorgu}): {engel}")
                    else:
                        liste = _liste(sayfa, azami_sonuc)
                        if liste is None:
                            tek = sayfa.locator("[role=main] h1")
                            kayit["tek_sonuc"] = tek.first.inner_text().strip() if tek.count() else None
                            kayit["sonuclar"] = []
                        else:
                            kayit["sonuclar"] = liste
                            kayit["sponsorlu_sayisi"] = sum(1 for s in liste if s["sponsorlu"])
                        if klasor:
                            yol = klasor / f"harita-arama-{i}-{_kisa_ad(sorgu)}.png"
                            sayfa.screenshot(path=str(yol))
                            sonuc["ekran_goruntuleri"].append(str(yol))
                    sonuc["olgular"]["aramalar"].append(kayit)
            baglam.close()
            tarayici.close()
    except Exception as e:
        sonuc["hata"] = f"Tarayıcı çalıştırılamadı: {type(e).__name__}: {str(e).splitlines()[0]}"
        sonuc["olculmeyen"].append("harita ölçümü tamamlanamadı")
    profil = sonuc["olgular"].get("profil")
    # nap.tablo / `seo-crew nap --kaynaklar` için hazır kayıtlar
    kayitlar: dict = {}
    if profil:
        if hedef and sonuc.get("sorgu_turu") == "ad":
            profil["eslesme"] = _eslesme(hedef, profil["ad"], profil["adres"])
            if not profil["eslesme"]["uygun"]:
                sonuc["bulgular"].append({"kontrol": "B01", "onem": "yuksek", "kod": "ad_ortusmuyor",
                                          "mesaj": "Açılan profilin adı aranan ifadeyle zayıf örtüşüyor; doğru işletme olduğu elle doğrulanmalı",
                                          "kanit": {"aranan": hedef, "bulunan": profil["ad"]}})
        kayitlar["Google"] = {"ad": profil["ad"], "adres": profil["adres"], "telefon": profil["telefon"],
                              "site": profil["site"], "saatler": profil["saatler"]}
    for ad, etiket in (("yandex", "Yandex"), ("apple", "Apple")):
        k = sonuc["olgular"].get("diger_platformlar", {}).get(ad)
        if k and k.get("bulundu"):
            kayitlar[etiket] = {"ad": k["ad"], "adres": k["adres"], "telefon": k["telefon"], "site": k["site"]}
    sonuc["kaynak_kayitlari"] = kayitlar
    yor = sonuc["olgular"].get("yorumlar") or {}
    sonuc["ozet"] = {"profil_okundu": bool(profil), "okunan_yorum": yor.get("okunan"),
                     "toplam_yorum": (profil or {}).get("yorum_sayisi"),
                     "arama": len(sonuc["olgular"].get("aramalar", [])), "bulgu": len(sonuc["bulgular"])}
    return sonuc
