"""robots.txt ayrıştırma ve Google kurallarına göre eşleştirme.

Kurallar: bota en özgül uyan grup seçilir (gruplar birleştirilmez); en uzun
eşleşen yol kuralı kazanır; eşitlikte Allow kazanır; `*` ve `$` desteklenir.
"""
from __future__ import annotations

import re

BOTLAR = {
    "Googlebot": "arama", "Bingbot": "arama", "Yandex": "arama", "YandexImages": "arama",
    "OAI-SearchBot": "ai-arama", "ChatGPT-User": "ai-arama", "Claude-SearchBot": "ai-arama",
    "Claude-User": "ai-arama", "PerplexityBot": "ai-arama", "Perplexity-User": "ai-arama",
    "DuckAssistBot": "ai-arama", "MistralAI-User": "ai-arama", "Meta-ExternalFetcher": "ai-arama",
    "Applebot": "ai-arama",
    "GPTBot": "ai-egitim", "ClaudeBot": "ai-egitim", "Google-Extended": "ai-egitim",
    "Applebot-Extended": "ai-egitim", "Bytespider": "ai-egitim", "CCBot": "ai-egitim",
    "Meta-ExternalAgent": "ai-egitim", "Amazonbot": "ai-egitim", "cohere-ai": "ai-egitim",
    "Diffbot": "ai-egitim",
}


def ayristir(metin: str) -> dict:
    """robots.txt metnini gruplara, sitemap satırlarına ve diğer satırlara ayırır."""
    gruplar: list[dict] = []
    sitemapler: list[str] = []
    diger: list[str] = []
    taninmayan: list[str] = []
    simdiki: dict | None = None
    kural_basladi = False
    for ham in metin.splitlines():
        satir = ham.split("#", 1)[0].strip()
        if not satir:
            continue
        if ":" not in satir:
            taninmayan.append(ham.strip()[:120])
            continue
        alan, deger = (x.strip() for x in satir.split(":", 1))
        alan = alan.lower()
        if alan == "user-agent":
            if simdiki is None or kural_basladi:
                simdiki = {"botlar": [], "kurallar": []}
                gruplar.append(simdiki)
                kural_basladi = False
            simdiki["botlar"].append(deger.lower())
        elif alan in ("allow", "disallow"):
            if simdiki is None:
                taninmayan.append(ham.strip()[:120])
                continue
            kural_basladi = True
            if deger or alan == "allow":
                simdiki["kurallar"].append((alan, deger))
        elif alan == "sitemap":
            sitemapler.append(deger)
        elif alan in ("crawl-delay", "clean-param", "host", "content-signal", "license", "noindex"):
            diger.append(f"{alan}: {deger}")
            if simdiki is not None:
                kural_basladi = True
        else:
            taninmayan.append(ham.strip()[:120])
    return {"gruplar": gruplar, "sitemapler": sitemapler, "diger": diger, "taninmayan": taninmayan}


def _grup_sec(gruplar: list[dict], bot: str) -> dict | None:
    bot = bot.lower()
    en_iyi, en_uzun = None, -1
    for g in gruplar:
        for ad in g["botlar"]:
            if ad == "*":
                if en_uzun < 0:
                    en_iyi, en_uzun = g, 0
            elif bot.startswith(ad) or ad in bot:
                if len(ad) > en_uzun:
                    en_iyi, en_uzun = g, len(ad)
    return en_iyi


def _desen(yol: str) -> re.Pattern:
    sonda = yol.endswith("$")
    govde = yol[:-1] if sonda else yol
    ifade = "".join(".*" if c == "*" else re.escape(c) for c in govde)
    return re.compile("^" + ifade + ("$" if sonda else ""))


def izin(ayrik: dict, bot: str, yol: str) -> dict:
    """Bir botun bir yola erişip erişemediğini ve eşleşen kuralı döndürür."""
    grup = _grup_sec(ayrik["gruplar"], bot)
    if grup is None:
        return {"izinli": True, "kural": None, "grup": None}
    en_iyi: tuple[int, str, str] | None = None
    for tur, desen in grup["kurallar"]:
        if not desen:
            continue
        if _desen(desen).match(yol):
            aday = (len(desen), tur, desen)
            if en_iyi is None or aday[0] > en_iyi[0] or (aday[0] == en_iyi[0] and tur == "allow"):
                en_iyi = aday
    if en_iyi is None:
        return {"izinli": True, "kural": None, "grup": grup["botlar"]}
    return {"izinli": en_iyi[1] == "allow", "kural": f"{en_iyi[1].capitalize()}: {en_iyi[2]}",
            "grup": grup["botlar"]}


def matris(ayrik: dict, yollar: list[str], botlar: dict[str, str] | None = None) -> list[dict]:
    """Her yol × bot için erişim tablosu."""
    satirlar = []
    for yol in yollar:
        for bot, tur in (botlar or BOTLAR).items():
            sonuc = izin(ayrik, bot, yol)
            satirlar.append({"yol": yol, "bot": bot, "tur": tur, **sonuc})
    return satirlar
