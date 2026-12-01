# seo-yerel: Kontrol Listesi

Güncellendi: 2026-12-01 · 134 kontrol · 12 grup (A-L)

**Etiketler**
- Dayanak: **G** Google resmî belgeleri · **TR** Türkiye resmî kaynakları (Resmî Gazete, yönetmelikler) · **S** diğer harita servislerinin kendi yardım belgeleri (Yandex, Apple, Bing). Hepsi bu dosyanın "Güncellendi" tarihinde okunmuş hâliyle geçerlidir. Etiketsiz kurallar kendi yöntemimizdir.
- Veri: **Açık** herkese açık harita sayfası, site ve arama sonuçları (başkasının profili de yalnızca böyle okunur) · **Sahip** profil panelinden ekran görüntüsü ya da dışa aktarım · **Kullanıcı** işletmenin verdiği bilgi · **GSC** Search Console dışa aktarımı · **Rapor** başka uzmanın raporu.
- Önem: 🔴 Kritik · 🟠 Yüksek · 🟡 Orta · ⚪ Düşük · ℹ️ Bilgi. Önem sütununda "—" yazan satır bir yöntem kuralıdır, puana girmez.
- `[teyit bekliyor: …]` maddenin resmî kaynağından doğrudan okunmadığını gösterir. Raporda bu maddeye dayanan her bulgunun yanına "teyit bekliyor" notu düşülür; kesin hüküm gibi yazılmaz.
- **Sahip** ya da **GSC** verisi gereken kontrol, veri yoksa "ölçülmedi (neden)" yazılır; geçti sayılmaz.
- **Arama gerektiren kontroller** (B06, D13, E19, F06): arama aracı Türkiye konumlu olmayabilir ve tırnaklı Türkçe aramalarda ilgisiz sonuç döndürebilir. Sonuçlar açıkça işletmeyle ilgili değilse kontrol "ölçülmedi (arama aracı Türkiye sonuçlarını vermedi)" yazılır; "kayıt yok" denmez.
- **Ajan soru soramaz.** Bir kuralda iki aday arasında karar gerekiyorsa ikisi de gerekçesiyle rapora yazılır ve hangisiyle devam edildiği belirtilir; onay skill üzerinden kullanıcıdan gelir.
- **Puanlama** `islemler.md` bölüm 5.3'tedir: ağırlık bu listedeki önemdir; araç bir bulguyu daha hafif bir önemle verdiyse kayıp o kadardır, listedeki önemi aşamaz.
- Tazelik: bugün "Güncellendi" tarihinden 90 günden fazla sonraysa rapora tek satır "kurallar yeniden okunmalı" notu düşülür. Maddelerin içindeki tarihler (ör. 1 Ağu 2026, 31 Tem 2024) olay tarihidir; tazelik hesabına girmez.

Mod → çalışan gruplar:

| Mod | Gruplar |
|---|---|
| Denetim | A · B · C · D · E (okunan örneklemle) · F · G · J · K; hedef arama verildiyse H; şube varsa I'dan örneklem; panel verisi verildiyse L |
| Rakip | A01, A03, A08 · H (tamamı) · rakipler için B04, C01, E02-E04 |
| Şubeler | A · I (tamamı) · her şube için B01, B02, B04, B09, B10, C01, C03, C06, C07, D03 |
| Yorum | A03, A04 · E (tamamı) · J01-J04 |

---

### A. İşletmeyi tanıma

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| A01 | İşletme tipi | **Vitrinli** (müşteri adrese gelir) · **hizmet bölgeli** (işletme müşteriye gider, adres gösterilmez) · **karma** (ikisi de). İşaretler: sitede adres ve çalışma saati, "yerinde servis", "adresinize geliyoruz", hizmet bölgesi listesi. Belirsizse iki aday gerekçesiyle yazılır ve hangisiyle devam edildiği belirtilir (varsayılan: sitede açık adres varsa vitrinli) | Açık + Kullanıcı | 🟠 |
| A02 | Uygunluk | Profil yalnızca müşteriyle yüz yüze temas eden işletmeye açılır: ziyaret edilebilen yer ya da müşteriye giden hizmet. Yalnızca internetten satan işletme uygun değildir: rapor "yerel profil sizin için uygun değil" der ve durur. Ofisi olan, müşteriyle orada ya da müşterinin yerinde görüşen hizmet işletmesi (ajans, danışmanlık, muhasebe gibi) uygundur; müşteri ofise gelmiyorsa hizmet bölgeli sayılır (B11). Müşteri kabulü siteden anlaşılamıyorsa "uygun (müşteri kabulü doğrulanmadı)" yazılır ve devam edilir [G] | Açık + Kullanıcı | 🔴 |
| A03 | Sektör | Restoran, sağlık, hukuk, otomotiv, konaklama, ev hizmetleri, perakende, eğitim, güzellik, emlak, diğer. Sektöre göre F grubundaki platform listesi ve J grubundaki kısıtlar seçilir | Açık | 🟠 |
| A04 | Kısıtlı sektör kapısı | Sağlık kuruluşu / hekim ve avukat tespit edilirse rapor "kısıtlı sektör" başlığıyla açılır; yorum isteme, teklif, kampanya ve reklam tavsiyeleri kapanır (J05-J07) [TR] | Açık | 🔴 |
| A05 | Şube sayısı | Tek adres · 2-9 şube · 10+ şube (toplu yönetim ve toplu doğrulama eşiği). Şubeler siteden okunur, kullanıcı tamamlar | Açık + Kullanıcı | 🟠 |
| A06 | Resmî kimlik | Ticaret unvanı, tabeladaki ad, sitedeki ad. Üçü farklı olabilir; profilde **tabeladaki / müşterinin bildiği ad** geçerlidir. Unvan Ticaret Sicili Gazetesi kaydıyla karşılaştırılır | Açık + Kullanıcı | 🟠 |
| A07 | Eldeki veri | Profilin yöneticisi kim (işletme, ajans, eski çalışan, bilinmiyor); panel ekran görüntüsü / dışa aktarım alınabilir mi; Search Console var mı | Kullanıcı | 🟠 |
| A08 | Hedef bölge | İşletmenin müşteri beklediği il / ilçe / mahalleler. Rakip ve görünürlük kontrolleri bu listeyle çalışır | Kullanıcı | 🟡 |

### B. Google İşletme Profili: varlık ve kurallara uygunluk

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| B01 | Profil var mı | Haritalar'da "ad + ilçe" ve "telefon" ile aranır. Yoksa: rapor ilk iş olarak profil açmayı yazar | Açık | 🔴 |
| B02 | Sahiplenilmiş mi | Profilde "Bu işletmenin sahibi misiniz?" / "İşletmeyi sahiplen" bağlantısı görünüyorsa sahiplenilmemiştir. Sahiplenilmemiş profili herkes düzenleme önerisiyle değiştirebilir. Bağlantı görülmediyse "sahiplenme bağlantısı görülmedi (sahiplenilmiş olabilir)" yazılır: Muhtemel geçiş. Bağlantının yeri profil ekran görüntüsünün alt bölümüdür ("Düzenleme önerin" düğmesinin yanı) | Açık | 🔴 |
| B03 | Erişim kimde | Profil sahipli ama işletme giremiyorsa: erişim isteği yolu anlatılır (mevcut sahibin yanıt süresi 3 gün; sonrasında sahiplenme seçeneği her zaman açılmaz) [G] | Kullanıcı | 🟠 |
| B04 | Ad kuralı | Profildeki ad gerçek dünyadaki adla aynı olmalı. Ada eklenen şehir / ilçe, hizmet kelimesi, slogan, telefon, adres, tamamı büyük harf yazım kural ihlalidir ve askıya alma nedenidir. Profil adı ↔ site logosu / altbilgi ↔ tabela fotoğrafı karşılaştırılır [G] | Açık | 🔴 |
| B05 | Adres kuralı | Kesin ve gerçek adres. Posta kutusu ve uzaktaki posta adresi kabul edilmez. Kat / daire ikinci satırda [G] | Açık | 🔴 |
| B06 | Sanal ofis | Yalnızca posta adresi kiralanan, işletmenin fiilen çalışmadığı yer profile uygun değildir. Ortak çalışma alanı ancak tabela, mesai saatlerinde müşteri kabulü ve işletmenin kendi personeli varsa kabul edilir. Adres aratılır: aynı adreste çok sayıda ilgisiz işletme ya da bilinen bir sanal ofis sağlayıcısı varsa işaretlenir [G] | Açık | 🔴 |
| B07 | Tabela | Adres gösteren işletmenin kalıcı tabelası olmalı. Sokak görünümü ve işletme fotoğraflarından bakılır; görülemiyorsa "doğrulanamadı" [G] | Açık | 🟠 |
| B08 | Konum iğnesi | Haritadaki iğne binanın / girişin üstünde mi; adres metniyle aynı yeri mi gösteriyor | Açık | 🟠 |
| B09 | Kopya profil | Aynı işletme için aynı yerde birden çok profil: ad, telefon ve adresle ayrı ayrı aranır. Bir konum için tek profil kuralı [G]. Kopya bulunursa birleştirme / kaldırma yolu yazılır | Açık | 🔴 |
| B10 | Eski / taşınmış kayıt | Eski adreste açık görünen profil, "kalıcı olarak kapalı" ya da "geçici olarak kapalı" etiketi. Kimlik değiştiren işletme profili yeniden adlandırmaz: eskisi kapalı işaretlenir, yenisi açılır [G] | Açık | 🔴 |
| B11 | Hizmet bölgeli işletme kuralları | Müşteri kabul etmeyen işletme adresini gizler, yalnızca hizmet bölgesi girer. En çok 20 bölge (il / ilçe / posta kodu); yarıçap olarak girilemez; bölgenin sınırı işletmenin bulunduğu yerden yaklaşık 2 saatlik sürüşü aşmamalı [G] | Açık + Sahip | 🟠 |
| B12 | Tek hizmet bölgesi profili | Tabelalı bir dükkânı olmayan hizmet bölgeli işletme aynı metropolde birden çok profil açamaz. Aynı markanın aynı ilde adresi gizli birkaç profili varsa işaretlenir [G] | Açık | 🔴 |
| B13 | Bölüm ve kişi profilleri | Aynı adresteki bölümler (ör. hastane içi eczane, galeri içi servis) ancak ayrı müşteri kabul ediyorsa ve adı ile ana kategorisi farklıysa ayrı profil alır. Tek başına çalışan uzman (hekim, avukat) marka profiliyle tek profil paylaşır: "Marka: Ad Soyad" biçimi [G] | Açık | 🟡 |
| B14 | Askı ve kısıtlama işaretleri | Profil aramada çıkmıyor, "yorumlar geçici olarak kapalı" ya da "sahte yorumlar kaldırıldı" uyarısı görünüyor. Askıdaki profil için: yeni profil **açılmaz**; itiraz bir kez yapılır; belge olarak vergi levhası, ticaret sicil kaydı, faaliyet belgesi, adına fatura (ad ve adres profille aynı olmalı) [G] | Açık + Kullanıcı | 🔴 |
| B15 | Google'ın yaptığı değişiklikler | Google kullanıcı bildirimleriyle profil bilgisini değiştirebilir. Sitedeki bilgiyle uyuşmayan her alan "kim değiştirdi belli değil, panelden kontrol edin" notuyla yazılır [G] | Açık | 🟡 |
| B16 | Doğrulama beklerken | Doğrulama sürerken ad, adres ve kategori değiştirilmez (süreç baştan başlar). Yöntemi Google belirler; inceleme 5 iş gününe kadar sürer [G] | Kullanıcı | ℹ️ |

### C. Profilin doluluğu ve doğruluğu

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| C01 | Ana kategori | "Bu işletme bir …dır" cümlesini tamamlayan **en özel** kategori. Harita kutusundaki rakiplerin ana kategorileriyle karşılaştırılır; işletmeninki daha genelse işaretlenir [G] | Açık | 🔴 |
| C02 | Ek kategoriler | Ana + en çok 9 ek. "Mümkün olduğunca az": hizmet verilmeyen alan için kategori eklenmez. Ek kategoriler açık sayfada güvenilir görünmez [G] | Sahip | 🟡 |
| C03 | Çalışma saatleri | Profil saatleri ↔ sitedeki saatler aynı mı. Yalnızca randevuyla çalışan işletme, otel, okul saat girmez. Mevsimlik işletme sezon dışında "geçici olarak kapalı" işaretlenir [G] | Açık | 🟠 |
| C04 | Özel gün saatleri | Önümüzdeki 30 gün içinde resmî ya da dinî tatil varsa profilde tatil saati girilmiş mi (takvim seo-strateji K grubundan) [G] | Açık | 🟡 |
| C05 | Ek saatler | Paket servis, gel-al, teslimat gibi ek saatler ana saatlerin içinde kalmalı [G] | Açık | ⚪ |
| C06 | Telefon | O konuma ait numara; çağrı merkezi yerine yerel numara tercih edilir. Ücretli (0900) numara kabul edilmez. 444 / 0850 numara ek numara olarak girilir, birincil numara sabit ya da cep hattı olur [G] | Açık | 🟠 |
| C07 | Web sitesi bağlantısı | İşletmenin kendi sitesine gider; sosyal medya sayfasına, bağlantı toplayan sayfaya ya da yönlendirmeye gitmez. Çok şubede o şubenin sayfasına gider. Bağlantı tıklanır: 200 dönüyor mu, doğru sayfa mı [G] | Açık | 🟠 |
| C08 | Eski Google sitesi | Bağlantı `business.site` uzantılıysa ölü bağlantıdır (Google bu siteleri 2024'te kapattı) | Açık | 🟠 |
| C09 | Bağlantıda ölçüm etiketi | Web sitesi bağlantısında kaynak etiketi (UTM) var mı. Yoksa Search Console ve analitikte profil trafiği organik trafikten ayrılamaz | Açık | 🟡 |
| C10 | Açıklama | En çok 750 karakter; bağlantı, HTML, fiyat, kampanya, indirim yazılmaz. Ne yapıldığı, nerede, kime: ilk 250 karakterde [G] | Açık | 🟡 |
| C11 | Fotoğraflar | Dış cephe (tabela görünür), iç mekân, ekip / iş başında, ürün ya da yapılan iş. Sahibin yüklediği son fotoğrafın tarihi; stok görsel ve üzeri yazılı afiş işaretlenir | Açık | 🟡 |
| C12 | Logo ve kapak | İkisi de var mı; kapak işletmeyi gösteriyor mu | Açık | ⚪ |
| C13 | Hizmetler / ürünler | Hizmet listesi sitedeki hizmetlerle aynı mı; eksik ana hizmet var mı. Kısıtlı ürünler (alkol, tütün, ilaç, tıbbi cihaz, finansal hizmet) ürün olarak listelenmez [G] | Açık | 🟡 |
| C14 | Menü (yeme-içme) | Menü tam olmalı; doğrudan üçüncü taraf sipariş sitesine bağlanmaz [G] | Açık | 🟡 |
| C15 | Özellikler | Sektöre uygun özellikler işaretli mi (tekerlekli sandalye erişimi, otopark, kart geçerli, Wi-Fi, açık alan, kadın girişimci vb.) | Açık | ⚪ |
| C16 | Randevu / rezervasyon bağlantısı | Varsa çalışıyor mu, işletmenin kendi sayfasına mı gidiyor | Açık | ⚪ |
| C17 | Güncellemeler | Son paylaşımın tarihi. 6 aydan eski paylaşımlar arşive düşer; profilde görünen güncel paylaşım yoksa işaretlenir. Paylaşımda telefon numarası reddedilebilir [G] | Açık | ⚪ |
| C18 | Sosyal bağlantılar | Platform başına bir bağlantı; hesaplar çalışıyor ve işletmeye ait mi [G] | Açık | ⚪ |
| C19 | Açılış tarihi | Ay ve yıl girilmiş mi; sitedeki "kuruluş" bilgisiyle çelişmiyor mu [G] | Açık | ⚪ |
| C20 | Soru-cevap | Google bu bölümü yapay zekâ destekli "Sor" düğmesiyle değiştiriyor. "Soru ekleyip cevaplama" artık tavsiye edilmez; yerine profil ve sitenin sık sorulan konuları (fiyat aralığı, otopark, randevu, ödeme) yanıtladığına bakılır | Açık | ℹ️ |
| C21 | Mesajlaşma | Profil içi sohbet ve arama geçmişi 31 Tem 2024'te kaldırıldı; tavsiye edilmez [G] | — | ℹ️ |

### D. Ad-adres-telefon tutarlılığı

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| D01 | Asıl kayıt | Karşılaştırmanın ölçüsü tek bir "asıl kayıt"tır: ad (tabeladaki), açık adres, birincil telefon, site adresi, çalışma saatleri. Kullanıcı onaylar; onay yoksa sitenin iletişim sayfası ölçü alınır ve bu raporda yazılır | Kullanıcı | 🔴 |
| D02 | Site içi tutarlılık | Altbilgi ↔ iletişim sayfası ↔ hakkımızda ↔ şube sayfaları ↔ JSON-LD: aynı ad, adres, telefon | Açık | 🔴 |
| D03 | Site ↔ profil | Asıl kayıt ↔ Google profili alan alan | Açık | 🔴 |
| D04 | Schema ↔ profil | JSON-LD'deki `name`, `address`, `telephone`, `geo`, `openingHoursSpecification` profille aynı mı. Yalnızca eşleşmeye bakılır; schema'nın biçim doğrulaması seo-teknik'tedir | Açık | 🟠 |
| D05 | Karşılaştırmadan önce sadeleştirme | Şunlar **fark sayılmaz**: Mah. / Mh. / Mahallesi · Cad. / Cd. / Caddesi · Sk. / Sok. / Sokak / Sokağı · Blv. / Bulvarı · No:12 / No.12 / No 12 · Kat 3 Daire 5 / K:3 D:5 / 12/5 · "İlçe/İl" ile "İl, İlçe" sırası · büyük-küçük harf · Türkçe karakterin ASCII yazımı (ş/s, ğ/g, ı/i) | — | — |
| D06 | Gerçek fark | Şunlar **farktır**: farklı kapı numarası, farklı sokak / mahalle, farklı ilçe, **farklı** posta kodu, bir tarafta hiç bulunmayan kapı numarası, eski adres, farklı telefon, farklı işletme adı. **Fark sayılmayan eksikler** (not olarak yazılır, D08'e gider): bir tarafta posta kodunun, mahalle adının, il adının, iç kapı / daire numarasının ya da bina adının yazılmamış olması. Asıl kayıtta bulunmayan alan karşılaştırılamaz: kaynağın hatası sayılmaz | Açık | 🔴 |
| D07 | Fark önemi | Ad farkı 🔴 · adres farkı 🟠 · telefon farkı 🟠 · yalnızca yazım / kısaltma farkı ℹ️ (düzeltme önerilir ama sorun sayılmaz) | — | — |
| D08 | Adres biçimi | Önerilen tek yazım: `[Mahalle] Mah. [Cadde / Sokak] No: [dış kapı]/[iç kapı] [posta kodu] [İlçe]/[İl]`. İl, ilçe, dış kapı numarası ve 5 haneli posta kodu her adreste bulunur [TR] | Açık | 🟡 |
| D09 | Telefon biçimi | Görünen: `+90 212 555 12 34` ya da `0212 555 12 34`. Schema ve `tel:` bağlantısı: `+902125551234`. Kontrol: `tel:` bağlantısında `+90` var mı; "(0212)", "0 212", "90212…" gibi karışık yazımlar tek biçime indirilmiş mi [TR] | Açık | 🟡 |
| D10 | WhatsApp numarası | `wa.me` bağlantısındaki numara profildeki ve sitedeki numarayla aynı mı; farklıysa bilinçli mi (ayrı hat) | Açık | 🟡 |
| D11 | Büyük harf hatası | "ISTANBUL", "IZMIR", "KADIKOY" gibi yanlış büyütülmüş ya da karaktersiz yazımlar görünen metinde ve schema'da işaretlenir | Açık | ⚪ |
| D12 | Değişen adres adı | Sokak / mahalle adı değişmiş ya da ilçe sınırı yeniden düzenlenmişse eski ad hangi kayıtlarda kalmış | Açık + Kullanıcı | 🟡 |
| D13 | Eski bilgiyle arama | Kullanıcının bildirdiği eski telefon / eski adres tırnak içinde aranır; hâlâ yayında olan kayıtlar listelenir | Açık + Kullanıcı | 🟠 |
| D14 | Tutarlılık tablosu | Rapor çıktısı: satırlar = kaynaklar (site, schema, Google, Yandex, Apple, sektör platformları), sütunlar = ad, adres, telefon, site, saat; her hücre ✓ / yazım farkı / **fark** / bulunamadı | — | — |

### E. Yorumlar

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| E01 | Okunan örneklem | Haritalar oturum açmadan yorumların yalnızca bir kısmını gösterir (1 Ara 2026 ölçümü: profil başına 5 yorum, Haritalar'ın kendi sırasıyla). Rapor kaç yorum okunduğunu ve toplamın kaç olduğunu yazar; sonuçlar "okunan N yorum üzerinden" diye sunulur. Sahip dışa aktarım verirse tamamı incelenir | Açık / Sahip | 🟠 |
| E02 | Sayı ve puan | Toplam yorum sayısı ve ortalama puan. Sabit hedef sayı yazılmaz; harita kutusundaki rakiplerin ortancasıyla karşılaştırılır (H04) | Açık | 🟠 |
| E03 | Tazelik | Son yorumun tarihi; son 90 günde yorum var mı. Uzun süredir yorum gelmemesi işaretlenir | Açık | 🟠 |
| E04 | Yanıt oranı | Okunan yorumlarda sahibin yanıtladıklarının oranı; olumsuz yorumlarda ayrıca. Google yanıt vermeyi önerir [G] | Açık | 🟠 |
| E05 | Yanıt gecikmesi | Yorum tarihi ile yanıt tarihi arasındaki süre (Haritalar göreli tarih gösterir: "yaklaşık" yazılır) | Açık | 🟡 |
| E06 | Yanıt niteliği | Aynı metnin her yoruma yapıştırılması, tartışan / suçlayan dil, yanıtın reklama dönüşmesi işaretlenir. Google: "sohbet eder gibi, tanıtım yapmadan" [G] | Açık | 🟡 |
| E07 | Yanıtta kişisel veri | Yanıt, yorum sahibinin müşteri / hasta olduğunu doğrulayan ya da ayrıntı veren (tedavi, sipariş içeriği, telefon, tam ad) bilgi içermemeli. Sağlıkta özel nitelikli veridir [TR · teyit bekliyor: bu konuda özel bir Kurul kararı bulunamadı, genel ilke] | Açık | 🔴 |
| E08 | Tekrar eden konular | Olumsuz yorumlarda yinelenen şikâyet başlıkları (bekleme, fiyat, ilgi, temizlik, ulaşım) ve olumlu yorumlarda yinelenen övgüler. İşletmeye geri bildirim, seo-icerik'e brif malzemesi | Açık | 🟡 |
| E09 | Yığılma | Kısa sürede gelen çok sayıda 5 yıldız, metinsiz yorum dizisi, başka şehirlerden yorumcular, aynı kalıpta cümleler. "İşaret" olarak yazılır, suçlama olarak değil | Açık | 🟠 |
| E10 | Yorum karşılığı teşvik | Sitede, sosyal medyada ya da yorumların içinde "yorum yapana indirim / hediye" izi. Google'da kesin yasak: yazma, değiştirme ya da silme karşılığı teşvik [G] | Açık | 🔴 |
| E11 | Seçerek yorum isteme | Önce memnuniyet sorup yalnızca memnun olanı Google'a yönlendiren form / akış. Yasak [G] | Açık + Kullanıcı | 🔴 |
| E12 | Personele kota ve içerik | Personele "şu kadar yorum topla" hedefi vermek ve yorumda belirli içerik (personel adı dahil) geçmesini istemek yasak; müşteriye işletmedeyken yorum yazması için baskı da yapılamaz [G] | Kullanıcı | 🟠 |
| E13 | Çıkar çatışması | İşletme sahibinin, çalışanın ya da eski çalışanın yorumu; rakibe yazılan yorum [G] | Açık | 🟠 |
| E14 | Kaldırma talebi | Yalnızca kural ihlali bildirilebilir; "katılmıyorum" bir neden değildir. Değerlendirme birkaç gün sürer; tek seferlik itiraz hakkı vardır [G]. Rapor hangi yorumların bildirilebilir göründüğünü gerekçesiyle listeler | Açık | 🟡 |
| E15 | Kısıtlama uyarısı | Profilde "yorumlar geçici olarak kapalı" ya da "sahte yorumlar kaldırıldı" bandı. Google ayrıca yeni yorumları durdurabilir ve mevcutları yayından kaldırabilir [G] | Açık | 🔴 |
| E16 | Yorum isteme yolu | İzinli yol: müşteriye yorum bağlantısı ya da karekod vermek, herkese aynı şekilde [G]. Var mı: fiş / fatura, teşekkür sayfası, tezgâh | Kullanıcı | 🟡 |
| E17 | Sitede yayımlanan yorumlar | Sitedeki müşteri yorumu bölümü 1 Ağustos 2026'dan beri yönetmeliğe tabidir: J01-J03'e bakılır. Yorumlar ticari müşterilerden (şirketlerden) geliyorsa yönetmeliğin kapsamı belirsizdir: bulgu bir kademe düşük (🟠) ve "kapsam belirsiz, hukuk danışmanına sorun" notuyla yazılır; şablondan kalmış yer tutucu yorumlar (ör. uydurma ad) her durumda işaretlenir [TR] | Açık | 🔴 |
| E18 | Başka platformlardaki puanlar | Sektör platformlarındaki puan ve yorum sayısı (F grubu) Google'la yan yana yazılır; büyük fark işaretlenir | Açık | 🟡 |
| E19 | Şikâyet platformu | Marka adıyla şikâyet platformunda arama: şikâyet sayısı, yanıtlanma durumu, son şikâyet tarihi. 1 Ağustos 2026'dan beri satıcının yanıt süresi 48 saattir; yanıt gelmezse şikâyet doğrudan yayımlanır [TR] | Açık | 🟠 |

### F. Diğer harita platformları ve rehber kayıtları

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| F01 | Yandex Haritalar | Kayıt var mı, sahibi doğrulanmış mı, bilgiler asıl kayıtla aynı mı. Kayıt ücretsizdir. Her kuruluşun tek "sahibi" olur; sahip rolünü başka kullanıcıya devredebilir. Kişisel hesap yerine şirket hesabıyla açılması önerilir [S] | Açık | 🟠 |
| F02 | Apple Haritalar | Kayıt var mı, bilgiler aynı mı. Apple'ın işletme yönetim aracı ücretsizdir ve Türkiye desteklenen ülkeler arasındadır (14 Nis 2026'dan beri "Apple Business") | Açık | 🟠 |
| F03 | Bing Haritalar | Kayıt var mı, bilgiler aynı mı. Türkiye'de işletmenin kendi yönetebildiği doğrulanamadı [teyit bekliyor] | Açık | ⚪ |
| F04 | Sektör platformları | Sektöre göre işletmenin zaten bulunduğu yerler: yeme-içme → yemek sipariş uygulamaları, Tripadvisor · konaklama → Tripadvisor, rezervasyon siteleri · sağlık → hekim randevu rehberleri (J05 kısıtıyla) · otomotiv ve emlak → ilan sitesindeki mağaza sayfası · ev hizmetleri → hizmet pazar yerleri · ajans, danışmanlık ve diğer B2B hizmetler → belirli bir sektör platformu yok (kontrol uygulanmaz, puana girmez). Bakılan: kayıt var mı, ad-adres-telefon-saat aynı mı, puan | Açık | 🟡 |
| F05 | Resmî kayıtlar | Ticaret Sicili Gazetesi'ndeki unvan ve adres, oda üyeliği, sektör lisansı (seyahat acentesi belge no, sağlık ruhsatı). Düzenlenebilir rehber değildir; güven kanıtıdır ve asıl kaydın dayanağıdır [TR] | Açık + Kullanıcı | 🟡 |
| F06 | Genel firma rehberleri | Mevcut kayıtlar aranır (`"ad" "telefon"`), yanlış bilgi içerenler listelenir. **Yeni kayıt ve ücretli "öne çıkarma" önerilmez**; değeri yalnızca bilginin tutarlı olmasındadır | Açık | ⚪ |
| F07 | Arama operatörü uyarısı | `site:` ve tırnaklı aramalar tam liste vermez. Sonuç "bulunanlar" diye sunulur, "tüm kayıtlar" diye değil | — | ℹ️ |
| F08 | Kapanmış platformlar | Türkiye'de çalışmayan ya da kapanmış platformlar önerilmez (Zomato Türkiye 2017'de durdu; Foursquare şehir rehberi 2024-2025'te kapandı, yalnızca veri kaynağı olarak sürüyor) | — | ℹ️ |
| F09 | Sosyal profiller | Instagram / Facebook profilindeki adres, telefon ve saat asıl kayıtla aynı mı; profil bağlantısı siteye gidiyor mu | Açık | 🟡 |

### G. Sitedeki yerel işaretler

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| G01 | İletişim sayfası | Ad, açık adres, telefon, e-posta, çalışma saatleri **metin olarak** yazılı (görselin içinde değil) | Açık | 🔴 |
| G02 | Altbilgi | Her sayfada ad, adres, telefon; çok şubede şubeler sayfasına bağlantı | Açık | 🟠 |
| G03 | Tıklanabilir telefon | Telefon `tel:` bağlantısı; mobilde ilk ekranda arama düğmesi | Açık | 🟠 |
| G04 | Harita ve yol tarifi | İletişim / şube sayfasında gömülü harita ya da "yol tarifi al" bağlantısı; bağlantı işletmenin kendi profiline gidiyor (adres aramasına değil) | Açık | 🟡 |
| G05 | Profil ↔ site bağı | Sitede profil bağlantısı var; schema'da `sameAs` içinde profil bağlantısı var; profildeki site bağlantısı siteye dönüyor | Açık | 🟡 |
| G06 | İşletme schema'sı var mı | Ana sayfada / iletişimde / şube sayfasında işletme schema'sı bulunuyor mu ve en özel alt tip mi seçilmiş. Zorunlu: `name`, `address`. Önerilen: `geo` (en az 5 ondalık), `telephone`, `url`, `openingHoursSpecification` [G]. Schema'nın hiç olmaması ya da adres / telefon içermemesi **burada** raporlanır (seo-teknik'e geri devredilmez); yalnızca biçim doğrulaması ve şablon seo-teknik'tedir | Açık | 🟠 |
| G07 | Kendi sitesinde yıldız | İşletmenin kendi sayfasında kendisi için puan / yorum schema'sı Google'da yıldız göstermez; ekleme önerilmez [G] | Açık | 🟡 |
| G08 | Künye bilgileri | E-ticaret sitesinde ana sayfada "iletişim" başlığı altında zorunlu: tacir için ticaret unvanı, MERSİS numarası ve merkez adresi; esnaf için ad-soyad, vergi kimlik numarası ve merkez adresi; ikisi için KEP adresi, e-posta, telefon, varsa işletme adı / marka ve meslek odası (6563 sayılı Kanun md. 3; Yönetmelik RG 29.12.2022, md. 5). Vergi dairesi zorunlu değildir. Diğer sitelerde güven işareti [TR] | Açık | 🟡 |
| G09 | Şube sayfası var mı | Her şubenin kendi sayfası, kendi adresi, telefonu, saati, haritası. Sayfanın içerik kalitesi seo-icerik'e, sayfa sayısı kararı seo-strateji'ye devredilir | Açık | 🟠 |
| G10 | Hizmet bölgesi sayfaları | Hizmet bölgeli işletmede bölge sayfaları profildeki bölgelerle uyumlu mu. Adres bulunmayan ilçe için "şubemiz" denmez | Açık | 🟡 |
| G11 | Yerel kanıt | Sitede gerçek mekân ve ekip fotoğrafı, yapılan işlerden yerel örnekler, bölgeye özgü bilgi (otopark, ulaşım, yakın durak) | Açık | 🟡 |
| G12 | Yerel aramalarda site | Search Console sorgularında "yakınımda", "en yakın", "[ilçe] + hizmet", "nöbetçi", "açık" kalıpları; hangi sayfa karşılıyor | GSC | 🟡 |

### H. Harita sonuçlarında görünürlük ve rakipler

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| H01 | Hedef aramalar | 3-5 arama: "hizmet + ilçe", "hizmet + il", marka adı. Kullanıcı verir. Yoksa: **rakip modunda** siteden 3 arama çıkarılır, ölçülür ve raporda "kullanıcı onaylamadı" notuyla yazılır; **denetim modunda** ölçülmez, siteden çıkarılan 3-5 aday raporda "önerilen hedef aramalar" diye listelenir ve H grubu "ölçülmedi: hedef arama verilmedi" olur | Kullanıcı | 🟠 |
| H02 | Harita kutusu | Her aramada harita kutusu çıkıyor mu, ilk 3'te kim var, işletme görünüyor mu. **Anlık görünümdür**: sonuç arayanın konumuna göre değişir; raporda "sıralama ölçümü değildir" yazılır | Açık | 🟠 |
| H03 | Marka araması | Marka adıyla aramada sağda işletme paneli çıkıyor mu, doğru profil mi | Açık | 🟠 |
| H04 | Rakip tablosu | Harita kutusundaki işletmeler + işletmenin kendisi: ana kategori, yorum sayısı, puan, son yorum tarihi, yanıt var mı, fotoğraf sayısı, site bağlantısı, saat girilmiş mi, adın içinde anahtar kelime var mı | Açık | 🟠 |
| H05 | Fark listesi | Rakiplerin çoğunda olup işletmede olmayanlar (kategori, hizmet listesi, fotoğraf türü, yorum tazeliği). Öneri fark listesinden çıkar | Açık | 🟠 |
| H06 | Kural çiğneyen rakip | Adına anahtar kelime doldurmuş, sanal adres kullanan ya da kopya profil açmış rakip not edilir. Bildirme kararı kullanıcınındır; rapor **taklit etmeyi önermez** | Açık | ℹ️ |
| H07 | Üç etken | Google'ın açıkladığı yerel sıralama etkenleri: **ilgi** (profil aramayla ne kadar örtüşüyor), **uzaklık**, **bilinirlik**. Uzaklık değiştirilemez; rapor önerilerini ilgi ve bilinirlik altında toplar [G] | — | ℹ️ |
| H08 | Sıralama için ödeme | "Google'da daha iyi yerel sıralama istenemez ve satın alınamaz" [G]. Böyle söz veren hizmetler için uyarı | — | ℹ️ |
| H09 | Izgara sıralama takibi | Haritayı noktalara bölüp her noktadan sıralama ölçmek ücretli veri ister: **kapsam dışıdır**. Yerine H02 anlık görünümü kullanılır | — | ℹ️ |

### I. Çok şubeli işletmeler

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| I01 | Şube envanteri | Sitedeki şube listesi ↔ Haritalar'daki profiller: profili olmayan şube, sitede olmayan profil, kapanmış şubenin açık profili | Açık + Kullanıcı | 🔴 |
| I02 | Aynı ad | Bir ülkedeki tüm şubeler aynı adı kullanır; şube adı / ilçe adın parçası yapılmaz (tabelada öyle yazmıyorsa) [G] | Açık | 🟠 |
| I03 | Aynı ana kategori | Aynı hizmeti veren şubeler aynı ana kategoriyi kullanır [G] | Açık | 🟠 |
| I04 | Şubeye özel bilgi | Her profilde o şubenin telefonu, saati, fotoğrafı ve o şubenin sayfasına giden bağlantı | Açık | 🟠 |
| I05 | Şube schema'sı | Her şube sayfasında o şubenin işletme schema'sı, ana kuruluşa bağlı (şablon seo-teknik'te) | Açık | 🟡 |
| I06 | Şube örneklemi | Kaç şubenin denetleneceği sorulur; cevap yoksa 10 şube (en çok trafik alan iller + rastgele) | Kullanıcı | — |
| I07 | Toplu yönetim | Aynı işletmenin 10 ve üzeri profili için toplu doğrulama ve tablo ile toplu güncelleme yolu bilgi olarak yazılır. Hizmet bölgeli işletmeler ve birden çok işletme yöneten ajans hesapları kapsam dışıdır; kopya, askıda ya da devre dışı profil sayılmaz [G] | — | ℹ️ |
| I08 | İki marka tek profil | İki ayrı marka tek profilde birleştirilmez [G] | Açık | 🟡 |
| I09 | Şubeler arası yorum dengesi | Şubelerin yorum sayısı, puanı ve yanıt oranı yan yana; geride kalan şubeler | Açık | 🟡 |

### J. Türkiye mevzuatı ve kısıtlı sektörler

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| J01 | Sitede yorum yayımlama | Yalnızca ürünü / hizmeti **satın alanın** yorumu yayımlanabilir; satın almanın doğrulanamadığı ortamdan alınan yorum yayımlanamaz. Yıldız ve puan da "değerlendirme" sayılır (Ticari Reklam ve Haksız Ticari Uygulamalar Yönetmeliği md. 28/B, 1 Ağu 2026'da yürürlükte) Düzenleme **tüketici** değerlendirmelerini konu alır; ticari müşterilerin (şirketlerin) referans yorumları için kapsam belirsizdir: bkz. E17 [TR] | Açık | 🔴 |
| J02 | Seçilmiş yorum vitrini | Yorumlar en az 1 yıl, olumlu / olumsuz ayrımı yapılmadan ve nesnel bir sırayla yayımlanır. Yalnızca övgülerden oluşan kaydırmalı bölüm, ekran görüntüsüyle taşınmış Google yorumları ve reklamda kullanılan doğrulanmamış yorumlar işaretlenir [TR] | Açık | 🔴 |
| J03 | Gerçek dışı yorum | Satışı artırmak için gerçeğe aykırı yorum yaptırmak ya da bu yönde hizmet satın almak yasaktır [TR] | Kullanıcı | 🔴 |
| J04 | Şikâyet platformu süresi | Satıcının yayın öncesi yanıt süresi 48 saat (md. 28/C). İşletmede bu bildirimleri izleyen biri var mı [TR] | Kullanıcı | 🟠 |
| J05 | Sağlık | Sağlık kuruluşu ve hekim, diş hekimi, eczacı dahil sağlık meslek mensupları için: reklam yasak; hasta teşekkür / memnuniyet ifadesine dayalı paylaşım yasak; fiyat, indirim, kampanya yazılamaz; arama motoru ve platform kaydı ücretli, sponsorlu ve öne çıkarmaya yönelik olamaz (tek istisna: kuruluşun açılışından sonraki ilk ay). **İzinli:** adres, iletişim, çalışma gün ve saatleri, uzmanlık ve unvan. Sitede son güncelleme tarihi ve editör iletişimi bulunur; görsel içerikli paylaşımlarda yorum, beğeni ve yeniden paylaşım kapatılır. Yetkili sağlık turizmi kuruluşu ayrı, yurt dışına yönelik sitesinde hasta yorumu ve indirim duyurabilir. Raporda kapatılan tavsiyeler: yorum toplama kampanyası, teklif / fiyat paylaşımı, reklam, Türkçe sitede hasta yorumu sayfası (Sağlık Hizmetlerinde Tanıtım ve Bilgilendirme Faaliyetleri Hakkında Yönetmelik, RG 12.11.2025 sayı 33075: md. 4, 5, 7, 8) [TR] | Açık | 🔴 |
| J06 | Avukatlık | Site belirli bilgilerle sınırlı; arama motorunda üst sıraya çıkmaya yönelik kod, anahtar kelime ve alt alan adı kullanımı ve internet reklamı yasak. Rapor yalnızca doğru ad-adres-telefon-saat ve edilgen varlık önerir; anahtar kelime çalışması, yorum isteme, rehber tanıtımı, reklam önermez ve "baronuza danışın" notu düşer (TBB Reklam Yasağı Yönetmeliği) [TR] | Açık | 🔴 |
| J07 | Diğer meslekler | Diş hekimi ve eczacı J05 kapsamındadır. Noter: reklam ve rekabet niteliğinde eylem yasak (1512 sayılı Kanun md. 50). Mali müşavir: iş elde etmek için reklam sayılabilecek faaliyet yasak (3568 sayılı Kanun md. 45; ilgili yönetmeliğin internet maddesi okunmadı). Tespit edilirse reklam ve yorum isteme tavsiyeleri kapanır, "meslek kuralınızı kontrol edin" notu düşer [TR] | Açık | 🟡 |
| J08 | Hukuki not | Rapordaki mevzuat maddeleri bilgi amaçlıdır, hukuki görüş değildir; her biri kaynağı ve okunma tarihiyle yazılır | — | ℹ️ |

### K. Yapay zekâ ve yerel arama

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| K01 | Profil güncelliği | Google, yapay zekâ özellikleri için hâlâ işe yarayan işler arasında "İşletme Profili bilgisinin güncel olması"nı sayar; nasıl kullanıldığını açıklamaz [G] | — | ℹ️ |
| K02 | Yanıtlanabilir bilgi | Müşterinin soracağı temel bilgiler (fiyat aralığı, otopark, randevu gerekir mi, hangi ödeme, erişilebilirlik) profilde ve sitede **metin olarak** var mı | Açık | 🟡 |
| K03 | Yapay zekâda yerel öneri | Bir hedef soru ("Kadıköy'de … önerir misin") ChatGPT / Perplexity / Gemini'ye sorulur: işletme anılıyor mu, hangi kaynaklar gösteriliyor. Ajan hiçbir motora giriş yapmaz: seo-ai-arama kuruluysa girişsiz sorulabilen motorlara `seo-crew yz-sor` ile bir soru sorulur (bkz. `araclar.md`); değilse "ölçülmedi" yazılır ve soru seo-ai-arama'ya devredilir. Anlık görünümdür; tekrarlanabilir ölçüm değildir | Açık | ⚪ |
| K04 | Haritalar'da sohbetli arama | Google Haritalar'daki sohbetli arama özelliğinin Türkiye'de açık olduğu doğrulanamadı; tavsiye buna dayandırılmaz [teyit bekliyor] | — | ℹ️ |

### L. Sahibin verisi (panel)

| ID | Ne yapılır | Kural | Veri | Önem |
|---|---|---|---|---|
| L01 | Performans özeti | Görüntülenme, arama terimleri, yol tarifi, arama, site tıklaması; iki dönem karşılaştırması. Görüntülenme tekil kullanıcıdır (kişi günde bir kez sayılır) [G] | Sahip | 🟡 |
| L02 | Arama terimleri | İşletmeyi buldukları terimler ↔ hedef aramalar (H01) ↔ kategori ve hizmet listesi | Sahip | 🟡 |
| L03 | Değişim yorumu | Düşüş / artışın yanına olası nedenler yazılır (mevsim, saat değişikliği, askı, yorum kısıtı); tek nedene bağlanmaz | Sahip | 🟡 |
| L04 | Yöneticiler | Profilde kimler sahip / yönetici; ayrılmış çalışan ya da eski ajans duruyor mu | Sahip | 🟠 |
| L05 | Bekleyen düzenlemeler | Panelde onay bekleyen Google / kullanıcı düzenlemeleri var mı. Google önemli düzenlemeler yayımlanmadan önce sahibe e-posta gönderir (16 Nis 2026) [G] | Sahip | 🟡 |

---

## Kaçınılacak yanlış tavsiyeler

Bu listedeki önerilerin hiçbiri rapora yazılmaz. Sitede, profilde ya da önceki bir raporda görülürse doğrusu yazılır.

- Profil adına şehir, ilçe ya da hizmet kelimesi eklemek
- Sanal ofis ya da tanıdık adresiyle yeni "şube" profili açmak
- Askıya alınan profilin yerine yenisini açmak
- Yorum karşılığı indirim / hediye; yalnızca memnun müşteriden yorum istemek; personele yorum kotası koymak
- Sahte ya da satın alınmış yorum; rakibe olumsuz yorum
- "Soru-cevap bölümüne kendi sorularınızı ekleyin" (bölüm kaldırılıyor)
- "Onlarca firma rehberine kayıt olun" ve ücretli rehber paketleri
- Kapanmış ya da Türkiye'de çalışmayan platformlara kayıt
- "Çalışma saatini 24 saat yapın, sıralama artar" (gerçek dışı saat kural ihlali; etkisi de Google'ca doğrulanmamış)
- "Schema eklerseniz haritada yükselirsiniz" (Google böyle bir şey söylemiyor)
- Hizmet bölgesini bütün ülke ya da onlarca il olarak girmek
- Web sitesi bağlantısına Instagram ya da bağlantı toplayan sayfa koymak
- Sağlık kuruluşuna hasta yorumu kampanyası, fiyat / kampanya paylaşımı; avukata anahtar kelime çalışması ve reklam
- Sitede yalnızca övgülerden oluşan "müşteri yorumları" vitrini
- Sıralama garantisi ve "Google ortağıyız, sizi öne çıkarırız" vaatleri

---

## Teyit bekleyenler

Bu tablodaki maddelere dayanan bulgu raporda "teyit bekliyor" notuyla yazılır. Tablo `mevzuat-tr.md` ile aynı durumu gösterir.

| Konu | Durum |
|---|---|
| Yorum yanıtında kişisel veri (E07) | Yorum yanıtlarına özgü bir Kurul kararı bulunamadı; genel ilke olarak uygulanır |
| Bing'in Türkiye'de işletme tarafından yönetilebilmesi (F03) | Doğrulanamadı |
| Haritalar'da sohbetli aramanın Türkiye'de durumu (K04) | Doğrulanamadı |
| Mali müşavirlerin reklam kuralının internet maddesi (J07) | Kanun maddesi okundu; ilgili yönetmeliğin internet maddesi okunmadı |
| Adres bileşenlerinin dayanağı (D08) | Arama özetinden okundu; yönetmelik metni okunmadı |
| Telefon numara biçiminin dayanağı (D09) | Resmî numaralandırma planı okunamadı; yaygın biçim uygulanır |

Kapananlar (1 Ara 2026, kaynağından okundu): sağlık tanıtım yönetmeliği (J05) · personele yorum kotası ve içerik yasağı (E12) · Yandex'te sahiplik devri (F01) · e-ticaret sitesinde künye zorunluluğu ve içeriği (G08) · toplu doğrulama eşiği (I07) · diş hekimi, eczacı ve noter kısıtları (J07).

Kendi aracımızla ölçülen (1 Ara 2026): oturum açmamış ziyaretçiye profil başına 5 yorum gösterildi, sıralama değiştirilemedi (E01). Sayı değişebilir; her raporda aracın `okunan` değeri yazılır.

Kaynağından teyit edilenler (30 Kas 2026): 20 hizmet bölgesi ve yarıçap yasağı · 2 saatlik sürüş sınırı · sanal ofis ve posta kutusu kuralı · 750 karakter · ana + 9 ek kategori · 6 aydan eski paylaşımların arşivlenmesi · yorum teşviki ve seçerek yorum isteme yasağı · soru-cevap API'sinin 3 Kas 2025'te kapanması · yönetmelik md. 28/B ve 28/C değişiklikleri ile 1 Ağu 2026 yürürlük tarihi.
