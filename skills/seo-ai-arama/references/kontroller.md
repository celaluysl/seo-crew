# seo-ai-arama: Kontroller

Güncellendi: 2026-12-01

Bu dosya neye bakılacağını söyler. Süreç, ölçüm yöntemi ve rapor biçimi `islemler.md`, araç komutları `araclar.md`, hızlı değişen satıcı bilgileri (bot adları, veri kaynakları, hangi motor girişsiz soru kabul ediyor) `olgu-defteri.md` dosyasındadır.

**Temel ilke:** Google'ın resmî tutumu, yapay zekâ aramaları için optimizasyonun "hâlâ SEO" olduğudur. Bu uzman özel bir "yapay zekâ formülü" satmaz; ölçer, engeli bulur, kanıtsız taktikleri ayıklar.

**Dayanak etiketleri:** **G** Google resmî belgeleri · **S** diğer satıcıların kendi belgeleri (OpenAI, Perplexity, Anthropic, Microsoft, Yandex) · **TR** Türkiye resmî kaynakları · **Ç** akademik çalışma (ilişki gösterir, neden göstermez). Etiketli bilgiler 1 Ara 2026'da kaynağından okundu; okunamayanlar satırında **[teyit bekliyor]** diye işaretlidir ve dosyanın sonundaki "Teyit bekleyenler" tablosunda toplanır. Etiketsiz kurallar kendi yöntemimizdir. **[teyit bekliyor]** işaretli bilgi resmî kaynaktan doğrulanmamıştır; raporda kesin bilgi gibi yazılmaz.

**Veri etiketi:**
- **Açık**: herkese açık sayfalar, robots.txt, ham HTML, arama sonuçları
- **Soru**: motorlara soru sorularak alınan anlık görünüm (tekrarlanabilir ölçüm değildir, oran olarak sunulur)
- **Sahip**: Search Console, Bing Webmaster Tools, analitik, sunucu kayıtları, CDN paneli
- **Kullanıcı**: işletmenin verdiği bilgi (bilgi kartı, rakipler)
- **Rapor**: seo-teknik / seo-icerik raporu

Sahip ya da Kullanıcı verisi yoksa o kontrol "ölçülmedi: neden" yazılır, geçti sayılmaz.

**Önem:** 🔴 Kritik · 🟠 Yüksek · 🟡 Orta · ⚪ Düşük · ℹ️ Bilgi

**Mod kapsamı:**

| Mod | Çalışan gruplar |
|---|---|
| Denetim | A, B, C, D (D06 hariç), E, F01-F02 (ölçüm yapıldıysa F03-F04 de), G ve H (5 soru: 2 markasız, 1 karşılaştırma, 1 bilgi, 1 markalı), J (veri verildiyse), K, L, N. **I grubu (doğruluk) çalışmaz; `dogruluk.md` yazılmaz** |
| Ölçüm | A, G, H, F03-F07, D06 |
| Doğruluk | A, I, D01-D04, F07 |
| Erişim | A01, A08, B, C |

---

## Kontroller

### A. Tanıma ve hazırlık

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| A01 | Marka adları | Markanın bütün yazımları: tam ad, kısa ad, alan adı, Türkçe karaktersiz yazım, eski ad. Eşleştirmede hepsi aranır | Açık + Kullanıcı | 🟠 |
| A02 | Karışabilecek ad | Marka adı genel bir kelimeyse ya da aynı adlı başka işletme varsa işaretlenir; eşleşmeler yanıt okunarak doğrulanır | Açık | 🟠 |
| A03 | Rakipler | 3-5 rakip: kullanıcının saydıkları ve arama sonuçlarından bulunanlar ayrı ayrı yazılır | Kullanıcı + Açık | 🟠 |
| A04 | Bilgi kartı | Doğruluk ölçümünün ölçüsü: kuruluş yılı, adres, telefon, çalışma saatleri, hizmet / ürün listesi, fiyat ya da fiyat aralığı, hizmet bölgesi, öne çıkan özellikler. `isletme.md`'den okunur; eksikleri kullanıcı tamamlar ve **onaylar** | Kullanıcı | 🔴 |
| A05 | Hedef motorlar | **Soru sorulanlar:** Google (Yapay Zekâ Özetleri + Yapay Zekâ Modu), ChatGPT, Perplexity, Gemini. **Yalnızca erişim kararı ve sahibin verisi:** Copilot, Yandex, Claude | — | — |
| A06 | Dil ve ülke | Sorular Türkçe, konum Türkiye. İki dilli sitede her dil ayrı ölçülür | Kullanıcı | 🟡 |
| A07 | Hassas konu | Sağlık, finans, hukuk gibi konularda ve haberi az olan güncel olaylarda Google yapay zekâ yanıtı göstermeyebilir. Bu sektörlerde "yanıt çıkmadı" olağandır, sorun sayılmaz [G] | Açık | ℹ️ |
| A08 | Eldeki veri | Search Console, Bing Webmaster Tools, analitik, sunucu kayıtları, CDN paneli: hangilerine erişim var | Kullanıcı | 🟠 |
| A09 | Haber yayıncısı mı | Evetse N03 (Rekabet Kurumu tedbiri) ve C08 (tercih edilen kaynak düğmesi) devreye girer | Açık | 🟡 |

### B. Motor başına erişim kararı

Ham ölçüm seo-teknik'tedir (robots.txt bot × yol tablosu, JavaScript'siz içerik, güvenlik duvarı). Bu grup o ölçümü okur ve her motor için tek satırlık karar yazar: **açık · kapalı · kısmen · bilinmiyor**.

| ID | Motor | Karar neye bakarak verilir | Veri | Önem |
|---|---|---|---|---|
| B01 | Google Yapay Zekâ Özetleri ve Yapay Zekâ Modu | Googlebot'a açık + sayfa indekslenebilir + snippet gösterilebilir + Search Console denetimi "dahil" (C grubu). **Google-Extended bunu etkilemez** [G] | Rapor + Açık | 🔴 |
| B02 | Gemini uygulaması | Google aramasıyla beslenir; **Google-Extended engeliyse** Gemini uygulamasındaki kaynak gösterimi kapanır. Arama sonuçlarını ve sıralamayı etkilemez [G] | Açık | 🟠 |
| B03 | ChatGPT araması | `OAI-SearchBot` açık mı. Kapalıysa site ChatGPT arama yanıtlarında gösterilmez (yalnızca gezinme bağlantısı olarak çıkabilir). `GPTBot` eğitim içindir; onu engellemek aramayı **etkilemez**. Değişiklik yaklaşık 24 saatte işler [S] | Açık | 🔴 |
| B04 | Perplexity | `PerplexityBot` açık mı (arama dizini; model eğitimi için kullanılmaz) [S] | Açık | 🟠 |
| B05 | Claude | `Claude-SearchBot` (arama dizini) ve `Claude-User` (kullanıcı isteğiyle çekme) açık mı. `ClaudeBot` eğitim içindir [S] | Açık | 🟡 |
| B06 | Copilot | `bingbot` açık mı, site Bing'de indeksli mi (`site:` sorgusu); IndexNow kullanılıyor mu [S] | Açık | 🟠 |
| B07 | Yandex yapay zekâ yanıtları | Yandex'te indeksli mi; robots.txt'te `YandexAdditional` / `YandexAdditionalBot` engeli var mı (bu bot `*` grubunu dikkate almaz, adıyla yazılmalıdır; değişiklik 2-14 günde işler) [S] | Açık | 🟡 |
| B08 | Diğerleri | Meta AI (`meta-webindexer`), Apple (`Applebot`; `Applebot-Extended` yalnızca eğitim), Amazon (`Amzn-SearchBot`), Mistral (`MistralAI-Index`), DuckDuckGo (`DuckAssistBot`): yalnızca açık / kapalı | Açık | ⚪ |
| B09 | Üç iş ayrı satırda | Her satıcı için botlar üç işe ayrılır ve ayrı raporlanır: **arama dizini** · **model eğitimi** · **kullanıcı isteğiyle çekme**. "Yapay zekâ botları engelli" diye tek cümle yazılmaz | Açık | 🟠 |
| B10 | Yanlış botu engelleme | En sık hata: eğitimi engellemek isterken arama botunu da engellemek, ya da görünür olmak isterken yalnızca eğitim botuna izin vermek. Niyet ↔ kural karşılaştırılır | Açık + Kullanıcı | 🔴 |
| B11 | "Hepsini yasakla, şunlara izin ver" kalıbı | `User-agent: *` altında `Disallow: /` + adı sayılan birkaç bot: yeni çıkan her yapay zekâ botu sessizce engellenir | Açık | 🟠 |
| B12 | Kendi grubu olan bot | Adıyla grubu olan bot `*` grubundaki kuralları hiç okumaz. `*` altına yazılıp ilgili bota ulaşmayan kurallar işaretlenir | Açık | 🟡 |
| B13 | Kullanıcı isteğiyle çekenler | `ChatGPT-User`, `Perplexity-User`, `Google-Agent`, `meta-externalfetcher` robots.txt'e uymayabilir. Sonuç: **robots.txt erişim denetimi değildir**; gizli kalması gereken sayfa parola ister [G · S] | Açık | 🟠 |
| B14 | CDN ve güvenlik duvarı | robots.txt izin verse bile CDN engelleyebilir. Cloudflare'de "eğitim" engeli hem arama hem eğitim için kullanılan çok amaçlı botları (Googlebot, Bingbot, Applebot) da durdurur. Yeni alan adlarında varsayılanın "engelle" olacağı 15 Eyl 2026 için duyurulmuştu; satıcının güncel belgesi (2 Kas 2026) varsayılanı "izin ver" olarak gösteriyor. İki kaynak çeliştiği için varsayım yapılmaz: **her sitede panelden bakılır** [S] | Sahip | 🔴 |
| B15 | Sahte bot testi uyarısı | Bot adını taklit ederek yapılan istek yalnızca **doğrulanmamış** trafiğe nasıl davranıldığını gösterir. Gerçek durum sunucu kayıtlarından ya da CDN panelinden okunur; CDN'in engellediği istek sunucu kaydına hiç düşmez | — | ℹ️ |
| B16 | JavaScript'siz içerik | İki ayrı durum ayrı yazılır. **İnce sayfa:** ham HTML'de ana içerik 50 kelimenin altında; sayfa boş da olabilir, içerik JavaScript'le de geliyor olabilir. Tek başına motor kararını değiştirmez; "JavaScript bağımlılığı bilinmiyor" notu düşülür. **JavaScript'e bağlı içerik:** yalnızca render ölçümü varsa söylenir (seo-teknik'in ham / render farkı ya da `seo-crew tarayici`); ana sayfa ya da denetlenen sayfaların yarısından fazlası bağımlıysa JavaScript çalıştırmayan motorlar için karar "kısmen" olur. Hangi botun JavaScript çalıştırdığına dair güncel satıcı belgesi yoktur [Ç · teyit bekliyor: 2024 tarihli gözlem] | Rapor + Açık | 🔴 |

### C. Google'a özel koşullar

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| C01 | Uygunluk | Tek teknik koşul: sayfa indeksli ve snippet ile gösterilebilir. "Ek teknik gereksinim yoktur" [G] | Rapor | 🔴 |
| C02 | Search Console denetimi | Ayarlar'daki üretken yapay zekâ denetimi "dahil" mi. "Hariç" ise site Yapay Zekâ Özetleri'nde, Yapay Zekâ Modu'nda ve Discover'ın yapay zekâ özelliklerinde gösterilmez. Varsayılan "dahil"dir; alt mülk üst mülkten devralır. Bu ayar sıralamayı ve model eğitimini etkilemez [G] | Sahip | 🔴 |
| C03 | Kazara `nosnippet` | Sayfada ya da `X-Robots-Tag` başlığında `nosnippet` varsa içerik yapay zekâ yanıtına girdi olmaz. Önemli sayfalarda bilinçli mi | Rapor + Açık | 🔴 |
| C04 | `max-snippet` | Çok düşük değer (ör. `max-snippet:50`) aynı sonucu doğurur; değer raporlanır [G] | Açık | 🟠 |
| C05 | `data-nosnippet` | Sayfanın yanıt veren bölümü (fiyat, tanım, adım listesi) bu özniteliğin içinde mi kalmış | Açık | 🟠 |
| C06 | Yapılandırılmış veri ↔ görünen metin | Google'ın saydığı temel işlerden: yapılandırılmış veri görünen metinle aynı olmalı. Yapay zekâ için özel bir schema türü **yoktur** [G] | Rapor | 🟡 |
| C07 | Merchant Center ve İşletme Profili | Google'ın açıkça saydığı iki kaynak: ürün satan sitede ürün verisi, yerel işletmede profil güncel mi (profil seo-yerel'de) [G] | Sahip + Rapor | 🟡 |
| C08 | Tercih edilen kaynak düğmesi | Yayıncılar için: kullanıcı siteyi "tercih edilen kaynak" seçebilir; sitede düğme var mı. Sıralama etkeni değildir, kişiye özeldir [G] | Açık | ⚪ |
| C09 | Ücretli içerik | Abonelik duvarı varsa: ücretli içerik işaretlemesi + `data-nosnippet` ya da `max-snippet` birlikte kullanılır [G] | Açık | 🟡 |
| C10 | Tarih dürüstlüğü | İçerik esaslı değişmeden sayfa tarihi değiştirilmez [G] (ayrıntı seo-icerik J grubunda) | Rapor | 🟡 |

### D. Sorulacak bilgi sitede var mı

Yazım kuralları seo-icerik'tedir. Burada yalnızca bilgi kartındaki olguların motorların okuyabileceği biçimde sitede bulunup bulunmadığına bakılır.

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| D01 | Olgu eşleme | Bilgi kartındaki her olgu (A04) için: sitede hangi sayfada, **metin olarak** yazıyor mu. Hiçbir sayfada yazmayan olgu için yapay zekâ ya başka kaynağa gider ya uydurur Araç: `seo-crew yz-olgu` | Açık | 🔴 |
| D02 | Ham HTML'de mi | Fiyat, paket sınırı, teknik özellik, saat, sık sorulan sorunun yanıtı: JavaScript'le sonradan mı yükleniyor, görselin içinde mi, tıklanınca açılan sekmede mi | Açık | 🔴 |
| D03 | Tanım cümlesi | Ana sayfada ve hakkımızda sayfasında markayı adıyla tanımlayan tek cümle var mı: "X, [şehir]'de [ne yapan] bir [ne]dir" | Açık | 🟠 |
| D04 | Çelişen olgu | Aynı olgu sitede iki farklı değerle geçiyor mu (eski fiyat, eski adres, farklı kuruluş yılı) | Açık | 🟠 |
| D05 | Video ve görsel ağırlıklı sayfa | Yanıtı yalnızca videoda ya da görselde olan sayfada metin karşılığı var mı | Açık | 🟡 |
| D06 | Dil sürümü | İki dilli sitede Türkçe soruya hangi dil sürümü kaynak gösteriliyor (H grubundaki ölçümden) | Soru | 🟡 |
| D07 | Devir | Bölüm yapısı, ilk cümlede yanıt, kaynak gösterme, tablo fırsatı gibi yazım konuları seo-icerik'e devredilir; burada yeniden denetlenmez | — | — |

### E. Varlık (marka kimliği) netliği

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| E01 | Tek ad | Site, schema, sosyal profiller, harita profili ve rehberlerde aynı ad. Farklı yazımlar listelenir | Açık | 🟠 |
| E02 | Marka araması | Google'da marka adıyla aramada bilgi paneli çıkıyor mu, doğru işletme mi | Açık | 🟡 |
| E03 | Vikiveri / Vikipedi | Marka için kayıt var mı (açık API ile sorgulanır). Yoksa "yok" yazılır; **kayıt açmak önerilmez**: yalnızca bağımsız kaynaklarca ele alınmış, kayda değer markalar için anlamlıdır | Açık | ℹ️ |
| E04 | `sameAs` denetimi | Schema'daki her profil bağlantısı: 200 dönüyor mu, yönlendirmesiz mi, gerçekten bu markaya mı ait. Yalnızca schema'yı doldurmak için profil açılmaz Araç: `seo-crew yz-olgu` (`sameas` listesi); sosyal ağların otomatik isteği reddetmesi "bozuk bağlantı" sayılmaz | Açık | 🟡 |
| E05 | Kim olduğumuz | Hakkımızda sayfası kimin, ne zamandan beri, nerede, ne yaptığını düz cümlelerle söylüyor mu; yetkili kişi adı ve iletişim var mı | Açık | 🟠 |
| E06 | Yazar ve kaynak | İçeriklerde yazar adı, yazarın sayfası ve kaynak gösterimi var mı (Google: "net kaynak ve yazar / site hakkında arka plan") [G]. Ayrıntı seo-icerik'te | Rapor | 🟡 |
| E07 | Ad çakışması | Aynı adlı başka işletme / kavram varsa (A02) sitede ayırt edici bilgi: şehir, sektör, kuruluş yılı | Açık | 🟡 |

### F. Site dışı kaynaklar

Motorlar marka hakkında çoğu zaman markanın kendi sitesinden değil, başka sitelerden okur. Bu grup **neyin var olduğunu** çıkarır; sahte anılma üretmeyi önermez.

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| F01 | Kaynak envanteri | Marka adı tırnak içinde, kendi sitesi hariç aranır (`"marka" -site:marka.com`). İlk 30 sonuç türlerine ayrılır: haber · sektör yayını · forum / sözlük · şikâyet platformu · pazar yeri / uygulama mağazası yorumu · video · rehber · rakip sitesi | Açık | 🟠 |
| F02 | Türkçe kaynak ortamı | Sektöre göre bakılacak yerler: sözlük ve forumlar, teknoloji forumları, şikâyet platformu, pazar yeri yorumları, YouTube, haber siteleri, sektör dernekleri. Liste sabit değildir; ölçümde (H06) gerçekten kaynak gösterilen sitelerden güncellenir | Açık | 🟡 |
| F03 | Ölçümden gelen kaynaklar | H grubunda motorların gösterdiği bütün kaynaklar toplanır: hangi siteler tekrar tekrar çıkıyor, hangilerinde marka anılıyor, hangilerinde yalnızca rakipler var | Soru | 🟠 |
| F04 | Kaynak boşluğu | Hedef sorularda kaynak gösterilen ama markayı anmayan sayfalar listelenir (ör. karşılaştırma yazısı, "en iyi …" listesi, sektör rehberi). İşletmeye "buralarda yoksunuz" listesi | Soru + Açık | 🟠 |
| F05 | Olumsuz kaynak | Şikâyet platformu ya da olumsuz forum başlığı marka sorularında kaynak gösteriliyor mu (I06 ile bağlantılı) | Soru | 🟠 |
| F06 | Video | Markanın YouTube kanalı ve markayı anan videolar: başlık, açıklama ve altyazı metni var mı (motorlar videoyu metninden okur) | Açık | 🟡 |
| F07 | Eski bilgi taşıyan kaynak | Site dışında eski adres, eski fiyat, eski ad taşıyan sayfalar (doğruluk ölçümünde yanlışın kaynağı çoğu zaman budur) | Açık | 🟠 |
| F08 | Kazanılmış anılma | Çalışmalar motorların markanın kendi içeriğinden çok bağımsız yayınlara ağırlık verdiğini gösteriyor [Ç: ilişki, neden değil]. Tavsiye yalnızca gerçek yollarla: basın, sektör yayını, gerçek müşteri yorumu, iş ortaklığı. Sahte hesap, satın alınan liste yeri, ekilen forum yorumu **önerilmez** [G: "sahte anılma peşinde koşmak sanıldığı kadar yararlı değil"] | — | 🟠 |

### G. Ölçüm: soru seti ve yöntem

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| G01 | Soru seti | Sabit bir set; her ölçümde aynı sorular sorulur ki dönemler karşılaştırılabilsin. Ölçüm modunda 10 soru (4 markasız kategori, 3 karşılaştırma, 3 bilgi); denetim modunda 5 soru (2 markasız, 1 karşılaştırma, 1 bilgi, 1 markalı); doğruluk modunun marka soruları ayrıdır (5-8) | Kullanıcı | 🔴 |
| G02 | Soru türleri | **Markasız kategori** ("Kadıköy'de … için kim iyi") · **karşılaştırma** ("A mı B mi", "… alternatifleri") · **markalı** ("X güvenilir mi", "X fiyatları") · **bilgi** (markanın uzman olduğu konuda soru). Her tür ayrı raporlanır; markalı sorular görünürlük oranına katılmaz | — | 🟠 |
| G03 | Soruların kaynağı | Önce müşterinin gerçek soruları: Search Console'daki uzun ve soru biçimli sorgular, işletmeye gelen sorular, seo-strateji'nin kelime planı. Uydurma soru en son çare | Sahip + Kullanıcı | 🟠 |
| G04 | Doğal dil | Sorular insanların yazdığı gibi yazılır, anahtar kelime gibi değil. Türkçe, konuşma dilinde | — | 🟡 |
| G05 | Tekrar | Aynı soru birden çok kez sorulur; yanıtlar her seferinde değişir. Sonuç **oran** olarak yazılır ("3 denemenin 2'sinde anıldı"). Tek denemeyle "çıkmıyor" denmez. Her soru her motorda **3 kez** sorulur | Soru | 🔴 |
| G06 | Temiz oturum | Her soru yeni sohbette, giriş yapılmadan, geçmiş ve kişiselleştirme olmadan sorulur. Giriş, kayıt ya da bot denetimi isteyen motor "ölçülmedi" yazılır; kullanıcı o motorda soruları kendisi sorup yanıtı ya da ekran görüntüsünü verebilir | Soru | 🟠 |
| G07 | Zorlamadan sorma | Motora "internette ara" denmez. Motor aramadan, kendi belleğinden yanıtladıysa bu ayrı bir sonuçtur ve öyle kaydedilir. Arama yapılıp yapılmadığı kaynak sayısından çıkarılmaz; görülen izlerden (kaynak listesi, kaynak çipi, harita, "aranıyor" durumu) okunur: aramalı · aramasız · bilinmiyor | Soru | 🟠 |
| G08 | Kayıt | Her deneme için: tarih, motor, dil, ülke, soru, yanıtın tam metni, gösterilen kaynakların listesi (sırasıyla), motorun gösterdiği arama sorguları (görünüyorsa), ekran görüntüsü | Soru | 🔴 |
| G09 | Sonuç etiketi | Her deneme tek etiket alır: **kaynak gösterildi** (markanın sitesi motorun kaynak listesinde) · **anıldı** (adı geçiyor; markanın sitesi yalnızca yanıt içi bağlantı olarak verildiyse "anıldı (bağlantılı)") · **yok** · **yapay zekâ yanıtı çıkmadı** · **okunamadı** (engel, yarıda kalan yanıt, motor hatası, yalnızca arayüz metni). Başarısız deneme "yok" sayılmaz. Etiket araçtan gelir; `yok` etiketli her satır yanıt uzunluğu ve ekran görüntüsüyle karşılaştırılır, düzeltme gerekçesiyle kaydedilir | — | 🔴 |
| G10 | Sayım temizliği | Kaynak bağlantısındaki ad ayrıca "anılma" sayılmaz · alt alan adları tek site · `#:~:text=` ekli adresler tek sayfa · görsel ve CDN adresleri kaynak sayılmaz · kısa / genel marka adında eşleşme yanıt okunarak doğrulanır | — | 🟠 |
| G11 | Türkçe eşleştirme | Marka adı ekleriyle aranır ("Marka'nın", "Marka'da"); İ/ı ve I/i büyük-küçük harf dönüşümü Türkçe kurala göre yapılır; karaktersiz yazım da eşleşir | — | 🟠 |
| G12 | İlk ölçüm | İlk ölçüm başlangıç değeridir; "arttı / azaldı" denmez. Karşılaştırma ancak aynı soru seti ve aynı yöntemle yapılan ikinci ölçümde olur | — | 🟡 |
| G13 | Sınır notu | Raporun başında: "Yapay zekâ yanıtları kişiye, konuma ve zamana göre değişir. Bu sonuçlar [tarih]'te [N] soru × [M] deneme ile alınmış anlık görünümdür; sıralama ölçümü değildir" | — | 🔴 |

### H. Ölçüm sonuçları: görünürlük

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| H01 | Soru × motor tablosu | Satır = soru, sütun = motor, hücre = oran ve etiket (ör. "2/3 kaynak gösterildi") | Soru | 🔴 |
| H02 | Görünürlük oranı | Motor başına: **markasız ve karşılaştırma** sorularında markanın anıldığı ya da kaynak gösterildiği denemelerin oranı. Bilgi soruları ve markalı sorular bu orana girmez; ayrı satırda yazılır. Motorlar toplanıp tek sayı yapılmaz; yüzde yazılmaz | Soru | 🟠 |
| H03 | Rakip karşılaştırması | Aynı denemelerde her rakibin oranı; marka × motor tablosu | Soru | 🟠 |
| H04 | Konumu | Marka yanıtın neresinde: önerilen seçenek · listede kaçıncı · yalnızca kaynak listesinde · "ayrıca" diye geçiyor | Soru | 🟡 |
| H05 | Kaynak gösterilen sayfalarımız | Sitenin hangi sayfaları kaynak gösterildi; beklenen sayfa mı (ör. hizmet sayfası yerine eski bir blog yazısı) | Soru | 🟠 |
| H06 | Kaynak gösterilen diğer siteler | Marka çıkmadığında kim çıktı: site adı, sayfa, türü. En çok tekrar eden 10 kaynak | Soru | 🟠 |
| H07 | Anıldı ama kaynak başkası | Marka adı geçiyor, bağlantı başka siteye gidiyor: motor markayı biliyor ama başka sayfayı tercih etmiş. O sayfalar F04'e eklenir | Soru | 🟡 |
| H08 | Motorun arama sorguları | Motor yaptığı aramaları gösteriyorsa kaydedilir: soruyu nasıl yeniden yazdı, yıl / şehir / "resmî" gibi ne ekledi. En sık tekrar eden sorgular seo-strateji'ye aday olarak devredilir | Soru | 🟡 |
| H09 | Sahiplik haritası | Sorular üçe ayrılır: **bizde** (ölçülen denemelerin en az üçte ikisinde çıkıyoruz) · **çekişmeli** (bazen biz, bazen rakip) · **yokuz** (hiç çıkmıyoruz) | Soru | 🟠 |
| H10 | Motorlar arası fark | Aynı soruda motorlar çok farklı kaynaklar gösterir; her motor ayrı değerlendirilir, biri için bulunan sonuç diğerine genellenmez | Soru | ℹ️ |
| H11 | Yanıt çıkmayan sorular | Google'da yapay zekâ özeti çıkmayan sorular listelenir; bu sorularda klasik sonuçlar geçerlidir | Soru | ℹ️ |

### I. Doğruluk ve çerçeve

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| I01 | Marka soruları | Her motora markayı doğrudan soran 5-8 soru: "X nedir / kimdir", "X nerede", "X fiyatları", "X çalışma saatleri", "X güvenilir mi", "X hangi hizmetleri veriyor" | Soru | 🔴 |
| I02 | Olgu olgu karşılaştırma | Yanıttaki her olgu bilgi kartıyla (A04) karşılaştırılır ve etiketlenir: **doğru** · **eski** (bir zamanlar doğruydu) · **yanlış** · **uydurma** (hiçbir kaynağı yok) · **doğrulanamadı** (kartta yok) | Soru + Kullanıcı | 🔴 |
| I03 | Yanlışın kaynağı | Yanlış ya da eski olgu için motorun gösterdiği kaynak açılır: bilgi orada mı yazıyor. Kaynak sitenin kendisiyse D04, site dışıysa F07 | Soru + Açık | 🟠 |
| I04 | Düzeltme yolu | Kaynak kendi sitemizse: düzelt, yeniden taransın. Site dışıysa: kaynağın sahibinden düzeltme istenir. Kaynak yoksa (uydurma): doğru bilgi sitede açık ve metin olarak yazılır (D01). Motorların geri bildirim düğmesi bilgi olarak anılır; sonuç sözü verilmez | — | 🟠 |
| I05 | Karıştırma | Motor markayı aynı adlı başka işletmeyle karıştırıyor mu (A02, E07) | Soru | 🟠 |
| I06 | Çerçeve | Marka nasıl anlatılıyor: hangi sıfatlar, hangi uyarılar, hangi rakiplerle yan yana. Yanıt bir şikâyet platformuna mı dayanıyor. "Olumlu / olumsuz" diye puan verilmez; kısa alıntıyla aktarılır | Soru | 🟡 |
| I07 | Bellekten bilgi | Motor arama yapmadan marka hakkında ne biliyor (G07'de aramasız gelen yanıtlar). Bu bilgi yavaş değişir ve site düzeltmesiyle hemen düzelmez; ayrı raporlanır. Marka sorularından 3'ü, mümkün olan motorda arama kapalıyken de sorulur | Soru | 🟡 |
| I08 | Hassas yanlış | Yanlış bilgi sağlık, güvenlik, hukuk ya da fiyatla ilgiliyse 🔴 ve raporun başına alınır | Soru | 🔴 |

### J. Sahibin verisi

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| J01 | Search Console: üretken yapay zekâ raporu | Yalnızca **gösterim** verir; Yapay Zekâ Özetleri ve Yapay Zekâ Modu birlikte. Boyutlar: sayfa, ülke, tarih, cihaz. Sorgu, tıklama ve konum **yoktur**. 1.000 satır sınırı [G] | Sahip | 🟠 |
| J02 | Hangi sayfalar | Yapay zekâ gösterimi alan sayfalar ↔ H05'te kaynak gösterilen sayfalar ↔ hedef sayfalar | Sahip | 🟠 |
| J03 | Yapay zekâ payı | Sayfa başına: yapay zekâ gösterimi ÷ aynı tarihlerdeki web gösterimi. Yapay zekâ gösterimleri web gösterimlerinin **içindedir**; ikisi toplanmaz | Sahip | 🟡 |
| J04 | Tıklama ayrılamaz | Google yapay zekâ özelliklerinden gelen tıklamalar klasik arama tıklamalarından ayrılamaz (ne Search Console'da ne yönlendiren bilgisinde). Rapor bunu açıkça yazar [G] | — | ℹ️ |
| J05 | Bing Webmaster Tools: yapay zekâ performansı | Copilot ve Bing özetleri için: toplam kaynak gösterilme, kaynak gösterilen sayfalar, örneklenmiş arama ifadeleri, kaynak gösterilme payı. Tıklama vermez. Önizleme aşamasında [S] | Sahip | 🟠 |
| J06 | Bing'deki arama ifadeleri | Bing'in gösterdiği ifadeler Google'ın gizlediği uzun sorguları açığa çıkarabilir; soru seti (G03) için kaynak | Sahip | 🟡 |
| J07 | Analitik: yapay zekâ asistanı kanalı | GA4'teki varsayılan "AI Assistant" kanalı ChatGPT, Gemini, Copilot gibi kaynakları toplar; **Google'ın yapay zekâ özetlerini ve modunu içermez**. Yönlendiren bilgisi göndermeyen uygulamalar "doğrudan" trafiğe düşer, yani sayı eksik sayar [G] | Sahip | 🟡 |
| J08 | Yönlendiren listesi | Oturumların kaynağında: chatgpt.com, perplexity.ai, gemini.google.com, copilot.microsoft.com, claude.ai ve benzerleri; hangi sayfalara iniyorlar, dönüşüyorlar mı | Sahip | 🟡 |
| J09 | Sunucu kayıtları: botlar | Bot başına istek sayısı ve durum kodu dağılımı (200 / 403 / 429); arama botu ile eğitim botu ayrı. Gerçek bot mu: satıcının yayımladığı IP listesiyle doğrulanır | Sahip | 🟠 |
| J10 | Sunucu kayıtları: kullanıcı çekmeleri | `ChatGPT-User`, `Claude-User`, `Perplexity-User` istekleri sayfa bazında: asistanların kullanıcı adına hangi sayfaları açtığının en doğrudan kanıtı | Sahip | 🟡 |
| J11 | Dönem karşılaştırması | İki dönem karşılaştırılırken büyük güncelleme ve model değişikliği tarihleri not edilir; değişim tek nedene bağlanmaz | Sahip | 🟡 |

### K. Tercih beyanları ve dosyalar (yalnızca bilgi)

Hiçbiri görünürlük etkeni değildir; puana girmez.

| ID | Konu | Durum | Veri | Önem |
|---|---|---|---|---|
| K01 | `llms.txt` | Topluluk önerisidir, standart değildir. Google arama için **dikkate almadığını** açıkça söylüyor; başka hiçbir motor arama ya da kaynak gösterme için kullandığını belgelemiyor. Varsa: bozuk mu, yanlış bilgi içeriyor mu. Yoksa: eklenmesi önerilmez, eksik sayılmaz [G] | Rapor | ℹ️ |
| K02 | Markdown kopyaları | Google arama için gerekmediğini söylüyor [G]. Varsa içerik asıl sayfayla aynı mı | Rapor | ℹ️ |
| K03 | `Content-Signal` satırı | Bir CDN satıcısının önerisi; onu uyguladığını söyleyen yapay zekâ motoru bulunamadı | Açık | ℹ️ |
| K04 | Eğitim tercihi işareti | İnternet standardı taslağı aşamasında. Anthropic 30 Eki 2026'dan beri tanıyor; Google 2027 başında desteklemeyi planlıyor [G · S] | Açık | ℹ️ |
| K05 | Lisans beyanı (RSL) | robots.txt'te `License:` satırı. Uyduğunu açıklayan yapay zekâ şirketi yok | Rapor | ℹ️ |
| K06 | Eğitim botlarını engelleme | Kullanıcının kararıdır; rapor iki sonucu yazar, yön göstermez: engellemek arama yanıtlarından çıkarmaz, ama modelin belleğine girme yolunu (I07) kapatır | Kullanıcı | ℹ️ |
| K07 | Ajanların siteyi kullanması | Formu doldurma, satın alma gibi işleri yapay zekâ ajanlarının yapabilmesi ayrı bir konudur ve görünürlüğü etkilediğine dair kanıt yoktur. Ölçümü seo-teknik M grubundadır; buraya alınmaz | — | ℹ️ |

### L. Alışveriş yüzeyleri (yalnızca ürün satan sitede)

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| L01 | Google | Merchant Center ürün verisi güncel mi (C07) | Sahip | 🟡 |
| L02 | ChatGPT alışveriş | 1 Ara 2026 itibarıyla yalnızca ABD'deki kullanıcılara açık; Türkiye'de sonuç göstermiyor. Tavsiye buna dayandırılmaz [S] | — | ℹ️ |
| L03 | Ürün bilgisi ham HTML'de | Fiyat, stok, özellik ham HTML'de ve schema'da (D02; şablon seo-teknik'te) | Rapor | 🟠 |

### N. Türkiye

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| N01 | Kullanılabilirlik | Google'ın Yapay Zekâ Özetleri ve Yapay Zekâ Modu Türkiye'de ve Türkçe olarak açık [G] | — | ℹ️ |
| N02 | Yandex | Türkiye'de çalışıyor ve yapay zekâ yanıtı veriyor; B07 her denetimde bakılır | Açık | 🟡 |
| N03 | Rekabet Kurumu | Kurum, Google'ın yapay zekâ özetleri ve modu hakkında 4054 sayılı Kanun md. 6 kapsamında soruşturma açtı (ön araştırma kararı 27.08.2026, 26-31/932-M) ve **haber yayıncıları** için geçici tedbir kararı verdi (08.10.2026, 26-37/1000-423; 2 Kas 2026'da duyuruldu): Google ayrımcı olmayan, içeriğin ekonomik değerini yansıtan koşullar kuracak ve yayıncıların tercihlerini diğer Google hizmetlerindeki görünürlükten bağımsız kullanabilmesini sağlayacak. İhlal tespiti değildir. Haber sitesinde bilgi notu olarak yazılır; hukuki sonuç çıkarılmaz [TR] | — | ℹ️ |
| N04 | Türkçe çalışma yok | Hangi sitelerin kaynak gösterildiğine dair yayımlanmış çalışmaların hepsi İngilizce ve ABD ağırlıklıdır. Türkçe için tek güvenilir veri bu ajanın kendi ölçümüdür; yabancı yüzdeler rapora yazılmaz | — | ℹ️ |
| N05 | Hukuki not | Kişisel veri ve telif konularında (eğitim botlarına izin / engel) rapor görüş bildirmez | — | ℹ️ |

---

## Değişmez kurallar

1. **Hedef motorlar.** Soru sorulanlar: Google (Yapay Zekâ Özetleri + Yapay Zekâ Modu), ChatGPT, Perplexity, Gemini. Copilot, Yandex ve Claude için yalnızca erişim kararı ve sahibin verisi.
2. **Ölçüm yöntemi.** Ücretli izleme aracı kullanılmaz. Motorların herkese açık arayüzüne giriş yapmadan sorulur. Giriş, kayıt ya da bot denetimi isteyen motor "ölçülmedi" yazılır; kullanıcı o motorda soruları kendisi sorup yanıtı verebilir.
3. **Soru seti.** Ölçüm modunda 10 soru: 4 markasız kategori, 3 karşılaştırma, 3 bilgi. Marka soruları ayrıdır (doğruluk modunda 5-8). Denetim modunda 5 soru: 2 markasız, 1 karşılaştırma, 1 bilgi, 1 markalı. Görünürlük oranı her modda yalnızca markasız ve karşılaştırma sorularından hesaplanır; bilgi ve markalı sorular ayrı yazılır.
4. **Tekrar.** Her soru her motorda 3 kez; sonuç oran olarak yazılır (ör. 2/3).
5. **Puan yok.** Tek birleşik puan verilmez. Üç ayrı gösterge: motor başına erişim (açık / kapalı / kısmen / bilinmiyor) · motor başına görünürlük oranı · doğruluk (doğru / eski / yanlış / uydurma sayıları).
6. **Sınır.** Bot erişiminin ve JavaScript'siz içeriğin ölçümü seo-teknik'te, yazım kuralları seo-icerik'te kalır. Onların raporu varsa okunur; yoksa yalnızca gereken dar ölçüm yapılır (robots tablosu, ham HTML).
7. **Eğitim botları.** Engelle / izin ver tavsiyesi verilmez; iki sonuç yazılır, karar kullanıcınındır.
8. **Dosyalar.** `llms.txt`, Markdown kopyası, `Content-Signal`, lisans beyanı puana ve göstergelere girmez; eklenmesi önerilmez, yokluğu eksik sayılmaz.
9. **Site dışı anılma.** Yalnızca gerçek yollar önerilir. Sahte hesap, ekilen forum yorumu, satın alınan liste yeri ve markanın kendi sitesinde kendini birinci gösteren "en iyi X" listesi önerilmez.
10. **Bellek testi.** Marka sorularından 3'ü, mümkün olan motorda arama kapalıyken sorulur ve bilgi amaçlı ayrı raporlanır.
11. **Ajanların siteyi kullanabilmesi** kapsam dışıdır; seo-teknik'te kalır.
12. **Bilgi kartı.** Doğruluk ölçümü kullanıcının onayladığı bilgi kartıyla çalışır. Onay yoksa yalnızca siteden okunan olgularla "kısmi" ölçüm yapılır ve bu raporda yazılır.
13. **Tazelik.** `olgu-defteri.md` 60 günden eskiyse rapor "olgu defteri yeniden okunmalı" notu düşer.
14. **Yüzde ve istatistik.** Üçüncü taraf çalışmalardan yüzde yazılmaz. Yalnızca kendi ölçümümüz ve sahibin verisi.
15. **Rakip sayısı.** En çok 5.

---

## Diğer uzmanlarla iş bölümü

| Konu | seo-ai-arama | Diğeri |
|---|---|---|
| Bot erişimi | Motor başına karar, niyet ↔ kural karşılaştırması | seo-teknik: robots tablosu, CDN / güvenlik duvarı testi, başlıklar |
| JavaScript'siz içerik | Bilgi kartındaki olgular ham HTML'de mi | seo-teknik: ham / render farkı ölçümü |
| İçeriğin alıntılanabilirliği | Yalnızca "olgu sitede var mı" | seo-icerik: yazım, bölüm yapısı, kaynak, tarih, GEO bölümü |
| "Şu an kim kaynak gösteriliyor" | Tekrarlı, soru setiyle, bütün motorlarda | seo-icerik: brif sırasında tek seferlik bakış |
| Hedef sorular | Motorların yeniden yazdığı sorguları ve "yokuz" sorularını bulur | seo-strateji: kelime planına ve yol haritasına alır |
| Yerel sorular | Kapsam dışı | seo-yerel K grubu |
| `llms.txt` ve benzeri | Durum bilgisi, tavsiye yok | seo-teknik: dosya var mı, bozuk mu |
| Search Console üretken yapay zekâ denetimi | "Dahil" mi, sonuçları | seo-teknik: doğrulama ve ayar kontrol listesi |

Devredilen her iş raporda "Devredilen işler" başlığında, hangi uzmana ve hangi kontrol kimliğiyle gittiği yazılarak listelenir.

---

## Kaçınılacak yanlış tavsiyeler

Aşağıdakilerin hiçbiri rapora öneri olarak yazılmaz. Sitede ya da önceki bir raporda görülürse doğrusu yazılır.

- "`llms.txt` ekleyin, yapay zekâ sizi bulur"
- "Yapay zekâ görünürlüğü için GPTBot'a izin verin" (yanlış bot: arama için `OAI-SearchBot`)
- "Google-Extended'ı engellerseniz yapay zekâ özetlerinden çıkarsınız" (çıkmazsınız; Gemini uygulamasını etkiler)
- İçeriği belirli kelime sayısında parçalara bölmek ("134-167 kelime", "40-60 kelimelik yanıt")
- "Yapay zekâ için özel schema ekleyin"; SSS schema'sını bu amaçla eklemek
- Her soru çeşidi için ayrı sayfa açmak (Google'ın ölçekli içerik kötüye kullanımı politikasına girer)
- Forumlarda, sözlüklerde sahte hesapla marka övmek; satın alınan "en iyi" listeleri
- Kendi sitende kendini birinci gösteren "en iyi X" listesi
- İçerik değişmeden tarihi güncellemek
- Sayfaya yapay zekâya yönelik gizli metin ya da talimat koymak
- "İstatistik eklemek kaynak gösterilmeyi %X artırır" gibi yüzdeli vaatler
- "ChatGPT Bing'i kullanır, Bing'de birinci olan ChatGPT'de çıkar" (sağlayıcılar açıklanmıyor ve değişiyor)
- Yalnızca marka adına Vikipedi maddesi açtırmak
- Tek sorgunun ekran görüntüsüyle "görünürlük raporu" sunmak
- Üçüncü taraf araçların "yapay zekâ görünürlük puanını" Google verisi gibi sunmak (Google: hiçbir üçüncü taraf aracın sistemlerine erişimi yok)
- Görünürlük garantisi

---

## Teyit bekleyenler

| Konu | Durum |
|---|---|
| Yapay zekâ botlarının JavaScript çalıştırmaması (B16) | 2024 tarihli gözlem; güncel satıcı belgesi yok |
| ChatGPT'nin yönlendirmelere `utm_source=chatgpt.com` eklemesi (J08) | Resmî sayfa açılamadı. Kendi denememizde (1 Ara 2026) yanıt içi bağlantıların ve kaynak penceresindeki adreslerin hepsinde bu ek görüldü: gözlem, belge değil |
| Search Console üretken yapay zekâ raporunun API'de olup olmadığı | Belgede yok |

Kapananlar (1 Ara 2026): CDN varsayılanları için satıcının duyurusu ile güncel belgesi çelişiyor, B14 bu yüzden koşullu yazıldı ("panelden bakılır") · Microsoft'un ayrı eğitim botu yok, denetim meta etiketiyle (olgu defteri) · Gemini web uygulaması Türkiye'de ve Türkçe açık · Rekabet Kurumu duyurusu Kurum'un kendi sayfasından okundu (N03) · hangi motorun girişsiz soru kabul ettiği kendi aracımızla denendi (olgu defteri, bölüm 4).

---

## Eklenecekler

Bu bölüm sonradan eklenecek GEO ayrıntıları içindir. Her ekleme şu tabloya göre yerine konur; yeni grup gerekirse **M** harfi boş bırakılmıştır.

| Ekleme şuna benziyorsa | Gideceği yer |
|---|---|
| İçerik nasıl yazılmalı, nasıl yapılandırılmalı | seo-icerik (brifin GEO bölümü ve I grubu) |
| Ne ölçülmeli, nasıl sorulmalı, nasıl raporlanmalı | Bu dosya, G / H / I grupları |
| Hangi kaynaklarda yer alınmalı | Bu dosya, F grubu |
| Teknik erişim, dosya, başlık | seo-teknik; burada yalnızca karar satırı |

---

## Sayım

| Grup | Kontrol |
|---|---|
| A. Tanıma ve hazırlık | 9 |
| B. Motor başına erişim kararı | 16 |
| C. Google'a özel koşullar | 10 |
| D. Sorulacak bilgi sitede var mı | 7 |
| E. Varlık (marka kimliği) netliği | 7 |
| F. Site dışı kaynaklar | 8 |
| G. Ölçüm: soru seti ve yöntem | 13 |
| H. Ölçüm sonuçları: görünürlük | 11 |
| I. Doğruluk ve çerçeve | 8 |
| J. Sahibin verisi | 11 |
| K. Tercih beyanları ve dosyalar (yalnızca bilgi) | 7 |
| L. Alışveriş yüzeyleri (yalnızca ürün satan sitede) | 3 |
| N. Türkiye | 5 |
| **Toplam** | **115** |
