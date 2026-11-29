"""seo-crew ölçüm araçları: komut satırı girişi.

    seo-crew kur                     ortamı ve Chromium'u kur
    seo-crew durum                   kurulum durumunu göster
    seo-crew sayfa <url>             tek sayfa denetimi
    seo-crew site <url>              site geneli denetim
    seo-crew tarayici <url>          render, mobil görünüm, laboratuvar hız
    seo-crew hiz <url>               PageSpeed Insights (saha + laboratuvar)
    seo-crew robots <url> <yol>...   robots.txt yol × bot tablosu

Çıktı JSON'dur. `--cikti dosya.json` ile dosyaya yazılır.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.parse


def _url(deger: str) -> str:
    return deger if deger.startswith(("http://", "https://")) else "https://" + deger


def main(argumanlar: list[str] | None = None) -> int:
    ayristirici = argparse.ArgumentParser(prog="seo-crew", description="seo-crew ölçüm araçları")
    alt = ayristirici.add_subparsers(dest="komut", required=True)
    alt.add_parser("kur", help="ortamı ve Chromium'u kur")
    alt.add_parser("durum", help="kurulum durumunu göster")
    for ad, yardim in (("sayfa", "tek sayfa denetimi"), ("site", "site geneli denetim"),
                       ("tarayici", "render ve mobil denetim"), ("hiz", "PageSpeed Insights")):
        k = alt.add_parser(ad, help=yardim)
        k.add_argument("url")
        k.add_argument("--cikti", help="JSON'un yazılacağı dosya")
        if ad == "sayfa":
            k.add_argument("--googlebot", action="store_true", help="Googlebot kullanıcı ajanıyla çek")
            k.add_argument("--baglanti-yokla", type=int, default=60,
                           help="durumu yoklanacak iç bağlantı sayısı (0 = yoklama)")
        if ad == "site":
            k.add_argument("--azami-alt-sitemap", type=int, default=30)
        if ad == "tarayici":
            k.add_argument("--klasor", help="ekran görüntülerinin kaydedileceği klasör")
        if ad == "hiz":
            k.add_argument("--cihaz", choices=("mobile", "desktop"), default="mobile")
    r = alt.add_parser("robots", help="robots.txt yol × bot tablosu")
    r.add_argument("url")
    r.add_argument("yollar", nargs="+")
    r.add_argument("--cikti")
    a = ayristirici.parse_args(argumanlar)

    if a.komut == "kur":
        from . import kurulum
        return kurulum.kur()
    if a.komut == "durum":
        from . import kurulum
        d = kurulum.durum()
        print(json.dumps(d, ensure_ascii=False, indent=2))
        return 0 if d["hazir"] else 1

    url = _url(a.url)
    if a.komut == "sayfa":
        from . import sayfa
        sonuc = sayfa.denetle(url, googlebot=a.googlebot, baglanti_yokla=a.baglanti_yokla)
    elif a.komut == "site":
        from . import site
        sonuc = site.denetle(url, azami_alt_sitemap=a.azami_alt_sitemap)
    elif a.komut == "tarayici":
        from . import tarayici
        sonuc = tarayici.denetle(url, cikti_klasoru=a.klasor)
    elif a.komut == "hiz":
        from . import hiz
        sonuc = hiz.olc(url, cihaz=a.cihaz)
    else:
        from . import ag, robots
        p = urllib.parse.urlsplit(url)
        y = ag.getir(f"{p.scheme}://{p.netloc}/robots.txt")
        if y.get("hata") or y.get("durum") != 200:
            sonuc = {"hata": f"robots.txt alınamadı ({y.get('durum') or y.get('hata')})"}
        else:
            metin, _ = ag.metne_cevir(y["govde"], y["basliklar"].get("content-type", ""))
            sonuc = {"tablo": robots.matris(robots.ayristir(metin), a.yollar)}
    metin = json.dumps(sonuc, ensure_ascii=False, indent=2, default=str)
    if getattr(a, "cikti", None):
        with open(a.cikti, "w", encoding="utf-8") as dosya:
            dosya.write(metin)
        ozet = {k: sonuc.get(k) for k in ("son_url", "durum", "hata", "ozet") if sonuc.get(k) is not None}
        print(json.dumps({"yazildi": a.cikti, **ozet}, ensure_ascii=False))
    else:
        print(metin)
    return 1 if sonuc.get("hata") else 0


if __name__ == "__main__":
    sys.exit(main())
