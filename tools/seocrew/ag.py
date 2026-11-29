"""Ağ katmanı: tek istek, yönlendirme zinciri, güvenli hedef kontrolü.

Yalnızca standart kütüphane kullanır. Her istek tek adımdır; yönlendirmeleri
`getir` kendisi izler, böylece zincirin her adımı raporlanabilir.
"""
from __future__ import annotations

import gzip
import http.client
import ipaddress
import os
import socket
import ssl
import time
import urllib.parse
import zlib

TARAYICI_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36 seo-crew/1.0"
)
GOOGLEBOT_UA = (
    "Mozilla/5.0 (Linux; Android 6.0.1; Nexus 5X Build/MMB29P) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/130.0.0.0 Mobile Safari/537.36 "
    "(compatible; Googlebot/2.1; +http://www.google.com/bot.html)"
)
AZAMI_GOVDE = 6_000_000  # bayt; daha büyüğü kesilir ve işaretlenir


class HedefReddedildi(Exception):
    """İstek özel, yerel ya da geçersiz bir adrese gidiyordu."""


def _izinli_yerel_hedefler() -> set[str]:
    ham = os.environ.get("SEO_CREW_YEREL", "")
    return {p.strip().lower() for p in ham.split(",") if p.strip()}


def hedefi_dogrula(url: str) -> tuple[str, str, int, str]:
    """URL'yi ayrıştırır; özel / yerel adreslere isteği reddeder.

    Döndürür: (şema, host, port, yol+sorgu)
    """
    p = urllib.parse.urlsplit(url)
    if p.scheme not in ("http", "https") or not p.hostname:
        raise HedefReddedildi(f"Geçersiz adres: {url}")
    host = p.hostname.lower()
    port = p.port or (443 if p.scheme == "https" else 80)
    izinli = _izinli_yerel_hedefler()
    if host in izinli or f"{host}:{port}" in izinli:
        return p.scheme, host, port, _yol(p)
    try:
        adresler = {a[4][0] for a in socket.getaddrinfo(host, port, proto=socket.IPPROTO_TCP)}
    except socket.gaierror as e:
        raise HedefReddedildi(f"DNS çözülemedi: {host} ({e})") from e
    for adres in adresler:
        ip = ipaddress.ip_address(adres.split("%")[0])
        if (ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved
                or ip.is_multicast or ip.is_unspecified):
            raise HedefReddedildi(
                f"Özel ya da yerel adres reddedildi: {host} → {adres}. "
                "Yerel test için SEO_CREW_YEREL ortam değişkenine host eklenir."
            )
    return p.scheme, host, port, _yol(p)


def _yol(p: urllib.parse.SplitResult) -> str:
    yol = p.path or "/"
    # ASCII dışı karakterleri isteğe koymadan önce kodla
    yol = urllib.parse.quote(yol, safe="/%:@!$&'()*+,;=~-._")
    if p.query:
        yol += "?" + urllib.parse.quote(p.query, safe="=&%:@!$'()*+,;/?~-._")
    return yol


def _govdeyi_coz(ham: bytes, kodlama: str) -> bytes:
    kodlama = (kodlama or "").lower()
    try:
        if "gzip" in kodlama:
            return gzip.decompress(ham)
        if "deflate" in kodlama:
            try:
                return zlib.decompress(ham)
            except zlib.error:
                return zlib.decompress(ham, -zlib.MAX_WBITS)
    except (OSError, zlib.error, EOFError):
        return ham
    return ham


def tek_istek(url: str, *, yontem: str = "GET", basliklar: dict | None = None,
              zaman_asimi: float = 20.0, ua: str = TARAYICI_UA,
              sikistirma: str = "gzip, deflate") -> dict:
    """Yönlendirme izlemeden tek bir HTTP isteği yapar."""
    sonuc: dict = {"url": url, "durum": None, "basliklar": {}, "govde": b"",
                   "sure_ms": None, "hata": None, "kesildi": False}
    try:
        sema, host, port, yol = hedefi_dogrula(url)
    except HedefReddedildi as e:
        sonuc["hata"] = str(e)
        return sonuc
    istek_basliklari = {
        "Host": host if port in (80, 443) else f"{host}:{port}",
        "User-Agent": ua,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "tr-TR,tr;q=0.9,en;q=0.5",
        "Accept-Encoding": sikistirma,
        "Connection": "close",
    }
    istek_basliklari.update(basliklar or {})
    baglanti = None
    basla = time.monotonic()
    try:
        if sema == "https":
            baglanti = http.client.HTTPSConnection(
                host, port, timeout=zaman_asimi, context=ssl.create_default_context())
        else:
            baglanti = http.client.HTTPConnection(host, port, timeout=zaman_asimi)
        baglanti.request(yontem, yol, headers=istek_basliklari)
        yanit = baglanti.getresponse()
        sonuc["sure_ms"] = round((time.monotonic() - basla) * 1000)
        sonuc["durum"] = yanit.status
        basliklar_cok: dict[str, list[str]] = {}
        for ad, deger in yanit.getheaders():
            basliklar_cok.setdefault(ad.lower(), []).append(deger)
        sonuc["basliklar"] = {k: ", ".join(v) for k, v in basliklar_cok.items()}
        sonuc["cerezler"] = basliklar_cok.get("set-cookie", [])
        if yontem != "HEAD":
            ham = yanit.read(AZAMI_GOVDE + 1)
            if len(ham) > AZAMI_GOVDE:
                sonuc["kesildi"] = True
                ham = ham[:AZAMI_GOVDE]
            sonuc["aktarilan_bayt"] = len(ham)
            sonuc["govde"] = _govdeyi_coz(ham, sonuc["basliklar"].get("content-encoding", ""))
    except ssl.SSLCertVerificationError as e:
        sonuc["hata"] = f"Sertifika doğrulanamadı: {e.verify_message or e}"
    except (OSError, http.client.HTTPException) as e:
        sonuc["hata"] = f"{type(e).__name__}: {e}"
    finally:
        if baglanti is not None:
            baglanti.close()
    return sonuc


def getir(url: str, *, azami_adim: int = 10, **secenekler) -> dict:
    """URL'yi yönlendirmeleri izleyerek getirir; zincirin her adımını kaydeder."""
    zincir: list[dict] = []
    gorulen: set[str] = set()
    simdiki = url
    son: dict = {}
    for _ in range(azami_adim + 1):
        son = tek_istek(simdiki, **secenekler)
        adim = {"url": simdiki, "durum": son["durum"], "sure_ms": son["sure_ms"]}
        konum = son["basliklar"].get("location")
        if son["hata"]:
            adim["hata"] = son["hata"]
            zincir.append(adim)
            break
        if son["durum"] in (301, 302, 303, 307, 308):
            if not konum:
                adim["hata"] = "Yönlendirme yanıtında Location başlığı yok"
                zincir.append(adim)
                break
            hedef = urllib.parse.urljoin(simdiki, konum)
            adim["konum"] = hedef
            zincir.append(adim)
            if hedef in gorulen:
                zincir.append({"url": hedef, "hata": "Yönlendirme döngüsü"})
                break
            gorulen.add(simdiki)
            simdiki = hedef
            continue
        zincir.append(adim)
        break
    else:
        zincir.append({"url": simdiki, "hata": f"{azami_adim} adımdan fazla yönlendirme"})
    son["zincir"] = zincir
    son["istenen_url"] = url
    son["son_url"] = zincir[-1]["url"] if zincir else url
    son["adim_sayisi"] = sum(1 for a in zincir if a.get("konum"))
    return son


def metne_cevir(govde: bytes, icerik_tipi: str = "") -> tuple[str, str]:
    """Baytları metne çevirir. Döndürür: (metin, kullanılan kodlama)."""
    aday = None
    if "charset=" in icerik_tipi.lower():
        aday = icerik_tipi.lower().split("charset=")[-1].split(";")[0].strip().strip('"')
    if not aday:
        bas = govde[:4096].lower()
        i = bas.find(b"charset=")
        if i != -1:
            parca = bas[i + 8:i + 40].lstrip(b"\"' ")
            aday = "".join(chr(c) for c in parca if chr(c).isalnum() or chr(c) in "-_") or None
    for kodlama in (aday, "utf-8"):
        if not kodlama:
            continue
        try:
            return govde.decode(kodlama), kodlama
        except (LookupError, UnicodeDecodeError):
            continue
    return govde.decode("utf-8", errors="replace"), "utf-8 (hatalı baytlar değiştirildi)"
