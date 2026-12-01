# seo-strateji: Kontroller

Güncellendi: 2026-12-01

Planlama uzmanının 93 kontrolü, 11 grupta (A-K). Süreç ve çıktı biçimleri `islemler.md`, araç komutları `araclar.md` dosyasındadır.

**Dayanak etiketleri:** **G** Google resmî belgeleri (30 Kas 2026'da okundu) · **TR** Türkiye kaynakları (MEB, Diyanet, StatCounter; 30 Kas 2026'da okundu, satırında ayrı tarih yazanlar o tarihte). Etiketsiz kurallar kendi yöntemimizdir.

**Arama sonucu kanıtı:** arama sonucuna dayanan kontroller (B01-B05, C01'in arama önerileri, C05, D01, D03, D07, G04) için kanıt düzeyi yazılır. Oturumdaki arama aracı Türkiye konumlu olmayabilir ve sıralı ilk 10 sonucu vermez; onunla yapılan ölçüm **Hipotez** düzeyindedir ve "kısmen ölçüldü" diye yazılır. Kesin düzey yalnızca kullanıcının Türkiye'den aldığı sıralı sonuçlarla olur (`araclar.md` → "Arama sonucu verisi").

**Veri etiketi:** **Açık** (site + arama sonuçları, veri gerekmez) · **GSC** (Search Console dışa aktarımı) · **Kullanıcı** (işletmenin verdiği bilgi) · **Rapor** (diğer uzmanların raporu). Gereken veri yoksa kontrol "ölçülmedi: neden" yazılır, geçti sayılmaz.

**Önem:** 🔴 Kritik · 🟠 Yüksek · 🟡 Orta · ⚪ Düşük · ℹ️ Bilgi
**[teyit bekliyor]** kaynağından doğrulanmamış bilgi: raporda kesin gibi yazılmaz.

**Mod → gruplar:** kelime: A, B, C, D, K · sayfalar: A, B, C, D, E, F, K · envanter: A, G, H · plan: A, I, J, K (diğer grupların çıktısını girdi olarak okur).

---

## Genel kurallar

| # | Kural |
|---|---|
| 1 | **Arama hacmi:** veri yoksa hacim sütunu yoktur; "hacim verisi yok (Keyword Planner ya da Search Console gerekir)" yazılır |
| 2 | **Üçüncü taraf ölçütler kullanılmaz:** alan adı otoritesi puanı, tahmini trafik, hazır tıklama oranı eğrileri. Yalnızca Search Console ve işletmenin kendi verisi (Google: üçüncü taraf araçların sıralama verisine erişimi yoktur). Tıklama oranı beklentisi sitenin kendi eğrisinden; veri yetmiyorsa "veri yetersiz" |
| 3 | **Sayı hedefi yok:** küme boyutunu arama sonucu kanıtı belirler; sayfa uzunluğu seo-icerik'in brif yöntemiyle çıkar |
| 4 | **Ölçütler:** Search Console marka dışı tıklama ve gösterim, indekslenen sayfa, dönüşüm (verilirse). "Otorite" puanı ve sıralama sözü yok |
| 5 | **Kelime planı çıktısı:** öncelikli 10 satır raporda, tam liste ayrı CSV'de |
| 6 | **Rakip analizi sınırı:** burada site düzeyi (kim rakip, hangi sayfa tipleri, hangi boşluklar); sayfa düzeyi rakip okuması seo-icerik'te |
| 7 | **Trafik düşüşü teşhisi** ayrı bir mod değildir; J06-J07 kuralları plan yapılırken uygulanır |

---

## Kontroller

### A. İşi ve veriyi tanıma

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| A01 | İş tanımı | Ne satılıyor, kime, hangi şehir / bölgede, hangi dilde; dönüşüm ne (arama, form, rezervasyon, satış) | Açık + Kullanıcı | 🟠 |
| A02 | Sektör tipi | Ana sayfa işaretlerinden: yerel hizmet (telefon, adres, hizmet bölgesi) · e-ticaret (sepet, ürün, kategori) · kurumsal / B2B hizmet · yayıncı · SaaS. Belirsizse iki aday işaretleriyle yazılır; hangisi olduğu kullanıcıya skill üzerinden sorulur, cevap gelene kadar plan ilk adaya göre kurulur ve bu belirtilir | Açık | 🟠 |
| A03 | Eldeki veri | GSC var mı (sorgular, sayfalar, iki dönem); analitik / dönüşüm verisi var mı; seo-teknik ve seo-icerik raporları var mı ve 30 günden yeni mi (eskiyse "bayat" notu) | Kullanıcı | 🟠 |
| A04 | Kapasite | İşi kim yapacak, ayda kaç sayfa / kaç saat. Plan kapasiteyi aşamaz: "2 kişilik ekibe 30 şehir sayfası önerilmez" | Kullanıcı | 🟠 |
| A05 | Daha önce denenenler | Kullanıcının zaten yaptığı / denediği işler tekrar önerilmez | Kullanıcı | 🟡 |
| A06 | Kısıtlar | **Kısıtlı sektör:** işletme ya da hizmet verdiği müşteri kesimi sağlık (hekim, diş hekimi, eczacı, klinik, hastane) ya da avukatlık ise olağan SEO tavsiyesi kapanır: reklam, fiyat / kampanya, hasta ya da müvekkil yorumu, karşılaştırma ve "en iyi" iddiası içeren sayfa ve ifadeler **plana girmez**; avukatlıkta arama motorunda öne çıkmaya yönelik anahtar kelime çalışması da önerilmez. Plan yalnızca izinli bilgilendirme kapsamında kalır, çıktının başına "kısıtlı sektör: hukuki kontrol gerekir (sağlıkta ilgili yönetmelik, avukatlıkta baro)" uyarısı yazılır ve içerik işleri bu notla devredilir. Diğer kısıtlar: platform kısıtı (hazır e-ticaret altyapısı), bütçe, hukuki sınırlar | Açık + Kullanıcı | 🟠 |

### B. Pazar ve rakipler

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| B01 | Gerçek rakipleri bul | 3-5 hedef aramanın ilk sonuçlarından (kanıt düzeyiyle; arama aracıyla "aramada görülenler" diye yazılır); "arama rakipleri çoğu zaman sanılandan farklıdır". Dizin, pazar yeri, sözlük, kamu siteleri rakip sayılmaz ama not edilir | Açık | 🟠 |
| B02 | İlk sayfada kim var | Her hedef arama için: rakip işletme / dizin ya da aracı / blog / büyük marka | Açık | 🟠 |
| B03 | Kazanılabilirlik | **Kazanılabilir:** ilk sonuçlarda forum, zayıf dizin, eski sayfa, küçük işletme var. **Uzak dur:** her sonuç büyük marka; gereken veri bulunamıyor; yalnızca başkasının yeniden yazımı mümkün | Açık | 🟠 |
| B04 | Rakip sayfa haritası | Rakiplerin hangi sayfa tiplerine sahip olduğu (hizmet, bölge, karşılaştırma, rehber): title, H1, URL yapısı. Not: "Bu bir anlık görünüm, sıralama ölçümü değil" | Açık | 🟡 |
| B05 | Konu boşluğu | Rakiplerin 2+'sında olup sitede olmayan konular (sitemap + başlık taraması). Talep kanıtı değildir; yalnızca aday üretir | Açık | 🟡 |
| B06 | Rakip iddiası | Rakip hakkında kaynak gösterilmeden olgu yazılmaz; rakibin trafiği ya da "otoritesi" tahmin edilmez [G] | — | 🟠 |

### C. Anahtar kelime ve niyet

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| C01 | Aday toplama | Üç kaynak, her adayın kaynağı yazılır: sitenin kendi metni ve hizmet listesi · kullanıcının sorguları (GSC) · arama önerileri ("Diğer kullanıcılar şunları da sordu", ilgili aramalar, rakip başlıkları). Soru kutuları ve ilgili aramalar yalnızca kullanıcının verdiği arama sonuçlarından alınır; arama aracı bunları göstermez | Açık + GSC + Kullanıcı | 🟠 |
| C02 | Müşteri dili | Soru ("… nasıl yapılır"), fiyat ("… fiyatları"), yakınlık ("… İstanbul", "yakınımda"), karşılaştırma ("… mı … mı", "en iyi …") kalıplarıyla genişletme [TR] | Açık | 🟡 |
| C03 | Türkçe varyantlar | Ekli biçimler tek kök grubu (*kiralama / kiralık / kiralamak*); Türkçe karaktersiz yazımlar ayrı ifade değil, aynı ifadenin yazım varyantı (Search Console aracı bu yazımları tek satırda toplar; ekli biçimleri ajan gruplar, sayılarını toplamaz) [TR] | Açık | 🟡 |
| C04 | Niyet etiketi | bilgi · karşılaştırma · satın alma · yerel · navigasyon. Navigasyon (marka) ifadeleri tam listede kalır ama öncelik almaz: `oneri = plana girmez` | Açık | 🟠 |
| C05 | SERP'in söylediği sayfa tipi | Her ifade için ilk sonuçlarda hangi tip kazanıyor; öneri SERP ile çelişiyorsa SERP kazanır, istisna gerekçelendirilir. Kanıt düzeyi yazılır: yalnızca arama aracına dayanıyorsa Hipotez | Açık | 🔴 |
| C06 | Sitedeki karşılığı | var / zayıf / yok | Açık | 🟠 |
| C07 | Öncelik | Dört ölçüt, her biri 0-2 puan ve tek satır gerekçeyle: niyet (satın almaya yakınlık) · sitedeki boşluk · kazanılabilirlik (B03) · efor. Toplam yalnızca sıralama içindir; çıktıya sıra numarası yazılır (ölçek `islemler.md` 2.3) | Açık | 🟠 |
| C08 | Öneri | yeni sayfa · mevcut sayfayı güçlendir · blog yazısı · atla | — | 🟠 |
| C09 | Mevsimsellik | Google Trends Türkiye ile yön ve zamanlama (0-100 göreli ölçek; düşük hacim 0 görünür; hacim değildir). Sayfa araçla okunamadığı için varsayılan "ölçülmedi"; kullanıcının bakacağı adres yazılır, ekran görüntüsü verilirse oradan okunur [G, TR] | Açık + Kullanıcı | 🟡 |

### D. Kümeleme ve sayfa eşleme

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| D01 | SERP örtüşmesi | İki ifadenin ilk 10 organik sonucundaki ortak URL sayısı: **7-10** aynı sayfa · **4-6** aynı küme, ayrı sayfa olabilir · **2-3** komşu, çapraz link · **0-1** ayrı. Reklam, snippet ve soru kutuları sayılmaz. **Yalnızca sıralı ilk 10 sonuç varsa** (kullanıcının Türkiye'den aldığı arama) ölçülür; yoksa "ölçülmedi" ve kümeler niyet + ana ifadeyle kurulur | Açık + Kullanıcı | 🟠 |
| D02 | Yöntem kuralları | Yalnızca metin ya da kök benzerliğiyle kümelenmez; "ilgili aramalar" otomatik aynı küme sayılmaz; her yerde çıkan alanlar (Wikipedia vb.) sayım dışı; farklı niyetler aynı kümeye girmez | — | 🟠 |
| D03 | Sınırdaki durum (3-4 ortak) | 3 ortak adres "komşu", 4 ortak adres "aynı küme" bandındadır; ikisi de bant sınırına bitişik olduğu için karar gözden geçirilir: alan adı örtüşmesi ve niyet uyumuna bakılır; emin olunamazsa aynı küme, ayrı sayfa | Açık | 🟡 |
| D04 | Bir niyet, bir URL | Her arama kalıbı tek bir sayfaya eşlenir; aynı iş için ikinci sayfa planlanmaz | — | 🔴 |
| D05 | En küçük sayfa tipi | Aramayı tam karşılayan en küçük tip: araç → açılış / hizmet sayfası → rehber | — | 🟡 |
| D06 | Uzun varyantlar | Ayrı ince sayfa değil, güçlü sayfada bölüm olur; her soru için ayrı sayfa açılmaz (Google: ölçekli içerik kötüye kullanımı) [G] | — | 🔴 |
| D07 | Maliyet azaltma | Önce niyete ve ana ifadeye göre ön gruplama; yalnızca sınırdaki ifadeler karşılaştırılır; atlanan çiftlerin %20'si örnekle kontrol edilir. Sıralı arama sonucu yoksa örnek kontrol yapılamaz: "ölçülmedi" yazılır ve ön gruplama Hipotez etiketiyle kalır | — | ⚪ |

### E. Site mimarisi ve sayfa planı

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| E01 | Sayfa listesi (rota tablosu) | Sütunlar: sayfa tipi · URL kalıbı · hedef arama kalıbı · beklenen sayfa sayısı | — | 🟠 |
| E02 | Hiyerarşi | Menü → kategori / hizmet → alt kategori → ürün / detay; önemli sayfaya ana sayfadan link ("bir sayfaya site içinden ne kadar çok link gelirse göreli önemi o kadar artar") [G e-ticaret yapısı] | — | 🟠 |
| E03 | URL kuralları | Küçük harf, tireli, konuyla başlar, 1-2 klasör derinliği, ID yok, URL'de yıl yok; canlı URL en yakın sayfaya 301 olmadan değiştirilmez [G] | — | 🟡 |
| E04 | Ana sayfa / alt sayfa (hub) tasarımı | Her hub gerçek bir sayfadır ("500 linklik liste değil"); alt sayfa ↔ hub linki iki yönlü; her sayfaya en az bir iç link; ana sayfadan en fazla 3 tık [G] | — | 🟠 |
| E05 | İç link tasarımı | Bağlantı metni açıklayıcı ve çeşitli; tek bir bağlantı metni bir sayfaya gelen linklerin %40'ını geçmez; linkler gövde içinde [G] | — | 🟡 |
| E06 | Breadcrumb | URL'yi değil, kullanıcının tipik yolunu yansıtır [G] | — | ⚪ |
| E07 | Alt alan adı / alt klasör | Google: "işiniz için mantıklı olanı yapın". Aynı konu hem `blog.site.com` hem `site.com/blog`'da ise birleştirme adayı; farklı altyapılar arasında birleştirme kısıt olarak yazılır [G] | Açık | 🟡 |
| E08 | Eksik sayfa | İşletmenin sattığı her hizmet / ürün / bölge için sayfa var mı; karşılığı olmayan her kalem plana girer | Açık + Kullanıcı | 🟠 |
| E09 | Karşılaştırma sayfaları | "A mı B mi", "A alternatifleri", "en iyi …" sayfaları yalnızca SERP bu tipi gösteriyorsa ve gerçek veri varsa planlanır; rakip marka adını hedeflemek kullanıcı onayına bağlı | Açık | 🟡 |
| E10 | Yeniden yapılandırma uyarısı | Google: "her şeyi bırakıp siteyi yeniden düzenlemeye başlamayın". Büyük mimari değişiklik yalnızca somut gerekçeyle ve taşıma planıyla [G] | — | 🟠 |

**Sektör şablonları (Türkiye'ye uyarlanmış taslak)**

*Yerel hizmet / kurumsal hizmet:*
```
/                              ana sayfa (hizmet bölgesi net)
/hizmetler/<hizmet>/           her hizmet için bir sayfa
/bolgeler/<il-ya-da-ilce>/     yalnızca gerçek varlık / hizmet olan bölgeler (F grubu)
/hakkimizda/  /referanslar/  /blog/  /sss/  /iletisim/
```
Öncelik: 1) ana sayfa 2) ana hizmet sayfaları 3) birincil şehir sayfası 4) iletişim → sonra hizmet × bölge, SSS, hakkımızda, yorumlar.

*E-ticaret:*
```
/                              ana sayfa
/<kategori>/<alt-kategori>/    kategori ağacı
/<urun>/                       ürün (varyantlar tek üst URL ya da üst URL'ye canonical)
/markalar/<marka>/  /kampanyalar/  /blog/<rehber>/
/kargo/  /iade/  /sss/  /iletisim/
```
Öncelik: 1) üst kategori sayfaları 2) en çok satan ürünler 3) ana sayfa 4) ana kategoriler için satın alma rehberi → sonra alt kategoriler, markalar, karşılaştırmalar, dönemsel sayfalar. Filtre sayfaları: taranması ve indekslenmesi teknik denetimin konusudur (parametreli adreslerin taranması ve kopya sayfalar); plan yalnızca hangi filtre birleşimlerinin kendi sayfasını hak ettiğini söyler.

### F. Lokasyon ve toplu (ölçekli) sayfa kararları

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| F01 | Gerçek varlık | Bölge sayfası yalnızca işletmenin gerçekten hizmet verdiği / bulunduğu yer için. Google İşletme Profili: lokasyon başına tek profil; sanal ofis ve posta kutusu kabul edilmez; hizmet bölgesi işletmesi tek profil + hizmet alanı [G işletme profili] | Kullanıcı | 🔴 |
| F02 | Kapı sayfası tanımı | "Belirli bölge ya da şehirleri hedefleyip kullanıcıyı tek sayfaya yönlendiren çok sayıda sayfa" ve "arama sonucuna, gezilebilir bir hiyerarşiden daha yakın, birbirine çok benzeyen sayfalar" Google'da kapı sayfası ihlalidir. İl × ilçe × hizmet matrisi bu tanıma girer [G spam] | — | 🔴 |
| F03 | Sayı kapıları | 30+ bölge sayfası: uyarı, her sayfada o bölgeye özgü içerik şartı · 50+: dur, gerekçe iste (gerçek varlık, özgün içerik planı, yerel sinyaller). Teknik denetim de aynı eşikleri mevcut sayfalar için uygular | — | 🟠 |
| F04 | Sayfa açma ölçütü | Bir toplu sayfa ancak verisi onu yararlı kılıyorsa açılır: en az 5 ayırt edici bilgi; üst sayfada ve kardeşlerinde olmayan olgular; "benzerleri olmasa da yayınlanmaya değer mi?" testi | Kullanıcı | 🔴 |
| F05 | İki boyut önerisi | Veri iki ölçeğe izin veriyorsa ikisi de sunulur (ör. ~40 sayfa ya da ~400 sayfa) ve riskle birlikte karar kullanıcıya bırakılır | — | 🟡 |
| F06 | Yayın planı | Pilot (10-50 sayfa) → 2-4 hafta izle → genişlet; hepsi birden yayımlanmaz | GSC | 🟠 |
| F07 | Devre kesici | İlk partiden sonra GSC'de indekslenme oranı düşükse ya da 60 günde gösterim yoksa genişleme durur; sayfalar birleştirilir ya da geliştirilir | GSC | 🟠 |
| F08 | Elle yazılmış sayfa önceliği | Toplu sayfa elle yazılmış bir sayfayla aynı işi görüyorsa elle yazılan kalır | Açık | 🟡 |
| F09 | Türkiye yer verisi | Hiyerarşi: il → ilçe → mahalle; 81 il, 922 ilçe (İçişleri Bakanlığı, 1 Ara 2026'da okundu); nüfus için TÜİK ADNKS [TR] | — | ℹ️ |

### G. Mevcut içerik envanteri

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| G01 | Sayfa dökümü | Her sayfa: URL, tip, hedef niyet, title / H1, gelen iç link sayısı (seo-teknik raporu varsa oradan; yoksa sayfa çıktılarından betikle türetilir ve "türetildi" yazılır) | Açık / Rapor | 🟠 |
| G02 | Sayfa kararı | **KORU / YENİLE / BİRLEŞTİR / KALDIR.** YENİLE = tıklama ≥ %20 düştü ya da ana sorgu ilk 10'dan çıktı ya da bilgi eskidi · BİRLEŞTİR = aynı sorguda birden çok sayfa (G03) + aynı niyet · KALDIR = 12 ayda tıklama yok **ve** iç link yok **ve** içerik kurtarılamaz · aksi halde KORU. Arada kalırsa YENİLE. Veri yoksa yalnızca BİRLEŞTİR adayları (G04) ve "veri gerekli" notu | GSC | 🟠 |
| G03 | Kanibalizasyon (GSC ile) | Sorgu ≥ 50 gösterim ve marka dışı; en az 2 URL, her biri ≥ 10 gösterim ve ≥ %10 pay; en büyük URL payı ≤ %80 (üstüyse baskın, sorun değil) | GSC | 🟠 |
| G04 | Kanibalizasyon (GSC'siz) | Aynı ana ifadeyi hedefleyen title / H1 grupları + iki sayfanın hedef ifadelerinde SERP örtüşmesi ≥ 7 | Açık | 🟡 |
| G05 | Kanibalizasyon kararı | Her zaman niyet incelemesiyle: aynı niyet → tercih edilen sayfa seçilir, iç linkler ve odak ona hizalanır, gerekirse birleştirilir; farklı niyet → ikisi kalır, ayrım netleştirilir. Aynı sorguyu paylaşan bölge sayfaları meşru olabilir | — | 🟠 |
| G06 | Birleştirme kuralı | Birleştirilen sayfalar yeni tek sayfaya 301; çok sayıda eski URL ilgisiz tek URL'ye (ana sayfa) yönlendirilmez (yumuşak 404) [G] | — | 🟠 |
| G07 | Kaldırma kuralı | Karşılığı yoksa 404 / 410 ("manuel işlem tetiklemez, sıralamaya zarar vermez"); sitemap'ten çıkarılır; ana sayfaya yönlendirilmez. Google: **"İçerik silmek son çaredir; yalnızca içerik kurtarılamayacaksa"** [G] | — | 🟠 |
| G08 | Toplu silme uyarısı | Sitenin bir bölümünü komple silmeyi düşündürüyorsa, o bölüm büyük olasılıkla arama motoru için yazılmıştır (Google'ın ifadesi); önce nedeni incelenir [G] | — | 🟡 |

### H. Fırsatlar (Search Console verisiyle)

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| H01 | Başlık fırsatları | Ortalama konum **4-10**: title / description gözden geçirilir | GSC | 🟡 |
| H02 | İçerik fırsatları | Ortalama konum **11-20**: aramayı cevaplayan bölüm güçlendirilir. Sıralama: `gösterim × ((21 − konum) / 10)` (en az 0,1, en çok 1). Tahmini tıklama artışı yazılmaz | GSC | 🟡 |
| H03 | En az gösterim eşiği | Siteye göre ölçeklenir: toplam gösterimin on binde ikisi, en az 10, en çok 100 | GSC | ⚪ |
| H04 | Tıklama oranı düşük sayfalar | Gerçek oran, beklenenin %60'ından düşükse. Beklenen oran **sitenin kendi eğrisinden** (yeterli veri varsa); yoksa bu kontrol "veri yetersiz" | GSC | 🟡 |
| H05 | Zayıflayan sayfalar | İki eşit dönem karşılaştırılır: tıklama ≥ %20 düştü. **Teşhis:** konum 1'den fazla kötüleşti → *konum kaybı* · gösterim aynı (≥ %90) ama tıklama oranı < %80 → *tıklama oranı kaybı* · gösterim < %90 → *talep / gösterim kaybı* | GSC | 🟠 |
| H06 | Teşhise göre iş | Konum kaybı: önce indeks, canonical, rakip URL, SERP niyeti ve iç linkler kontrol edilir (teknik denetime devredilir), sonra içerik · Tıklama oranı: SERP'e bakılır, sonra title / description · Gösterim kaybı: önce mevsimsellik ve talep (Trends), içerik suçlanmaz [G] | GSC | 🟠 |
| H07 | Hariç tutulanlar | Marka sorguları (GSC marka filtresi varsa onunla), anlamsız sorgular, site bağlantısı yapaylıkları [G] | GSC | ⚪ |
| H08 | Sorgu kapsamı | En çok gösterim alan sorgunun terimleri gövdede yoksa → içerik boşluğu (seo-icerik'e); yalnızca title / H1'de yoksa → başlık işi | GSC | 🟡 |
| H09 | Devir | Her fırsat ilgili uzmana iş olarak yazılır: içerik boşluğu → seo-icerik brifi · teknik kontrol → seo-teknik | — | 🟠 |

### I. Önceliklendirme ve yol haritası

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| I01 | Girdileri topla | seo-teknik bulguları + devrettikleri, seo-icerik bulguları, kelime / sayfa planı, envanter | Rapor | 🟠 |
| I02 | Engeli öne al | Her şeyi kilitleyen kısıt ilk sıradadır: "sayfa indekslenmiyorsa başka hiçbir şeyin önemi yok" | Rapor | 🔴 |
| I03 | Bağımlılık haritası | "Plan bir liste değil, bağımlılık grafiğidir": hangi iş hangisini açıyor; kritik yol yazılır; paralel yapılabilecekler işaretlenir | — | 🟠 |
| I04 | İş kartı | Her iş: ne · hangi uzman / rapor üretti · sahibi · efor (küçük / orta / büyük) · bağımlı olduğu iş · aşama sonu ölçütü · "başarısız olduğunu nasıl anlarız" | — | 🟠 |
| I05 | İş tipi | Engel kaldırma → hızlı kazanım (yüksek etki, düşük efor) → stratejik (yüksek etki, yüksek efor) → bakım | — | 🟡 |
| I06 | Aşamalar | Varsayılan **90 gün, 3 aşama** (istenirse 6 / 12 aylık ana hatlar eklenir): Temel (1-4. hafta) · İnşa (5-8) · Büyütme + ölçüm (9-12). Her aşamanın çıkış ölçütü var | — | 🟠 |
| I07 | Kapasiteye sığdır | Aşamadaki iş yükü A04'teki kapasiteyi aşarsa iş sonraki aşamaya kayar; ekibin yapamayacağı iş plandan çıkarılır ve nedeni yazılır | Kullanıcı | 🟠 |
| I08 | Öncelik sırası | Aynı tipteki işler arasında: `önem × etkilenen sayfa ÷ efor` (teknik denetimle aynı formül; yalnızca plan modunda, kelime modunun önceliği C07'dir); GSC varsa tıklama alan sayfalardaki işler öne çekilir; her zaman önce bağımlılık sırası | — | 🟡 |
| I09 | Güven etiketi | Her öneri: Kesin (ölçüldü) / Muhtemel / Hipotez; "bilinmeyenler" bölümü ayrı | — | 🟡 |
| I10 | "Bu hafta yapılacak 3 şey" | Planın sonunda, en küçük eforla en çok etki eden üç iş | — | 🟠 |
| I11 | Türkiye takvimi | İşler bayram, okul tatili ve kampanya dönemlerine göre zamanlanır (K grubu); site taşıma gibi riskli işler düşük trafikli döneme [G, TR] | — | 🟡 |

### J. Ölçüm ve değişimi yorumlama

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| J01 | Ölçütler | Öncü (haftalık / aylık): hedef kümenin GSC gösterimi, indekslenen sayfa, teknik sorun sayısı · Sonuç (üç aylık): marka dışı tıklama, dönüşüm (kullanıcı verirse). Aşama başına bir öncü + bir sonuç ölçütü | GSC | 🟠 |
| J02 | Hedef yazma kuralı | Hedef savunulabilir olmalı; "3 ayda trafiği ikiye katla" yazılmaz; başlangıç verisi yoksa sayısal hedef yazılmaz, yalnızca yön | GSC | 🟠 |
| J03 | Ölçülemeyenleri adlandır | Telefonla gelen müşteri, marka bilinirliği gibi ölçülemeyenler açıkça yazılır | — | 🟡 |
| J04 | Önce / sonra | Bir seferde tek değişiklik; tarih ve ne değiştiği not edilir (GSC ek açıklaması: en çok 120 karakter); eşit dönemlerle 4. ve 8. haftada karşılaştırma [G] | GSC | 🟠 |
| J05 | Google güncellemesi | Değişiklik bir güncellemeyle aynı haftadaysa tek başına bir şey kanıtlamaz; güncelleme neden olarak değil zamanlama olarak yazılır. Core güncellemesi bittikten **en az bir hafta sonra** analiz edilir; karşılaştırma güncelleme başlamadan önceki haftayla [G] | GSC | 🟠 |
| J06 | Konum düşüşünü okuma | 2'den 4'e gibi küçük düşüş: "köklü değişiklik yapmayın" · ilk 10'dan 29'a gibi büyük düşüş: sitenin tamamı gözden geçirilir. "Hızlı çözüm" değişikliklerinden kaçınılır [G] | GSC | 🟠 |
| J07 | Düşüş nedenleri | Google'ın listesi sırayla elenir: teknik (site geneli / sayfa bazlı) · güvenlik · spam / manuel işlem · algoritma güncellemesi · mevsimsellik / ilgi değişimi (16 ay geriye bakılır, sonra Trends) · site taşıma · raporlama hatası [G] | GSC | 🟠 |
| J08 | GSC verisini doğru okuma | Ortalama konum = sitenin en üstteki sonucunun ortalaması; tablo en çok 1.000 satır; anonim sorgular tabloda yok ama toplamda var; veri 2-3 gün gecikmeli; 16 ay saklanır; veriler canonical URL'ye yazılır. "Mutlak konuma fazla odaklanmayın; başarının ölçüsü gösterim ve tıklamadır" [G] | GSC | 🟡 |
| J09 | Bekleme süresi | Değişiklikten sonra "birkaç hafta" beklenir; bazı etkiler günler, bazıları aylar sürer. Core güncellemesinden toparlanma aylar alabilir, bir sonraki güncellemeyi beklemek gerekebilir. **Sıralama ya da süre sözü verilmez** [G] | — | 🟠 |
| J10 | Yeniden planlama | 90. günde plan, karşılaştırma verisiyle yeniden çalıştırılır; son paragraf bir sonraki incelemede neye bakılacağını yazar | GSC | 🟡 |
| J11 | Kayıt | Sorun ve iş listesi kalıcı kimlikle tutulur; "yapıldı" kullanıcının işaretidir, kontrol hâlâ buluyorsa plan bunu söyler | — | 🟡 |

### K. Türkiye verisi ve takvimi

| ID | Bilgi | Ayrıntı | Önem |
|---|---|---|---|
| K01 | Arama motorları | Google baskın; Yandex oynak bir ikinci (StatCounter'da 2026 boyunca kabaca %11-25 arası, aydan aya çok değişiyor); Bing ~%1. **Tek bir kesin pay yazılmaz** [TR] | ℹ️ |
| K02 | Cihaz | Türkiye'de mobil ~%79, masaüstü ~%21 (StatCounter, Ekim 2026) [TR] | ℹ️ |
| K03 | Talep verisi kaynakları | Search Console (tek birinci el veri) · Keyword Planner (reklam aracı; tahmin; faturalı Ads hesabı ister) · Google Trends Türkiye (yön ve mevsim) · Yandex Wordstat (Türkçe arayüz var, giriş ister, son 30 günü bölge / şehre göre kırar; Türkiye illerini kapsadığı ve ücret **[teyit bekliyor]**) · arama önerileri (nitel) [G, TR] | ℹ️ |
| K04 | Okul takvimi 2026-27 | 1. dönem 14 Eyl 2026 – 22 Oca 2027 · ara tatil 16-20 Kas 2026 · yarıyıl 25 Oca – 5 Şub 2027 · 2. ara tatil 8-12 Mar 2027 · okullar 25 Haz 2027'de kapanır [MEB] | ℹ️ |
| K05 | Bayramlar 2027 | Ramazan başlangıcı 8 Şub · Ramazan Bayramı 9-11 Mar (arefe 8 Mar) · Kurban Bayramı 16-19 May (arefe 15 May) [Diyanet]. Ramazan Bayramı 2. ara tatille çakışıyor | ℹ️ |
| K06 | Resmî tatiller 2027 | 1 Oca · 23 Nis · 1 May · 19 May · 15 Tem · 30 Ağu · 29 Eki | ℹ️ |
| K07 | Kampanya dönemleri | Kasım indirimleri (11.11, "Efsane Cuma" / Black Friday: 26 Kas 2027), yılbaşı, Sevgililer Günü, Anneler Günü (9 May 2027), Babalar Günü (20 Haz 2027), okula dönüş. Perakendeci tarihleri her yıl değişir **[teyit bekliyor: yılı gelince]** | ℹ️ |

---

## Diğer uzmanlarla iş bölümü

| Konu | seo-strateji | Diğeri |
|---|---|---|
| Hangi ifade, hangi sayfa | Karar verir | **seo-icerik:** verilen hedef için brif yazar |
| Rakipler | Site düzeyi: kim, hangi sayfa tipleri, boşluklar | **seo-icerik:** sayfa düzeyi rakip okuması |
| Kanibalizasyon | Tespit (GSC) ve birleştir / ayır kararı | **seo-teknik:** title / H1 örtüşme ölçümü · **seo-icerik:** birleştirme brifi |
| Site mimarisi | Tasarım | **seo-teknik:** mevcut sitenin tasarıma uyumunu ölçer (site mimarisi kontrolleri) |
| Bölge sayfaları | Hangileri açılır / açılmaz | **seo-yerel:** Google İşletme Profili, adres tutarlılığı · **seo-icerik:** yerel içerik brifi |
| Toplu sayfalar | Açma ölçütü, yayın planı | **seo-teknik:** özgünlük yüzdesi ölçümü |
| Bulguları tek plana çevirme | Yapar (yol haritası) | **`/seo` yönetici:** uzmanları çağırır, özetler |
| Trafik değişimi | Plan yaparken yorumlar (J06-J07) | Ayrı bir uzmanı yoktur |

## Kaçınılacak yanlış tavsiyeler

Aşağıdakilerin hiçbiri plana yazılmaz; sitede ya da önceki raporda görülürse doğrusu yazılır.

| Yanlış | Doğrusu |
|---|---|
| "SEO sonuçları 4-12 ayda gelir" | Google bu ifadeyi belgesinden kaldırdı (Haziran 2026; Google belgesi 30 Kas 2026'da okundu); güncel ifade: "bazı değişiklikler saatler, bazıları aylar sürer; genelde birkaç hafta bekleyin". Süre sözü verilmez |
| "Alan adı otoritesi puanını yükseltelim" | Üçüncü taraf ölçütü; Google sinyali değil |
| "Bu kelime ayda X aranıyor" (kaynaksız) | Veri yoksa yazılmaz |
| "Her il ve ilçe için sayfa açalım" | Google'ın kapı sayfası tanımına girer; yalnızca gerçek varlık ve özgün bilgi olan yerler |
| "Her soru için ayrı sayfa" | Ölçekli içerik kötüye kullanımı; varyantlar güçlü sayfada bölüm olur |
| "Zayıf sayfaları toplu silelim (içerik budama)" | Google: silmek son çare; önce geliştir ya da birleştir |
| "Kaldırılan sayfaları ana sayfaya yönlendir" | Yumuşak 404 sayılır; yalnızca gerçek karşılığına yönlendirilir |
| "Güncellemeden düştük, hemen her şeyi değiştirelim" | Güncelleme bittikten en az bir hafta sonra analiz; "hızlı çözüm"den kaçın |
| "Ortalama konum 3,2'den 3,8'e düştü, sorun var" | Mutlak konuma değil gösterim ve tıklamaya bakılır |
| "Rakibin trafiği şu kadar" | Tahmin; kaynak gösterilmeden rakip olgusu yazılmaz |
| "Ana sayfa (pillar) 3.000 kelime olmalı" | Uzunluk hedefi yok |
| "Alt alan adı SEO'ya zarar verir" | Google: işiniz için mantıklı olanı yapın |

## Sayım

| Grup | Kontrol |
|---|---|
| A İşi ve veriyi tanıma | 6 |
| B Pazar ve rakipler | 6 |
| C Anahtar kelime ve niyet | 9 |
| D Kümeleme ve sayfa eşleme | 7 |
| E Site mimarisi ve sayfa planı | 10 |
| F Lokasyon ve toplu sayfalar | 9 |
| G Mevcut içerik envanteri | 8 |
| H Fırsatlar | 9 |
| I Önceliklendirme ve yol haritası | 11 |
| J Ölçüm ve değişimi yorumlama | 11 |
| K Türkiye verisi ve takvimi | 7 |
| **Toplam** | **93** |
