# seo-icerik: Kontrol Listesi

Güncellendi: 2026-12-01

75 kontrol, 14 grup. Her kontrolün iki yüzü vardır: **analizde** ölçülen şey, **brifte** yazara verilen talimat. Analizde çıkan her bulgu iyileştirme brifinde bir yere bağlanır (eşleme tablosu: `islemler.md` → bölüm 5); ölçümler bir kez yapılır.

**Kapsam:** seo-icerik iki iş yapar: mevcut bir sayfanın içeriğini analiz eder ya da yazara gidecek brifi çıkarır. Metin yazmaz, siteye dokunmaz, anahtar kelime araştırması ve site geneli planlama yapmaz.

**seo-teknik ile sınır:** Ölçümler seo-teknik'tedir (title / description uzunluğu, H1 var mı, canonical, hız, schema doğrulaması, sayfalar arası benzerlik yüzdesi). seo-icerik bunların **ifadesine, kalitesine ve arama niyetine uygunluğuna** bakar.

**Dayanak etiketleri:** **G** Google resmî belgeleri (29 Kas 2026'da okundu) · **QRG** Kalite Değerlendirici Yönergeleri, 11 Eyl 2025 · **TR** Türkçe kaynaklar ve mevzuat. Etiketsiz kurallar kendi yöntemimizdir.

**Önem:** 🔴 Kritik · 🟠 Yüksek · 🟡 Orta · ⚪ Düşük · ℹ️ Bilgi
**[TEYİT BEKLİYOR]** ikincil kaynaktan alınmış, resmî metinden teyit edilmemiş bilgi. Raporda bu notla yazılır; kesin hüküm gibi sunulmaz. (Bu sürümde böyle işaretli madde yoktur.)

**Tazelik:** yalnızca bu dosyanın "Güncellendi" tarihi sayılır. Bugün o tarihten 90 günden fazla sonraysa rapora tek satır düşülür: **"Başvuru dosyaları 90 günden eski: kurallar ve mevzuat yeniden okunmalı."** Madde içindeki tarihler (bir politikanın duyurulduğu, bir özelliğin kaldırıldığı gün) olay tarihidir; eski diye uyarı üretmez.

**Arama sonuçlarının kanıt düzeyi:** A02-A04 ve rakip seçimi Google'ın Türkiye'deki sıralı ilk 10 sonucunu ister. Eldeki arama aracı bunu vermiyorsa bu kontroller "Hipotez" düzeyinde yazılır; yöntem `islemler.md` → "Arama sonucu verisi" bölümündedir.

| Grup | Kontrol |
|---|---|
| A. Arama niyeti ve sonuç sayfası uyumu | 6 |
| B. Yararlılık ve bilgi kazancı | 7 |
| C. E-E-A-T ve güven | 8 |
| D. Kapsam ve derinlik | 5 |
| E. Anahtar kelime ve varlık kullanımı | 6 |
| F. Yapı ve okunabilirlik | 7 |
| G. Dil, üslup ve dürüstlük | 5 |
| H. Title, description ve H1'in ifadesi | 3 |
| I. Yapay zekâ aramalarında alıntılanabilirlik | 4 |
| J. Tazelik ve tarihler | 4 |
| K. Yerel ve lokasyon sayfaları | 3 |
| N. Sayfa tipine özel | 7 |
| O. Görsel ve medya | 3 |
| P. Türkiye mevzuatı | 7 |
| **Toplam** | **75** |

Grup harfleri A-K, N, O, P'dir. L ve M harfleri kullanılmaz (ekipteki başka bir listenin harfleriyle karışmasın diye boş bırakıldı); eksik kontrol yoktur.

---

## A. Arama niyeti ve sonuç sayfası uyumu

| ID | Kontrol | Analizde nasıl ölçülür | Brifte neye dönüşür | Önem |
|---|---|---|---|---|
| A01 | Niyet | Hedef ifadenin niyeti: bilgi / karşılaştırma / satın alma / navigasyon / yerel. Türkçe işaretler: *nedir, nasıl* · *en iyi, karşılaştırma, yorum* · *fiyat, kiralama, teklif, randevu* · *+ şehir / "yakınımda"*. Karışıksa baskın olan; sınırdaysa "insan kararı" [TR] | "Arama niyeti ve okur" bölümü | 🟠 |
| A02 | SERP'te kazanan sayfa tipi | İlk 10 organik sonucun tipi (hizmet, ürün, liste, rehber, karşılaştırma, yerel, araç). 10'da 6+ = güçlü baskın · 4-5 = karışık · <4 = dağınık | "Sayfa tipi ve neden bu tip" satırı | 🔴 |
| A03 | Sayfa tipi uyuşmazlığı | Sayfanın tipi baskın tiple uyuşuyor mu. Uyuşmuyorsa içerik iyileştirmesi açığı kapatmaz; rapor bununla başlar | Brif baskın tipe göre yazılır; uyuşmazlıkta "sayfa tipi değişmeli" uyarısı en üstte | 🔴 |
| A04 | SERP özellikleri | Öne çıkan snippet biçimi (paragraf / liste / tablo), "Diğer kullanıcılar şunları da sordu" soruları, AI Overview, yerel paket / video | Yapıda beklenen biçimler ve cevaplanacak sorular | 🟡 |
| A05 | Tek sayfa, tek niyet | Sayfanın tek bir net işi var mı | Brifin kapsam sınırı: "bu sayfa şunu yapar, şunu yapmaz" | 🟠 |
| A06 | Aynı niyete başka sayfa | Sitede aynı niyete hizmet eden başka sayfa var mı (title / H1 taraması, sitemap) | **Yeni sayfa brifinde ön koşul:** varsa brif yazılmaz; mevcut sayfanın iyileştirme brifi önerilir. **İyileştirme brifinde:** "bu ifadeyi sitede başka bir sayfa zaten hedefliyor" demektir; brif bu sayfanın hedefini daraltır / ayırır ve bunu en başta söyler | 🟠 |

**Kural: sonuç sayfası ikiye bölünmüşse** (ör. 4 hizmet + 4 rehber): niyetler farklı işse iki ayrı brif, aynı işse tek sayfada iki bölüm.

## B. Yararlılık ve bilgi kazancı

| ID | Kontrol | Analizde nasıl ölçülür | Brifte neye dönüşür | Önem |
|---|---|---|---|---|
| B01 | Google'ın "insanlar için içerik" soruları | Özgün bilgi / analiz var mı; konu eksiksiz mi; bariz olanın ötesinde görüş var mı; derlemeyse değer eklenmiş mi; okur tekrar arama yapmak zorunda kalıyor mu [G] | "Bu sayfa okura ne kazandıracak" cümlesi | 🟠 |
| B02 | **Bilgi kazancı** | Sayfa ilk sıradakilerde olmayan neyi ekliyor. Sınama: 3 önemli iddia seçilir; üçü de ilk 10'un yeniden yazımıysa özgünlük yok | **Zorunlu bölüm:** "Bu sayfanın farkı". Kabul edilen: özgün veri, gerçek vaka, uzman görüşü, birinci elden deneyim. "Daha ayrıntılı" kabul edilmez | 🔴 |
| B03 | Arama motoru için yazılmış içerik | Kelime sayısına göre yazılmış; uzmanlık olmadan girilmiş konu; olmayan cevabı vaat ediyor; yalnızca taze görünmek için değiştirilmiş [G] | Yazım kurallarında "yapma" maddeleri | 🟠 |
| B04 | Dolgu içerik | Sayfanın amacını desteklemeyen düşük emekli metin; en yararlı içerik üstte mi; 20 sayfaya aynen yapıştırılabilecek paragraf [QRG 5.2.2] | İyileştirme brifinde "çıkarılacak / kısaltılacak bölümler" | 🟠 |
| B05 | Site ilgililik kuralı | Her bölüm sitenin gerçekten sunduğu bir şey mi; rakipten kopyalanmış, sitenin sunmadığı konular var mı | Her başlık önerisi "bu site bunu verebilir mi?" testinden geçer | 🟠 |
| B06 | Tek başına değer | "Benzer sayfalar hiç olmasaydı bu sayfa yayınlanmaya değer miydi?" | Geçmiyorsa brif yazılmaz; "bu sayfa açılmamalı / birleştirilmeli" önerisi | 🟠 |
| B07 | Yer tutucu içerik yayında | Yayındaki sayfada bitmemiş / şablondan kalmış içerik: lorem ipsum ve benzeri doldurma metni, çevrilmemiş şablon paragrafı, örnek ad ("John Doe", "Ad Soyad"), "başlık buraya" türü cümle, aynı bloğun yinelenmesi. Araç işaret verir; sayfa metni okunarak doğrulanır. Yer tutucu bir müşteri yorumuysa P03 ile birlikte yazılır | İyileştirme brifinde ilk satır: "kaldırılacak yer tutucular" (hangi blok, yerine ne gelecek: gerçek bilgi ya da `[BİLGİ GEREKİYOR]`) | 🔴 |

## C. E-E-A-T ve güven

| ID | Kontrol | Analizde nasıl ölçülür | Brifte neye dönüşür | Önem |
|---|---|---|---|---|
| C01 | Kim yazdı | Okurun bekleyeceği yerde yazar adı; yazar sayfasına bağlı; "admin" gibi kimliksiz imza yok [G] | "Yazar / inceleyen kim olacak" satırı | 🟠 |
| C02 | Uydurma yazar | Uydurma ya da yapay zekâyla üretilmiş yazar profili (QRG: aldatıcı, en düşük kalite) [QRG 4.5.3] | Brifte yalnızca gerçek kişi adı; yoksa `[BİLGİ GEREKİYOR: yazar]` | 🔴 |
| C03 | Nasıl yapıldı | Yöntem açık mı (test, ölçüm, inceleme); yapay zekâ kullanımı okurun soracağı yerde açıklanmış mı [G] | "Yöntem notu" gereksinimi (inceleme / karşılaştırma sayfalarında) | 🟡 |
| C04 | Deneyim sinyalleri | Özgün fotoğraf, öncesi / sonrası, gerçek proje, uydurulamayacak kadar özgül ayrıntı | "İşletmeden istenecek kanıtlar" listesi | 🟡 |
| C05 | Kaynak | Olgusal iddialar kaynaklı mı (birincil kaynak, metin içinde, tarihiyle) [G] | Her bölüm için "Kaynak / veri" notu | 🟠 |
| C06 | Olgu hatası | Kolayca doğrulanabilecek hata [G] | İyileştirme brifinde "düzeltilecek bilgiler" | 🔴 |
| C07 | Site düzeyi güven | Hakkımızda, gerçek iletişim bilgisi, abartısız kurum tanıtımı [QRG] | Brifte not olarak geçer; eksikse seo-strateji'ye devir | 🟡 |
| C08 | YMYL | Konu sağlık / güvenlik, finans, devlet / toplum mu. Öyleyse: kimliği belli uzman yazar ya da inceleyen, birincil kaynak, güncellik tarihi zorunlu [QRG 2.3] | YMYL brifinde bu üçü zorunlu alan; yoksa **"yayınlanmamalı"** uyarısı | 🔴 |

**Kural: E-E-A-T puanı yok.** Sayısal puan verilmez (Google: "E-E-A-T sıralama faktörü değil"). Dört boyut durum etiketiyle (`islemler.md` → "Durum etiketi"), kanıtıyla yazılır. C02, C06 ve C08 kesin "yayınlanmamalı" durumlarıdır.

## D. Kapsam ve derinlik

| ID | Kontrol | Analizde nasıl ölçülür | Brifte neye dönüşür | Önem |
|---|---|---|---|---|
| D01 | Konu boşluğu | İlk sıradaki gerçek rakiplerin ortak alt konuları sayfada var mı | "Eklenecek bölümler" | 🟠 |
| D02 | Derinlik ve kalite boşluğu | Var ama yüzeysel olanlar; eski ya da kaynaksız olanlar | "Güçlendirilecek bölümler" | 🟡 |
| D03 | Sorgu kapsamı (Search Console verisi verilirse) | Sayfanın en çok gösterim alan sorgusunun terimleri gövdede yoksa içerik boşluğu; yalnızca title / H1'de yoksa başlık sorunu | Boşluksa yeni bölüm; başlık sorunuysa yalnızca title / H1 önerisi | 🟡 |
| D04 | İnce içerik | Ana içerik < 150 kelime (menü / footer hariç) | Brif gerekçesi | 🟡 |
| D05 | Kopya içerik | Başka kaynaktan kopyalanmış, eşanlamlıyla değiştirilmiş ya da çevrilmiş metin; tek bir sayfanın değer katmayan özeti [QRG 4.6.6, G]. **Yöntem:** sayfadan 3 ayırt edici cümle seçilir, tırnak içinde aranır; okunan rakip sayfalarıyla `seo-crew metin --karsilastir` çalıştırılır. Arama aracı sonuç vermiyorsa ve rakiplerle örtüşme yoksa "ölçülmedi: kopya araması yapılamadı" yazılır, "kopya yok" yazılmaz | "Baştan yazılacak bölümler" | 🔴 |

**Kural: kelime sayısı.** Analizde hedef ya da taban yoktur (Google: "uzunluk tek başına sıralamayı etkilemez"; kelime sayısına göre yazmak uyarı işaretidir); sayı yalnızca bilgi notu olarak raporlanır. Brifte yazarın planlaması için bir **uzunluk aralığı** verilir; yöntemi `islemler.md` → "Uzunluk aralığı" bölümündedir. Aralık sıralama hedefi değildir.

## E. Anahtar kelime ve varlık kullanımı

| ID | Kontrol | Analizde nasıl ölçülür | Brifte neye dönüşür | Önem |
|---|---|---|---|---|
| E01 | Ana ifadenin yeri | Title, H1 ve ilk paragrafta doğal geçiyor mu | "İfade kullanımı" bölümü: nerede geçecek | 🟡 |
| E02 | Doldurma | Doğal olmayan tekrar, şehir adı blokları, her H2'de aynı ifade. Yoğunluk yüzdesi hedefi yok [G spam] | "Zorla tekrar etme" notu; H1 + 1-2 H2 yeterli | 🟠 |
| E03 | Türkçe ek varyantları | *kiralama / kiralık / kiralamak / kiralayan* aynı kök grubu sayılır; birebir eşleşme aranmaz [TR] | Varyant listesi; "hangisi doğal okunuyorsa" notu | 🟡 |
| E04 | Türkçe karakter | Metin doğru Türkçe karakterle yazılmış; karaktersiz yazım ("kiralik") yalnızca arama verisidir [TR, G] | URL önerisi karaktersiz, metin karakterli | 🟡 |
| E05 | Yan ifadeler | Yakın ilgili terimler ve eşanlamlılar metne dağılmış mı | Yan ifade listesi (bölüm bölüm) | 🟡 |
| E06 | Varlık adlandırma | Marka, hizmet, yer ilk geçişte tam adıyla ve sitede tutarlı | Kullanılacak adların yazımı | ⚪ |

## F. Yapı ve okunabilirlik

| ID | Kontrol | Analizde nasıl ölçülür | Brifte neye dönüşür | Önem |
|---|---|---|---|---|
| F01 | Başlıkların ifadesi | Başlıklar cevabı önceden söylüyor mu; "Genel bakış", "Giriş", "Bilmeniz gereken her şey" gibi etiket / merak tuzağı var mı; yalnızca başlıklar okunarak sayfa izlenebiliyor mu | Önerilen H2'ler bu kurala göre yazılır; müşterinin gerçekten sorduğu sorulardan | 🟡 |
| F02 | Cevap önce | İlk paragraf aranan sorunun cevabını veriyor mu; "aşağıda göreceğiz" var mı | "İlk paragrafta verilecek cevap" satırı | 🟠 |
| F03 | Biçim | Adımlar numaralı liste, karşılaştırma tablo, uzun içerikte içindekiler | Her bölüm için biçim notu (liste / tablo / tanım kutusu) | 🟡 |
| F04 | Paragraf | Çoğunlukla 2-4 cümle, bir paragrafta bir fikir | Yazım kuralı | ⚪ |
| F05 | SSS | Sorular gerçek müşteri sorularından mı; yalnızca bir aramayı yakalamak için eklenmiş soru bloğu var mı | SSS yalnızca gerçek takip soruları için, sayfa sonunda | 🟡 |
| F06 | Türkçe okunabilirlik | **Ateşman:** `198,825 − 40,175 × (hece / kelime) − 2,610 × (kelime / cümle)`. Bantlar: 90-100 çok kolay · 70-89 kolay · 50-69 orta · 30-49 zor · 1-29 çok zor. Bilgi sayfalarında ikinci görüş **Çetinkaya-Uzun:** `118,823 − 25,987 × OSU − 0,971 × OTU`. Hece = ünlü sayısı. İngilizce Flesch kullanılmaz [TR] | Hedef kitleye göre okunabilirlik notu (genel kitle: Ateşman 50+) | ℹ️ |
| F07 | Cümle uzunluğu | Ortalama cümle uzunluğu ve çok uzun cümlelerin oranı | "Kısa cümle" yazım kuralı | ⚪ |

**Kural: açılışta "X nedir" tanımı.** bilgi aramalarında evet; hizmet / satış sayfalarında hayır (orada önce teklif, fiyat, bölge).
**Kural: cümle uzunluğu.** Başlangıç eşiği ≤ 20 kelime. Türkçe kelimeler eklerle uzadığı için eşik katı uygulanmaz: tek tek cümleler değil, 20 kelimeyi aşan cümlelerin oranı raporlanır.

## G. Dil, üslup ve dürüstlük

| ID | Kontrol | Analizde nasıl ölçülür | Brifte neye dönüşür | Önem |
|---|---|---|---|---|
| G01 | Yazım ve dil bilgisi | Yazım, noktalama, Türkçe karakter hatası, çeviri kokan cümle [G] | Teslim kontrol listesinde "yazım denetimi" | 🟡 |
| G02 | Abartılı iddia | "En iyi", "1 numara", "lider", "garantili", "en ucuz" gibi kanıtsız üstünlük iddiaları [QRG 5.6, TR] | "Kullanılmayacak ifadeler" listesi | 🟠 |
| G03 | Yanıltıcı başlık | Title ya da H1 abartılı, şok edici, yanıltıcı (hafifi düşük, aşırısı en düşük kalite) [QRG, G] | Title seçenekleri abartısız | 🟠 |
| G04 | Yapay zekâ kokan kalıplar | "Günümüzde", "Sonuç olarak", "Unutulmamalıdır ki", "önemli bir rol oynamaktadır", art arda "-maktadır", hep üçlü sıralama, her bölümün aynı iskeleti. Tek tek kanıt değil; kümelenince "dolgu / özensizlik" bulgusu. Raporda **asla "yapay zekâ yazmış" denmez** [TR zayıf kaynak, QRG] | "Kaçınılacak kalıplar" listesi | 🟡 |
| G05 | Ton | Sitenin mevcut tonu ve hitabıyla (siz / sen) tutarlı; tek ve net eylem çağrısı | Ton ve eylem çağrısı satırı | ⚪ |

## H. Title, description ve H1'in ifadesi

| ID | Kontrol | Analizde nasıl ölçülür | Brifte neye dönüşür | Önem |
|---|---|---|---|---|
| H01 | Title ifadesi | Sayfayı doğru ve kısa anlatıyor; H1 ile aynı niyet; marka bir kez; yarı boş ("| Marka") değil; içerikten eski yıl yok; sayfa diliyle aynı dil [G title-link] | 2-3 title seçeneği: ana ifade başta, marka sonda | 🟠 |
| H02 | Description ifadesi | Sayfaya özgü; anahtar kelime listesi değil; title'ı tekrar edip kalıp eylem çağrısıyla bitmiyor; yararlı ayrıntı içeriyor (fiyat, bölge, süre) [G snippet] | Description önerisi (~140-155 karakter; Google'da sınır yok, kesilme payı) | 🟡 |
| H03 | H1 ifadesi | Kısa, düz, sayfanın ne olduğunu söylüyor | H1 önerisi | 🟡 |

## I. AI aramalarında alıntılanabilirlik

*Google: AI arama için "ek şart yok, yine SEO"; parçalara bölmek, özel dosya ya da işaretleme gerekmiyor [G, 15 May 2026]. Bu grup okur için iyi yazımın AI'a da yarayan kısmı.*

| ID | Kontrol | Analizde nasıl ölçülür | Brifte neye dönüşür | Önem |
|---|---|---|---|---|
| I01 | Kendi başına anlaşılır bölüm | Her bölüm konuyu adıyla anıyor, cevabı ilk bir-iki cümlede veriyor; "Bu", "O" ile başlamıyor. "Tek başına oku" testi | Yazım kuralı: "her bölüm bağlamsız okunabilsin" | 🟡 |
| I02 | Olgu + kaynak + tarih | Sayılar ve olgular kaynağı ve tarihiyle görünür metinde; ilk yarıda en az bir somut olgu [G] | Bölüm bazında "verilecek somut bilgi" | 🟠 |
| I03 | Sıradan olmayan içerik | Ortak bilginin ötesinde uzman / deneyim görüşü (B02 ile aynı veri) [G] | "Bu sayfanın farkı" bölümü | 🟠 |
| I04 | Yapılmayacaklar | Her soru varyantı için ayrı sayfa; AI için ayrı dil ya da yapay parçalama [G] | Brifte önerilmez | ℹ️ |

**Kural: cevap / pasaj uzunluğu için sayı yok.** Google "ideal uzunluk yok" diyor; "şu kadar kelimelik cevap" hedefleri yazılmaz. Yalnızca I01 kuralı geçerlidir.

## J. Tazelik ve tarihler

| ID | Kontrol | Analizde nasıl ölçülür | Brifte neye dönüşür | Önem |
|---|---|---|---|---|
| J01 | Görünür tarih | "Yayınlandı" / "Güncellendi" etiketli tarih (blog, haber, rehber) [G] | "Tarih gösterilecek" notu | 🟡 |
| J02 | Sahte tazelik | İçerik esaslı değişmeden tarih güncellenmiş [G] | İyileştirme brifinde: tarih yalnızca gerçek değişiklikte güncellenir | 🟠 |
| J03 | Eskiyen bilgi | Fiyat, kampanya, mevzuat, istatistik güncel mi; "… itibarıyla" tarihi var mı; 3+ yıl önceki istatistikler | "Güncellenecek bilgiler" listesi | 🟡 |
| J04 | Gözden geçirme sıklığı | Hizmet sayfası 3 ayda bir · rehber yılda bir · araç / ürün fiyat ya da özellik değişince | Brifte "bir sonraki gözden geçirme" notu | ℹ️ |

## K. Yerel ve lokasyon sayfaları

| ID | Kontrol | Analizde nasıl ölçülür | Brifte neye dönüşür | Önem |
|---|---|---|---|---|
| K01 | Kapı sayfası riski | Benzer bölge sayfalarıyla karşılaştırma: yalnızca şehir / ilçe adı mı değişiyor [G doorway] | Brif o bölgeye özgü bilgiyle kurulur; yoksa "açılmamalı" | 🔴 |
| K02 | Lokasyona özgü içerik | Semt, mesafe, teslim noktası (havalimanı, otel), yerel kurallar; o lokasyonda sunulan hizmet; o bölgeden gerçek yorum | "İşletmeden istenecek yerel bilgiler" listesi | 🟠 |
| K03 | Kurgusal varlık | Fiziksel varlığı olmayan şehir için "X şubemiz" gibi yanıltıcı ifade | Brifte yalnızca doğrulanmış adres / hizmet bölgesi | 🔴 |

## N. Sayfa tipine özel

| ID | Sayfa tipi | Analizde bakılan | Brifte zorunlu bölümler | Önem |
|---|---|---|---|---|
| N01 | Hizmet | Ne, kime, nerede, ne kadar sürede, nasıl çalışır; fiyat ya da aralığı (yoksa nedeni); somut sonuç dili; gerçek sosyal kanıt | Hizmet tanımı · süreç · fiyat · bölge · neden biz (kanıtlı) · SSS · eylem çağrısı | 🟠 |
| N02 | Ürün / araç | Üreticinin kopyalanmış açıklaması değil; karar verdiren özellikler (vites, yakıt, kişi, bagaj, depozito, kilometre sınırı); güncel fiyat ve koşullar [G] | Özellik tablosu · koşullar · fiyat · kime uygun | 🟠 |
| N03 | Kategori / liste | Kısa yararlı giriş; alt kategorilerin hepsi bölüm ve link olarak var | Giriş metni · her alt sayfa için kısa bölüm ve link | 🟡 |
| N04 | Blog / rehber | Cevap önce, yazar, tarih, kaynak; ilgili hizmet sayfasına doğal link | Cevap paragrafı · alt konular · sık yapılan hatalar · ilgili hizmete link | 🟡 |
| N05 | Karşılaştırma / "en iyi" listesi | Rakip iddiaları herkese açık kaynakla doğrulanabilir; fiyatlarda tarih; kendi ürününü öne koyduğu belirtilmiş; rakibin güçlü yanı kabul edilmiş; kendini hep 1. koyan liste spam riski [G] | Karşılaştırma tablosu · "ne zaman A, ne zaman B" · yöntem notu · kaynak listesi | 🟠 |
| N06 | İnceleme | Kullanıcı gözünden; birinci elden kanıt; artı / eksi; alternatiflerle fark; nicel ölçüm [G reviews] | Kanıt listesi · artı / eksi · alternatifler | 🟠 |
| N07 | SSS sayfası | Sorular gerçek müşteri sorularından. FAQ zengin sonucu Mayıs 2026'dan beri yok; işaretleme Google görünürlüğü için önerilmez [G] | Soru listesi ve kaynağı | 🟡 |

**Kural: ana sayfa / kurumsal sayfa.** Ayrı bir kontrol değildir; N01 ana sayfaya şöyle uygulanır. *Analizde bakılan:* işletmeyi adıyla tanımlayan tek cümle; sunulan her hizmet için kısa bölüm ve o hizmetin kendi sayfasına link; kanıt (gerçek müşteri, sonuç, yıl); iletişim ve tek eylem çağrısı. Ana sayfa genel bilgi makalesi değildir: "X nedir" türü bölümler dolgu sayılır (B04). *Hedef ifade:* title iki ifade taşıyorsa ve sitede o ifadelerden birinin kendi sayfası varsa ana sayfanın hedefi diğeridir (A06); ikisinin de kendi sayfası varsa ana sayfanın hedefi marka adı + işletmenin genel tanımıdır ve niyet navigasyon / marka sayılır. Seçim raporun başında "hedef ifade sayfadan çıkarıldı" notuyla, gerekçesiyle yazılır. *Brifte:* `brif.md` → "Ana sayfa / kurumsal" satırı; URL önerisi yazılmaz.

## O. Görsel ve medya

| ID | Kontrol | Analizde nasıl ölçülür | Brifte neye dönüşür | Önem |
|---|---|---|---|---|
| O01 | Görsellerin içerik değeri | Özgün fotoğraf mı stok mu; görsel metni destekliyor mu. **Yöntem:** araç görseli göremez; dosya adı ve alt metinden işaret aranır (stok görsel sitesi adı, "stock", sıra numaralı genel ad). İşaret yoksa "ölçülmedi: görsel incelenemedi" yazılır; görselin özgün olduğu varsayılmaz | "Gerekli görseller" listesi (ne çekilecek) | 🟡 |
| O02 | Alt metin ifadesi | Görseli anlatıyor mu; anahtar kelime yuvası olarak kullanılmış mı | Alt metin yazım kuralı | ⚪ |
| O03 | Grafik ve tablo | Her grafiğin yanında veri tablosu ve bir cümlelik açıklama | Biçim notu | ⚪ |

**Kural: alt metin.** Görseli anlatır; hedef ifade doğal uyuyorsa geçer, zorla eklenmez.

## P. Türkiye mevzuatı (resmî metinlerden 1 Ara 2026'da okundu; hukuki görüş değildir)

*Madde numaraları Resmî Gazete metinlerinden okunmuştur. Mevzuat değişir: bu dosyanın "Güncellendi" tarihi 90 günden eskiyse rapora baştaki tazelik notu düşülür ("Başvuru dosyaları 90 günden eski: kurallar ve mevzuat yeniden okunmalı").*

*Ajan hukuki görüş vermez; riskli ifadeyi işaretler ve "hukuki kontrol önerilir" yazar.*

| ID | Kontrol | Analizde nasıl ölçülür | Brifte neye dönüşür | Önem |
|---|---|---|---|---|
| P01 | Kanıtsız üstünlük iddiası | "En iyi", "en hızlı", "lider" ispatlanabilir mi. İddianın doğruluğunu ispat yükü reklam verendedir (Ticari Reklam Yönetmeliği md. 9) [TR] | "Mevzuat notları": kullanılmayacak ifadeler | 🟠 |
| P02 | Yanıltıcı vaat | Garanti, teslim ve iade bilgisi yanıltıcı olamaz (md. 7/5-e). Tüketicinin ödeme yapması gereken durumda "bedava", "ücretsiz", "bedelsiz" denemez (md. 13/8 ve Ek A-16) [TR] | Aynı bölüm | 🟠 |
| P03 | Yorum ve referans | Tanıklı reklam gerçek olmalı (md. 16); örtülü reklam yasak (md. 22). **Hangi madde:** müşterisi tüketici olan işletmenin sitesindeki yorum ve puanlar md. 28/B'ye tabidir (1 Ağu 2026): yalnızca satın alanın yorumu yayımlanır; satın alması doğrulanmamış yorum reklamda kullanılamaz. Müşterisi işletme olan sitedeki referans ve tanıklık metinleri için dayanak md. 16'dır (gerçek kişi, gerçek deneyim); md. 28/B'nin uygulanıp uygulanmadığı "kapsam belirsiz, hukuk danışmanına sorun" notuyla yazılır. Kimliği belirsiz ya da yer tutucu yorum her iki durumda da bulgudur (B07) [TR] | Yalnızca işletmenin verdiği, satın alması doğrulanmış gerçek yorumlar | 🟠 |
| P04 | Karşılaştırma | Karşılaştırmalı reklamda rakibin ürün adı, markası, logosu, unvanı **yazılamaz**; karşılaştırma yanıltıcı olmamalı, ölçülebilir iddialar kanıtlı olmalı (md. 8) [TR] | N05 brifinde kaynak zorunluluğu; rakip adı geçen karşılaştırma sayfası brifinde hukuki kontrol uyarısı | 🟠 |
| P05 | İndirim ve fiyat | İndirim öncesi fiyat: indirimin başlangıcından önceki **10 gün** içinde uygulanan en düşük fiyat (Fiyat Etiketi Yönetmeliği md. 11/1, RG 11.10.2025; Ticari Reklam Yönetmeliği md. 14/3, 1 Ağu 2026). Çabuk bozulan mallarda ve hizmetlerde indirimden hemen önceki fiyat. Önceki fiyat satış kanalına göre belirlenir (md. 14/5). Fiyat bütün vergiler dahil yazılır (md. 13/2) [TR] | Fiyat yazım notu | 🟡 |
| P06 | Yapay zekâ açıklaması | Genel bir açıklama zorunluluğu yoktur. Açıklama şu iki durumda zorunludur: yapay zekâ ya da yazılım tüketicinin ekonomik davranışını önemli ölçüde etkileyecek biçimde kullanıldıysa, ya da reklamda insandan ayırt edilemeyen dijital karakter varsa (md. 18/8). Gerçek bir kişinin yapay zekâ kopyasının ürünü kullanmış ya da önermiş gibi gösterilmesi yasaktır (md. 27/12). İkisi de 1 Ağu 2026'da yürürlükte [TR] | Görsel / metin için açıklama notu | 🟡 |
| P07 | Kısıtlı sektörler | **Avukat / hukuk bürosu:** reklam yasak; site sayılan kimlik ve iletişim bilgileriyle sınırlı; arama motorunda üst sıraya çıkmaya yönelik kod, anahtar kelime, sayfa adresi ve internet reklamı yasak; iş elde etmek için genel hukuki bilgi içeriği yayımlamak da yasak (TBB Reklam Yasağı Yönetmeliği md. 7/c-d-e). **Sağlık hizmetleri (hekim, diş hekimi, eczacı dahil):** reklam yasak; sınırlı tanıtım ve bilgilendirme serbest; fiyat, indirim, kampanya ve hasta teşekkürüne dayalı tanıtım yazılamaz (RG 12.11.2025). **Yasak ürünler:** beşerî tıbbi ürün, elektronik sigara, tütün mamulü ve alkollü içki reklamı yapılamaz (Ticari Reklam Yönetmeliği md. 27/11). Finans ayrıca işaretlenir. **Referans olarak kısıtlı sektör müşterisi:** site kendisi kısıtlı sektörde olmasa da avukat, hekim ya da sağlık kuruluşu müşterilerini adıyla "referans" ya da başarı öyküsü olarak gösteriyorsa bilgi notu düşülür (güven: Hipotez): o müşterinin kendi meslek kuralı bu gösterimi kısıtlıyor olabilir; "müşteriyle ve hukuk danışmanıyla teyit edin" [TR] | **Bu sektörlerde olağan SEO brifi yazılmaz.** Sağlıkta yalnızca bilgilendirme içeriği brifi + hukuki kontrol uyarısı; avukatlıkta bilgilendirme içeriği brifi de "baronuza danışın" uyarısıyla | 🔴 |

---

## Kesin "yayınlanmamalı" durumları

Aşağıdakilerden biri varsa rapor bununla açılır ve brif "yayınlanmamalı" uyarısı taşır:
- **B07** yayında yer tutucu içerik (lorem ipsum, örnek ad, şablon metni): kaldırılana kadar
- **C02** uydurma ya da üretilmiş yazar profili
- **C06** kolayca doğrulanabilecek olgu hatası (düzeltilene kadar)
- **C08** sağlık / finans / hukuk gibi konuda kimliği belli uzman, birincil kaynak ve güncellik tarihi yok
- **K03** fiziksel varlığı olmayan yer için "şubemiz" gibi yanıltıcı ifade
- **P07** kısıtlı sektörde olağan tanıtım içeriği

Brifin hiç yazılmadığı durumlar: **A06** (yalnızca yeni sayfa brifinde: aynı niyete sitede başka sayfa var, o sayfanın iyileştirme brifi önerilir; iyileştirme brifinde A06 brifi durdurmaz, hedefi daraltır), **B06** (sayfa tek başına değer taşımıyor: "açılmamalı / birleştirilmeli"), **K01** (bölgeye özgü bilgi yok), **P07** (kısıtlı sektör: yalnızca bilgilendirme içeriği brifi + hukuki kontrol uyarısı).

## Kaçınılacak yanlış tavsiyeler

Bunların hiçbiri rapora ya da brife yazılmaz; sitede ya da eski bir raporda görülürse doğrusu yazılır.

| Yanlış | Doğrusu |
|---|---|
| "Anahtar kelime yoğunluğu %1-3 olmalı" | Google yoğunluk hedefi yayınlamıyor; doğal kullanım |
| "Google uzun içerik sever, 1.500+ kelime yaz" | Uzunluk tek başına etkilemez; kelime sayısına göre yazmak uyarı işareti |
| "LSI anahtar kelimeleri ekle" | Google böyle çalışmıyor; konuyu eksiksiz anlatan doğal ifadeler |
| "E-E-A-T puanını yükselt" | Sıralama etkeni değil; güven işaretleri somut gösterilir |
| "Tarihi güncelle, taze görünsün" | İçerik değişmeden tarih değiştirmek uyarı işareti |
| "Yapay zekâ için llms.txt / özel işaretleme / parçalama" | Google arama için kullanmıyor; "yine SEO" |
| "SSS işaretlemesi ekle, zengin sonuç gelsin" | Mayıs 2026'da kaldırıldı |
| "Her soru için ayrı sayfa" | Ölçekli içerik kötüye kullanımı |
| "Flesch puanı 60-70 olmalı" | Türkçede geçersiz; Ateşman kullanılır, o da sıralama etkeni değil |
| "Bu metni yapay zekâ yazmış" | Tespit edilemez; risk adlandırılır (dolgu, özensizlik, kalıp) |
| "Her H2'de anahtar kelime olsun" | Başlık doldurma |

## Diğer ajanlarla iş bölümü

| Konu | seo-icerik | Diğer ajan |
|---|---|---|
| Title / description / H1 | İfade ve yazım önerisi | **seo-teknik:** var mı, uzunluk, kopya |
| Benzer sayfalar | Neden ve içerik çözümü (brif) | **seo-teknik:** benzerlik / özgünlük ölçümü |
| Schema | İçerikle uyumlu mu notu | **seo-teknik:** doğrulama ve şablon |
| Yapay zekâ botlarının erişimi | Brifte "erişim kontrolü yapılmadıysa teknik denetim gerekli" notu (brifte uzman / araç adı yazılmaz) | **seo-teknik:** bot × yol tablosu |
| Hangi sayfalar açılacak, hangi ifadeler hedeflenecek | Verilen hedef için brif | **seo-strateji:** anahtar kelime, envanter, kanibalizasyon kararı, öncelik |
| Lokasyon sayfaları | Yerel içerik brifi | **seo-yerel:** Google İşletme Profili, adres tutarlılığı, yorumlar |
| Yapay zekâ yanıtlarında görünürlük | Brif sırasında tek seferlik "şu an kim kaynak gösteriliyor" bakışı; 30 günden yeni yapay zekâ aramaları raporu varsa ondan okunur | **seo-ai-arama:** soru setiyle tekrarlı ölçüm |

## Kapsam dışı (seo-strateji'nin işi)

Anahtar kelime keşfi ve önceliklendirme · site envanteri (koru / yenile / birleştir / kaldır) · kanibalizasyon taraması · zayıflayan sayfalar ve sıralama fırsatları · kümeleme · ölçekli içerik denetimi. Taslak ve metin yazımı hiçbir ajanın işi değildir; yazar yapar.
