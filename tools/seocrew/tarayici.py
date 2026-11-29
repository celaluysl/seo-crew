"""Tarayıcıyla denetim: ham / render farkı, mobil görünüm, laboratuvar hız
ölçümü ve ekran görüntüsü. Chromium gerekir (`seo-crew kur`).
"""
from __future__ import annotations

import os
from pathlib import Path

from . import ag, html_oku

GORUNUMLER = {
    "masaustu": {"width": 1366, "height": 768, "mobil": False},
    "mobil": {"width": 375, "height": 667, "mobil": True},
    "mobil-buyuk": {"width": 390, "height": 844, "mobil": True},
}
MOBIL_UA = ("Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/130.0.0.0 Mobile Safari/537.36 seo-crew/1.0")

# Sayfa yüklenmeden önce çalışır: geçmiş çağrılarını, düzen kaymasını ve LCP'yi kaydeder.
ON_BETIK = """
(() => {
  window.__sc = {push: 0, replace: 0, cls: 0, lcp: null, lcpOge: null, uzunGorev: 0};
  for (const ad of ['pushState', 'replaceState']) {
    const asil = history[ad];
    history[ad] = function () { window.__sc[ad === 'pushState' ? 'push' : 'replace']++; return asil.apply(this, arguments); };
  }
  try {
    new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__sc.cls += e.value; })
      .observe({type: 'layout-shift', buffered: true});
    new PerformanceObserver(l => { const e = l.getEntries().pop(); window.__sc.lcp = e.startTime;
      window.__sc.lcpOge = e.element ? (e.element.tagName + (e.url ? ' ' + e.url : '')) : null; })
      .observe({type: 'largest-contentful-paint', buffered: true});
    new PerformanceObserver(l => { window.__sc.uzunGorev += l.getEntries().length; })
      .observe({type: 'longtask', buffered: true});
  } catch (e) {}
})();
"""

MOBIL_OLCUM = """
() => {
  const gen = window.innerWidth, yuk = window.innerHeight;
  const gorunur = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
  const kucuk = [];
  for (const el of document.querySelectorAll('a[href], button, input[type=submit], input[type=button], [role=button]')) {
    if (!gorunur(el)) continue;
    const r = el.getBoundingClientRect();
    if (r.width < 24 || r.height < 24) kucuk.push((el.innerText || el.getAttribute('aria-label') || el.tagName).trim().slice(0, 40) + ' ' + Math.round(r.width) + 'x' + Math.round(r.height));
  }
  const tasan = [];
  for (const el of document.querySelectorAll('h1, h2, h3, p, a, button, li, img, table, iframe')) {
    if (!gorunur(el)) continue;
    const r = el.getBoundingClientRect();
    if (r.right > gen + 1 || el.scrollWidth > el.clientWidth + 1 && getComputedStyle(el).overflow === 'hidden' && el.tagName.match(/^H[1-3]$/))
      tasan.push(el.tagName + ' ' + (el.innerText || el.src || '').trim().slice(0, 40));
  }
  const h1 = document.querySelector('h1');
  const h1r = h1 ? h1.getBoundingClientRect() : null;
  const sabit = [];
  for (const el of document.querySelectorAll('body *')) {
    const s = getComputedStyle(el);
    if ((s.position === 'fixed' || s.position === 'sticky') && gorunur(el)) {
      const r = el.getBoundingClientRect();
      sabit.push({etiket: el.tagName, sinif: (el.className || '').toString().slice(0, 50),
                  ust: Math.round(r.top), yukseklik: Math.round(r.height),
                  ekran_payi: Math.round(100 * (r.width * r.height) / (gen * yuk))});
    }
  }
  const boyutlar = [...document.querySelectorAll('p, li')].filter(gorunur)
    .map(el => parseFloat(getComputedStyle(el).fontSize)).sort((a, b) => a - b);
  return {
    genislik: gen, yukseklik: yuk,
    yatay_tasma: document.documentElement.scrollWidth > gen + 1,
    belge_genisligi: document.documentElement.scrollWidth,
    kucuk_hedef_sayisi: kucuk.length, kucuk_hedef_ornek: kucuk.slice(0, 12),
    tasan_ogeler: tasan.slice(0, 12),
    h1_metni: h1 ? h1.innerText.trim().slice(0, 100) : null,
    h1_ust: h1r ? Math.round(h1r.top) : null, h1_alt: h1r ? Math.round(h1r.bottom) : null,
    h1_ilk_ekranda: h1r ? (h1r.bottom > 0 && h1r.top < yuk) : null,
    sabit_ogeler: sabit.slice(0, 10),
    ortanca_yazi_boyutu: boyutlar.length ? boyutlar[Math.floor(boyutlar.length / 2)] : null,
    kucuk_yazi_orani: boyutlar.length ? Math.round(100 * boyutlar.filter(b => b < 12).length / boyutlar.length) : null,
  };
}
"""


def _tarayici_yolu() -> None:
    if "PLAYWRIGHT_BROWSERS_PATH" not in os.environ:
        kok = Path(os.environ.get("SEO_CREW_EV", Path(__file__).resolve().parent.parent))
        os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(kok / "tarayicilar")


def denetle(url: str, *, cikti_klasoru: str | None = None, ekran_goruntusu: bool = True) -> dict:
    """Sayfayı Chromium'da açar; ham HTML ile karşılaştırır ve mobil ölçüm yapar."""
    try:
        ag.hedefi_dogrula(url)
    except ag.HedefReddedildi as e:
        return {"istenen_url": url, "hata": str(e)}
    _tarayici_yolu()
    try:
        from playwright.sync_api import Error as PwHata, sync_playwright
    except ImportError:
        return {"istenen_url": url, "hata": "Tarayıcı kurulu değil; `seo-crew kur` çalıştırılmalı",
                "olculmeyen": ["render", "mobil", "laboratuvar hız"]}
    ham = ag.getir(url)
    ham_olgu = None
    if not ham.get("hata") and ham.get("govde"):
        ham_metin, _ = ag.metne_cevir(ham["govde"], ham["basliklar"].get("content-type", ""))
        ham_olgu = html_oku.oku(ham_metin)
    sonuc: dict = {"istenen_url": url, "gorunumler": {}, "bulgular": [], "olculmeyen": []}
    klasor = Path(cikti_klasoru) if cikti_klasoru else None
    if klasor:
        klasor.mkdir(parents=True, exist_ok=True)
    try:
        with sync_playwright() as pw:
            tarayici = pw.chromium.launch()
            for ad, g in GORUNUMLER.items():
                baglam = tarayici.new_context(
                    viewport={"width": g["width"], "height": g["height"]},
                    user_agent=MOBIL_UA if g["mobil"] else ag.TARAYICI_UA,
                    is_mobile=g["mobil"], has_touch=g["mobil"], locale="tr-TR")
                baglam.add_init_script(ON_BETIK)
                sayfa = baglam.new_page()
                konsol: list[str] = []
                sayfa.on("console", lambda m: konsol.append(m.text[:200]) if m.type == "error" else None)
                sayfa.on("pageerror", lambda e: konsol.append(str(e)[:200]))
                try:
                    yanit = sayfa.goto(url, wait_until="load", timeout=45000)
                    sayfa.wait_for_timeout(2500)
                except PwHata as e:
                    sonuc["gorunumler"][ad] = {"hata": str(e).split("\n")[0]}
                    baglam.close()
                    continue
                olcum = sayfa.evaluate(MOBIL_OLCUM)
                sc = sayfa.evaluate("() => window.__sc || {}")
                zaman = sayfa.evaluate(
                    "() => { const n = performance.getEntriesByType('navigation')[0]; const f = performance.getEntriesByName('first-contentful-paint')[0];"
                    " return n ? {ttfb: Math.round(n.responseStart), dom: Math.round(n.domContentLoadedEventEnd), yuk: Math.round(n.loadEventEnd), fcp: f ? Math.round(f.startTime) : null} : {}; }")
                kayit = {"durum": yanit.status if yanit else None, "son_url": sayfa.url,
                         "olcum": olcum, "konsol_hatalari": konsol[:10],
                         "lab": {"ttfb_ms": zaman.get("ttfb"), "fcp_ms": zaman.get("fcp"),
                                 "lcp_ms": round(sc["lcp"]) if sc.get("lcp") else None,
                                 "lcp_ogesi": sc.get("lcpOge"), "cls": round(sc.get("cls", 0), 3),
                                 "uzun_gorev": sc.get("uzunGorev"), "yuklenme_ms": zaman.get("yuk")},
                         "gecmis_cagrilari": {"pushState": sc.get("push", 0), "replaceState": sc.get("replace", 0)}}
                if ad == "masaustu":
                    kayit["_render_html"] = sayfa.content()
                if klasor and ekran_goruntusu:
                    yol = klasor / f"ekran-{ad}.png"
                    sayfa.screenshot(path=str(yol), full_page=False)
                    kayit["ekran_goruntusu"] = str(yol)
                sonuc["gorunumler"][ad] = kayit
                baglam.close()
            tarayici.close()
    except Exception as e:  # tarayıcı başlatılamadı
        sonuc["hata"] = f"Tarayıcı çalıştırılamadı: {type(e).__name__}: {str(e).splitlines()[0]}"
        sonuc["olculmeyen"] = ["render", "mobil", "laboratuvar hız"]
        return sonuc

    b = sonuc["bulgular"]

    def ekle(kontrol, onem, kod, mesaj, kanit=None):
        b.append({"kontrol": kontrol, "onem": onem, "kod": kod, "mesaj": mesaj, "kanit": kanit})

    # ---- ham / render karşılaştırması
    masaustu = sonuc["gorunumler"].get("masaustu", {})
    render_html = masaustu.pop("_render_html", None)
    if ham_olgu and render_html:
        r = html_oku.oku(render_html)

        def ilk(o, anahtar):
            return o[anahtar][0]["metin"] if o[anahtar] else ""

        def canon(o):
            return [c["href"] for c in html_oku.rel(o, "canonical")]
        fark = {
            "ham_kelime": ham_olgu["kelime_sayisi"], "render_kelime": r["kelime_sayisi"],
            "ham_metin_karakter": len(ham_olgu["gorunur_metin"]),
            "render_metin_karakter": len(r["gorunur_metin"]),
            "ham_title": ilk(ham_olgu, "titlelar"), "render_title": ilk(r, "titlelar"),
            "ham_canonical": canon(ham_olgu), "render_canonical": canon(r),
            "ham_robots": html_oku.meta(ham_olgu, "robots"), "render_robots": html_oku.meta(r, "robots"),
            "ham_description": html_oku.meta(ham_olgu, "description"),
            "render_description": html_oku.meta(r, "description"),
            "ham_h1": sum(1 for h in ham_olgu["basliklar"] if h["seviye"] == 1),
            "render_h1": sum(1 for h in r["basliklar"] if h["seviye"] == 1),
            "ham_baglanti": len(ham_olgu["baglantilar"]), "render_baglanti": len(r["baglantilar"]),
            "ham_jsonld": len(ham_olgu["jsonld"]), "render_jsonld": len(r["jsonld"]),
        }
        sonuc["ham_render_farki"] = fark
        if fark["ham_metin_karakter"] < 200 and fark["render_metin_karakter"] >= 500 \
                and fark["render_metin_karakter"] >= 3 * max(1, fark["ham_metin_karakter"]):
            ekle("G01.4", "kritik", "icerik_js_bagimli",
                 "Ana içerik ham HTML'de yok, yalnızca JavaScript ile geliyor",
                 {"ham": fark["ham_metin_karakter"], "render": fark["render_metin_karakter"]})
        if masaustu.get("durum") == 200 and fark["render_metin_karakter"] < 500:
            ekle("B13.7", "kritik", "js_yumusak_404",
                 "Sayfa 200 dönüyor ama render sonrası neredeyse boş", fark["render_metin_karakter"])
        if fark["ham_title"] != fark["render_title"]:
            ekle("G02.1", "yuksek", "title_js_degisiyor", "JavaScript title'ı değiştiriyor",
                 [fark["ham_title"], fark["render_title"]])
        if fark["ham_canonical"] and fark["render_canonical"] and \
                fark["ham_canonical"] != fark["render_canonical"]:
            ekle("G03.2", "kritik", "canonical_js_farkli", "Ham ve render canonical farklı",
                 [fark["ham_canonical"], fark["render_canonical"]])
        if "noindex" in " ".join(fark["ham_robots"]).lower() and \
                "noindex" not in " ".join(fark["render_robots"]).lower():
            ekle("G04.1", "kritik", "noindex_js_kaldiriyor",
                 "Ham HTML'de noindex var, JavaScript kaldırıyor; Google yine de uygulayabilir")
        if fark["ham_description"] != fark["render_description"]:
            ekle("G02.3", "orta", "description_js_degisiyor", "JavaScript description'ı değiştiriyor")
        if fark["ham_jsonld"] == 0 and fark["render_jsonld"] > 0:
            ekle("G05.2", "yuksek", "schema_yalnizca_render", "Schema yalnızca JavaScript ile ekleniyor")
        if fark["ham_h1"] != fark["render_h1"]:
            ekle("G11.1", "orta", "h1_sayisi_farki", "Ham ve render H1 sayısı farklı",
                 [fark["ham_h1"], fark["render_h1"]])
    else:
        sonuc["olculmeyen"].append("Ham / render karşılaştırması yapılamadı")
    if masaustu.get("konsol_hatalari"):
        ekle("G06.3", "yuksek", "konsol_hatasi", "Konsolda JavaScript hatası var",
             masaustu["konsol_hatalari"][:5])
    cagri = masaustu.get("gecmis_cagrilari", {})
    if cagri.get("pushState", 0) >= 1:
        ekle("C14.1", "bilgi", "yuklemede_pushstate",
             "Yüklemede history.pushState çağrıldı; geri tuşu davranışı elle kontrol edilmeli", cagri)

    # ---- mobil
    for ad in ("mobil", "mobil-buyuk"):
        g = sonuc["gorunumler"].get(ad, {})
        o = g.get("olcum")
        if not o:
            continue
        etiket = f"{o['genislik']}x{o['yukseklik']}"
        if o["yatay_tasma"]:
            ekle("E02.1", "yuksek", "yatay_tasma",
                 f"{etiket} görünümde yatay kaydırma var (belge {o['belge_genisligi']} px)",
                 o["tasan_ogeler"])
        if o["kucuk_hedef_sayisi"] and ad == "mobil":
            ekle("E03.1", "orta", "kucuk_dokunma_hedefi",
                 f"{o['kucuk_hedef_sayisi']} dokunma hedefi 24 px'ten küçük", o["kucuk_hedef_ornek"])
        if o["h1_metni"] and o["h1_ilk_ekranda"] is False:
            ekle("E09.3", "orta", "h1_ilk_ekranda_degil",
                 f"{etiket} görünümde H1 ilk ekranda değil (üst kenar {o['h1_ust']} px)", o["h1_metni"])
        ust_sabit = max((s["ust"] + s["yukseklik"] for s in o["sabit_ogeler"] if s["ust"] <= 0), default=0)
        if o["h1_metni"] and o["h1_alt"] is not None and o["h1_alt"] <= ust_sabit:
            ekle("E02.4", "yuksek", "h1_kapaniyor",
                 f"{etiket} görünümde H1 sabit üst alanın altında kalıyor", o["h1_metni"])
        buyuk = [s for s in o["sabit_ogeler"] if s["ekran_payi"] >= 30]
        if buyuk and ad == "mobil":
            ekle("E06.1", "orta", "buyuk_sabit_katman",
                 "Ekranın %30'undan fazlasını kaplayan sabit katman var (çerez bandı olabilir)", buyuk)
        if o["ortanca_yazi_boyutu"] and o["ortanca_yazi_boyutu"] < 14 and ad == "mobil":
            ekle("E04.1", "dusuk", "kucuk_yazi", f"Ortanca yazı boyutu {o['ortanca_yazi_boyutu']} px")
    sonuc["not"] = ("Hız değerleri bu bilgisayarda, kısıtlamasız ölçülen laboratuvar değerleridir; "
                    "gerçek kullanıcı verisi değildir.")
    return sonuc
