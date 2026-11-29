# seo-teknik: Araçlar

Güncellendi: 2026-11-30

Ölçüm araçları `~/.claude/seo-crew-tools/` altındadır. Bu belgede `seo-crew` diye yazılan komut şudur:

```bash
~/.claude/seo-crew-tools/seo-crew
```

Kurulum / onarım: `seo-crew kur` · Durum: `seo-crew durum`. Ortam hazır değilse doğaçlama paket kurulmaz; kullanıcıya `kur` önerilir. `sayfa`, `site` ve `robots` komutları tarayıcı gerektirmez; `tarayici` Chromium ister.

Her komut JSON üretir. `--cikti dosya.json` ile dosyaya yazılır ve ekrana yalnızca özet düşer; uzun denetimlerde böyle kullan ve dosyayı kanıt klasörüne kaydet.

## Komutlar

| Komut | Ne ölçer |
|---|---|
| `seo-crew site <url> --cikti site.json` | **Site geneli:** robots.txt (durum, içerik tipi, boyut, gruplar, sitemap satırları, bot × yol tablosu), sitemap (bulma, XML, URL sayısı, kopya, yabancı host, lastmod), dört host varyantının yönlendirmeleri (http / https × www / www'siz), TLS (sertifika bitişi, kapsam, TLS 1.0-1.3, HTTP/2), güvenlik başlıkları ve çerez bayrakları, olmayan adres testi (3 sahte yol), DNS, test alt alan adları (`test.`, `dev.`, `staging.`, `beta.`, `demo.`), `/llms.txt` |
| `seo-crew sayfa <url> --cikti sayfa.json` | **Tek sayfa:** durum kodu, yönlendirme zinciri, title, description, başlıklar, canonical, robots meta ve `X-Robots-Tag`, `lang`, viewport, görseller (alt, boyut, lazy-load), bağlantılar (metinsiz, genel metin, http, kırık iç bağlantılar), karışık içerik, Open Graph, favicon, JSON-LD (sözdizimi, `@context`, `@type`, yer tutucu, kaldırılmış tipler), URL biçimi, hreflang, form etiketleri, ana içerik kelime sayısı, doğrulama ve izleme kodları |
| `seo-crew sayfa <url> --googlebot` | Aynı denetim, Googlebot kullanıcı ajanıyla (canonical'ın `<head>` içinde gelip gelmediğini görmek için) |
| `seo-crew sayfa <url> --baglanti-yokla 0` | İç bağlantıların durumunu yoklamadan (hızlı; tam modda çok sayfa için) |
| `seo-crew tarayici <url> --klasor <kanit-klasoru> --cikti tarayici.json` | **Chromium ile:** ham / render farkı (kelime, title, canonical, robots, description, H1, JSON-LD), konsol hataları, üç görünüm (1366×768, 375×667, 390×844): yatay taşma, 24 px'ten küçük dokunma hedefleri, H1'in konumu, sabit katmanlar, yazı boyutu; laboratuvar TTFB / FCP / LCP / CLS; ekran görüntüleri |
| `seo-crew hiz <url> --cihaz mobile` | **PageSpeed Insights:** gerçek kullanıcı (saha) LCP / INP / CLS / FCP / TTFB ve Lighthouse laboratuvar değerleri. Anahtarsız kota çabuk dolar; `SEO_CREW_GOOGLE_ANAHTARI` ortam değişkeni önerilir |
| `seo-crew robots <url> <yol> [<yol> …]` | Verilen yollar için bot × yol erişim tablosu ve eşleşen kural |

## Çıktıyı okuma

- `bulgular`: her biri `kontrol` (kontrol listesindeki kimlik, ör. `B01.3`), `onem` (kritik / yuksek / orta / dusuk / bilgi), `kod`, `mesaj`, `kanit`. Önem varsayılandır; sayfa bağlamına göre gerekçesiyle değiştirilebilir.
- `olgular`: ölçülen değerler (uzunluklar, sayılar, listeler). Elle yeniden sayılmaz.
- `olculmeyen`: çalışmayan kontroller. Raporda "ölçülmedi" diye yazılır, geçti sayılmaz.
- `hata`: komut çalışamadıysa nedeni. Ortam hatası site hatası değildir.

## Araçların ölçmediği kontroller

Araçlar kontrol listesinin tamamını kapsamaz. Aşağıdakiler `curl` ve kısa Python parçalarıyla ölçülür; komut kanıt olarak not edilir. Ölçülemeyen "ölçülmedi" yazılır.

| Kontrol | Yöntem |
|---|---|
| Canonical zinciri (B04.8) | Canonical hedefini `seo-crew sayfa` ile çek, onun canonical'ına bak |
| Hreflang karşılıklılığı (K03, K10) | Her alternatifi çek, dönüş etiketini ara |
| Accept-Language yönlendirmesi (A14.2) | `curl -sI -H 'Accept-Language: en'` ve `tr` ile karşılaştır |
| Sitemap URL'lerinin sağlığı (I09, I10) | `site.json` içindeki `sitemap_urlleri` örneklemini `seo-crew sayfa … --baglanti-yokla 0` ile dene |
| Kopya ve benzer sayfalar (B08, O03) | Sayfaların `ana_metin` özetlerini karşılaştır |
| Görsel boyutu ve gerçek biçimi (J04, J05) | Görseli indirip bayt ve dosya imzasına bak |
| Search Console gerektirenler (B12, H06, I17, O06) | Bağlantı yok: "ölçülmedi (Search Console bağlı değil)" |
| Markdown kopya (M05) | `curl -H 'Accept: text/markdown'` |
| Kırık dış bağlantı (N14.2) | HEAD, 405 / 501'de GET; aynı sonuçla iki deneme |

## Yerel / test sunucusu

Araçlar `localhost` ve özel IP'lere istek atmaz. Yayın öncesi denetim için kullanıcı host'u kendisi tanımlar (ajan kendiliğinden ayarlamaz):

```bash
SEO_CREW_YEREL="localhost:3000" ~/.claude/seo-crew-tools/seo-crew sayfa http://localhost:3000/
```
