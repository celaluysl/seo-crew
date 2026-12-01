# seo-icerik: Brif Biçimi ve Şablonlar

Güncellendi: 2026-12-01

Brif, yazara gidecek **tek dosyadır**: yazar başka hiçbir dosyaya ihtiyaç duymamalıdır. Brif içerik değildir; paragraf ve taslak metin içermez. İçeriğin dilinde yazılır.

Dosya: `seo-raporlari/<alan-adı>/icerik-<YYYY-AA-GG>/brif-<konu>.md`

---

## 1. Brifin bölümleri (17 bölüm)

**Brifin en başında (bölümlerden önce) üst notlar:** hedef ifadenin nereden geldiği ("verildi" / "sayfadan çıkarıldı, teyit edilmeli") · arama sonucu verisinin kanıt düzeyi (kullanıcı sonuçları verdiyse *Kesin*; yalnızca arama aracı kullanıldıysa "*Hipotez*: Türkiye'deki sıralı sonuçlar görülemedi") · varsa kalite kontrolünde "notla geçen" maddeler · varsa "Sizden istenen aramalar" kutusu (`islemler.md` → 2A).

1. **Özet:** hedef ifade · niyet · sayfa tipi ve nedeni · brif türü (yeni / iyileştirme) · sayfanın işi (tek cümle) · beklenen uzunluk aralığı ve rakip ortancası (`islemler.md` → "Uzunluk aralığı")
2. **Okur:** kim arıyor, ne bilmek ya da yapmak istiyor, ne biliyor
3. **Bu sayfanın farkı** (zorunlu): sayfanın ilk sıradakilerde olmayan neyi ekleyeceği. Kabul edilen: özgün veri, gerçek vaka, uzman görüşü, birinci elden deneyim. "Daha ayrıntılı", "daha kapsamlı" kabul edilmez
4. **Rakipler:** 5 rakip; her biri için ana başlıklar, güçlü yan, eksik. Rakip metninden alıntı yapılmaz
5. **Boşluklar:** eklenecek / güçlendirilecek konular, kanıtıyla (hangi rakiplerde var)
6. **Önerilen yapı:** aşağıdaki "Yapı tablosu" biçiminde. İlk paragrafta verilecek cevap ayrıca yazılır
7. **İyileştirme brifinde ek:** kaldırılacak yer tutucular (varsa en üstte: hangi blok, yerine ne gelecek) · korunacak · güçlendirilecek · eklenecek · çıkarılacak / kısaltılacak · düzeltilecek bilgiler · güncellenecek bilgiler. Sitede aynı ifadeyi hedefleyen başka sayfa varsa: bu sayfanın hedefinin ondan nasıl ayrıldığı
8. **İfade kullanımı:** ana ifade nerede geçecek (title, H1, ilk paragraf); yan ifadeler bölüm bölüm; Türkçe ek varyantları ("hangisi doğal okunuyorsa"); "zorla tekrar etme" notu. Oran ve yoğunluk hedefi yazılmaz
9. **Title, description, H1, URL önerisi:** 2-3 title seçeneği (ana ifade başta, marka sonda, abartısız); description (~140-155 karakter, sayfaya özgü, yararlı ayrıntı içerir); H1; URL (kısa, tireli, Türkçe karaktersiz). Ana sayfada (`/`) ve adresi değişmeyecek mevcut sayfada URL önerisi yazılmaz
10. **Doğrulanmış bilgiler ve işletmeden alınacaklar:** siteden okunan gerçek bilgiler (hangi sayfada görüldüğüyle) ve `[BİLGİ GEREKİYOR: …]` listesi
11. **Güven gereksinimleri:** yazar / inceleyen (yalnızca gerçek kişi; yoksa `[BİLGİ GEREKİYOR: yazar]`), birincil kaynaklar, özgün görseller, görünür tarih, inceleme / karşılaştırma sayfasında yöntem notu; bir sonraki gözden geçirme zamanı (hizmet sayfası 3 ayda bir · rehber yılda bir · ürün / araç fiyat ya da özellik değişince)
12. **Gerekli görseller:** ne çekilecek, ne gösterilecek; alt metin kuralı (görseli anlatır, ifade doğal uyuyorsa geçer); grafik varsa yanında veri tablosu ve bir cümlelik açıklama
13. **İç linkler:** en az 3 mevcut sayfa, bağlantı metniyle. Hedef sayfaların sitede gerçekten var olduğu sitemap'ten kontrol edilir
14. **GEO bölümü** (zorunlu; bölüm 3)
15. **Mevzuat notları:** sektöre göre kullanılmayacak ifadeler; kısıtlı sektörse hukuki kontrol uyarısı; "bilgi amaçlıdır, hukuki görüş değildir" notu
16. **Yazım kuralları** (bölüm 4)
17. **Yazarın teslim kontrol listesi** (bölüm 5)

İyileştirme brifinde bunların ardından, yazara değil ekibe dönük **analiz eki** gelir (`islemler.md` → bölüm 5): durum tablosu ve bulgu → brif eşleme tablosu.

Arama hacmi yalnızca kullanıcı veri verdiyse yazılır. Brifin gövdesinde araç adı, uzman / ajan adı ve kontrol kimliği geçmez; başka bir uzmanın işi gerekiyorsa işin adı yazılır ("teknik denetim gerekli"). Kontrol kimlikleri yalnızca analiz ekinde görünür.

### Yapı tablosu

Başlık ağacı ayrıca HTML olarak da verilir (`<h1>`…`<h3>`). En çok 15 H2; H3 sayısı serbesttir, ama her H3 yapı tablosunda bir satırdır.

| Başlık | Ne anlatılacak | İlk cümlede verilecek cevap | Kaynak / veri | Biçim | Boyut |
|---|---|---|---|---|---|
| H1: … | … | Sayfanın tek cümlelik cevabı | … | … | … |
| H2: … | … | … | siteden: … / `[BİLGİ GEREKİYOR: …]` | paragraf / liste / tablo / tanım kutusu | kısa / orta / uzun |

Başlık kuralları: başlık cevabı önceden söyler; "Giriş", "Genel bakış", "Bilmeniz gereken her şey" gibi etiket başlık önerilmez; başlıklar müşterinin gerçekten sorduğu sorulardan gelir; hedef ifade H1 + 1-2 H2'de yeter. Her başlık "bu site bunu verebilir mi?" sınamasından geçer; sitenin sunmadığı konu rakipte var diye eklenmez. Rakiplerde tablo ya da listeyle anlatılan konu için "tablo / liste ile anlatılacak" notu düşülür.

Açılış: bilgi aramalarında ilk paragraf kısa tanımla başlar ("X nedir"); hizmet ve satış sayfalarında tanımla değil teklif, fiyat ve bölgeyle başlar.

---

## 2. Sayfa tipine göre zorunlu bölümler

| Sayfa tipi | Zorunlu bölümler |
|---|---|
| **Ana sayfa / kurumsal** | İşletmeyi adıyla tanımlayan tek cümle (ne yapar, kime, nerede) · sunulan her hizmet için kısa bölüm ve o hizmetin kendi sayfasına link (hizmetin ayrıntısı kendi sayfasında kalır) · kanıt (gerçek müşteri, sonuç, yıl; yoksa `[BİLGİ GEREKİYOR]`) · neden biz (kanıtlı) · iletişim ve tek eylem çağrısı. Genel bilgi bölümleri ("X nedir") ana sayfaya konmaz. URL önerisi yazılmaz. Hedef ifade: title iki ifade taşıyorsa ve birinin sitede kendi sayfası varsa ana sayfa diğerini hedefler; ikisinin de sayfası varsa marka adı + genel tanım (niyet: marka / navigasyon) |
| **Hizmet** | Hizmet tanımı · süreç (nasıl çalışır, ne kadar sürer) · fiyat ya da aralığı (yoksa nedeni) · bölge · neden biz (kanıtlı) · SSS · tek eylem çağrısı |
| **Ürün / araç** | Özellik tablosu (karar verdiren özellikler) · koşullar · fiyat · kime uygun. Üretici açıklaması kopyalanmaz |
| **Kategori / liste** | Aşağıdaki kategori şablonu |
| **Blog / rehber** | Cevap paragrafı · alt konular · sık yapılan hatalar · ilgili hizmete doğal link · yazar, tarih, kaynak |
| **Karşılaştırma / "en iyi" listesi** | Karşılaştırma tablosu · "ne zaman A, ne zaman B" · yöntem notu · kaynak listesi (her rakip iddiası herkese açık kaynakla, fiyatlar tarihli) · kendi ürününün öne konduğu açıkça belirtilir |
| **İnceleme** | Birinci elden kanıt listesi · artı / eksi · alternatifler · nicel ölçüm |
| **SSS sayfası** | Soru listesi ve her sorunun kaynağı (gerçek müşteri sorusu). SSS işaretlemesi Google görünürlüğü için önerilmez |
| **Yerel / lokasyon** | O bölgeye özgü bilgi: semt, mesafe, teslim noktası, yerel kurallar, o lokasyonda sunulan hizmet, o bölgeden gerçek yorum. "İşletmeden istenecek yerel bilgiler" listesi. Yalnızca doğrulanmış adres / hizmet bölgesi; fiziksel varlık yoksa "şubemiz" denmez |

**Sağlık, finans, hukuk gibi konularda** (C08): kimliği belli uzman yazar ya da inceleyen, birincil kaynak ve güncellik tarihi zorunlu alandır; yoksa brif "yayınlanmamalı" uyarısı taşır.

### Kategori sayfası metni şablonu

Metin ürün listesinin **altında** yer alır; ilk paragraf `<!--more-->` ile ayrılır.

1. **Kısa giriş** (kısa): bu kategoride ne var, kime uygun, fiyat aralığı ya da seçenek sayısı (siteden okunan gerçek veriyle)
2. **Nasıl seçilir** (orta / uzun): karar ölçütleri; varsa karşılaştırma tablosu
3. **Alt kategoriler / türler** (orta): sitede var olan her alt kategori için kısa bölüm ve link
4. **Koşullar** (kısa): teslimat, iade, garanti, ödeme (yalnızca sitede görünen bilgi)
5. **Sık sorulanlar** (orta): Google'daki sorulardan 3-6 soru

---

## 3. GEO bölümü (her brifte zorunlu)

Hedef sistemler: Google'ın yapay zekâ özetleri ve yapay zekâ modu, ChatGPT, Perplexity, Gemini. Google'a göre yapay zekâ araması için ek şart yoktur; aşağıdakiler iyi yazımın bu sistemlerin kolay alıntıladığı biçimidir. Kaynak gösterilme sözü verilmez.

1. **Sayfanın tek cümlelik cevabı:** hedef aramaya verilecek, tek başına alıntılanabilir cümlenin **ne söyleyeceği** (içerdiği olgularla); ilk paragrafa girer
2. **Bölüm cevapları:** her H2 için ilk cümlede verilecek cevap (yapı tablosundaki sütun)
3. **Cevaplanacak sorular:** yalnızca Google'dan ("Diğer kullanıcılar şunları da sordu" ve ilgili aramalar); her soru hangi bölümde cevaplanacak. Google sonuçları görülemediyse (kullanıcı yapıştırmadıysa) bu madde uydurulmaz: `[BİLGİ GEREKİYOR: müşterilerin gerçekten sorduğu sorular]` yazılır ve kullanıcıdan istenen aramalar kutusuna soru kutusu eklenir. Rakiplerin soru-cevap bölümlerindeki **konular** "aday, doğrulanmadı" etiketiyle ayrıca listelenebilir; Google sorusu gibi sunulmaz
4. **Alıntılanabilir olgular:** fiyat, süre, sayı, koşul; her biri kaynağı ve tarihiyle ("Aralık 2026 itibarıyla"). Siteden okunamayanlar `[BİLGİ GEREKİYOR]`
5. **Varlık kartı:** marka, hizmet / ürün ve yer adlarının tam ve tek yazımı
6. **Tablo fırsatları:** karşılaştırılabilir veri varsa tablo (model × özellik, paket × fiyat, bölge × süre)
7. **Şu an kim kaynak gösteriliyor:** sistem başına görülen kaynaklar ve onlarda olup bizde olmayan. Verinin geldiği yol yazılır: hazır yapay zekâ aramaları raporu · tek seferlik soru (ChatGPT ve Gemini, birer deneme) · kullanıcının yapıştırdığı yanıt (`islemler.md` → 2B)
8. **Özgün katkı:** başka yerde olmayan veri, deneyim ya da görüş ("Bu sayfanın farkı" ile aynı alan)

**Ölçümün sınırları:**
- Her sistem için ayrı yazılır: **görüldü** (kaynaklarıyla) · **yanıt çıktı, kaynak göstermedi** · **yapay zekâ özeti çıkmadı** · **ölçülmedi** (neden).
- Giriş ya da doğrulama isteyen sistem ölçülmez; ajan hiçbir hesaba giriş yapmaz, engel aşmaz. Google'ın yapay zekâ özeti / modu ve Perplexity otomatik sorulamaz: kullanıcı yanıtı yapıştırmadıysa "ölçülmedi" yazılır, tahmin yürütülmez.
- Tek deneme tek görünümdür: "bir denemede şu kaynaklar görüldü" denir; "kaynak gösterilmiyoruz" hükmü verilmez.
- Görülen sonuç anlık görünümdür; kişiye, konuma ve zamana göre değişir. Tarihiyle yazılır.

**Sistemler arası fark (brifte tek satır):** yazım kuralları dört sistem için aynıdır; fark erişimdedir. Her sistemin kendi botu vardır ve engellenip engellenmediği teknik denetimin konusudur. Erişim kontrolü yapılmadıysa brife "yapay zekâ botlarının erişimi için teknik denetim gerekli" notu düşülür (uzman ya da araç adı yazılmaz).

**Brife girmeyenler:** `llms.txt`, yapay zekâ için özel işaretleme, yapay "parçalama", cevap için kelime sayısı hedefi, her soru çeşidi için ayrı sayfa. Schema teknik denetimin işidir.

---

## 4. Yazım kuralları (brife aynen girer)

- Cevap önce: ilk paragraf aranan sorunun cevabını verir; "aşağıda göreceğiz" yok
- Her bölüm konuyu adıyla anar; "Bu", "O", "Yukarıda" ile başlamaz. Cevap ilk cümlede, koşul ve ayrıntı sonra
- "Tek başına oku" sınaması: bölüm sayfadan koparıldığında anlaşılıyor mu
- Sayı ve olgu, kaynağı ve tarihiyle aynı cümlede
- Paragraf çoğunlukla 2-4 cümle, bir paragrafta bir fikir; kısa cümle (çoğu 20 kelimenin altında)
- Adımlar numaralı liste, karşılaştırma tablo, uzun içerikte içindekiler
- Sitenin tonu ve hitabı (siz / sen) korunur; tek ve net eylem çağrısı
- Metin doğru Türkçe karakterle yazılır; URL karaktersizdir
- Hedef ifade zorla tekrar edilmez; ek varyantlarından doğal okunan kullanılır
- **Kullanılmayacak ifadeler:** kanıtsız "en iyi", "1 numara", "lider", "garantili", "en ucuz"; ödeme gerektirirken "bedava"
- **Kaçınılacak kalıplar:** "Günümüzde", "Sonuç olarak", "Unutulmamalıdır ki", "önemli bir rol oynamaktadır", art arda "-maktadır", hep üçlü sıralama, her bölümün aynı iskeleti
- Kelime sayısına göre yazılmaz; uzmanlık olmayan konuya girilmez; olmayan cevap vaat edilmez
- SSS yalnızca gerçek takip soruları için, sayfanın sonunda
- Tarih yalnızca gerçek değişiklikte güncellenir
- Yalnızca işletmenin verdiği gerçek yorumlar kullanılır
- **Biçim etiketleri** (teslim HTML ise): `h1`-`h3`, `p`, `ul`, `ol`, `li`, `strong`, `em`, `a` (yalnızca `href`), `table` (ve `thead`, `tbody`, `tr`, `th`, `td`, `caption`), `blockquote`, `cite`; ilk paragraftan sonra `<!--more-->`

---

## 5. Yazarın teslim kontrol listesi (brifin son bölümü)

- [ ] `[BİLGİ GEREKİYOR]` yer tutucusu kalmadı
- [ ] Doğrulanamayan iddia yok
- [ ] Tek H1
- [ ] En az 3 iç link
- [ ] Kaynaklar tarihli
- [ ] Bölüm cevapları ilk cümlede
- [ ] Olgular tarihli ("… itibarıyla")
- [ ] Varlık adları kartla aynı yazılmış
- [ ] Yazım denetimi yapıldı

---

## 6. Brifin kalite kontrolü (yazara gitmeden önce ajan yapar)

- [ ] "Bu sayfanın farkı" somut mu ("daha ayrıntılı" değil)
- [ ] Her H2'nin altında ne anlatılacağı belli mi
- [ ] Her öneri sitenin gerçekten sunduğu bir şey mi
- [ ] Uydurulmuş bilgi var mı (fiyat, istatistik, yorum, adres); bilinmeyenler `[BİLGİ GEREKİYOR]` mi
- [ ] Sayfa tipi arama sonuçlarındaki baskın tiple uyumlu mu. Türkiye'deki sıralı sonuçlar görülemediyse bu madde **"notla geçti"** sayılır: brifin üst notunda kanıt düzeyi (Hipotez) ve kullanıcıdan istenen aramalar yazılıdır
- [ ] Sitede aynı niyete başka sayfa olmadığı kontrol edildi mi
- [ ] İç link hedefleri gerçekten var mı (sitemap'te)
- [ ] Kısıtlı sektör ve riskli ifade kontrolü yapıldı mı
- [ ] GEO bölümü dolu mu; her sistem için görüldü / kaynak göstermedi / çıkmadı / ölçülmedi yazıldı mı; ölçülemeyen madde uydurulmadan `[BİLGİ GEREKİYOR]` ya da "ölçülmedi" olarak bırakıldı mı
- [ ] Yayında yer tutucu içerik varsa (lorem ipsum, örnek ad, şablon metni) brifin "kaldırılacak yer tutucular" satırında mı
- [ ] Gövdede araç adı, uzman adı ya da kontrol kimliği var mı (olmamalı)
- [ ] Rakip metninden cümle ya da paragraf aktarılmış mı (aktarılmamalı)
- [ ] Brifte paragraf ya da taslak metin var mı (olmamalı)
- [ ] Yazar bu dosya dışında bir şeye ihtiyaç duyar mı

Geçmeyen madde düzeltilir; düzeltilemiyorsa brifin başına açık not olarak yazılır ("notla geçti: …").
