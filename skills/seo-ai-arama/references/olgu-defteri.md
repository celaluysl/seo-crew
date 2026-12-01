# seo-ai-arama: Olgu Defteri

Güncellendi: 2026-12-01

Bu alandaki satıcı bilgileri hızlı değişir. Bu dosya **60 günden eskiyse** rapor "olgu defteri yeniden okunmalı" notu düşer ve aşağıdaki tablolar kesin bilgi gibi kullanılmaz. Kurallara model adı ya da ürün sürümü gömülmez; hepsi burada, tarihiyle durur.

Aynı bot tablosu araçta da vardır (`seo-crew yz-erisim` çıktısındaki `bot_tablosu_okundu`). İkisi birlikte güncellenir.

---

## 1. Botlar: satıcı × iş

Kaynak: satıcıların kendi belgeleri, 1 Ara 2026'da okundu.

| Satıcı | Arama dizini | Model eğitimi | Kullanıcı isteğiyle çekme |
|---|---|---|---|
| Google | `Googlebot` | `Google-Extended` (denetim adı; ayrı bot değil) | `Google-Agent` |
| OpenAI | `OAI-SearchBot` | `GPTBot` | `ChatGPT-User` |
| Perplexity | `PerplexityBot` | — | `Perplexity-User` |
| Anthropic | `Claude-SearchBot` | `ClaudeBot` | `Claude-User` |
| Microsoft | `bingbot` | ayrı bot yok; `noarchive` / `nocache` meta etiketi (kaynak: 2023 tarihli duyuru) | — |
| Yandex | Yandex dizini; yapay zekâ yanıtı denetimi `YandexAdditional` / `YandexAdditionalBot` | — | — |
| Meta | `meta-webindexer` | `meta-externalagent` | `meta-externalfetcher` |
| Apple | `Applebot` | `Applebot-Extended` | — |
| Amazon | `Amzn-SearchBot` | `Amazonbot` | `Amzn-User` |
| Mistral | `MistralAI-Index` | `MistralAI-Training` | `MistralAI-User` |
| DuckDuckGo | `DuckAssistBot` | — | — |

Notlar:
- `Google-Extended` Google aramasını, Yapay Zekâ Özetleri'ni ve Yapay Zekâ Modu'nu etkilemez; Gemini uygulamasındaki kaynak gösterimini etkiler.
- `OAI-SearchBot` engelliyse site ChatGPT arama yanıtlarında gösterilmez (gezinme bağlantısı olarak çıkabilir). `GPTBot` ile ayarlar birbirinden bağımsızdır. robots.txt değişikliği yaklaşık 24 saatte işler.
- `YandexAdditional` `*` grubunu dikkate almaz; adıyla yazılmalıdır. Değişiklik 2-14 günde işler.
- Kullanıcı isteğiyle çekenlerden robots.txt'e uymayabileceğini satıcının kendisi söyleyenler: `ChatGPT-User`, `Perplexity-User`, `Google-Agent`, `meta-externalfetcher`, `Amzn-User`. `Claude-User` robots.txt'e uyar.

## 2. Google'a özel

| Olgu | Durum (1 Ara 2026) |
|---|---|
| Yapay zekâ özelliklerinde görünme koşulu | Sayfa indeksli ve snippet ile gösterilebilir; ek teknik gereksinim yok |
| Search Console üretken yapay zekâ denetimi | Ayarlar'da; varsayılan "dahil"; alt mülk üst mülkten devralır; sıralamayı ve eğitimi etkilemez |
| `nosnippet`, `max-snippet` | İçeriğin yapay zekâ yanıtına doğrudan girdi olmasını engeller |
| Yapay zekâ için özel dosya, işaretleme ya da schema | Gerekmez; Google arama `llms.txt` ve Markdown kopyalarını dikkate almaz |
| Her soru çeşidi için ayrı sayfa | Ölçekli içerik kötüye kullanımı politikasına girer |
| Türkiye | Yapay Zekâ Özetleri ve Yapay Zekâ Modu Türkiye'de ve Türkçe açık |

## 3. Sahibin elindeki veri kaynakları

| Veri kaynağı | Ne verir | Ne vermez |
|---|---|---|
| Search Console üretken yapay zekâ raporu | Gösterim (sayfa, ülke, tarih, cihaz); 1.000 satır sınırı | Sorgu, tıklama, konum; özet / mod ayrımı |
| Bing Webmaster Tools yapay zekâ performansı (önizleme) | Kaynak gösterilme sayısı, sayfalar, örnek arama ifadeleri, pay | Tıklama |
| GA4 "AI Assistant" kanalı | ChatGPT, Gemini, Copilot vb. oturumları | Google yapay zekâ özellikleri; yönlendiren bilgisi göndermeyenler |
| Sunucu kayıtları | Bot ziyaretleri, kullanıcı çekmeleri | Kaynak gösterilme |

Google yapay zekâ özelliklerinden gelen tıklamalar klasik arama tıklamalarından ayrılamaz.

## 4. Girişsiz soru sorma (Yol 1: araç)

Kendi aracımızla 1 Ara 2026'da, Türkiye'den, giriş yapmadan, Türkçe sorularla denendi: önce araç denemesi, sonra bir sitede uçtan uca çalıştırma (20 deneme), sonra düzeltmelerin yeniden denenmesi. Deneme sayısı küçüktür; sonuç ağa, saate ve hacme göre değişebilir.

| Motor | `yz-sor` adı | Sonuç | Ayrıntı |
|---|---|---|---|
| ChatGPT | `chatgpt` | **Çalışıyor** | Girişsiz yanıt veriyor (uçtan uca denemede 10 / 10). **Kaynak listesi** yanıtın "Diğer işlemler" menüsündeki "Kaynakları görüntüle" penceresindedir; araç menüyü açıp adresleri okur (yeniden denemede 8 adres okundu). Yanıt içindeki bağlantılar çoğu zaman önerilen işletmenin kendi sitesidir ve ayrı tutulur (`yanit_baglantilari`). Yerel "öneri" sorularında yanıt harita kartlarıyla gelir: kaynak menüsü ve kaynak adresi yoktur, arama yapılmıştır. Bazı sorularda arama yapmadan yanıtlıyor. Kaynak çıkmayan yanıtlarda menü öğesi bulunmaz; araç bunu "kaynak paneli: yok" diye yazar |
| Gemini | `gemini` | **Çalışıyor, kararsız** | Girişsiz yanıt veriyor (uçtan uca denemede 9 / 10). Kaynak çipleri açılıp adresler okunuyor; "Kaynak + N" çipi birden çok adres verir, aynı kaynak birkaç çipte yinelenir. Uzun yanıtlarda motor zaman zaman "Bir hata oluştu" deyip yarıda kesiyor ya da yanıtı geç yüklüyor: araç bunları "okunamadı" diye kaydeder, "yok" saymaz. "Web'de aranıyor" yazısı yanıt bittikten sonra da ekranda kalır; bitişi "Yanıtı durdur" düğmesinin kaybolması belirler |
| Perplexity | `perplexity` | **Ölçülemiyor** | Soru açılıyor ama yanıt yerine "Kaydolun ve isteğinizi tekrar edin" çıkıyor: kayıt isteniyor |
| Google Yapay Zekâ Modu | `google-mod` | **Ölçülemiyor** | Google "sıra dışı trafik" doğrulama sayfasını gösteriyor: bot denetimi |
| Google Yapay Zekâ Özetleri | `google-ozet` | **Ölçülemiyor** | Aynı doğrulama sayfası. Özet bölümünü ayıklayan kod bu yüzden gerçek sayfada denenemedi |

Ölçülemeyen motorlar için Yol 2 (ana oturumdaki tarayıcı) ya da Yol 3 (kullanıcı) kullanılır. Bot denetimi ve kayıt duvarı aşılmaz.

Bilinen sınırlar:
- Araç motorun yaptığı arama sorgularını (H08) hiçbir motorda okuyamıyor; `sorgular` sütunu ancak Yol 2 ya da 3'te elle doldurulur.
- Arayüzler sık değişir. Kaynak menüsü ya da çipler bulunamazsa araç "kaynak paneli okunamadı: ekran görüntüsünden doğrula" notu düşer ve satırı `elle_dogrula` yapar; sessizce "kaynak yok" demez.
- Arama kapalıyken soru sorma (bellek testi) araçta yoktur; `aramasiz = evet` gelen yanıtlar bellek örneği sayılır.
- Yanıt içi bağlantılarda ve kaynak adreslerinde `utm_source=chatgpt.com` eki görüldü (gözlem; resmî belge açılamadı).

## 5. Standartlar ve tercih beyanları

| Konu | Durum (1 Ara 2026) |
|---|---|
| `llms.txt` | Topluluk önerisi; standart değil. Google arama dikkate almıyor; arama ya da kaynak gösterme için kullandığını belgeleyen motor yok |
| Eğitim tercihi işareti | İnternet standardı taslağı. Anthropic 30 Eki 2026'dan beri tanıyor; Google 2027 başında desteklemeyi planlıyor |
| `Content-Signal` | Bir CDN satıcısının önerisi; uyduğunu açıklayan motor bulunamadı |
| Lisans beyanı (`License:` satırı) | Belirtim yayımlandı; uyduğunu açıklayan yapay zekâ şirketi yok |
| ChatGPT alışveriş | Yalnızca ABD'deki kullanıcılara açık; Türkiye'de sonuç göstermiyor |

## 6. Türkiye

| Konu | Durum |
|---|---|
| Rekabet Kurumu | Google'ın yapay zekâ özetleri ve modu hakkında soruşturma; haber yayıncıları için geçici tedbir (2 Kas 2026'da duyuruldu). İhlal tespiti değildir. Kararlar: ön araştırma 27.08.2026, 26-31/932-M; geçici tedbir 08.10.2026, 26-37/1000-423 (Kurum duyurusundan okundu) |
| Yandex | Türkiye'de çalışıyor ve yapay zekâ yanıtı veriyor |
| Türkçe kaynak çalışması | Yok; hangi sitelerin kaynak gösterildiğine dair yayımlanmış çalışmalar İngilizce ve ABD ağırlıklı |

## 7. Bu dosya nasıl güncellenir

1. Her satıcının bot belgesi yeniden okunur; tablo 1 ve araçtaki bot tablosu birlikte düzeltilir.
2. Tablo 4 için her motor tek soruyla denenir (`seo-crew yz-sor <motor> "<soru>" --tekrar 1`).
3. "Güncellendi" tarihi değiştirilir. Okunamayan satır "teyit bekliyor" olarak işaretlenir, silinmez.
