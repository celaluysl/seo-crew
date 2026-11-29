# seo-teknik: Kontrol Ağacı

Güncellendi: 2026-11-29 · 222 ana kontrol · 818 alt madde

**Etiketler**
- Kapsam: 🌐 site geneli (bir kez ölçülür) · 📄 sayfa başına (her sayfada ölçülür, site raporunda toplamı verilir) · 🌐📄 ikisi
- Önem: 🔴 Kritik · 🟠 Yüksek · 🟡 Orta · ⚪ Düşük · ℹ️ Bilgi. Alt maddede ayrı önem yazıyorsa o geçerlidir, yazmıyorsa ana kontrolünkü.
- Mod: `H` hızlı · `T` tam. Yazmıyorsa iki modda da çalışır.
- Parantez içi koşul ("e-ticaret varsa", "video varsa", "yalnızca haber sitesi", "son 12 ayda taşıma varsa") tutmuyorsa kontrol atlanır ve raporda listelenmez.
- `[DOĞRULANDI: …]` maddenin resmî kaynaktan teyit edildiğini gösterir; içindeki tarihler **olayın** tarihidir (ör. politikanın duyurulduğu gün), doğrulama tarihi değildir. Doğrulama tarihi bu dosyanın üstündeki "Güncellendi" tarihidir; 90 günlük tazelik kuralı yalnızca ona göre hesaplanır. `[DOĞRULA: …]` henüz teyit edilmemiş bilgidir (raporda "doğrulanmadı" notuyla verilir).
- "(Google bağlıysa)" yazan maddeler Search Console / PageSpeed anahtarı yoksa "ölçülmedi" olarak raporlanır, geçti sayılmaz.

---

## A. Taranabilirlik

- **A01 robots.txt erişimi** 🌐 🟠
  - A01.1 `/robots.txt` 200 dönüyor
  - A01.2 Her host için ayrı kontrol (`https://site.com`, `https://www.site.com`, alt alan adları)
  - A01.3 404 ise "her şey serbest" sayılır ℹ️
  - A01.4 Yönlendirme varsa en fazla 5 adım
  - A01.5 `Content-Type: text/plain`
  - A01.6 Boyut ≤ 500 KiB (Google sınırı; fazlası okunmaz)
  - A01.7 UTF-8 kodlama, bozuk karakter yok
  - A01.8 Sözdizimi hataları (tanınmayan satırlar, `User-agent` olmadan kural)
  - A01.9 robots.txt HTML sayfası olarak sunuluyor (her yola ana sayfayı döndüren site): `User-agent` satırı yoksa robots.txt yok sayılır 🔴
  - A01.10 robots.txt başka bir host'a yönleniyorsa kurallar hedef host'tan okunur; yanlışlıkla "her şey serbest" denmez
- **A02 robots.txt sunucu hatası** 🌐 🔴
  - A02.1 5xx / 429 / zaman aşımı / DNS hatası dönüyor mu. Google: ilk 12 saat taramayı durdurur; sonraki 30 gün son başarılı kopyayı kullanır; sonra site genel olarak erişilebilirse robots.txt yokmuş gibi davranır, erişilemiyorsa taramayı durdurur. robots.txt en fazla 24 saat önbellekte tutulur
  - A02.2 Zaman aşımı
  - A02.3 Tekrar denemede tutarlı mı (geçici mi kalıcı mı)
- **A03 robots.txt engellemeleri** 🌐📄 🔴
  - A03.1 Site geneli `Disallow: /`
  - A03.2 Ana sayfa engelli mi
  - A03.3 Önemli şablonlar (şehir, araç, blog örneklemi) engelli mi
  - A03.4 CSS ve JS dosyaları engelli mi (render bozulur)
  - A03.5 Görsel klasörleri engelli mi (`/uploads`, `/images`)
  - A03.6 `Googlebot`'a özel blok genel bloğu ezip beklenmedik engel koyuyor mu
  - A03.7 Joker (`*`, `$`) kurallarının istenmeyen eşleşmeleri
  - A03.8 `Allow` / `Disallow` çakışması (en uzun eşleşme kuralına göre sonuç)
  - A03.9 robots.txt içinde `Noindex:` satırı (desteklenmiyor) 🟡
  - A03.10 `Crawl-delay`: Google yok sayar; Yandex belgelerinde geçer ama Yandex Webmaster'daki tarama hızı ayarını önerir ℹ️
  - A03.11 Kaldırılmış (404 / 410) URL'ler robots.txt ile engellenmemiş (Google 404'ü görmek için taramak zorunda) 🟠
  - A03.12 Yol × bot matrisi: her önemli URL için Googlebot, Bingbot, YandexBot, GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot, Google-Extended → izinli / engelli + eşleşen kural
  - A03.13 Özel durum tarayıcıları (AdsBot, Mediapartners) `*` grubuna uymaz; onlar `*` kurallarıyla değerlendirilmez
- **A04 Sitemap tanımı** 🌐 🟡
  - A04.1 `Sitemap:` satırı var
  - A04.2 Mutlak URL
  - A04.3 Gösterdiği dosya 200 dönüyor
  - A04.4 Birden fazla satır varsa hepsi geçerli
  - A04.5 Eski / ölü sitemap adresi kalmış mı
- **A05 noindex ve robots direktifleri** 📄 🔴
  - A05.1 `<meta name="robots" content="noindex">`
  - A05.2 Bota özel meta (`googlebot`, `yandex`)
  - A05.3 `X-Robots-Tag` HTTP başlığı
  - A05.4 `nofollow` / `none`
  - A05.5 `nosnippet` ve `max-snippet` (AI Overviews ve AI Mode'a doğrudan girdiyi de kısıtlar) 🟡. `noarchive` ve `nocache` Google Search'te artık kullanılmıyor → ℹ️ "Google'da etkisi yok"
  - A05.6 `unavailable_after` ℹ️
  - A05.7 **Ters kontrol:** sepet, dahili arama, teşekkür, panel sayfaları indekse açık mı 🟡
  - A05.8 Staging'den kalma site geneli noindex
  - A05.9 `max-image-preview` / `max-video-preview` direktifleri (görsel ve video önizlemesini kısıtlıyor mu) 🟡
  - A05.10 `max-snippet:0` = `nosnippet` sayılır; meta ve `X-Robots-Tag` birlikte okunur, en küçük pozitif değer geçerlidir
- **A06 İç link yapısı ve derinlik** 🌐📄 🟡 `T`
  - A06.1 Ana sayfadan tıklama derinliği: önemli sayfalar ≤ 3 hedef, 4'ü aşan 🟡
  - A06.2 Öksüz sayfalar (sitemap'te var, hiçbir iç link gelmiyor) 🟠
  - A06.3 Önemli sayfalara gelen iç link sayısı
  - A06.4 İç linklerde `nofollow`
  - A06.5 Link yerine `onclick` / `<button>` ile gezinme (Google takip etmez) 🟠
  - A06.6 Kırık iç linkler (4xx/5xx) 🟠
  - A06.7 Yönlendirmeye giden iç linkler
  - A06.8 Sayfa başına 100'den fazla iç link ⚪
  - A06.9 Değerli sayfa (tıklama > 0, gösterim ≥ 100 veya oturum ≥ 25) ama 1 ya da daha az iç link alıyor 🟠 (Google bağlıysa)
  - A06.10 Kısmi taramada yetim / derin sayfa bulguları "kanıtlanamaz" notuyla verilir ℹ️
- **A07 HTML boyutu** 📄 🟠
  - A07.1 Sıkıştırılmamış HTML boyutu (< 2MB)
  - A07.2 JSON-LD bloklarının konumu (ilk 2MB içinde mi)
  - A07.3 Ana içeriğin konumu
  - A07.4 gzip / brotli sıkıştırma açık mı 🟡
  - A07.5 Ana içeriğin başlangıç byte'ı (ilk `<h1>` / `<main>`) 2MB sınırının %90'ını geçiyorsa "yakın" 🟠; sınırın ötesinde kalan görünür kelime sayısı raporlanır
  - A07.6 Sıkıştırma yalnızca 4 KiB üstü HTML için aranır; sıkıştırılmış yanıtta `Vary: Accept-Encoding` var ⚪
  - A07.7 Her CSS / JS kaynağının kendi 2MB sınırı var: sıkıştırılmamış hali 2MB'ı aşan JS / CSS dosyası 🟠
  - A07.8 `<title>`, canonical ve robots meta da ilk 2MB içinde ve belgenin üst kısmında
- **A08 Şişkin HTML** 📄 🟡
  - A08.1 Satır içi base64 görsel toplamı
  - A08.2 Satır içi CSS boyutu
  - A08.3 Satır içi JS boyutu
  - A08.4 DOM düğüm sayısı (1.500 üstü uyarı) ⚪
- **A09 Yapay zekâ arama botları** 🌐 🟠
  - A09.1 `OAI-SearchBot` (ChatGPT Search)
  - A09.2 `ChatGPT-User` (kullanıcı tetiklemeli)
  - A09.3 `Claude-SearchBot`
  - A09.4 `Claude-User`
  - A09.5 `PerplexityBot`
  - A09.6 `Perplexity-User`
  - A09.7 `Googlebot` (AI Overviews bununla gelir)
  - A09.8 `Bingbot` (Copilot bununla gelir)
  - A09.9 robots.txt izin verse bile WAF / Cloudflare bot engeli 403 veriyor mu `T`
  - A09.10 `DuckAssistBot` (DuckDuckGo yapay zekâ yanıtları)
  - A09.11 `MistralAI-User`
  - A09.12 `Meta-ExternalFetcher`
  - A09.13 `Applebot` (Siri, Spotlight, Safari önerileri; `Applebot-Extended` ile karıştırılmaz)
  - A09.14 `Google-Agent` (Google altyapısında kullanıcı adına gezinen ajan; robots.txt'ye genelde uymaz, WAF engellememeli) ve diğer kullanıcı tetiklemeli Google getiricileri: `Google-GeminiNotebook`, `Google-Pinpoint`, `Google-Read-Aloud` ℹ️
- **A10 Yapay zekâ eğitim botları** 🌐 ℹ️ (karar kullanıcının, sadece raporlanır)
  - A10.1 `GPTBot`
  - A10.2 `ClaudeBot`
  - A10.3 `Google-Extended` (yalnızca token, ayrı kullanıcı ajanı yok): Gemini eğitimi + Gemini Apps ve Vertex AI grounding. Search'e girişi, sıralamayı, AI Overviews ve AI Mode'u etkilemez
  - A10.4 `Applebot-Extended`
  - A10.5 `Bytespider`
  - A10.6 `CCBot`
  - A10.7 `Meta-ExternalAgent`
  - A10.8 Cloudflare `Content-Signal` satırı var mı
  - A10.9 `Amazonbot`
  - A10.10 `cohere-ai`
  - A10.11 `Diffbot`
  - A10.12 `anthropic-ai` (eski Anthropic tokeni; tek başına yeterli değil)
  - A10.13 `Content-Signal` değerleri tek tek okunur: `search`, `ai-input`, `ai-train` (yes / no)
  - A10.14 RSL 1.0 lisans beyanı: robots.txt'de `License: <lisans.xml adresi>` satırı (alternatifler: HTTP `Link: rel="license"`, HTML, RSS, `/.well-known`); her alt alan adı kendi robots.txt'sinde ayrı beyan ister. Uyum gönüllüdür, çoğu bot okumaz ℹ️ **[DOĞRULANDI: rslstandard.org, 10 Ara 2025 standardı]**
  - A10.15 `GoogleOther`, `GoogleOther-Image`, `GoogleOther-Video`, `Google-CloudVertexBot` (Search dışı; engellemek Search'ü etkilemez) ℹ️
  - A10.16 Yakında: IETF AIPREF ortak eğitim tokeni `user-agent: __usage_ai-training` (Google 2027 başında destekleyecek; açıkça Google-Extended yazılmamışsa Google-Extended engeli gibi okunacak) ℹ️
- **A11 Yandex** 🌐 🟠
  - A11.1 `User-agent: Yandex` bloğu ve engelleri
  - A11.2 `YandexImages` engeli
  - A11.3 `Clean-param` ile parametreli kopyaların temizlenmesi (Yandex'e özel) 🟡. Yandex `utm_*`, `ysclid`, `yrclid`'i kendisi atar; yalnız bunlar için eksik Clean-param bulgu değildir; kural ≤ 500 karakter
  - A11.4 Eski `Host:` direktifi (artık kullanılmıyor) ℹ️
- **A12 Tarama bütçesi** 🌐 🟡 `T`
  - A12.1 Tarama bütçesi yalnızca büyük sitelerde konu: ~1 milyon+ sayfa haftalık değişiyorsa, ~10.000+ sayfa günlük değişiyorsa ya da "Bulundu, dizine eklenmedi" payı yüksekse
  - A12.2 Filtre / sıralama parametreleri (`?sirala=`, `?renk=`)
  - A12.3 Sonsuz takvim veya tarih seçici URL'leri (rezervasyon formları)
  - A12.4 Oturum kimliği içeren URL'ler
  - A12.5 Yumuşak 404'ler. Gerçek 404'ler normaldir ve tarama bütçesi sorunu değildir; yalnızca sitemap'te ya da iç linkte geçiyorsa veya sayfa yanlışlıkla silindiyse işlem gerekir
  - A12.6 Kontrolsüz filtre URL'leri: robots.txt ile engellenmemiş ve taranabilir filtre kombinasyonları (3+ parametre, aynı yolda 5+ varyant, sayfalanmış + filtreli). Google'ın tercihi robots.txt engeli ya da filtreyi URL parçasına (#) almak; canonical / nofollow uzun vadede daha zayıf; tarama kontrolü için noindex kullanılmaz 🟠

- **A13 Googlebot'un siteye erişimi (WAF / CDN)** 🌐 🔴
  - A13.1 Normal istekte "Checking your browser" / captcha / JS challenge sayfası dönüyor mu
  - A13.2 GSC URL denetiminde tarama durumu "başarısız / engellendi" mi (Google bağlıysa)
  - A13.3 Yurt dışı IP'lere kapalı site var mı (Googlebot çoğunlukla ABD'den tarar; kullanıcıya sorulur)
  - A13.4 Engel sınıflandırması yanıt başlığından: `cf-mitigated: challenge` = Cloudflare doğrulaması, 429 = hız sınırı, 401 = kimlik doğrulama, diğer = güvenlik duvarı. `server: cloudflare` tek başına kanıt değildir
  - A13.5 Doğrulanmış Googlebot'a 401 / 403 ya da doğrulama sayfası: tarama hızını düşürmek için 401 / 403 kullanılmaz; CDN / WAF'ta "doğrulanmış botlar" izni açık olmalı 🔴
  - A13.6 Cloudflare Bot Fight Mode (ücretsiz plan) açık: Super Bot Fight Mode'un aksine doğrulanmış botları muaf tutmaz, Googlebot / Bingbot'u engelleyebilir 🔴
  - A13.7 503 / 429 en fazla birkaç saat, en çok 1-2 gün; daha uzun sürerse URL'ler indeksten düşer ve tarama kalıcı yavaşlayabilir (tekrarlanan testte veya logda görülen 503 / 429) 🟠
  - A13.8 Türk internet servis sağlayıcılarının Cloudflare IP bloklarını filtrelemesi: farklı ISS'lerden erişim testi (manuel kontrol listesine) 🟡
- **A14 Otomatik dil / konum yönlendirmesi** 🌐📄 🔴
  - A14.1 IP'ye göre otomatik yönlendirme (Googlebot Türkçe sayfayı hiç göremeyebilir)
  - A14.2 `Accept-Language` başlığına göre yönlendirme (farklı dillerle istek atılıp karşılaştırılır)
  - A14.3 Yönlendirme yerine dil öneri bandı kullanılıyor mu (doğru yöntem) ℹ️
- **A15 Sunucu log analizi** 🌐 🟡 `T` (kullanıcı log dosyası verirse)
  - A15.1 Googlebot hangi sayfaları ne sıklıkla ziyaret ediyor
  - A15.2 Googlebot'un 4xx / 5xx aldığı URL'ler
  - A15.3 Hiç taranmayan önemli sayfalar
  - A15.4 Tarama bütçesini yiyen URL'ler (parametre, filtre, takvim)
  - A15.5 Sahte Googlebot: ters DNS (`googlebot.com`, `google.com`, `googleusercontent.com`) + ileri DNS eşleşmesi, ya da `developers.google.com/crawling/ipranges/` altındaki IP JSON dosyaları
  - A15.6 Yapay zekâ botlarının ziyaret oranı

- **A16 Taramanın kapsamı** 🌐 🟠
  - A16.1 Başlangıç sayfasında taranabilir `<a href>` yok ve sitemap da yok → tarama tek sayfada kaldı; raporun en başına yazılır, çünkü geri kalan sonuçlar siteyi temsil etmez

- **A17 Türkiye'den erişim** 🌐 🟠
  - A17.1 Site ya da kritik kaynakları (CSS, JS, font, görsel, AMP runtime) Türkiye'de toptan engellenmiş paylaşımlı bir alan adında mı (ör. `*.pages.dev` Kasım 2025'te, `ampproject.org` 2025-2026'da zaman zaman engellendi)
  - A17.2 Googlebot ABD'den taradığı için indeksi etkilemez; Türk kullanıcıları ve CrUX saha verisini etkiler. Türkiye'den / farklı ISS'lerden test edilir (manuel)
- **A18 Paylaşımlı platform alt alan adı** 🌐 ℹ️
  - A18.1 Site `*.netlify.app`, `*.vercel.app`, `*.pages.dev`, `*.blogspot.com`, `sites.google.com`, `*.web.app` gibi bir alt alan adında: ürün uzmanlarına göre genellikle daha geç taranır, kendi alan adı önerilir (topluluk görüşü, Google kuralı değil)

---

## B. İndekslenebilirlik

- **B01 Canonical varlığı** 📄 🟠
  - B01.1 `<link rel="canonical">` var (kopya varyantı olmayan benzersiz URL'de eksikliği 🟡, parametreli / www / sonda `/` varyantı olan sayfada 🟠)
  - B01.2 `<head>` içinde (body'de ise yok sayılır)
  - B01.3 Tek tane (birden fazla çelişen canonical = yok sayılır) 🔴
  - B01.4 HTTP `Link:` ve HTML canonical birlikte: Google tek yöntem önerir; ikisi aynıysa ⚪, farklıysa 🔴
  - B01.5 Canonical'ın `<head>` içinde olduğu Googlebot kullanıcı ajanıyla da kontrol edilir (Next.js App Router metadata'yı Googlebot'a `<body>` içinde akıtabilir; URL Denetimi canlı testi bunu göstermez) 🔴
  - B01.6 Robots meta `<body>` içinde de geçerlidir (Google uygular); canonical ise yalnızca `<head>`'de geçerli ℹ️
- **B02 Canonical hedefi** 📄 🟠
  - B02.1 Kendini gösteriyor
  - B02.2 Farklı sayfayı gösteriyorsa içerik gerçekten benzer mi
  - B02.3 Tüm sayfalar ana sayfaya canonical (yaygın tema hatası) 🔴
  - B02.4 Sayfalanmış sayfalar 1. sayfaya canonical (hata)
  - B02.5 Birden çok sayfanın canonical'ı aynı hedefi gösteriyor (hedef bazında gruplanır) 🟠
- **B03 Canonical çakışmaları** 📄 🔴
  - B03.1 Canonical + noindex aynı sayfada
  - B03.2 Canonical hedefi noindex
  - B03.3 Canonical hedefi robots.txt ile engelli
  - B03.4 Sitemap'teki URL ≠ canonical 🟠
  - B03.5 Hreflang URL'si ≠ canonical (K07 ile bağlantılı) 🟠
- **B04 Canonical hedef sağlığı** 📄 🟠
  - B04.1 Mutlak URL
  - B04.2 200 dönüyor
  - B04.3 Yönlendirme yok
  - B04.4 https
  - B04.5 Doğru host (www / www'siz)
  - B04.6 Sondaki `/` tercih edilen biçimde
  - B04.7 Parametre içermiyor
  - B04.8 Canonical zinciri: A → B, B → C (hedefin canonical'ı kendisi olmalı) 🟠
  - B04.9 Canonical başka bir alan adını / host'u gösteriyor (bilinçli değilse) 🟠
  - B04.10 Canonical etiketinde `hreflang`, `lang`, `media` veya `type` özniteliği varsa yok sayılır; parça (`#`) URL canonical olamaz; farklı yöntemlerle farklı canonical verilmez; site içinde canonical seçimini noindex ile yönlendirmek önerilmez 🟡
- **B05 www birleştirme** 🌐 🟠
  - B05.1 Biri diğerine 301
  - B05.2 Tek adım
  - B05.3 Yol ve sorgu korunuyor (`/istanbul?x=1` kaybolmuyor)
- **B06 http → https birleştirme** 🌐 🔴
  - B06.1 301 / 308
  - B06.2 Tek adım (`http://www` → `https://kök` doğrudan)
  - B06.3 Yol korunuyor
- **B07 Kopya URL varyasyonları** 🌐 🟡 `T`
  - B07.1 İzleme parametreleri (`utm_`, `gclid`, `fbclid`) canonical'a toplanıyor
  - B07.2 Filtre / sıralama parametreleri
  - B07.3 Büyük/küçük harf varyasyonları ikisi de 200
  - B07.4 `index.html` / `index.php` varyasyonları
  - B07.5 Sondaki `/` varyasyonu ikisi de 200
- **B08 Zayıf ve kopya içerik** 📄 🟡
  - B08.1 Ana içerik kelime sayısı (menü, footer hariç)
  - B08.2 Sayfa tipine göre alt sınır (eşikler tabloda belirlenecek)
  - B08.3 Şablon / özgün içerik oranı
  - B08.4 Birbirine çok benzeyen şehir sayfaları (benzerlik %) 🟠 `T`
  - B08.5 Birebir kopya: ana içerik özeti (hash) aynı olan birden çok indekslenebilir sayfa 🔴
  - B08.6 Yakın kopya: benzerlik (Jaccard) ≥ 0,85 🟠; çiftten biri noindex ise ℹ️
  - B08.7 Neredeyse boş ana içerik (< 10 kelime) 🟠
- **B09 Sayfalama** 📄 🟡 `T`
  - B09.1 Her sayfaya `<a href>` linki
  - B09.2 Her sayfanın kendi canonical'ı
  - B09.3 `?page=1` ile kök sayfa kopyası
  - B09.4 Sayfalanmış sayfalar noindex değil
  - B09.5 Liste / kategori sayfası: < 150 kelime görünür metin ⚪, < 4 taranabilir araç / ürün linki 🟡, sayfalanmış URL'de görünür ileri / geri linki yok 🟡. Filtre linklerinde `nofollow` hata değil, meşru ama zayıf bir yöntem ℹ️
- **B10 Sonsuz kaydırma / daha fazla yükle** 📄 🟡 `T`
  - B10.1 Arkasında gerçek, ziyaret edilebilir URL'ler var
  - B10.2 Bu URL'ler JS'siz içerik veriyor
- **B11 İndeks şişmesi** 🌐 🟡 `T`
  - B11.1 Etiket / arşiv sayfaları
  - B11.2 Dahili arama sonuç sayfaları
  - B11.3 Boş kategori sayfaları
  - B11.4 WordPress ek (attachment) sayfaları
  - B11.5 GSC'de indekslenen sayısı ile sitemap sayısı arasındaki fark (bağlıysa)
  - B11.6 İnce arşiv kalıbı: `/(etiket|kategori|yazar|sayfa|tag|category|author|page)/<sayı>`
  - B11.7 Platformun otomatik ürettiği etiket sayfaları (ör. IdeaSoft "SEO Etiket Sistemi" her etiket için URL açar) 🟡
- **B12 Search Console durumu** 📄 🟠 (Google bağlıysa)
  - B12.1 İndeks durumu ("Dizine eklendi" mi)
  - B12.2 Google'ın seçtiği canonical ile sitenin canonical'ı aynı mı
  - B12.3 Son tarama tarihi
  - B12.4 Zengin sonuç uygunluğu
  - B12.5 robots.txt / tarama izni durumu
  - B12.6 Son tarama 60 günden eski 🟡
  - B12.7 Taramayı yapan bot (`crawledAs`: mobil / masaüstü), getirme durumu (`pageFetchState`), Google'ın sayfayı bulduğu linkler (`referringUrls`)
  - B12.8 Google'ın seçtiği canonical beyan edilenden farklıysa ve sayfa önemliyse önem 🔴'ye yükseltilir
  - B12.9 Denetim ile GSC çelişkisi: GSC "dizinde" ama tarama noindex buldu → veri bayat; GSC "hariç" ama sayfa sağlıklı → gizli indeks sorunu 🟠
  - B12.10 GSC nedenleri üç etikete ayrılır: **düzelt** (aynı host'ta 302/307, robots.txt'nin engellediği 404, sitemap'teki 404, yönlendiren sitemap URL'si) · **kontrol et** (ana sayfaya yönlendirme, "Tarandı / Bulundu, dizine eklenmedi", farklı Google canonical'ı) · **beklenen** (host varyantının 301'i, `WWW-Authenticate`'li 401)
  - B12.11 "Kota aşıldı" günlük manuel dizine ekleme isteği sınırıdır, indekslemeye engel değildir; `site:` komutu indeks sayımı değildir ℹ️
- **B13 Hata sayfaları** 🌐 🟠
  - B13.1 Olmayan bir URL gerçekten 404 dönüyor (yumuşak 404 değil)
  - B13.2 404 sayfası 200 dönmüyor
  - B13.3 Kaldırılan içerik için 410 (404 gibi işlenir, daha seyrek taranır) ℹ️; hack temizliğinde spam URL'ler için 410 + taramaya açık bırakma 🟡
  - B13.4 404 sayfasında gezinme ve arama var ⚪
  - B13.5 Yöntem: 3 sahte yol denenir (kökte, iç içe, `/.well-known/` altında); engellenen / 429 / 503 sonuç "belirsiz" sayılır ve 2 sn sonra bir kez tekrarlanır
  - B13.6 Kaldırılan sayfanın ana sayfaya yönlendirilmesi Google için yumuşak 404'tür; yalnızca gerçek karşılığına yönlendirilir 🟠
  - B13.7 JavaScript yumuşak 404'ü: sayfa 200 dönüyor ama render sonrası gövde < 500 karakter 🔴
  - B13.8 Giriş sayfası 200 dönüyor (şifre formu + `login` / `giris` yolu): herkese açık URL'ler içeriğini göstermeli, korumalılar 401/403 dönmeli ve sitemap'te olmamalı 🟠
  - B13.9 Kaldırılan URL'ler sitemap'ten çıkarılmış; trafik alan yanlış yazılmış URL'ler 301 ile doğru sayfaya
  - B13.10 Sonuçsuz / anlamsız filtre kombinasyonları ve olmayan sayfalama 404 döner; genel bir "bulunamadı" sayfasına yönlendirilmez 🟡
- **B14 Durum kodu dağılımı** 🌐 🟡 `T`
  - B14.1 Örneklem sayfalarda 2xx / 3xx / 4xx / 5xx oranı
  - B14.2 Aralıklı 5xx (birkaç denemede)
  - B14.3 503 yalnızca planlı bakımda kullanılır; düzelince 200

- **B15 Test ortamı sızıntısı** 🌐 🔴
  - B15.1 `test.`, `dev.`, `staging.`, `beta.` alt alanları açık ve indekse açık mı
  - B15.2 Bu ortamlar şifreli ya da erişim kısıtlı mı (yalnızca noindex yeterli değil, canlıya geçerken unutulması kolay)
  - B15.3 Canlı sitede test ortamına giden canonical / link / görsel var mı
- **B16 HTML dışı dosyalar** 📄 🟡
  - B16.1 PDF'ler (fiyat listesi, sözleşme) indekslensin isteniyor mu; istenmiyorsa `X-Robots-Tag: noindex`
  - B16.2 PDF için HTTP `Link` canonical
  - B16.3 `noimageindex` kullanımı
- **B17 Ayrı mobil site / dinamik sunum** 🌐 🟠
  - B17.1 `m.site.com` varsa `rel="alternate"` ↔ `rel="canonical"` eşleşmesi
  - B17.2 Cihaza göre farklı HTML sunuluyorsa `Vary: User-Agent`

- **B18 URL başına tek indekslenebilirlik kararı** 📄 🟠
  - B18.1 Durum kodu, robots.txt, meta robots, `X-Robots-Tag`, canonical, sitemap'te olma, hreflang ve yönlendirme tek satırda birleştirilir
  - B18.2 Karar: indekslenebilir / engellenmiş + engelleyenlerin listesi

- **B19 Site taşıma / alan adı değişikliği** 🌐 🟠 `T` (son 12 ayda taşıma varsa)
  - B19.1 Eski → yeni URL haritası var; 1:1, sunucu tarafı 301 / 308, ideal ≤ 3 adım (5'ten az); her şey ana sayfaya değil
  - B19.2 Yönlendirmeler en az 1 yıl korunuyor; çok sayıda eski URL ilgisiz tek URL'ye gitmiyor
  - B19.3 Search Console Adres Değişikliği aracı yalnızca alan adı / alt alan adı değişiminde (http→https, www, yol değişiminde değil) ve eski alanın tüm doğrulanmış varyantları için kullanıldı
  - B19.4 Eski URL'lerin sitemap'i eski mülkte gönderildi
  - B19.5 Taşıma sırasında eski alanda 4xx / 410 kesintisi olmadı (25 saatlik kazara 410 taşımayı aylarca durdurabiliyor)
  - B19.6 İç linkler, canonical, hreflang ve sitemap yeni URL'lere güncellendi
  - B19.7 Test ortamındaki `Disallow: /` veya WordPress "arama motorlarını engelle" ayarı canlıya taşınmadı
  - B19.8 Eski görsel URL'leri de 301 ile yeni adreslerine gidiyor (Google Görseller trafiği)
- **B20 Eski URL seli (platform değişikliği sonrası)** 🌐 🟠 `T`
  - B20.1 Googlebot isteklerinin güncel URL kümesi dışına giden payı (log varsa); GSC "Tarandı / Bulundu, dizine eklenmedi" listesinde eski kalıplar
  - B20.2 Eski kalıplar için kalıp bazlı 301 ya da 410; bu kalıplar robots.txt ile engellenmemiş
- **B21 Alan adı geçmişi** 🌐 🟠 `T`
  - B21.1 Arşivde (Wayback) önceki içerik / konu; önceki spam kullanımı (süresi dolmuş alan adı riski)
  - B21.2 Google'ın seçtiği canonical başka bir alan adında (GSC URL Denetimi)
  - B21.3 GSC 404 / dizine eklenmedi listesinde sitenin hiç kullanmadığı eski URL kalıpları
- **B22 Yeni içeriğin ilk yayını** 📄 🟠
  - B22.1 Yeni bir URL ilk yayında yanlış host'ta 200 dönüp sonra yönlendirilmiyor (Google eski URL'yi canonical seçebilir); feed, sitemap ve hreflang eski host'u göstermiyor
- **B23 Slug değişikliğinde yönlendirme** 🌐 🟠
  - B23.1 Platform (ör. IdeaSoft) SEO URL'si değişince eski adresi kapatıyor ve otomatik 301 vermiyor: geçmiş sitemap / GSC'deki eski URL'ler 404 mü
- **B24 E-ticaret stok durumu** 📄 🟡 (e-ticaret varsa)
  - B24.1 Geçici stok dışı ürün 200 + `availability: OutOfStock`, yönlendirme yok
  - B24.2 Kalıcı kalkan ürün → en yakın ürün / kategoriye 301, yoksa 404 / 410; toplu ana sayfa yönlendirmesi yumuşak 404

---

## C. Güvenlik

- **C01 HTTPS zorunluluğu** 🌐 🔴
  - C01.1 http → https 301/308
  - C01.2 Örneklemdeki tüm sayfalarda
  - C01.3 İç linkler http'ye gitmiyor 🟡
- **C02 Sertifika geçerliliği** 🌐 🔴
  - C02.1 Güvenilir kök sertifika
  - C02.2 Eksik ara sertifika zinciri
  - C02.3 Host adı eşleşiyor
  - C02.4 Henüz geçerli değil
  - C02.5 Süresi dolmuş
- **C03 Sertifika bitişi** 🌐
  - C03.1 < 14 gün 🟠
  - C03.2 < 30 gün 🟡
- **C04 Sertifika kapsamı** 🌐 🟠
  - C04.1 Kök alan adı
  - C04.2 www
- **C05 TLS sürümü** 🌐 🟠
  - C05.1 TLS 1.0 / 1.1 kapalı
  - C05.2 TLS 1.3 destekleniyor ℹ️
- **C06 Karışık içerik** 📄
  - C06.1 Aktif: http script / iframe / CSS 🔴
  - C06.2 Pasif: http görsel / video 🟡
  - C06.3 Form `action` http'ye gidiyor 🟠
- **C07 HSTS** 🌐 🟡
  - C07.1 Başlık var
  - C07.2 `max-age` ≥ 1 yıl
  - C07.3 `includeSubDomains`
  - C07.4 Preload şartlarına uygun ℹ️
  - C07.5 Alan adı gerçekten HSTS preload listesinde mi ℹ️
- **C08 CSP** 🌐 ⚪
  - C08.1 Var
  - C08.2 Yalnızca `Report-Only`
  - C08.3 `unsafe-inline`
  - C08.4 `unsafe-eval`
  - C08.5 Joker kaynaklar (`*`)
- **C09 Çerçeveleme koruması** 🌐 ⚪
  - C09.1 `X-Frame-Options` veya CSP `frame-ancestors`
- **C10 MIME koruması** 🌐 ⚪
  - C10.1 `X-Content-Type-Options: nosniff`
- **C11 Referrer-Policy** 🌐 ⚪
  - C11.1 Var
  - C11.2 Güvenli değer (`unsafe-url` değil)
- **C12 Permissions-Policy** 🌐 ⚪
  - C12.1 Var
- **C13 Çerez bayrakları** 🌐 ⚪
  - C13.1 `Secure`
  - C13.2 `HttpOnly`
  - C13.3 `SameSite`
- **C14 Geri tuşu hırsızlığı** 📄 🔴 **[DOĞRULANDI: Google Search Central blog, 13 Nis 2026; uygulama 15 Haz 2026'dan beri, manuel işlem veya otomatik düşürme. Reklam / kütüphane kodundan gelse de site sahibi sorumlu]**
  - C14.1 Sayfa açılır açılmaz `history.pushState` / `replaceState`
  - C14.2 `popstate` dinleyicisiyle başka sayfaya atma
  - C14.3 Bunu yapan üçüncü taraf reklam / pop-up scriptleri
- **C15 Sunucu yazılımı ifşası ve açıkları** 🌐 🟠 `T` **[DOĞRULANDI: PHP2Shell, CVE-2026-109618 / 109619, 21 Eki 2026; CVSS 4.0 9,2; aktif istismar ediliyor; düzeltilmiş sürümler 8.5.12 / 8.4.27 / 8.3.36 / 8.2.35. Tarihli bilgi: referans tazeliği kuralına tabi]**
  - C15.1 `X-Powered-By` sürüm ifşası ⚪
  - C15.2 `Server` başlığında sürüm ⚪
  - C15.3 PHP sürümü ve bilinen kritik açık listesi
  - C15.4 WordPress sürümü (`generator` meta) ve güncelliği
  - C15.5 Yalnızca normal yanıttan okunur, deneme isteği atılmaz
- **C16 Hassas dosya ifşası** 🌐 🔴 `T` (yalnızca site sahibi onaylarsa)
  - C16.1 `/.env`
  - C16.2 `/.git/`
  - C16.3 Yedek dosyalar (`.zip`, `.sql`, `.bak`)
  - C16.4 Açık dizin listeleme

- **C17 Hacklenmiş içerik / spam enjeksiyonu** 🌐📄 🔴
  - C17.1 Gizli spam link (`display:none`, `font-size:0`, ekran dışı konum)
  - C17.2 Bahis / kumar / ilaç / Japonca anahtar kelime enjeksiyonu (Türkiye'de bahis spam'i çok yaygın)
  - C17.3 Bota başka, kullanıcıya başka içerik (cloaking): farklı istek tipleriyle karşılaştırma
  - C17.4 Beklenmeyen dış yönlendirme (mobilde veya Google'dan gelen ziyaretçide başka siteye atma)
  - C17.5 Sitemap'te sitenin kendi olmayan spam URL'leri
  - C17.6 Hacklink / nulled (korsan) tema ve eklentilerin gizli dış linkleri (footer'da base64 / kodlanmış link); yalnızca `Referer: google.com` iken gösterilen içerik 🔴
  - C17.7 Hack temizliği doğrulaması: GSC'de bilinmeyen kalıplı 404 patlaması (ör. `/dp/<hex>`, `?t=` sayfaları, binlerce `.html`); spam kalıpları 410 ve taramaya açık; `.htaccess` kuralları gerçek URL'leri yakalamıyor; spam URL'ler sitemap / iç linkte geri gelmiyor; Googlebot'a özel gizleme kuralı kalmamış 🔴
- **C18 Kara liste ve ceza durumu** 🌐 🔴
  - C18.1 Google Safe Browsing durumu: kendi site için Safe Browsing API (ticari olmayan, ücretsiz), ajans / müşteri işinde Web Risk API (aylık 100.000 sorgu ücretsiz); anahtar yoksa Google Transparency Report üzerinden manuel kontrol listesine düşer
  - C18.2 GSC "Güvenlik sorunları" ve "Manuel işlemler" (API'de yok → manuel kontrol listesine düşer)
  - C18.3 Manuel işlem olmaması algoritmik düşüş olmadığı anlamına gelmez ℹ️

- **C19 Yabancı doğrulama ve izleme kodları** 🌐 🟠
  - C19.1 Tüm `google-site-verification` meta etiketleri ve kökteki `google*.html` dosyaları listelenir (korsan temalar yabancıya Search Console erişimi verebilir)
  - C19.2 Tüm GA4 / GTM / Metrica kimlikleri sahibininkilerle karşılaştırılır
  - C19.3 Bilinmeyen alt alan adları
- **C20 Teknik iz bırakan spam politikaları** 🌐 🟠
  - C20.1 Gizli yönlendirme: arama motoruna ve kullanıcıya farklı hedef
  - C20.2 Site itibarı kötüye kullanımı: sitenin konusuyla ilgisiz üçüncü taraf bölümleri ("tanıtım yazısı", kupon, bahis klasörleri)
  - C20.3 Politika atlatma: ihlali sürdürmek için alt alan adı / yeni site
  - C20.4 Kullanıcı kaynaklı spam (yorum, profil, forum); link paylaşılan içeriğin indekslenmesi engellenmiş
  - C20.5 Üretken yapay zekâ yanıtlarını manipüle etme girişimleri de spam politikası kapsamında

---

## D. URL yapısı

- **D01 URL biçimi** 📄 ⚪
  - D01.1 Küçük harf
  - D01.2 Kelime ayırıcı tire (alt çizgi değil)
  - D01.3 Boşluk / `%20` yok
  - D01.4 Anlamlı kelimeler (sayısal ID değil)
  - D01.5 URL'de yıl yok (`/2025-fiyatlar` değil); yıl gerekiyorsa sadece title'da ⚪
- **D02 Sorgu parametreleri** 📄 🟡
  - D02.1 İçerik için `?id=` tipi parametre
  - D02.2 Oturum kimliği URL'de
  - D02.3 Parametre sözdizimi: `=` ve `&`; tek anahtarda birden çok değer için virgül; içeriği değiştirmeyen parametreler kaldırılır; sonsuz takvim linkleri nofollow ya da robots.txt ile kapatılır ⚪
- **D03 Türkçe karakter** 📄 🟡
  - D03.1 `ş ğ ı ö ü ç` → `s g i o u c` dönüşümü tutarlı
  - D03.2 Türkçe karakterler yüzde kodlu (`%C5%9F`) sunuluyor: Google'a göre doğru biçim, kusur değil ℹ️. Asıl sorun D03.3 (aynı sayfanın iki sürümü)
  - D03.3 Aynı sayfanın Türkçe karakterli ve karaktersiz iki sürümü yok
  - D03.4 `İ` / `I` büyük harf dönüşüm hatası (`istanbul` → `ıstanbul`)
  - D03.5 Noktalı `İ` küçültülürken birleşik nokta oluşması (`i` + U+0307 → URL'de `%CC%87`): URL'lerde `%CC%87` aranır 🟡
- **D04 Yönlendirme zinciri** 📄 🟠
  - D04.1 Adım sayısı: 1 ideal, 2 adım 🟡, 3+ adım 🟠 (Google 10 adıma kadar izler ama her adım taramayı yavaşlatır)
  - D04.2 Döngü 🔴
  - D04.3 İç linkler son adrese gidiyor
  - D04.4 Zincirde protokol düşüşü (https → http → https) 🟠
- **D05 Yönlendirme tipi** 📄 🟡
  - D05.1 Kalıcı taşımada 301 / 308
  - D05.2 Kalıcı iş için 302 / 307 kullanımı
  - D05.3 Meta refresh yönlendirmesi
  - D05.4 JavaScript yönlendirmesi
  - D05.5 `Location` başlığı olmayan 3xx yanıtı 🔴
- **D06 URL uzunluğu** 📄 ⚪
  - D06.1 ≤ 100 karakter
- **D07 Sondaki `/`** 🌐 ⚪ `T`
  - D07.1 İki sürüm de 200 dönüyor (kopya) 🟡
  - D07.2 Biri diğerine 301
- **D08 Hiyerarşi** 🌐 ⚪ `T`
  - D08.1 Klasör derinliği makul (≤ 3-4)
  - D08.2 Breadcrumb ile uyumlu
  - D08.3 Şehir / araç / kategori mantıklı sırada
- **D09 Diğer URL hataları** 📄 ⚪
  - D09.1 Çift `//`
  - D09.2 Büyük harfli URL küçük harfe 301 yapılıyor mu

---

## E. Mobil ve sayfa deneyimi

- **E01 Viewport** 📄 🔴
  - E01.1 Etiket var
  - E01.2 `width=device-width`
  - E01.3 `user-scalable=no` / `maximum-scale=1` (yakınlaştırma engeli) 🟡
- **E02 Yatay taşma** 📄 🟠
  - E02.1 375px genişlikte yatay kaydırma
  - E02.2 Sabit genişlikli öğeler
  - E02.3 Taşan görsel / tablo / iframe
  - E02.4 390px genişlikte kırpılan / taşan metin (h1-h3, p, a, button, li) 🟡
- **E03 Dokunma hedefleri** 📄 🟡
  - E03.1 24×24 px altı hedef sayısı
  - E03.2 Hedefler arası boşluk
- **E04 Yazı boyutu** 📄 ⚪
  - E04.1 Temel yazı ≥ 16px (öneri)
  - E04.2 12px altı metin oranı
- **E05 Mobil / masaüstü eşliği** 📄 🟠
  - E05.1 Ana içerik kelime farkı
  - E05.2 Title
  - E05.3 Description
  - E05.4 Schema
  - E05.5 Robots etiketleri
  - E05.6 İç linkler / menü
  - E05.7 Görseller ve alt metinleri
  - E05.8 Mobilde etkileşim gerektiren ana içerik (Google yüklemez); görsel URL'leri her yüklemede değişmiyor; mobile özel kaynaklar robots.txt ile engelli değil 🟠
- **E06 İçeriği kapatan katmanlar** 📄 🟠
  - E06.1 Tam ekran modal / pop-up
  - E06.2 Çerez bandının kapladığı alan
  - E06.3 "Uygulamayı indir" bandı
  - E06.4 WhatsApp / canlı destek balonu içeriği veya butonları kapatıyor mu 🟡
  - E06.5 Sesli otomatik oynayan video 🟠
  - E06.6 `position: fixed / sticky` öğe envanteri (içeriği kapatıp kapatmadığı ekran görüntüsüyle doğrulanır) ℹ️
  - E06.7 KVKK / çerez bandı: ham HTML'de ana içerikten önce mi geliyor ve `data-nosnippet` ile sarılı mı (yoksa snippet'e girebilir); bant LCP öğesi mi; CLS yaratıyor mu; onay scripti render'ı engelliyor mu 🟡
- **E07 Reklam yoğunluğu** 📄 🟡
  - E07.1 Ekranın reklama ayrılan oranı
  - E07.2 İçerik arasına giren yapışkan reklamlar
- **E08 Gizli içerik** 📄 🟡
  - E08.1 Ana içerik sekme / akordeon arkasında
  - E08.2 "Devamını oku" ile kesilen metin
  - E08.3 Yüklemede kaydırmanın ele geçirilmesi
  - E08.4 URL `#` parçası korunuyor
  - E08.5 İlk ekranda "Yükleniyor" göstergesi veya JavaScript bekleyen boş hero alanı 🟠
- **E09 Ekran görüntüsü** 📄 ℹ️
  - E09.1 Mobil ve masaüstü ekran görüntüsü rapora eklenir
  - E09.2 Ekranın ilk görünen kısmında ne var (ana mesaj, CTA)
  - E09.3 H1 ilk ekranda görünüyor
  - E09.4 Ek görünümler: 360×800, 768×1024, 1366×768 ve karanlık mod

- **E10 Örtüşen öğeler** 📄 🟡
  - E10.1 Mobilde birbirinin üstüne binen buton, metin veya görseller
- **E11 Form kullanılabilirliği** 📄 🟡
  - E11.1 Etiketsiz form alanları
  - E11.2 Doğru giriş tipi (`tel`, `email`, `date`) → mobilde doğru klavye (rezervasyon formu için önemli)
- **E12 Sayfa iskeleti** 📄 ℹ️
  - E12.1 `<main>` alanı var

---

## F. Hız (Core Web Vitals)

- **F01 LCP** 🌐📄 🟠
  - F01.1 Değer (≤ 2,5 sn)
  - F01.2 LCP öğesi ne (görsel / metin / video)
  - F01.3 Kırılım: TTFB · kaynak yükleme gecikmesi · yükleme süresi · render gecikmesi
  - F01.4 LCP görseli için `preload` / `fetchpriority`
  - F01.5 Kötü eşiği: > 4 sn
  - F01.6 Alt parça dağılımı (web.dev rehberi, katı kural değil): TTFB ~%40 · kaynak yükleme gecikmesi < %10 · kaynak yükleme süresi ~%40 · öğe render gecikmesi < %10. Milisaniyeye çevrilmez **[DOĞRULANDI: web.dev Optimize LCP; AS'nin milisaniye değerleri Google kaynaklı değil, alınmadı]**
- **F02 INP** 🌐📄 🟠
  - F02.1 Değer (≤ 200 ms, yalnızca gerçek kullanıcı verisinde)
  - F02.2 Uzun görevler (laboratuvarda TBT ile)
  - F02.3 Ağır üçüncü taraf scriptler
  - F02.4 Kötü eşiği: > 500 ms
  - F02.5 INP kod kokuları: senkron XHR, ağır `localStorage` kullanımı, ekran altı bölümlerde `content-visibility: auto` yok ⚪
- **F03 CLS** 🌐📄 🟠
  - F03.1 Değer (≤ 0,1)
  - F03.2 Kayan öğeler
  - F03.3 Boyutsuz görsel / iframe / reklam alanı
  - F03.4 Web font kayması (`font-display`)
  - F03.5 Kötü eşiği: > 0,25
- **F04 Mobil trend** 🌐 🟡 `T`
  - F04.1 25 haftalık LCP / INP / CLS eğilimi
  - F04.2 Son 4 haftada kötüleşme
  - F04.3 Yöntem: son 4 haftanın ortalaması ile ilk 4 haftanın ortalaması karşılaştırılır; ±%5 içi "sabit"
- **F05 Sunucu yanıtı** 📄 🟡
  - F05.1 TTFB (< 800 ms)
  - F05.2 `Cache-Control` başlıkları
  - F05.3 CDN kullanımı
  - F05.4 Sıkıştırma
  - F05.5 TTFB kötü eşiği: > 1,8 sn
  - F05.6 Taramada tek HTML isteği > 2 sn ise tekrar ölçülür, tek ölçümle karar verilmez
- **F06 Veri kaynağı etiketi** 📄 (puan değil, zorunlu not)
  - F06.1 Gerçek kullanıcı / laboratuvar / veri yok
  - F06.2 Saha verisi URL düzeyinde mi, yoksa yalnızca alan adı (origin) düzeyinde mi; hangisi kullanıldıysa yazılır
  - F06.3 SPA'larda istemci tarafı gezinmeler CWV'de eksik ölçülür notu ℹ️
- **F07 Kaynak yükü** 📄 🟡
  - F07.1 Toplam sayfa ağırlığı
  - F07.2 Toplam JS boyutu
  - F07.3 Render'ı engelleyen CSS / JS
  - F07.4 Kullanılmayan CSS / JS
  - F07.5 Üçüncü taraf script sayısı (analytics, pixel, chat, harita)
  - F07.6 Web font sayısı ve boyutu
  - F07.7 Üçüncü taraf eşikleri: 8+ script 🟡, toplam > 300 KB 🟡, `async` / `defer` olmayan bloklayan üçüncü taraf script 🟠
  - F07.8 Kopya JavaScript ve gereksiz eski JavaScript (polyfill) ⚪
  - F07.9 Render'ı engelleyen CSS içinde `@import` zinciri 🟡
  - F07.10 Kritik başka alan adı kaynakları için `preconnect` / `dns-prefetch` yok ⚪
- **F08 Cihaz ayrımı** 📄 ℹ️
  - F08.1 Mobil ve masaüstü sonuçlar ayrı raporlanır

- **F09 Sunucu ve protokol** 🌐 🟡
  - F09.1 HTTP/2 desteği (Google tarayıcıları HTTP/1.1 varsayılan + HTTP/2 kullanır; HTTP/3 yalnızca kullanıcı hızı içindir, taramaya etkisi yok)
  - F09.2 `ETag` ve `Last-Modified` ikisi birden, 304 yanıtı; ikisi varsa Google `ETag`'i kullanır
  - F09.3 Statik dosyalarda (CSS, JS, görsel, font) uzun önbellek süresi
  - F09.4 DNS çözümleme süresi
  - F09.5 Sunucu / CDN konumu Türkiye'deki kullanıcıya yakın mı ℹ️
  - F09.6 Statik dosyada `max-age` < 7 gün uyarı; ≥ 30 gün ise `immutable` önerisi
  - F09.7 Sıkıştırılabilir her yanıt (CSS, JS, JSON, XML, SVG) br veya gzip ile geliyor 🟡
  - F09.8 DNS sağlığı: NS → A kaydı çözülüyor; yetkili sunucular, 8.8.8.8 ve 1.1.1.1 aynı cevabı veriyor; SOA / DNSSEC hatası yok (başarısızsa 🔴)
  - F09.9 Google tarayıcıları gzip, deflate ve br sıkıştırmasını destekler; sunucu 421 ile HTTP/2'den çıkabilir ℹ️

- **F10 FCP (ilk içerik boyaması)** 📄 🟡
  - F10.1 İyi ≤ 1,8 sn, kötü > 3 sn
- **F11 Lighthouse kategorileri** 📄 ⚪
  - F11.1 Performans puanı: ≥ 90 iyi, ≥ 50 orta
  - F11.2 TBT: iyi ≤ 200 ms, kötü > 600 ms (INP'nin laboratuvar karşılığı)
  - F11.3 Lighthouse SEO kategorisindeki her denetim ≥ 0,9
- **F12 Font yükleme** 📄 🟡
  - F12.1 `@font-face` içinde `font-display` yok
  - F12.2 Önceden yüklenen fontta `crossorigin` yok
  - F12.3 WOFF2 olmayan font dosyaları
  - F12.4 100 KB'ı aşan font dosyaları

---

## G. JavaScript render

- **G01 Ana içerik ham HTML'de** 📄 🔴
  - G01.1 Ham / render kelime sayısı oranı
  - G01.2 H1 ham HTML'de
  - G01.3 Ana gezinme linkleri ham HTML'de
  - G01.4 Eşik: ham HTML'de < 200 karakter içerik, render'da ≥ 500 karakter ve ≥ 3 kat → "içerik JavaScript'e bağlı" 🔴
- **G02 Title değişimi** 📄 🟠
  - G02.1 Ham ≠ render
  - G02.2 Ham HTML'de title boş
  - G02.3 Meta description ham ≠ render 🟡
- **G03 Canonical değişimi** 📄 🔴
  - G03.1 Ham'da yok, render'da var: Google buna izin veriyor (canonical'ı yalnızca JavaScript ile eklemek kabul) ⚪; asıl hata G03.2 (ikisi farklı) ya da birden fazla canonical
  - G03.2 İkisi farklı
- **G04 Robots değişimi** 📄 🔴
  - G04.1 Ham'da noindex var, JS kaldırıyor (Google yine de noindex uygulayabilir)
  - G04.2 JS sonradan noindex ekliyor
- **G05 Schema konumu** 📄 🟠
  - G05.1 Ham HTML'de
  - G05.2 Yalnızca render'da
  - G05.3 Fiyat / Offer bilgisi ham HTML'de
- **G06 Render yöntemi** 🌐 🟡
  - G06.1 Çatı tespiti (Next.js, Nuxt, React SPA, Vue SPA, Angular, WordPress)
  - G06.2 SSR / SSG / CSR sınıflandırması
  - G06.3 Konsol JavaScript hataları 🟠
  - G06.4 Hash (`#/sayfa`) tabanlı yönlendirme (Google `#` sonrasını ayrı sayfa saymaz) 🟠
- **G07 Dynamic rendering** 🌐 🟡 `T`
  - G07.1 Bota farklı HTML sunuluyor mu (teknik borç)
- **G08 Hata sayfalarında JS** 🌐 ⚪ `T`
  - G08.1 404 / 500 sayfalarında JS'e bağlı içerik
- **G09 Engellenen JS kaynakları** 🌐 🟠
  - G09.1 Render için gereken JS / CSS robots.txt ile engelli (A03.4 ile bağlantılı)

- **G10 `<noscript>` yedeği** 📄 ⚪
  - G10.1 JavaScript'e bağlı kritik içerik için `<noscript>` karşılığı var
- **G11 Genişletilmiş ham / render farkı** 📄 🟡
  - G11.1 H1 sayısı farkı
  - G11.2 İç link sayısı farkı
  - G11.3 Schema blok sayısı farkı
  - G11.4 Kelime sayısı farkı
  - G11.5 Render örneklemine noindex / canonical sorunu olan sayfalar da bilerek eklenir

- **G12 Önbellek ve Shadow DOM** 📄 ⚪
  - G12.1 JS / CSS dosya adlarında içerik parmak izi (`main.2bb85551.js`): Googlebot önbellek başlıklarını yok sayıp eski dosyayı kullanabilir
  - G12.2 Shadow DOM içeriği render edilmiş HTML'de görünüyor (`<slot>`)
- **G13 AMP** 📄 🟡 (AMP varsa)
  - G13.1 `rel="amphtml"` ↔ canonical eşleşmesi ve AMP geçerliliği
  - G13.2 AMP hâlâ gerekli mi (Top Stories için şart değil, ayrı sıralama avantajı yok)
  - G13.3 AMP runtime'ı (`ampproject.org`) Türkiye'den erişilebiliyor mu **[DOĞRULA: güncel engel durumu]**

---

## H. Arama motoru doğrulama ve bildirimleri

- **H01 IndexNow** 🌐 🟡 `T`
  - H01.1 Anahtar dosyası (`/{anahtar}.txt`) erişilebilir
  - H01.2 İçerik anahtarla aynı
  - H01.3 CMS eklentisi / otomatik bildirim var mı ℹ️
  - H01.4 Anahtarın son değişim tarihi (`Last-Modified`) ve son gönderim zamanı
  - H01.5 Anahtar dosyası kökte değilse her bildirimde `keyLocation` gönderiliyor; anahtar dosyası robots.txt ile engellenmemiş 🟡 **[DOĞRULANDI: indexnow.org belgesi. SR / AS'nin "robots.txt veya başlıkta anahtar bildirimi" iddiası resmî belgede yok, alınmadı]**
- **H02 Yandex Webmaster** 🌐 🟡 `T`
  - H02.1 `yandex-verification` meta etiketi veya doğrulama dosyası
- **H03 Google Search Console** 🌐 🟡 `T`
  - H03.1 `google-site-verification` meta etiketi (DNS ile doğrulandıysa görünmez, bilgi olarak not edilir)
- **H04 Bing Webmaster** 🌐 ⚪ `T`
  - H04.1 `msvalidate.01` meta etiketi (Copilot Bing indeksini kullanır)

- **H05 Analitik ve etiket kurulumu** 🌐 🟡
  - H05.1 GA4 / GTM / Yandex Metrica kurulu mu
  - H05.2 Aynı etiket iki kez yüklenmiş (çift sayım)
  - H05.3 Örneklemdeki tüm şablonlarda var mı
- **H06 Sitemap gönderimi** 🌐 ⚪
  - H06.1 GSC'ye gönderilmiş, hata yok (Google bağlıysa)

- **H07 Search Console "Arama üretken yapay zekâ" ayarı** 🌐 🟠 (manuel kontrol)
  - H07.1 Ayarlar → Arama üretken yapay zekâ: Dahil et (varsayılan) / Hariç tut / Üst mülkten devral
  - H07.2 "Hariç tut": site AI Overviews, AI Mode ve Discover üretken özetlerinden çıkar; eğitimi etkilemez, sıralama sinyali değildir
  - H07.3 Alt alan / bölge mülkü üst mülkten "Hariç tut"u sessizce devralıyor mu
  - H07.4 Not: Google yardım sayfası okunamadı (captcha); birden çok bağımsız kaynakla teyit edildi
- **H08 Google Haberler ve Discover** 🌐 🟡 (yalnızca haber / yayıncı sitesi)
  - H08.1 Haber sitemap'i: yalnızca son 2 günün haberleri, en fazla 1.000 `<news:news>`, `publication` (ad, dil), `publication_date`, `title`; her güncellemede yeni sitemap açılmaz
  - H08.2 `NewsArticle` işaretlemesi; başlık ve yayın zamanı ham HTML'de
  - H08.3 Discover: `max-image-preview:large`; görsel ≥ 1200px genişlik, > 300.000 piksel, 16x9; logo değil
  - H08.4 Haberler alt alan adında mı alt klasörde mi (alt alan yeni site gibi davranır)
  - H08.5 Google Haberler'e başvuru yoktur (2019'dan beri otomatik); Discover raporu ilk Discover gösteriminden sonra görünür ℹ️
  - H08.6 Tercih edilen kaynaklar düğmesi / derin linki (yalnızca alan adı / alt alan adı siteleri) ℹ️

---

## I. Sitemap

- **I01 Bulunabilirlik** 🌐 🟠
  - I01.1 robots.txt'deki adres
  - I01.2 `/sitemap.xml`
  - I01.3 `/sitemap_index.xml`
  - I01.4 CMS yolları (`/wp-sitemap.xml`, `/sitemap-0.xml`)
- **I02 XML geçerliliği** 🌐 🔴 `T`
  - I02.1 Ayrıştırılabiliyor
  - I02.2 Doğru namespace
  - I02.3 gzip ise açılabiliyor
  - I02.4 UTF-8
  - I02.5 `&` gibi özel karakterler kaçışlı
  - I02.6 Sitemap'te hreflang varsa `xmlns:xhtml` tanımlı 🟡
- **I03 Boyut sınırları** 🌐 🔴 `T`
  - I03.1 ≤ 50.000 URL
  - I03.2 ≤ 50MB sıkıştırılmamış
- **I04 Sitemap index yapısı** 🌐 🟠 `T`
  - I04.1 Alt dosyaların hepsi erişilebilir
  - I04.2 Index içinde index yok
  - I04.3 Bir index'te 100'den fazla sitemap ℹ️
  - I04.4 Yüzlerce küçük alt sitemap (ör. 3.000+ dosya × 1.000 URL): daha büyük dosyalar önerilir (~10.000 URL); toplu alt dosya isteklerinde 429 / 403 dönüyor mu 🟡
- **I05 `<lastmod>` geçerliliği** 🌐 ⚪ `T`
  - I05.1 Var mı (oran). `lastmod` zorunlu değildir; yokluğu "Getirilemedi" nedeni değildir (toplulukta yaygın yanlış)
  - I05.2 W3C tarih biçiminde
  - I05.3 Gelecek tarih yok
- **I06 Sahte `<lastmod>`** 🌐 ⚪ `T`
  - I06.1 Tüm URL'lerde aynı tarih
  - I06.2 Her taramada "bugün" görünüyor
  - I06.3 Bayat `lastmod`: sayfanın tespit edilen son değişikliğinden eski ⚪
- **I07 Yabancı host** 🌐 🟡 `T`
  - I07.1 Başka alan adına ait URL
  - I07.2 Başka hosttaki alt sitemap
  - I07.3 `localhost` veya test ortamı URL'leri (derlemeden kalma) 🔴
- **I08 URL temizliği** 🌐 🟡 `T`
  - I08.1 Aynı dosyada kopya URL
  - I08.2 Dosyalar arası kopya URL
  - I08.3 Bozuk biçimli URL
  - I08.4 Oturum kimliği / token içeren URL
  - I08.5 Türkçe karakterli URL'ler sitemap'te ve canonical'da aynı biçimde (ikisi de kodlu ya da ikisi de ham); sitemap UTF-8 ve BOM'suz 🟡
- **I09 Örneklem URL sağlığı** 🌐 🟠 `T`
  - I09.1 200 dönüyor
- **I10 Uygunsuz URL** 🌐 🟠 `T`
  - I10.1 noindex olanlar
  - I10.2 Yönlendirilenler
  - I10.3 Canonical olmayanlar
  - I10.4 robots.txt ile engelli olanlar
- **I11 Protokol** 🌐 🟡 `T`
  - I11.1 Sadece https
- **I12 Eski etiketler** 🌐 ℹ️ `T`
  - I12.1 `<priority>`, `<changefreq>` (Google yok sayar)
- **I13 Eksik sayfalar** 🌐 🟡 `T`
  - I13.1 Sitede olup sitemap'te olmayan önemli sayfalar
  - I13.2 Eşik: taranan indekslenebilir URL'lerin %5'ten fazlası sitemap'te yoksa 🟠; sitemap taranan sayfaların %10'undan azını listeliyorsa sitemap şüpheli, keşif taramayla yapılır
  - I13.3 Kapsama yüzdesi ve bölüm dağılımı (ör. `/araclar/*` %42) ℹ️
- **I14** → O04.1'e taşındı
- **I15 Görsel sitemap** 🌐 ⚪ `T`
  - I15.1 Araç görselleri için görsel sitemap uygunluğu
  - I15.2 Görsel sitemap: yalnızca `<image:image>` ve `<image:loc>` desteklenir, `<url>` başına en fazla 1.000; `caption`, `title`, `license`, `geo_location` eskidi (işaretlenir); başka alan adındaki görsel CDN'i Search Console'da doğrulanmış ⚪
- **I16 Hreflang sitemap tutarlılığı** 🌐 🟡 `T`
  - I16.1 Hreflang sitemap'teyse K bölümüyle aynı sonuç

- **I17 Sitemap getirme sorunu ("Getirilemedi")** 🌐 🟠
  - I17.1 Sitemaps API alanları: `isPending`, `lastDownloaded`, `errors`, `warnings` (Google bağlıysa)
  - I17.2 Gönderim zamanı sunucu / CDN loglarıyla eşleşiyor mu; `CF-Cache-Status: HIT` ise istek origin'e hiç gitmemiş olabilir
  - I17.3 URL Denetimi canlı testinin başarılı olması sitemap'in getirildiğini kanıtlamaz
  - I17.4 Sitemap tekrar tekrar silinip gönderilmemeli (kuyruğun başına atar)
- **I18 Önbellekten bayat sitemap** 🌐 🟡
  - I18.1 Sitemap yanıtında `Age`, `CF-Cache-Status`, `X-Cache`; en yeni `lastmod` ile en yeni yayınlanan URL karşılaştırılır; sitemap sayfa önbelleğinden hariç
- **I19 Sitemap kapsam ve biçim kuralları** 🌐 ⚪
  - I19.1 Search Console'a gönderilmeyen sitemap yalnızca kendi klasörü ve altını kapsar
  - I19.2 Başka sitenin URL'lerini içeren sitemap için iki site de doğrulanmış ya da her sitenin robots.txt'si referans veriyor
  - I19.3 `.txt` ve RSS / Atom geçerli biçimlerdir; HTML sitemap gönderilemez
- **I20 Video sitemap** 🌐 ⚪ (video varsa)
  - I20.1 `<loc>` izleme sayfası, `<video:player_loc>` oynatıcı, `<video:content_loc>` dosya; `expiration_date` yalnızca gerçekten süresi dolan videoda; `restriction` ISO 3166 kodlarıyla

---

## J. Görseller

- **J01 Alt metin varlığı** 📄 🟠
  - J01.1 `alt` özniteliği hiç yok
  - J01.2 İçerik görselinde `alt=""` (yanlışlıkla dekoratif)
  - J01.3 Dekoratif görseller doğru işaretli (`alt=""` / `role="presentation"`)
- **J02 Alt metin kalitesi** 📄 🟡
  - J02.1 Dosya adı alt olarak kullanılmış
  - J02.2 "resim", "görsel", "foto" gibi boş ifadeler
  - J02.3 Tüm görsellerde aynı alt
  - J02.4 Anahtar kelime doldurma
  - J02.5 Uzunluk (10-125 karakter)
- **J03 Alt metin dili** 📄 🟡
  - J03.1 Sayfa diliyle aynı
- **J04 Dosya boyutu** 📄 🟡
  - J04.1 Küçük görsel < 50KB
  - J04.2 İçerik görseli < 100KB
  - J04.3 Hero < 200KB
  - J04.4 Sayfadaki toplam görsel ağırlığı
  - J04.5 Uyarı / kritik eşikleri: küçük > 100 / > 200 KB, içerik > 200 / > 500 KB, hero > 300 / > 700 KB
- **J05 Format** 📄 🟡
  - J05.1 Gerçekte sunulan format (byte'tan, uzantıdan değil)
  - J05.2 `Vary: Accept` ile format pazarlığı
  - J05.3 Fotoğraf için PNG kullanımı
  - J05.4 Kontrol edilemeyen görseller "doğrulanmadı" diye işaretlenir
  - J05.5 Modern format kapsamı: doğrudan WebP / AVIF sunulan %, `<picture>` içinde modern kaynakla sunulan %, alternatifsiz eski formatta kalan %
  - J05.6 500 KB üstü animasyonlu GIF → `<video autoplay muted loop playsinline>` 🟡
  - J05.7 Fotoğraf için SVG ⚪
  - J05.8 İndekslenebilir `<img src>` biçimleri: BMP, GIF, JPEG, PNG, WebP, SVG, AVIF; dosya uzantısı gerçek türle aynı; satır içi SVG için `<title>`; aynı görsel her yerde aynı URL ile
- **J06 Duyarlı görsel** 📄 ⚪
  - J06.1 `srcset`
  - J06.2 `sizes`
  - J06.3 Gösterildiğinden çok büyük görsel (doğal boyut / ekrandaki boyut) 🟡
  - J06.4 `srcset` adaylarının hepsi birbirine 100px yakın ya da yalnızca `1x` (gerçek seçenek yok) ⚪
  - J06.5 `<picture>` dışında `srcset` varsa `sizes` şart 🟡
  - J06.6 Doğal boyutu 2.000px'i aşan görseller ⚪
  - J06.7 `srcset` / `<picture>` içinde `src`'li `<img>` yedeği var 🟡
- **J07 Hero'da lazy-load** 📄 🟠
  - J07.1 İlk ekrandaki görselde `loading="lazy"` yok
- **J08 Ekran altında lazy-load** 📄 ⚪
  - J08.1 Var
  - J08.2 Yöntem (native / JS kütüphanesi)
  - J08.3 JS lazy-loader `src`'ye yer tutucu koymuş ve `<noscript>` yok → tarayıcı gerçek görseli göremeyebilir 🟠
- **J09 LCP görsel önceliği** 📄 🟡
  - J09.1 `fetchpriority="high"`
  - J09.2 `preload`
  - J09.3 LCP dışı görsellerde `decoding="async"`; LCP görselinde `async` yok ⚪
- **J10 Boyut öznitelikleri** 📄 🟡
  - J10.1 `width` / `height`
  - J10.2 Ya da CSS `aspect-ratio`
  - J10.3 `width`/`height` oranı ekrandaki oranla %5'ten fazla farklı ⚪
- **J11 Dosya adı** 📄 ⚪ `T`
  - J11.1 Açıklayıcı, küçük harf, tireli
  - J11.2 Kamera adları (`IMG_`, `DSC_`, `DSCN_`) ve yalnızca hash'ten oluşan adlar (alt metni de zayıfsa) ⚪
- **J12 Sunum** 🌐 ⚪ `T`
  - J12.1 CDN
  - J12.2 `Cache-Control` süresi
- **J13 CSS arka plan görseli** 📄 🟡
  - J13.1 Önemli görsel (araç, hero) CSS `background-image` ile verilmiş (Google görsel olarak indekslemez)

- **J14 Görsellerin erişilebilirliği** 🌐📄 🟠
  - J14.1 Görsellerin durduğu CDN / alan adının robots.txt'si görselleri engelliyor mu
  - J14.2 Kırık görseller (404)

- **J15 Lisanslı görsel bilgisi (ImageObject)** 📄 ⚪
  - J15.1 `contentUrl` (`url` değil) ve `creator` veya `copyrightHolder`
  - J15.2 Önerilen: `license`, `acquireLicensePage`, `creditText`, `copyrightNotice`
- **J16 Görsel metadata gizliliği** 📄 ⚪
  - J16.1 EXIF / GPS konum bilgisi temizlenmiş (SEO faydası yok, gizlilik riski var)

- **J17 Tercih edilen görsel** 📄 🟡
  - J17.1 `primaryImageOfPage` ya da `mainEntity` / `mainEntityOfPage` üzerinde `image`, ve `og:image`
  - J17.2 Temsil edici, yüksek çözünürlüklü; logo değil, yazı ağırlıklı değil, aşırı en / boy oranı yok
- **J18 Video indeksleme** 📄 🟠 (video varsa)
  - J18.1 Video indekslenmiş bir izleme sayfasında (ana amacı tek video); blog, ürün ve kategori sayfaları genellikle uygun değil
  - J18.2 `<video>`, `<embed>`, `<iframe>` veya `<object>` ile gömülü; gizli değil, yüklenmek için tıklama / kaydırma istemiyor
  - J18.3 Video dosyası sabit URL'de ve taranabilir (robots.txt ile engelli değil, data URL değil)
  - J18.4 Küçük resim ≥ 60x30, desteklenen biçimde, Googlebot ve Googlebot-Image tarafından erişilebilir, tüm metadata'da aynı sabit URL

---

## K. Hreflang (yalnızca çok dilli sitede)

- **K01 Çok dillilik tespiti** 🌐
  - K01.1 `<html lang>`
  - K01.2 URL yolu (`/en/`, `/de/`)
  - K01.3 Alt alan adı
  - K01.4 Dil seçici
- **K02 Kendini gösterme** 📄 🔴
  - K02.1 Her sayfada kendi diline hreflang
  - K02.2 Kendi URL'si canonical ile birebir aynı
- **K03 Karşılıklı dönüş** 🌐 🔴 `T`
  - K03.1 A→B varsa B→A
  - K03.2 Tüm diller birbirini gösteriyor
  - K03.3 Dönüş linkleri yalnızca taramanın ulaştığı alternatifler için değerlendirilir
- **K04 x-default** 📄 🟡
  - K04.1 Yedek sayfa varsa tanımlı
  - K04.2 Tek tane
- **K05 Dil kodu** 📄 🟠
  - K05.1 ISO 639-1 (`tr`, `en`, `de`, `ru`, `ar`)
  - K05.2 Üç harfli kod yok (`tur`, `eng`)
  - K05.3 Tire yerine alt çizgi (`en_GB`) 🟠
  - K05.4 Bilinen hatalı kodlar: `jp` → `ja`, `iw` → `he`, `in` → `id`; Çince için betik alt etiketi (`zh-Hans`, `zh-Hant`)
- **K06 Bölge kodu** 📄 🟠
  - K06.1 ISO 3166-1 (`en-GB`; `en-uk` değil)
  - K06.2 Bölge tek başına kullanılmamış
- **K07 Canonical uyumu** 📄 🟠
  - K07.1 Hreflang yalnızca canonical sayfalarda
- **K08 Biçim tutarlılığı** 🌐 🟡 `T`
  - K08.1 Hepsi https
  - K08.2 Sondaki `/` tutarlı
- **K09 Dil etiketi uyumu** 📄 🟡
  - K09.1 `<html lang>` hreflang ile aynı
  - K09.2 Sayfa içeriğinin gerçek dili ile aynı

- **K10 Hreflang çakışması** 📄 🟠
  - K10.1 Aynı kod farklı URL'leri gösteriyor (Google seti tümden yok sayar)
  - K10.2 Aynı kod aynı URL'ye tekrar yazılmış (temizlik) ⚪
  - K10.3 Birden çok kod aynı URL'yi gösteriyor (hata değil, strateji belirsizliği) ℹ️
- **K11 Uygulama yöntemi** 🌐 🟡
  - K11.1 HTML ve sitemap'teki hreflang setleri birbirinden farklı
  - K11.2 İki yöntem birden kullanılmış (birini seç) ⚪
  - K11.3 50'den fazla varyantta sitemap yöntemi önerilir
  - K11.4 PDF gibi dosyalarda HTTP `Link` başlığıyla hreflang
- **K12 Çok alan adlı hreflang** 🌐 🟡
  - K12.1 Her iki alan adında dönüş etiketleri var
  - K12.2 Hreflang hedefi olan her alan adı GSC'de doğrulanmış
- **K13 Hreflang kararı** 🌐 ℹ️
  - K13.1 Örneklemde hiç hreflang yoksa "tek dilli site, geçti" (yanlış alarm yok)
  - K13.2 GEÇTİ / DÜZELT / BOZUK: dönüş etiketi eksik sayfa oranı %25 ve %50 eşikleriyle

- **K14 Diller arası dengesiz indeksleme** 🌐 ℹ️
  - K14.1 Bir dil sürümü indekste, diğeri "Google'da yok" (GSC'de dil bazında karşılaştırma)

---

## L. Schema / yapısal veri

- **L01 Varlık** 📄 🟠
  - L01.1 JSON-LD
  - L01.2 Microdata
  - L01.3 RDFa
  - L01.4 Blok sayısı ve tipler listesi
- **L02 Biçim** 📄 ℹ️
  - L02.1 JSON-LD dışındakiler için JSON-LD önerisi
- **L03 Sözdizimi** 📄 🔴
  - L03.1 JSON ayrıştırılabiliyor
  - L03.2 Sondaki virgül, tırnaksız anahtar
  - L03.3 HTML karakter kodları bozulmuş
  - L03.4 Aynı tipten çelişen birden fazla blok 🟡
- **L04 `@context` / `@type`** 📄 🔴
  - L04.1 Belgede `@context` var (`@graph` öğeleri devralır)
  - L04.2 Her varlıkta `@type` (`@graph` kabının kendisi hariç)
  - L04.3 `@context` tam olarak `https://schema.org` (küçük harf, https, sonda `/` yok) 🟡
- **L05 Zorunlu alanlar** 📄 🟠
  - L05.1 `LocalBusiness` / `AutoRental`: name, address
  - L05.2 `Product`: name + (offers veya review veya aggregateRating)
  - L05.3 `Offer`: price, priceCurrency
  - L05.4 `BreadcrumbList`: her öğede position ve name; `item` son öğe hariç her öğede
  - L05.5 `Review` / `AggregateRating`: puan değeri, yorum sayısı
  - L05.6 `availability` schema.org adresi olarak (`https://schema.org/InStock`), düz metin değil 🟡
  - L05.7 `address` düz metin değil `PostalAddress` nesnesi 🟠
  - L05.8 `BreadcrumbList` en az 2 öğe, her `position` pozitif tam sayı
  - L05.9 `Review`: `reviewRating` ve `author` var; `itemReviewed` iç içe yorumda yazılmaz; `ratingValue` varsayılan 1-5, farklı ölçekte `bestRating` / `worstRating`; `AggregateRating`'de `ratingCount` veya `reviewCount`
  - L05.10 `Product` (araç sayfası): `sku` veya benzeri tanımlayıcı ⚪; Offer'da `url`
  - L05.11 `AggregateRating`: `ratingCount` veya `reviewCount` var
- **L06 Önerilen alanlar** 📄 ⚪
  - L06.1 İşletme: telephone, url, geo, openingHoursSpecification, image, priceRange
  - L06.2 Ürün: image, description, brand
  - L06.3 Yazı: author, datePublished, dateModified, image
  - L06.4 Yazı (Article / BlogPosting): `author` metin değil `Person` + `url`, `author.name` yalnızca isim ("yazan:", unvan, site adı yok); görsel ≥ 50.000 piksel, tercihen 16x9 / 4x3 / 1x1; tarihlerde saat dilimi (`+03:00`). `publisher.logo` ve `mainEntityOfPage` Google belgesinde yok, yalnızca iyi uygulama ⚪
- **L07 Yer tutucu metin** 📄 🔴
  - L07.1 `[Şirket Adı]`, `lorem ipsum`, `example.com`
  - L07.2 `TODO`, `REPLACE`, `INSERT` işaretleri
- **L08 Göreli URL** 📄 🟡
  - L08.1 Tüm URL'ler mutlak
- **L09 Tarih biçimi** 📄 🟡
  - L09.1 ISO 8601
  - L09.2 `dateModified`, `datePublished`'dan önce 🟡
  - L09.3 İçerik esaslı değişmeden tarih güncellenmiyor (sahte tazelik) ⚪
- **L10 Kaldırılmış tipler** 📄 🟡
  - L10.1 HowTo
  - L10.2 VehicleListing (araç için `Product` + `Offer` öner)
  - L10.3 SpecialAnnouncement, ClaimReview, EstimatedSalary, LearningVideo, CourseInfo
  - L10.4 `WebSite` + `SearchAction` (sitelinks arama kutusu Kasım 2024'te kaldırıldı; zararı yok, fayda da yok) ℹ️
- **L11 FAQPage** 📄 ℹ️ **[DOĞRULANDI: Google Search güncellemeleri, 8 May 2026 "Deprecating the FAQ rich result feature" (7 May 2026'dan itibaren gösterilmiyor) ve 15 Haz 2026 belge kaldırma; Search Gallery'de artık yok]**
  - L11.1 Var ise "zengin sonuç vermiyor" bilgisi, kaldırma önerilmez · SR ve AS'deki "devlet / sağlık sitelerine kısıtlı" bilgisi 2023'ten kalma, güncel değil
- **L12 Görünen içerikle uyum** 📄 🟠
  - L12.1 İşletme adı
  - L12.2 Telefon
  - L12.3 Adres
  - L12.4 Fiyat
  - L12.5 Puan ve yorum sayısı sayfada görünüyor
  - L12.6 Çalışma saatleri
  - L12.7 FAQ / soru-cevap işaretlemesi görünen soru ve cevaplarla kelimesi kelimesine aynı 🟠
- **L13 Yorum işaretleme kuralları** 📄 🔴
  - L13.1 İşletmenin kendi sitesinde kendisi için `AggregateRating` (Google yıldız göstermez) 🟡
  - L13.2 Sayfada görünmeyen yorumlar işaretlenmiş
  - L13.3 Sahte / gizli teşvikli yorum
- **L14 Türkiye biçimi** 📄 🟡
  - L14.1 `addressCountry: "TR"`
  - L14.2 `addressRegion` = il, `addressLocality` = ilçe
  - L14.3 Posta kodu 5 hane
  - L14.4 Telefon `+90` ile uluslararası biçimde
  - L14.5 `priceCurrency: "TRY"`
- **L15 Sayfa tipine göre eksik schema** 📄 🟡
  - L15.1 Ana sayfa: `AutoRental` / `LocalBusiness` veya `Organization` + `WebSite`
  - L15.2 Şube / şehir sayfası: `AutoRental` + `BreadcrumbList`
  - L15.3 Araç sayfası: `Product` + `Offer` veya `Service`
  - L15.4 Araç listesi: `ItemList` + `BreadcrumbList`
  - L15.5 Blog: `BlogPosting` + `BreadcrumbList`
  - L15.6 İletişim: `ContactPage`
  - L15.7 Hakkımızda: `AboutPage` + `Organization`
- **L16 Kimlik bağlantıları** 🌐📄 🟡
  - L16.1 `logo` en az 112x112px, taranabilir, beyaz zeminde düzgün görünüyor; Organization işaretlemesi ana sayfada veya hakkımızda sayfasında yeterli, her sayfada gerekmez
  - L16.2 `sameAs` (Google İşletme Profili, Instagram, Facebook, YouTube)
- **L17 Varlık grafiği** 🌐📄 ⚪
  - L17.1 `@id` ile Organization ↔ WebSite ↔ WebPage bağlantısı
  - L17.2 Aynı işletmenin her sayfada aynı `@id` ile tanımlanması
- **L18 Zengin sonuç özeti** 📄 ℹ️
  - L18.1 Sayfa hangi zengin sonuçlara uygun (breadcrumb, ürün, yerel işletme)

- **L19 VideoObject** 📄 🟡
  - L19.1 Zorunlu: `name`, `thumbnailUrl`, `uploadDate`; `description` önerilir
  - L19.2 `contentUrl` veya `embedUrl`
  - L19.3 `duration` ISO 8601 biçiminde
- **L20 Schema içindeki görseller** 📄 🟡
  - L20.1 Schema'da geçen görsel URL'leri 200 dönüyor
- **L21 Rakip kıyası** 📄 ℹ️
  - L21.1 Hedef aramada ilk 10 sonucun 6 veya daha fazlasında olan schema tipi bu sayfada yok
- **L22 Schema ekleme kuralı** 📄 ℹ️
  - L22.1 Sırf bulguyu kapatmak için genel tip (Organization vb.) eklenmez; site geneli işaretleme ilgisiz sayfa tiplerine kopyalanmaz

- **L23 Genel yapısal veri kuralları** 📄 🟠
  - L23.1 İşaretleme içeren sayfa robots.txt / noindex / erişim kısıtıyla engelli değil
  - L23.2 Gizli içerik işaretlenmemiş (yalnızca görünen içerik)
  - L23.3 Şemadaki görseller taranabilir ve indekslenebilir (robots.txt dahil)
  - L23.4 Görünen yorumların tamamı işaretli (bir alt küme değil); en özel tip kullanılmış
  - L23.5 Kopya ana sayfa varyantlarında (http / https, www / www'siz) aynı yapısal veri
- **L24 Ürün varyantları** 📄 🟡 (e-ticaret varsa)
  - L24.1 `ProductGroup` + `hasVariant` / `variesBy` / `productGroupID`
  - L24.2 Varyant URL'lerinin canonical stratejisi tutarlı (parametresiz ana URL'ye ya da bilinçli olarak kendine)
- **L25 Mağaza listeleme alanları** 📄 ⚪ (e-ticaret varsa)
  - L25.1 `shippingDetails`, `hasMerchantReturnPolicy`, GTIN / barkod

---

## M. Yapay zekâ ajanı sinyalleri

- **M01 JavaScript'siz içerik** 📄 🟠
  - M01.1 G01 sonucunu kullanır (ayrı ölçüm yok)
- **M02 robots.txt hatası** 🌐 🔴
  - M02.1 A02 sonucunu kullanır
- **M03 Agent-UX puanı** 🌐 ℹ️ `T`
  - M03.1 Ajan erişilebilirliği gözlemleri (başarısızlık sayılmaz; fırsat olarak yazılır). M grubunun hiçbiri Google sıralama sinyali değildir; çoğu "uygulanamaz" olan yüksek puan "hazır" demek değildir

- **M04 llms.txt** 🌐 ℹ️
  - M04.1 `/llms.txt` durum kodu; düz metin, özet ve linkler içeriyor. Google Search llms.txt'yi yok sayar; Google için yeni makine okunur dosya ya da Markdown gerekmez
  - M04.2 İçindeki linkler çalışıyor
- **M05 Markdown kopya** 📄 ℹ️
  - M05.1 `Accept: text/markdown` isteğine `text/markdown` + `Vary: Accept` yanıtı
  - M05.2 `<link rel="alternate" type="text/markdown">` var ve çalışıyor
  - M05.3 Giriş gerektiren sayfalarda Markdown kopya yok
- **M06 Ajan keşif dosyaları** 🌐 ℹ️
  - M06.1 `/.well-known/` altında MCP, API kataloğu, OpenAPI, OAuth ve ajan beceri dosyaları (varsa listelenir)

---

## N. Sayfa içi SEO

Ölçüm: `seo-crew sayfa`. Diğer gruplarda zaten olanlar (canonical, robots, viewport, alt, karışık içerik, URL, HTML boyutu, JSON-LD sözdizimi) burada tekrarlanmaz.

- **N01 Sayfa tipi tespiti** 📄 ℹ️
  - N01.1 Ana sayfa / şehir-şube / araç / araç listesi / blog / iletişim / hakkımızda / diğer
  - N01.2 B08 kelime eşiği, L15 schema beklentisi ve N02-N03 kuralları bu tipe göre seçilir
- **N02 Title** 📄 🟠
  - N02.1 Var 🔴
  - N02.2 Tek tane
  - N02.3 Boş değil
  - N02.4 Uzunluk 30-60 karakter (aşarsa "sonuçlarda kesilebilir"; Google'ın resmî sınırı yok) 🟡
  - N02.5 Sayfanın konusunu / ana anahtar kelimeyi içeriyor
  - N02.6 İçerikte karşılığı var (title-not-reflected-in-content) 🟡
  - N02.7 Marka adı tutarlı biçimde (sonda, aynı ayraçla) ⚪
  - N02.8 Bozuk Türkçe karakter (`Ä±`, `ÅŸ`) yok 🟠
  - N02.9 Title piksel genişliği (Arial 20px, 580px referans): ≥ 550px "yakın", > 580px "kesilebilir" (karakter sayısından daha doğru) ⚪
  - N02.10 Sayfanın GSC'deki en çok gösterim alan sorgusu (≥ 50 gösterim): terimlerinin %60'tan azı title, description, H1 veya içerikte geçiyorsa inceleme 🟡 (Google bağlıysa)
  - N02.11 Google'ın title'ı yeniden yazmasına yol açanlar: yarı boş title (yalnızca "| Marka"), eskimiş yıl, dil / alfabe uyuşmazlığı, her sayfada tekrar eden başlık stilindeki üst bant metni 🟡
- **N03 Meta description** 📄 🟡
  - N03.1 Var
  - N03.2 Tek tane
  - N03.3 Uzunluk 120-160 karakter yalnızca kesilme notu; Google'a göre description için uzunluk sınırı yok
  - N03.4 Title'ı tekrar edip kalıp bir CTA ile bitmiyor (şablon açıklama)
  - N03.5 İçerikte karşılığı var
  - N03.6 Bozuk Türkçe karakter yok
- **N04 Site genelinde benzersizlik** 🌐 🟠 `T`
  - N04.1 Aynı title'ı kullanan sayfa grupları (sayfalanmış seriler hariç: Google bunların ayrı title istemediğini söyler)
  - N04.2 Aynı description'ı kullanan sayfa grupları
  - N04.3 Aynı H1'i kullanan sayfa grupları
  - N04.4 Şehir adı dışında birebir aynı şablon metadata
- **N05 Kopya meta etiketleri** 📄 🟠
  - N05.1 Birden fazla title / description / robots etiketi
- **N06 H1** 📄 🟠
  - N06.1 Var
  - N06.2 Birden fazla (tek başına nadiren sorun) ⚪
  - N06.3 Boş ya da sadece alt metinsiz görsel değil
  - N06.4 Sayfa amacıyla uyumlu
  - N06.5 Duyarlı tasarım yüzünden HTML'de ayrı mobil ve masaüstü H1'i 🟡
- **N07 Başlık hiyerarşisi** 📄 🟡
  - N07.1 Ana içerikte seviye atlama yok (H2 → H4)
  - N07.2 H2'ler açıklayıcı
  - N07.3 Başlık etiketleri sadece stil için kullanılmamış (footer'da H2 yığını)
- **N08 Belge temelleri** 📄 🟡
  - N08.1 `<!DOCTYPE html>`
  - N08.2 `charset` tanımlı
  - N08.3 HTML charset ile HTTP başlığı aynı
  - N08.4 `<html lang>` var (Türkçe sayfada `tr`) 🟠
  - N08.5 `<frame>` / `<frameset>` kullanımı
  - N08.6 Eski HTML etiketleri (`<font>`, `<center>`)
  - N08.7 Yer tutucu metin (`lorem ipsum`, "buraya yazı gelecek") 🔴
- **N09 Open Graph** 📄 🟡
  - N09.1 `og:title`
  - N09.2 `og:description`
  - N09.3 `og:image` var ve 200 dönüyor
  - N09.4 `og:image` boyutu (1200×630 önerisi) ⚪
  - N09.5 `og:url` canonical ile aynı
  - N09.6 `og:type`
  - N09.7 `og:locale` = `tr_TR` ⚪
  - N09.8 `og:image:width` / `og:image:height` etiketleri ⚪
  - N09.9 Değer kuralları: `og:title` 10-60, `og:description` 50-200 karakter; `og:image` ve `og:url` mutlak URL; `og:site_name` var ⚪
- **N10 Twitter / X kartı** 📄 ⚪
  - N10.1 `twitter:card`
  - N10.2 `twitter:title`, `twitter:description` (yoksa OG'ye düşer, bilgi)
  - N10.3 `twitter:card` geçerli değer (`summary`, `summary_large_image`, `app`, `player`); `twitter:title` ≤ 70 karakter; `twitter:image` ⚪
- **N11 Link kalitesi** 📄 🟡
  - N11.1 Metinsiz link (görsel linkte alt yok)
  - N11.2 Genel anchor metni: İngilizce liste + **Türkçe liste** ("tıklayın", "buraya", "devamı", "detaylar", "incele")
  - N11.3 http'ye giden linkler
  - N11.4 Sayfadaki iç link sayısı
  - N11.5 Dış link sayısı ve hedeflerin güvenilirliği
  - N11.6 Ücretli / reklam linklerinde `rel="sponsored"`, kullanıcı içeriğinde `rel="ugc"`
  - N11.7 `target="_blank"` linklerde `rel="noopener"` ⚪
  - N11.8 Aynı hedefe sayfa başına tek link; H1 içinde link yok ⚪
  - N11.9 Dış linkler zararlı site listesine karşı kontrol 🟠: kendi siten için ücretsiz Safe Browsing API (yalnızca ticari olmayan kullanım); ajans / müşteri işinde **Web Risk API** (aylık 100.000 sorguya kadar ücretsiz) **[DOĞRULANDI: developers.google.com/safe-browsing, cloud.google.com/web-risk/pricing]**
- **N12 Temel içerik sinyalleri** 📄 🟡
  - N12.1 Kelime sayısı, N01 sayfa tipinin alt sınırına göre (B08 ile aynı veri)
  - N12.2 Yayın / güncelleme tarihi görünür (blog) ⚪
  - N12.3 Anahtar kelime doldurma şüphesi (aynı kalıbın anormal tekrarı)
- **N13 Favicon** 🌐 ⚪
  - N13.1 `<link rel="icon">` var
  - N13.2 Kare, en az 8x8px, 48x48px'ten büyüğü önerilir; biçim BMP, GIF, ICO, PNG, JPEG, PPM veya TIFF (SVG ve WebP listede yok: yalnızca SVG favicon varsa 🟡)
  - N13.3 Ana sayfadan erişilebilir, robots.txt ile engelli değil
  - N13.4 `rel` değerleri: `icon`, `shortcut icon`, `apple-touch-icon`, `apple-touch-icon-precomposed`; favicon URL'si sabit; eski favicon URL'leri eski görseli sunmuyor; Googlebot-Image erişebiliyor; host başına bir favicon (alt klasör desteklenmez); birden çok boyut sunulması önerilir 🟡

> **Kapsam dışı (seo-icerik'te kalır):** E-E-A-T, okunabilirlik puanı, içerik derinliği, yazar bilgisi, AI alıntılanabilirlik. seo-teknik sadece N12'deki temel sinyalleri ölçer.

- **N14 Kırık kaynaklar ve dış linkler** 📄 🟠
  - N14.1 404 dönen CSS / JS / font dosyaları
  - N14.2 Kırık dış linkler (4xx / 5xx)
  - N14.3 Dış linklerde yönlendirme zinciri ⚪
  - N14.4 Kırık dış link doğrulama yöntemi: önce HEAD, 405 / 501 alırsa GET; 401 / 403 / 451 "kısıtlı" sayılır (kırık değil); aynı durumla iki deneme = kesin kırık; 429 = hız sınırı
- **N15 Görünür breadcrumb** 📄 ⚪
  - N15.1 Sayfada görünür breadcrumb var
  - N15.2 `BreadcrumbList` schema'sı ile aynı yol

- **N16 Site adı** 🌐 🟠
  - N16.1 Ana sayfada `WebSite` JSON-LD: `name` (zorunlu), `url` = ana sayfa canonical'ı (zorunlu), isteğe bağlı `alternateName`
  - N16.2 Ad `<title>`, `og:site_name` ve ana başlıkla tutarlı
  - N16.3 Tüm kopya ana sayfa varyantlarında aynı işaretleme; alt klasör siteler desteklenmez
  - N16.4 Ana sayfanın kendisi indeksli (başka alan adına canonical kaybolmamış); Türkçe karakterli adın düzgün göründüğü kontrol edilir
- **N17 Yayın tarihi** 📄 🟡 (blog / haber sayfaları)
  - N17.1 Görünür "Yayınlandı" / "Güncellendi" tarihi `datePublished` / `dateModified` ile aynı
  - N17.2 Gelecek tarih ya da etkinlik tarihi yayın tarihi gibi gösterilmiyor; sayfada başka tarih az

---

## O. Site mimarisi ve ölçekli sayfalar

Tasarımı seo-strateji yapar; seo-teknik mevcut sitenin bu tasarıma uyup uymadığını ölçer.

- **O01 Mimari uyumu** 🌐 🟡 `T`
  - O01.1 URL hiyerarşisi sektör şablonuyla uyumlu (`/lokasyonlar/şehir/`, `/araclar/sinif/`)
  - O01.2 Her şehir ve kategori için hub (üst) sayfa var
  - O01.3 Hub sayfa altındaki tüm sayfalara link veriyor
  - O01.4 Aynı türden sayfalar farklı klasörlere dağılmamış
- **O02 Hub-spoke link matrisi** 🌐 🟠 `T`
  - O02.1 Her alt sayfa hub sayfasına link veriyor
  - O02.2 Hub sayfa her alt sayfaya link veriyor
  - O02.3 Küme içi çapraz link (alt sayfa başına 2-3)
  - O02.4 Her sayfaya en az 3 iç link geliyor
  - O02.5 Her sayfaya hub'dan en fazla 2 tıkla ulaşılıyor
  - O02.6 Linkler içerik içinde (sadece menü / footer'da değil)
  - O02.7 Anchor metinleri açıklayıcı ve çeşitli
- **O03 Ölçekli sayfa özgünlüğü** 🌐 🔴 `T`
  - O03.1 Şablon gruplarının tespiti (aynı yapıdaki sayfalar: şehir, araç sınıfı, şehir × araç)
  - O03.2 Sayfa başına özgünlük yüzdesi (gövde metni; menü ve footer hariç)
  - O03.3 %40 altı → zayıf 🟠, %30 altı → kritik 🔴
  - O03.4 "Boşluk doldurma" tespiti: sayfalar arasında yalnızca şehir / araç adı farklı
  - O03.5 Metadata şablon riski (title / description çiftleri karşılaştırılarak)
  - O03.6 300 kelime altı ölçekli sayfalar
  - O03.7 Paylaşılan şablon metni sayfanın %60'ından fazlası → ceza riski 🟠
- **O04 Ölçek kapıları** 🌐 🟠 `T`
  - O04.1 Şehir sayfası 30+ uyarı (en az %60 özgün içerik şartı), 50+ dur ve gerekçe iste (eski I14)
  - O04.2 Toplam ölçekli sayfa 100+ ise inceleme uyarısı, 500+ ise dur
  - O04.3 Yayın hızı: aynı gün `lastmod`'lu yüzlerce yeni sayfa (toplu yayın riski)
- **O05 Kanibalizasyon** 🌐 🟠 `T`
  - O05.1 Aynı ana kelimeyi hedefleyen birden fazla sayfa (title ve H1 örtüşmesi)
  - O05.2 GSC'de aynı sorgu için sıralama paylaşan birden fazla URL (Google bağlıysa)
  - O05.3 Birleştirme veya ayrıştırma önerisi (seo-strateji'ye devir)
  - O05.4 Toplu üretilmiş sayfa ile elle yazılmış sayfa çakışıyorsa canonical elle yazılandır 🟠
  - O05.5 Alt alan adları arası kanibalizasyon (`blog.site.com` ile `site.com/blog/` aynı konuda) 🟠
- **O06 Ölçekli sayfaların indeks durumu** 🌐 🟡 `T`
  - O06.1 Şablon grubu başına yayındaki sayfa ile indeksteki sayfa oranı (Google bağlıysa)
  - O06.2 "Tarandı, dizine eklenmedi" oranı yüksek şablon grupları
  - O06.3 Aylık sayım: indekslenen ile hedeflenen sayfa sayısı

- **O07 Eksik sayfa** 🌐 🟠
  - O07.1 İşletmenin sunduğu her hizmet / şehir / araç sınıfı için bir sayfa var (liste ana sayfadan çıkarılır ya da kullanıcıya sorulur)
  - O07.2 Karşılığı olmayan her kalem "eksik sayfa" olarak seo-strateji'ye devredilir

---

## Rapor yapısı: önce site, sonra sayfa sayfa

**Hangi sayfalar denetlenir?**
- Hızlı modda: verilen tek sayfa (+ 🌐 kontroller)
- Tam modda: sitemap'teki tüm sayfalar. Başlamadan önce sitemap'teki sayfa sayısını söyleyip **"Kaç sayfa denetleyeyim?"** diye sorulur. Cevap boş gelirse ya da cevap alınamazsa **100** kullanılır (`--limit` verilmişse soru sorulmaz). Sınır aşılırsa her şablondan (şehir, araç, blog...) eşit örneklem alınır ve raporda kaç sayfanın atlandığı yazılır.

**1. Bölüm: Site geneli** (`teknik-<tarih>/00-site-geneli.md`)
1. Genel teknik puan ve kategori tablosu
2. 🌐 kontrollerin sonuçları
3. 📄 kontrollerin site özeti: "Alt metin eksik: 100 sayfanın 42'sinde"
4. **Şablon bazlı sorunlar:** aynı sorun bir şablonun tüm sayfalarında varsa tek madde olarak yazılır ("Tüm araç sayfalarında `og:image` yok → şablonda bir kez düzelt")
5. Öncelikli iş listesi: 🔴 → 🟠 → 🟡 → ⚪
6. En kötü 10 sayfa (puana göre)

**2. Bölüm: Sayfa sayfa** (`teknik-<tarih>/sayfalar/<url-slug>.md`)
- Her sayfa için: sayfa puanı, sayfa tipi, 📄 kontrollerin sonucu, o sayfaya özel sorunlar, o sayfa için üretilen schema / meta önerisi
- Şablon kaynaklı sorunlar sayfa raporunda tekrar açılmaz, sadece "şablon sorunu, bkz. site raporu" diye bağlanır

**3. Bölüm: Sayfa tablosu** (`teknik-<tarih>/sayfa-tablosu.csv`)
- Her satır bir sayfa: URL, tip, puan, 🔴/🟠/🟡/⚪ sayıları, title, description uzunluğu, H1, kelime sayısı, LCP, durum kodu. Excel'de sıralanabilir.

---

## Önceki raporla karşılaştırma

- Aynı site için önceki teknik rapor varsa sonuçlar karşılaştırılır
- Site raporunun başına "Son denetimden bu yana" kutusu: puan farkı, düzelen sorunlar, yeni çıkan sorunlar, kötüleşen sayfalar
- Sürekli izleme (her yayından sonra otomatik) seo-izleme ajanının işi; burada sadece iki rapor arası fark verilir

---

## Manuel kontrol listesi

Ajanın erişemediği ama teknik sağlık için şart olan kontroller. Raporun sonunda kullanıcıya işaretlemesi için liste olarak verilir:

- [ ] GSC → Güvenlik ve Manuel İşlemler → **Manuel işlemler**: ceza var mı
- [ ] GSC → **Güvenlik sorunları**: hack / zararlı yazılım uyarısı var mı
- [ ] GSC → Ayarlar → **Tarama istatistikleri**: yanıt süresi, ana makine sorunları, 5xx oranı
- [ ] GSC → **Sayfa dizine ekleme** raporu: "Tarandı, dizine eklenmedi" ve "Bulundu, dizine eklenmedi" sayıları
- [ ] Yandex Webmaster → **Site teşhisi** ve **Güvenlik ihlalleri**
- [ ] Hosting paneli: sunucu kesinti geçmişi, PHP sürümü (C15 doğrulaması)
- [ ] Cloudflare / WAF: bot kuralları Googlebot ve Yandex'i engellemiyor (A13 doğrulaması)

- [ ] GSC → Ayarlar → **Arama üretken yapay zekâ**: "Hariç tut" seçili mi (H07)
- [ ] GSC → **Üretken yapay zekâ performans raporu**: AI Overviews / AI Mode gösterimleri
- [ ] Yandex Webmaster → **Bölgesellik**: bölge atanmış mı (adres / telefondan atanır, değişiklik ~1 hafta moderasyon)
- [ ] Yandex Webmaster → **Aranabilen sayfalar** ve tarama istatistikleri yanıt kodları
- [ ] Cloudflare → **Bot Fight Mode** kapalı mı ya da doğrulanmış botlar muaf mı (A13)
- [ ] Türkiye'den ve farklı ISS'lerden (Türk Telekom, Turkcell, Vodafone) erişim testi (A13, A17)

---

## Diğer ajanlara devir

seo-teknik kendi alanı dışındaki bulguları düzeltmeye çalışmaz; ilgili ajana iş olarak devreder. Site raporunun sonunda "Devredilen işler" bölümü:

| Bulgu | Devredilen ajan | Ne devredilir |
|---|---|---|
| B08 / N12 zayıf içerik, B08.4 birbirine benzeyen şehir sayfaları | **seo-icerik** | Sayfa listesi + sayfa tipi + mevcut kelime sayısı → içerikçiye brif |
| N02-N04 title / description sorunları (içerik yazımı gereken) | **seo-icerik** | Sayfa listesi + mevcut metadata + sorun |
| L15 `AutoRental` / `LocalBusiness` schema, NAP uyumsuzluğu (L12) | **seo-yerel** | Şube sayfaları + adres / telefon / saat tutarsızlıkları |
| O04 50+ şehir sayfası, O01 / D08 mimari uyumsuzluk | **seo-strateji** | Sayfa sayısı + şablon yapısı + uyumsuzluk listesi |
| O05 kanibalizasyon | **seo-strateji** | Çakışan URL'ler + sorgular → birleştirme / ayrıştırma kararı |
| O03 özgünlüğü düşük şablon grupları | **seo-icerik** | Şablon grubu + özgünlük % + örnek sayfalar → dinamik blok brifi |
| A09 / A10 AI bot kararları, llms.txt | **seo-ai-arama** | robots.txt durumu |
| Düzeltme sonrası takip | **seo-izleme** | Düzeltilen URL'ler için başlangıç ölçümü |

---

## Kaçınılacak yanlış tavsiyeler

Ajan raporda bunları önermez; sitede ya da önceki raporda görürse düzeltir:

| Yanlış | Doğrusu |
|---|---|
| "Google Haberler'e başvurun" | 2019'dan beri başvuru yok, değerlendirme otomatik |
| "Türkiye'de sunucu sıralama faktörüdür" | Kanıt yok; yalnızca hız (TTFB) ve erişim meselesi |
| Blog / e-ticaret sayfaları için Indexing API (Rank Math Instant Indexing vb.) | Resmî olarak yalnızca JobPosting ve BroadcastEvent için |
| `site:` ile indeks sayısı ölçmek | Kaba tahmindir; Search Console kullanılır |
| rel=next/prev, meta keywords, Google için Crawl-delay, sitemap ping | Hepsi Google'da etkisiz; ping uç noktası 2023'te kaldırıldı |
| "Tüm 404'leri ana sayfaya yönlendir" eklentileri | Yumuşak 404 üretir (B13.6); eklenti adıyla tespit edilir |
| Geçici stok dışı ürünü 302 / 301 ile yönlendirmek | 200 + `OutOfStock` (B24.1) |
| "`lastmod` zorunlu, yoksa sitemap okunmaz" | Zorunlu değil (I05.1) |
| "Favicon 16x16 veya 32x32 ICO olmalı" | Kare, ≥ 8x8, 48x48'den büyüğü önerilir (N13.2) |
| Platformların title / description karakter sınırları (ör. 20-60 / 160) | Platform önerisi, Google kuralı değil |
| Tarama bütçesi için noindex | Google noindex sayfaları yine ister; robots.txt kullanılır (A12.6) |
| Sitemap'i tekrar tekrar silip göndermek | Kuyruğun başına atar (I17.4) |
| llms.txt / Markdown kopya Google sıralamasını etkiler | Google Search llms.txt'yi yok sayar (M04.1) |
| FAQ / HowTo zengin sonuç almak için işaretleme | İkisi de kaldırıldı (L10, L11) |


