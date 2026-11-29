"""Google PageSpeed Insights ile hız ölçümü: gerçek kullanıcı (saha) verisi ve
laboratuvar değerleri. Anahtar isteğe bağlıdır: SEO_CREW_GOOGLE_ANAHTARI.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request

UC = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"
ESIKLER = {  # (iyi, kötü)
    "LARGEST_CONTENTFUL_PAINT_MS": (2500, 4000),
    "INTERACTION_TO_NEXT_PAINT": (200, 500),
    "CUMULATIVE_LAYOUT_SHIFT_SCORE": (10, 25),  # API yüzle çarpılmış verir
    "FIRST_CONTENTFUL_PAINT_MS": (1800, 3000),
    "EXPERIMENTAL_TIME_TO_FIRST_BYTE": (800, 1800),
}
ADLAR = {"LARGEST_CONTENTFUL_PAINT_MS": "LCP", "INTERACTION_TO_NEXT_PAINT": "INP",
         "CUMULATIVE_LAYOUT_SHIFT_SCORE": "CLS", "FIRST_CONTENTFUL_PAINT_MS": "FCP",
         "EXPERIMENTAL_TIME_TO_FIRST_BYTE": "TTFB"}


def _saha(blok: dict | None) -> dict | None:
    if not blok or not blok.get("metrics"):
        return None
    cikti = {}
    for anahtar, ad in ADLAR.items():
        m = blok["metrics"].get(anahtar)
        if not m:
            continue
        deger = m.get("percentile")
        iyi, kotu = ESIKLER[anahtar]
        cikti[ad] = {"p75": deger / 100 if ad == "CLS" else deger,
                     "durum": "iyi" if deger <= iyi else "kötü" if deger > kotu else "geliştirilmeli"}
    return cikti or None


def olc(url: str, *, cihaz: str = "mobile") -> dict:
    """PSI çağrısı yapar. Saha verisi yoksa bunu açıkça belirtir."""
    parametre = {"url": url, "strategy": cihaz, "category": "performance", "locale": "tr"}
    anahtar = os.environ.get("SEO_CREW_GOOGLE_ANAHTARI")
    if anahtar:
        parametre["key"] = anahtar
    try:
        with urllib.request.urlopen(UC + "?" + urllib.parse.urlencode(parametre), timeout=90) as y:
            veri = json.load(y)
    except urllib.error.HTTPError as e:
        neden = "kota aşıldı; SEO_CREW_GOOGLE_ANAHTARI tanımlanmalı" if e.code == 429 else f"HTTP {e.code}"
        return {"url": url, "cihaz": cihaz, "hata": f"PageSpeed alınamadı: {neden}",
                "olculmeyen": ["saha hız verisi", "Lighthouse"]}
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
        return {"url": url, "cihaz": cihaz, "hata": f"PageSpeed alınamadı: {e}",
                "olculmeyen": ["saha hız verisi", "Lighthouse"]}
    sayfa_saha = _saha(veri.get("loadingExperience"))
    kaynak = "sayfa"
    if veri.get("loadingExperience", {}).get("origin_fallback") or not sayfa_saha:
        kaynak = "alan adı" if _saha(veri.get("originLoadingExperience")) else None
    saha = sayfa_saha if kaynak == "sayfa" else _saha(veri.get("originLoadingExperience"))
    lh = veri.get("lighthouseResult", {})
    denetimler = lh.get("audits", {})

    def sayi(kimlik):
        return denetimler.get(kimlik, {}).get("numericValue")
    lab = {"performans_puani": round(100 * lh["categories"]["performance"]["score"])
           if lh.get("categories", {}).get("performance", {}).get("score") is not None else None,
           "lcp_ms": sayi("largest-contentful-paint"), "fcp_ms": sayi("first-contentful-paint"),
           "cls": sayi("cumulative-layout-shift"), "tbt_ms": sayi("total-blocking-time"),
           "sunucu_yaniti_ms": sayi("server-response-time"),
           "lcp_ogesi": (denetimler.get("largest-contentful-paint-element", {}).get("details", {})
                         .get("items", [{}])[0].get("items", [{}])[0].get("node", {}).get("snippet"))
           if denetimler.get("largest-contentful-paint-element", {}).get("details") else None}
    firsatlar = []
    for kimlik in ("render-blocking-resources", "unused-javascript", "unused-css-rules",
                   "modern-image-formats", "uses-optimized-images", "uses-responsive-images",
                   "offscreen-images", "duplicated-javascript", "legacy-javascript",
                   "font-display", "third-party-summary", "uses-long-cache-ttl", "uses-text-compression"):
        d = denetimler.get(kimlik)
        if d and d.get("score") is not None and d["score"] < 0.9:
            firsatlar.append({"kimlik": kimlik, "baslik": d.get("title"), "deger": d.get("displayValue")})
    return {"url": url, "cihaz": cihaz, "saha_kaynagi": kaynak or "veri yok", "saha": saha,
            "laboratuvar": lab, "firsatlar": firsatlar,
            "not": "Saha = gerçek Chrome kullanıcıları (75. yüzdelik). Laboratuvar = tek seferlik simülasyon."}
