"""HTML'den SEO için gereken olguları çıkarır (standart kütüphane ile)."""
from __future__ import annotations

import re
from html.parser import HTMLParser

METIN_DISI = {"script", "style", "noscript", "template", "svg"}
CERCEVE = {"nav", "header", "footer", "aside"}
ESKI_ETIKETLER = {"font", "center", "marquee", "blink", "frame", "frameset"}
BOS_ETIKETLER = {"area", "base", "br", "col", "embed", "hr", "img", "input",
                 "link", "meta", "source", "track", "wbr"}
KELIME = re.compile(r"[0-9A-Za-zÇĞİÖŞÜçğıöşüÂÎÛâîû]+(?:['’][0-9A-Za-zÇĞİÖŞÜçğıöşü]+)?")


class _Okuyucu(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.yigin: list[str] = []
        self.o: dict = {
            "doctype": False, "html_lang": None, "titlelar": [], "metalar": [],
            "linkler_rel": [], "basliklar": [], "gorseller": [], "baglantilar": [],
            "jsonld": [], "script_src": [], "stil_dosyalari": [], "iframeler": [],
            "satir_ici_script_bayt": 0, "satir_ici_stil_bayt": 0, "base64_bayt": 0,
            "eski_etiketler": [], "form_alanlari": [], "label_for": [], "main_var": False,
            "video_sayisi": 0, "dugum_sayisi": 0, "base_href": None,
        }
        self._metin: list[str] = []          # görünür metnin tamamı
        self._ana_metin: list[str] = []      # nav / header / footer dışı
        self._yakala: list[dict] = []        # açık title / başlık / a / script kayıtları
        self._bas_bitti = False

    # ---- yardımcılar
    def _icinde(self, kume: set[str]) -> bool:
        return any(e in kume for e in self.yigin)

    def handle_decl(self, decl: str) -> None:
        if decl.lower().startswith("doctype"):
            self.o["doctype"] = True

    def handle_starttag(self, etiket: str, oz: list) -> None:
        a = {k.lower(): (v if v is not None else "") for k, v in oz}
        self.o["dugum_sayisi"] += 1
        basta = "head" in self.yigin and not self._bas_bitti
        if etiket == "html":
            self.o["html_lang"] = a.get("lang") or None
        elif etiket == "body":
            self._bas_bitti = True
        elif etiket == "base" and a.get("href"):
            self.o["base_href"] = a["href"]
        elif etiket == "meta":
            self.o["metalar"].append({
                "ad": (a.get("name") or a.get("property") or a.get("http-equiv") or "").lower(),
                "icerik": a.get("content", ""), "charset": a.get("charset"), "basta": basta})
        elif etiket == "link":
            self.o["linkler_rel"].append({
                "rel": a.get("rel", "").lower().split(), "href": a.get("href", ""),
                "hreflang": a.get("hreflang"), "tip": a.get("type"), "as": a.get("as"),
                "boyutlar": a.get("sizes"), "basta": basta, "oz": a})
            if "stylesheet" in a.get("rel", "").lower():
                self.o["stil_dosyalari"].append(a.get("href", ""))
        elif etiket == "img":
            kaynak = a.get("src", "")
            if kaynak.startswith("data:"):
                self.o["base64_bayt"] += len(kaynak)
            self.o["gorseller"].append({
                "src": kaynak, "alt": a.get("alt"), "width": a.get("width"),
                "height": a.get("height"), "loading": a.get("loading"),
                "fetchpriority": a.get("fetchpriority"), "decoding": a.get("decoding"),
                "srcset": bool(a.get("srcset")), "sizes": bool(a.get("sizes")),
                "tembel_veri": next((a[k] for k in ("data-src", "data-lazy-src", "data-original")
                                     if a.get(k)), None),
                "dekoratif": a.get("role") == "presentation" or a.get("aria-hidden") == "true",
                "cercevede": self._icinde(CERCEVE)})
        elif etiket == "a":
            kayit = {"href": a.get("href"), "rel": a.get("rel", "").lower().split(),
                     "hedef": a.get("target"), "metin": "", "aria": a.get("aria-label", ""),
                     "gorsel_alt": None, "cercevede": self._icinde(CERCEVE), "_tip": "a"}
            self.o["baglantilar"].append(kayit)
            self._yakala.append(kayit)
        elif etiket in ("h1", "h2", "h3", "h4", "h5", "h6"):
            kayit = {"seviye": int(etiket[1]), "metin": "", "cercevede": self._icinde(CERCEVE),
                     "_tip": "h"}
            self.o["basliklar"].append(kayit)
            self._yakala.append(kayit)
        elif etiket == "title" and "svg" not in self.yigin:
            kayit = {"metin": "", "basta": basta, "_tip": "title"}
            self.o["titlelar"].append(kayit)
            self._yakala.append(kayit)
        elif etiket == "script":
            if a.get("src"):
                self.o["script_src"].append({
                    "src": a["src"], "async": "async" in a, "defer": "defer" in a,
                    "modul": a.get("type") == "module", "basta": basta})
            kayit = {"metin": "", "tip": a.get("type", "").lower(), "src": a.get("src"),
                     "_tip": "script"}
            self._yakala.append(kayit)
        elif etiket == "style":
            self._yakala.append({"metin": "", "_tip": "style"})
        elif etiket == "iframe":
            self.o["iframeler"].append(a.get("src", ""))
        elif etiket in ("input", "select", "textarea"):
            if a.get("type", "text").lower() not in ("hidden", "submit", "button", "image", "reset"):
                self.o["form_alanlari"].append({
                    "etiket": etiket, "tip": a.get("type", "text").lower(), "id": a.get("id"),
                    "ad": a.get("name"), "aria": a.get("aria-label") or a.get("aria-labelledby"),
                    "yer_tutucu": a.get("placeholder"), "label_icinde": "label" in self.yigin})
        elif etiket == "label" and a.get("for"):
            self.o["label_for"].append(a["for"])
        elif etiket == "main":
            self.o["main_var"] = True
        elif etiket == "video":
            self.o["video_sayisi"] += 1
        if etiket in ESKI_ETIKETLER:
            self.o["eski_etiketler"].append(etiket)
        # img'nin alt metni, içinde bulunduğu bağlantıya yazılır
        if etiket == "img":
            for k in reversed(self._yakala):
                if k.get("_tip") == "a":
                    k["gorsel_alt"] = (k["gorsel_alt"] or "") + (a.get("alt") or "")
                    break
        if etiket not in BOS_ETIKETLER:
            self.yigin.append(etiket)

    def handle_startendtag(self, etiket: str, oz: list) -> None:
        self.handle_starttag(etiket, oz)
        if etiket not in BOS_ETIKETLER and self.yigin and self.yigin[-1] == etiket:
            self.yigin.pop()

    def handle_endtag(self, etiket: str) -> None:
        if etiket in self.yigin:
            while self.yigin:
                if self.yigin.pop() == etiket:
                    break
        tip = {"a": "a", "title": "title", "script": "script", "style": "style"}.get(
            etiket, "h" if etiket in ("h1", "h2", "h3", "h4", "h5", "h6") else None)
        if tip is None:
            return
        for i in range(len(self._yakala) - 1, -1, -1):
            if self._yakala[i].get("_tip") == tip:
                kayit = self._yakala.pop(i)
                if tip == "script":
                    if kayit["tip"] == "application/ld+json":
                        self.o["jsonld"].append(kayit["metin"])
                    elif not kayit["src"]:
                        self.o["satir_ici_script_bayt"] += len(kayit["metin"].encode())
                elif tip == "style":
                    self.o["satir_ici_stil_bayt"] += len(kayit["metin"].encode())
                break

    def handle_data(self, veri: str) -> None:
        for k in self._yakala:
            k["metin"] += veri
        if self._icinde(METIN_DISI) or "head" in self.yigin and not self._bas_bitti:
            return
        self._metin.append(veri)
        if not self._icinde(CERCEVE):
            self._ana_metin.append(veri)


def _temizle(metin: str) -> str:
    return re.sub(r"\s+", " ", metin).strip()


def oku(html: str) -> dict:
    """HTML metnini olgular sözlüğüne çevirir."""
    okuyucu = _Okuyucu()
    try:
        okuyucu.feed(html)
        okuyucu.close()
    except Exception as e:  # bozuk HTML çözümlemeyi durdurmasın
        okuyucu.o["cozumleme_hatasi"] = f"{type(e).__name__}: {e}"
    o = okuyucu.o
    for grup in ("titlelar", "basliklar", "baglantilar"):
        for kayit in o[grup]:
            kayit.pop("_tip", None)
            kayit["metin"] = _temizle(kayit["metin"])
    tum = _temizle(" ".join(okuyucu._metin))
    ana = _temizle(" ".join(okuyucu._ana_metin))
    o["gorunur_metin"] = tum
    o["ana_metin"] = ana
    o["kelime_sayisi"] = len(KELIME.findall(tum))
    o["ana_kelime_sayisi"] = len(KELIME.findall(ana))
    return o


def meta(o: dict, ad: str) -> list[str]:
    return [m["icerik"] for m in o["metalar"] if m["ad"] == ad.lower()]


def rel(o: dict, deger: str) -> list[dict]:
    return [bag for bag in o["linkler_rel"] if deger in bag["rel"]]
