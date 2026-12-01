"""seo-crew ölçüm araçları: komut satırı girişi.

    seo-crew kur                        ortamı ve Chromium'u kur
    seo-crew durum                      kurulum durumunu göster

  Site ve sayfa (seo-teknik)
    seo-crew sayfa <url>                tek sayfa denetimi
    seo-crew site <url>                 site geneli denetim
    seo-crew tarayici <url>             render, mobil görünüm, laboratuvar hız
    seo-crew hiz <url>                  PageSpeed Insights (saha + laboratuvar)
    seo-crew robots <url> <yol>...      robots.txt yol × bot tablosu

  İçerik (seo-icerik)
    seo-crew metin <url|dosya>          ana içerik ölçümü, okunabilirlik, ifade yerleşimi

  Yazım (seo-yazar)
    seo-crew taslak <taslak.html>       taslak brife, izinli etiketlere ve yazım kurallarına uyuyor mu

  Planlama (seo-strateji)
    seo-crew gsc <dışa-aktarım.csv>     Search Console dışa aktarımından fırsatlar ve sayfa karar girdileri
    seo-crew kume <sonuclar.json>       arama sonucu örtüşmesine göre kümeleme

  Yerel (seo-yerel)
    seo-crew harita ["ad ilçe"|link]    açık harita profili, yorum örneklemi, harita araması
    seo-crew nap <site-url>             ad-adres-telefon çıkarımı ve tutarlılık tablosu

  Yapay zekâ aramaları (seo-ai-arama)
    seo-crew yz-erisim <site> [url...]  motor başına erişim kararı
    seo-crew yz-olgu <url...> --olgu x  bilgi kartındaki olgular sayfalarda metin olarak var mı
    seo-crew yz-sor <motor> "<soru>"    bir motora giriş yapmadan soru sor
    seo-crew yz-etiket <olcum.csv>      elle toplanmış yanıtı etiketleyip ölçüme ekle
    seo-crew yz-ozet <olcum.csv>        denemeleri tablolara topla

Çıktı JSON'dur. `--cikti dosya.json` ile dosyaya yazılır.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.parse


def _url(deger: str) -> str:
    return deger if deger.startswith(("http://", "https://")) else "https://" + deger


def _url_ya_da_dosya(deger: str) -> str:
    if os.path.exists(deger) or deger.startswith(("http://", "https://")):
        return deger
    return "https://" + deger


def _ayristirici() -> argparse.ArgumentParser:
    ayristirici = argparse.ArgumentParser(prog="seo-crew", description="seo-crew ölçüm araçları")
    alt = ayristirici.add_subparsers(dest="komut", required=True)
    alt.add_parser("kur", help="ortamı ve Chromium'u kur")
    alt.add_parser("durum", help="kurulum durumunu göster")

    def ekle(ad: str, yardim: str) -> argparse.ArgumentParser:
        k = alt.add_parser(ad, help=yardim)
        k.add_argument("--cikti", help="JSON'un yazılacağı dosya")
        return k

    for ad, yardim in (("sayfa", "tek sayfa denetimi"), ("site", "site geneli denetim"),
                       ("tarayici", "render ve mobil denetim"), ("hiz", "PageSpeed Insights")):
        k = ekle(ad, yardim)
        k.add_argument("url")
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
    k = ekle("robots", "robots.txt yol × bot tablosu")
    k.add_argument("url")
    k.add_argument("yollar", nargs="+")

    k = ekle("metin", "ana içerik ölçümü")
    k.add_argument("kaynak", help="sayfa adresi ya da yerel dosya (.html, .txt, .md)")
    k.add_argument("--ifade", help="hedef ifade")
    k.add_argument("--karsilastir", help="örtüşmesi ölçülecek ikinci sayfa ya da dosya")
    k.add_argument("--metin-yaz", help="ana içeriğin blok blok yazılacağı .txt dosyası")

    k = ekle("taslak", "taslağın brife ve yazım kurallarına uyumu")
    k.add_argument("taslak", help="taslak dosyası (.html)")
    k.add_argument("--brif", help="taslağın yazıldığı brif (.md)")
    k.add_argument("--kardes", action="append", help="karşılaştırılacak kardeş taslak (yinelenebilir)")
    k.add_argument("--sitemap", help="adres listesi dosyası ya da `seo-crew site` çıktısı")
    k.add_argument("--yer-adi", action="append", help="araç listesinde olmayan yer adı (yinelenebilir)")

    k = ekle("gsc", "Search Console dışa aktarımı")
    k.add_argument("dosya", help="Sorgular (ya da Sayfalar) dışa aktarımı")
    k.add_argument("--sayfalar")
    k.add_argument("--onceki")
    k.add_argument("--onceki-sayfalar")
    k.add_argument("--sorgu-sayfa")
    k.add_argument("--marka", help="marka adları, virgülle")
    k = ekle("kume", "arama sonucu örtüşmesine göre kümeleme")
    k.add_argument("dosya", help='{"ifade": ["url", ...]} ya da {"sonuclar": {...}, "haric": [...]} biçiminde JSON')

    k = ekle("harita", "açık harita profili ve harita araması")
    k.add_argument("hedef", nargs="?", help='"ad ilçe" ya da profil bağlantısı')
    k.add_argument("--arama", action="append", help="harita araması (yinelenebilir, en çok 5)")
    k.add_argument("--platformlar", action="store_true", help="Yandex ve Apple kayıtlarını da oku")
    k.add_argument("--yorumsuz", action="store_true", help="yorum örneklemini okuma")
    k.add_argument("--klasor", help="ekran görüntülerinin kaydedileceği klasör")
    k = ekle("nap", "ad-adres-telefon tutarlılığı")
    k.add_argument("url")
    k.add_argument("--asil", help="asıl kayıt (JSON)")
    k.add_argument("--kaynaklar", help="ek kaynaklar (JSON; harita çıktısı da olur)")
    k.add_argument("--tablo", help="tutarlılık tablosunun yazılacağı CSV")

    k = ekle("yz-erisim", "motor başına erişim kararı")
    k.add_argument("site")
    k.add_argument("sayfalar", nargs="*")
    k.add_argument("--js-bagimli", action="append", help="render ölçümünde JavaScript'e bağlı çıkan sayfa (yinelenebilir)")
    k.add_argument("--render-olculdu", action="store_true", help="ham / render farkı ölçüldü (seo-teknik ya da tarayici)")
    k = ekle("yz-olgu", "bilgi kartındaki olguları sayfalarda ara")
    k.add_argument("adresler", nargs="+")
    k.add_argument("--olgu", action="append", help="aranacak değer (yinelenebilir)")

    def marka_secenekleri(k: argparse.ArgumentParser, zorunlu: bool) -> None:
        k.add_argument("--marka", required=zorunlu, help="marka adı ya da marka.json")
        k.add_argument("--alan", action="append", help="markanın alan adı (yinelenebilir)")
        k.add_argument("--rakip", action="append", help='"Ad" ya da "Ad=alan.com" (yinelenebilir)')

    k = ekle("yz-sor", "bir motora giriş yapmadan soru sor")
    k.add_argument("motor", choices=("chatgpt", "gemini", "perplexity", "google-mod", "google-ozet"))
    k.add_argument("soru")
    k.add_argument("--tekrar", type=int, default=3)
    k.add_argument("--klasor")
    k.add_argument("--soru-no")
    k.add_argument("--tur", default="markasiz")
    k.add_argument("--olcum", help="denemelerin ekleneceği olcum.csv (--marka ile)")
    marka_secenekleri(k, False)
    k = ekle("yz-etiket", "elle toplanmış yanıtı ölçüme ekle")
    k.add_argument("olcum")
    marka_secenekleri(k, True)
    k.add_argument("--motor", required=True)
    k.add_argument("--soru", required=True)
    k.add_argument("--yanit")
    k.add_argument("--kaynak")
    k.add_argument("--soru-no")
    k.add_argument("--tur", default="markasiz")
    k.add_argument("--deneme", type=int, default=1)
    k.add_argument("--yol", default="kullanıcı")
    k.add_argument("--durum")
    k.add_argument("--not", dest="aciklama")
    k.add_argument("--arama", choices=("evet", "hayır"), help="motor arama yaptı mı (bilinmiyorsa verme)")
    k = ekle("yz-ozet", "denemeleri tablolara topla")
    k.add_argument("olcum")
    marka_secenekleri(k, True)
    k.add_argument("--kaynaklar", help="kaynaklar.csv çıktısı")
    k.add_argument("--yeniden-etiketle", action="store_true",
                   help="kayıtlı yanıt dosyalarını yeniden tara (sonradan eklenen rakipler için)")
    return ayristirici


def _calistir(a: argparse.Namespace) -> dict:
    if a.komut == "sayfa":
        from . import sayfa
        return sayfa.denetle(_url(a.url), googlebot=a.googlebot, baglanti_yokla=a.baglanti_yokla)
    if a.komut == "site":
        from . import site
        return site.denetle(_url(a.url), azami_alt_sitemap=a.azami_alt_sitemap)
    if a.komut == "tarayici":
        from . import tarayici
        return tarayici.denetle(_url(a.url), cikti_klasoru=a.klasor)
    if a.komut == "hiz":
        from . import hiz
        return hiz.olc(_url(a.url), cihaz=a.cihaz)
    if a.komut == "robots":
        from . import ag, robots
        p = urllib.parse.urlsplit(_url(a.url))
        y = ag.getir(f"{p.scheme}://{p.netloc}/robots.txt")
        if y.get("hata") or y.get("durum") != 200:
            return {"hata": f"robots.txt alınamadı ({y.get('durum') or y.get('hata')})"}
        metin, _ = ag.metne_cevir(y["govde"], y["basliklar"].get("content-type", ""))
        return {"tablo": robots.matris(robots.ayristir(metin), a.yollar)}
    if a.komut == "metin":
        from . import metin
        return metin.olc(_url_ya_da_dosya(a.kaynak), ifade=a.ifade,
                         karsilastir=_url_ya_da_dosya(a.karsilastir) if a.karsilastir else None,
                         metin_dosyasi=a.metin_yaz)
    if a.komut == "taslak":
        from . import taslak
        return taslak.denetle(a.taslak, brif=a.brif, kardesler=a.kardes, sitemap=a.sitemap, yer_adlari=a.yer_adi)
    if a.komut == "gsc":
        from . import gsc
        marka = [m.strip() for m in (a.marka or "").split(",") if m.strip()]
        return gsc.denetle(a.dosya, sayfalar=a.sayfalar, onceki=a.onceki, onceki_sayfalar=a.onceki_sayfalar,
                           sorgu_sayfa=a.sorgu_sayfa, marka=marka)
    if a.komut == "kume":
        from . import gsc
        return gsc.kume_dosyadan(a.dosya)
    if a.komut == "harita":
        if not a.hedef and not a.arama:
            return {"hata": 'bir hedef ("ad ilçe" ya da profil bağlantısı) ya da --arama gerekli'}
        from . import harita
        return harita.denetle(a.hedef, aramalar=a.arama, cikti_klasoru=a.klasor,
                              yorum=not a.yorumsuz, platformlar=a.platformlar)
    if a.komut == "nap":
        from . import nap
        sonuc = nap.denetle(_url(a.url), asil=nap.dosyadan_asil(a.asil) if a.asil else None,
                            ek_kaynaklar=nap.dosyadan_kaynaklar(a.kaynaklar) if a.kaynaklar else None)
        if a.tablo and sonuc.get("tablo"):
            with open(a.tablo, "w", encoding="utf-8", newline="") as dosya:
                dosya.write(nap.tablo_csv(sonuc["tablo"]))
            sonuc["tablo_dosyasi"] = a.tablo
        return sonuc
    if a.komut == "yz-erisim":
        from . import yzerisim
        return yzerisim.denetle(_url(a.site), sayfalar=[_url(s) for s in a.sayfalar] or None,
                                js_bagimli=[_url(u) for u in a.js_bagimli] if a.js_bagimli else None,
                                render_olculdu=a.render_olculdu)
    if a.komut == "yz-olgu":
        from . import yzerisim
        return yzerisim.olgu_ara([_url(u) for u in a.adresler], a.olgu or [])

    from . import yzolcum
    marka = rakipler = None
    if a.marka:
        marka, rakipler = yzolcum.marka_coz(a.marka, a.alan, a.rakip)
    if a.komut == "yz-sor":
        sonuc = yzolcum.sor(a.motor, a.soru, tekrar=a.tekrar, klasor=a.klasor, soru_no=a.soru_no, soru_turu=a.tur)
        if a.olcum and marka and sonuc.get("denemeler"):
            sonuc["eklenen"] = yzolcum.denemeleri_ekle(a.olcum, sonuc["denemeler"], marka, rakipler)
        elif a.olcum and not marka:
            sonuc.setdefault("uyarilar", []).append("--olcum için --marka gerekli; denemeler eklenmedi")
        return sonuc
    if a.komut == "yz-etiket":
        return yzolcum.kayitli_ekle(a.olcum, marka, rakipler, motor=a.motor, soru=a.soru, yanit_dosyasi=a.yanit,
                                    kaynak_dosyasi=a.kaynak, soru_no=a.soru_no, soru_turu=a.tur,
                                    deneme=a.deneme, yol=a.yol, durum=a.durum, aciklama=a.aciklama,
                                    aramasiz={"evet": False, "hayır": True}.get(a.arama))
    return yzolcum.dosyadan_ozetle(a.olcum, marka, rakipler, a.kaynaklar, yeniden=a.yeniden_etiketle)


def main(argumanlar: list[str] | None = None) -> int:
    a = _ayristirici().parse_args(argumanlar)
    if a.komut == "kur":
        from . import kurulum
        return kurulum.kur()
    if a.komut == "durum":
        from . import kurulum
        d = kurulum.durum()
        print(json.dumps(d, ensure_ascii=False, indent=2))
        return 0 if d["hazir"] else 1
    try:
        sonuc = _calistir(a)
    except (OSError, ValueError) as hata:
        sonuc = {"hata": f"{type(hata).__name__}: {hata}"}
    metin = json.dumps(sonuc, ensure_ascii=False, indent=2, default=str)
    yalniz_hata = bool(sonuc.get("hata")) and set(sonuc) <= {"hata", "kaynak", "url"}
    if getattr(a, "cikti", None) and yalniz_hata:
        # Komut hiç çalışamadıysa kanıt dosyası yazılmaz; hata ekrana düşer.
        print(json.dumps({"yazilmadi": a.cikti, "hata": sonuc["hata"]}, ensure_ascii=False))
    elif getattr(a, "cikti", None):
        with open(a.cikti, "w", encoding="utf-8") as dosya:
            dosya.write(metin)
        ozet = {k: sonuc.get(k) for k in ("son_url", "durum", "hata", "ozet") if sonuc.get(k) is not None}
        print(json.dumps({"yazildi": a.cikti, **ozet}, ensure_ascii=False))
    else:
        print(metin)
    return 1 if sonuc.get("hata") else 0


if __name__ == "__main__":
    sys.exit(main())
