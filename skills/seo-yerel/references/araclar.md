# seo-yerel: Araçlar

Güncellendi: 2026-12-01

Ölçüm araçları `~/.claude/seo-crew-tools/` altındadır. Bu belgede `seo-crew` diye yazılan komut şudur:

```bash
~/.claude/seo-crew-tools/seo-crew
```

Kurulum / onarım: `seo-crew kur` · Durum: `seo-crew durum`. Ortam hazır değilse doğaçlama paket kurulmaz; kullanıcıya `kur` önerilir. `nap` tarayıcı gerektirmez; `harita` Chromium ister.

Her komut JSON üretir. `--cikti dosya.json` ile dosyaya yazılır ve ekrana yalnızca özet düşer; dosya kanıt klasörüne kaydedilir.

## Komutlar

| Komut | Ne ölçer |
|---|---|
| `seo-crew nap <site> --cikti nap.json` | **Sitedeki işletme bilgisi:** ana sayfa, iletişim, hakkımızda ve şubeler sayfasından telefonlar (metin ve `tel:` bağlantısı), WhatsApp numarası, adres adayları, çalışma saati metinleri, harita bağlantısı / gömülü harita, sosyal bağlantılar, işletme schema'sı (ad, adres, telefon, konum, saatler, `sameAs`), adres / telefon içermeyen kuruluş schema'sı (ad, `sameAs`), künye izleri (MERSİS, vergi kimlik no, KEP), yanlış büyük harfle yazılmış il adları, sitedeki müşteri yorumu vitrininin işareti (tam puanlı kartlar, yer tutucu ad, tarih izi). Site içi tutarlılık ve asıl kayıtla karşılaştırma |
| `seo-crew nap <site> --asil asil.json` | Aynı ölçüm; ölçü olarak verilen asıl kayıt alınır. Dosya: `{"ad": "…", "adres": "…", "telefon": "…", "site": "…", "saatler": {"pazartesi": "09:00-18:00", …}, "onay": true}`. **`"onay": false`** kaydın kullanıcı tarafından onaylanmadığını söyler (ajanın siteden okuyup düzelttiği kayıt); çıktıda `asil_kaynagi` bunu yazar. Alan yoksa kayıt onaylı sayılır |
| `seo-crew nap <site> … --tablo tutarlilik.csv` | Tutarlılık tablosunu ayrıca CSV olarak yazar (D14) |
| `seo-crew nap <site> --kaynaklar harita.json` | Tutarlılık tablosuna dış kaynak ekler. Dosya `seo-crew harita` çıktısı olabilir (Google / Yandex / Apple kayıtları içinden alınır) ya da `{"Kaynak adı": {"ad", "adres", "telefon", "site", "saatler"}}` biçiminde elle hazırlanır (sektör platformları, sosyal profiller) |
| `seo-crew harita "<ad ilçe>" --klasor <kanit> --cikti harita.json` | **Google profili, herkese açık harita sayfasından:** ad, ana kategori, adres, telefon ve sınıfı, web sitesi bağlantısı ve çalışıp çalışmadığı, çalışma saatleri, puan, yorum sayısı, konum, sekmeler, özellikler, "Hakkında" metni, sahiplenme bağlantısı, kapalı etiketi, yorum uyarısı izi; oturum açmadan görülebilen yorum örneklemi (yıldız, tarih metni, metin, sahibin yanıtı); ekran görüntüleri. **Yorumcu adı ve fotoğrafı kaydedilmez:** çıktıya alınmaz, ekran görüntülerinde gri kutuyla maskelenir, maskelenemezse görüntü hiç kaydedilmez |
| `seo-crew harita "<telefon>"` / `"<adres>"` `--yorumsuz` | **Kopya ve eski kayıt taraması.** Telefon ya da adres biçimindeki arama **yalnızca aday listesi** döndürür (`sorgu_turu`: telefon / adres): açılan kayıt hedef işletme sayılmaz (adres aramasında çoğu zaman bina kaydıdır), profil bulgusu ve "ad örtüşmüyor" bulgusu üretilmez, `--platformlar` çalışmaz |
| `seo-crew harita <profil-bağlantısı> …` | Aynı ölçüm, arama yerine verilen profil bağlantısıyla (yalnızca harita servisinin kendi adresleri kabul edilir) |
| `seo-crew harita "<ad ilçe>" --platformlar` | Ek olarak aynı işletmeyi **Yandex Haritalar** ve **Apple Haritalar**'ın açık sayfalarında arar: ad, adres, telefon, site; Yandex'te ayrıca puan, yorum sayısı, kategoriler, sahiplik metni, saat girilmiş mi. Kayıt bulunamadıysa ya da açılan kaydın adı örtüşmüyorsa `bulundu: false` olur ve F01 / F02 bulgusu üretilir |
| `seo-crew harita "<ad ilçe>" --yorumsuz` | Yorum sekmesini okumadan (hızlı; kopya araması ve şube örneklemi için) |
| `seo-crew harita --arama "<sorgu>" [--arama "<sorgu>" …]` | **Arama sonuçlarının anlık görünümü** (en çok 5 sorgu): sıra, ad, sponsorlu mu, puan, yorum sayısı, kategori, adres özeti, telefon, site var mı. Profil ölçümüyle aynı komutta da kullanılabilir |

## Çıktıyı okuma

- `bulgular`: her biri `kontrol` (kontrol listesindeki kimlik, ör. `B02`), `onem` (kritik / yuksek / orta / dusuk / bilgi), `kod`, `mesaj`, `kanit`. `onem` o duruma özeldir: kontrol listesindeki önemle aynı ya da daha düşük olabilir, daha yüksek olamaz; bağlama göre gerekçesiyle bir kademe değiştirilebilir. Puanlama kuralı `islemler.md` 5.3'tedir.
- Mesajında **"elle doğrula"** geçen bulgu işarettir (ad kuralı, yorum vitrini, Yandex sahipliği, bulunamayan platform kaydı): sayfa açılıp doğrulanmadan rapora girmez.
- `olgular`: ölçülen değerler. Elle yeniden sayılmaz.
- `olculmeyen`: çalışmayan ölçümler ve nedeni (engel, okunamayan sekme). Raporda "ölçülmedi" diye yazılır, geçti sayılmaz.
- `hata`: komut çalışamadıysa nedeni. Ortam hatası işletmenin hatası değildir.

`harita` çıktısına özel alanlar:

| Alan | Anlamı |
|---|---|
| `erisim_tarihi`, `yontem` | Her bulgunun yanına yazılır |
| `sorgu_turu` | Aramanın türü: `ad` · `baglanti` · `telefon` · `adres`. Son ikisi yalnızca aday listesi verir |
| `secim`, `olgular.adaylar` | Hangi kaydın açıldığı ve diğer adaylar (her zaman liste; boş olabilir). Doğru işletme mi, kopya profil var mı (B09) buradan bakılır. Adayda `adres_kaydi: true` ise satır işletme değil adres kaydıdır; `tek_sonuc: true` ise arama doğrudan tek kayıt açmıştır |
| `olgular.profil.eslesme` | Aranan ifade ile bulunan adın örtüşmesi. **Kural:** en az bir ortak kelime (3+ harf) ve ya adın kelimelerinin %60'ı aramada geçer (`ad_orani`) ya da aramanın kelimelerinin %60'ı ad + adreste geçer (`sorgu_orani`). Uzun profil adında `ad_orani` düşük kalır (ör. 0,2), `sorgu_orani` 1,0 ise yine uygundur. Arama, adı örtüşmeyen tek bir kayıt açarsa profil **okunmaz**: kayıt `adaylar`'a konur ve B01 üretilir |
| `alan_durumu` | Alan alan okuma durumu: `okundu` · `görünmüyor` (panel okundu, alan yok: **girilmemiş olabilir**) · `okunamadı` (panel ya da bu alan okunamadı) · `belirsiz` (oturumsuz görünümde gösterilmiyor olabilir). Sekiz ana alan: ad, kategori, adres, telefon, site, saatler, puan, yorum sayısı. Sınırlı görünümden etkilenen alanlar: açıklama (`isletmeden`), fotoğraf sayacı, özellikler, güncelleme izi, hizmet bölgesi |
| `okunamayan_alanlar`, `belirsiz_alanlar` | `alan_durumu`'ndan türetilmiş listeler. `islemler.md` 5.5'teki puan güveni bunlardan hesaplanır. "Okunamadı" ve "belirsiz" alan için bulgu yazılmaz; "ölçülmedi" yazılır |
| `sinirli_gorunum` | `true` / `false`: harita servisi oturum açmamış ziyaretçiye sınırlı görünüm sunuyor mu. `true` ise `sinirli_gorunum_notu` açıklar |
| `olgular.profil.telefon`, `telefon_duzenli` | `telefon` profilde **yazıldığı gibidir** (ör. "0850 259 9587"); `telefon_duzenli` tek biçime indirilmiş hâli, `telefon_e164` uluslararası biçimidir. Tutarlılık tablosu yazıldığı gibi olanı karşılaştırır |
| `olgular.profil.site_durumu` | Profildeki bağlantının durum kodu, son adresi ve yönlendirme sayısı (`adim`). Yönlendirme varsa düşük önemli C07 notu çıkar |
| `olgular.diger_platformlar` | Yandex ve Apple kayıtları. `bulundu: false` ise `acilan_kayit` aramanın açtığı (örtüşmeyen) kaydı gösterir. Yandex'te `telefon_gizli: true` numaranın sayfada "Telefonu göster" düğmesinin arkasında olduğunu söyler (değer sayfa kodundan okunur) |
| `yorum_goruntusu` | Yorum ekran görüntüsünün durumu: kaç öğenin maskelendiği ya da neden kaydedilmediği |
| `olgular.yorumlar.okunan` / `toplam` | Örneklem büyüklüğü. Yorum bulguları "okunan N yorum (toplam M) üzerinden" yazılır |
| `olgular.yorumlar.ornek[].yaklasik_gun` | "3 ay önce" gibi göreli tarihten hesaplanan yaklaşık gün; kesin tarih değildir |
| `olgular.profil.ad_isaretleri` | Adın tamamı büyük harf mi, ayraçla (`:` `\|` `-` `•` `–` `,`) eklenmiş ifade var mı ve ayraçtan sonrası ne, adres / alan adı / telefon içeriyor mu (B04 için işaret; tabela ve siteyle karşılaştırılmadan hüküm verilmez). "Marka: Ad Soyad" biçimi tek başına çalışan uzmanda kurala uygundur (B13) |
| `kaynak_kayitlari` | `nap --kaynaklar` için hazır Google / Yandex / Apple kayıtları |

`nap` çıktısına özel alanlar:

| Alan | Anlamı |
|---|---|
| `asil`, `asil_kaynagi`, `asil_onayli` | Karşılaştırmanın ölçüsü, nereden alındığı ("kullanıcı (onaylı)" · "siteden okundu, ajan düzeltti; kullanıcı onaylamadı" · "sitenin … sayfası (kullanıcı onaylamadı)") ve onay durumu. Araç, sayfadaki adres adaylarından en dolu olanı seçer |
| `tablo` | Tutarlılık tablosu (D14): kaynak × alan; karar `aynı` / `yazım farkı` / `FARK` / `bulunamadı` (kaynakta bu alan yok) / **`asıl kayıtta yok`** (kaynakta var, asıl kayıtta yok: karşılaştırılamadı, kaynağın hatası değildir). Fark ve notlar yönüyle yazılır ("asıl kayıtta" / "kaynakta") |
| `olgular.sema_kuruluslari` | Adres ve telefon içermeyen kuruluş schema'ları (ad, `sameAs`). Yalnızca bunlar varsa G06 "kuruluş schema'sı var ama adres ve telefon içermiyor" diye çıkar; `sameAs` içinde gerçek profile gitmeyen bağlantı (ör. yolu boş ya da "admin") G05 işareti olur |
| `olgular.yorum_vitrini` | Sitedeki müşteri yorumu bölümünün işareti: başlık, tam puanlı kart görünümü, yer tutucu adlar, tarih izi. E17 ve J02 bulguları **işarettir**; sayfa açılıp doğrulanır ve yorumların tüketiciden mi ticari müşteriden mi geldiğine bakılır |
| `olgular.sayfalar` | Sayfa sayfa çıkarılan ham bilgiler |
| `olgular.site_telefonlari`, `site_adresleri` | Sitede geçen birbirinden farklı telefon ve adresler |

## Araçların sınırları (rapora yazmadan önce bil)

- **Harita sayfası oturumsuz ziyaretçiye sınırlıdır.** Yorumların yalnızca küçük bir örneklemi görünür (1 Ara 2026 ölçümünde profil başına 5), sıralama değiştirilemez ve "en yeni" değil servisin seçtiği sıradır. Fotoğraf sayısı, ek kategoriler, ürün / hizmet listesi, güncellemeler ve özelliklerin tamamı çoğu zaman görünmez: bunlar ekran görüntüsünden ya da sahibin panel verisinden bakılır; yoksa "ölçülmedi".
- **Sahiplenme durumu dolaylıdır.** Araç yalnızca sahiplenme bağlantısının görünüp görünmediğini okur. Görünmüyorsa "bağlantı görülmedi (sahiplenilmiş olabilir)" yazılır; *Muhtemel* güven. Profil ekran görüntüsü (`harita-<ad>-profil.png`) panelin tamamını gösterecek kadar uzun alınır; bağlantının yeri "Düzenleme önerin" düğmesinin çevresidir.
- **Ekran görüntüsü adları** aranan ifadeden türetilir (`harita-<ad>-profil.png`, `harita-<sorgu>-adaylar.png`, `harita-arama-<n>-<sorgu>.png`); aynı klasöre birden çok çalıştırma birbirinin üzerine yazmaz.
- **Kapak görseli için işaret yoktur.** Kapak işletmenin kendi fotoğrafı mı, sokak görünümü mü (C12, B07) ekran görüntüsünden bakılır.
- **Araç engeli aşmaz.** Doğrulama (CAPTCHA), bot denetimi ya da oturum sayfası çıkarsa ölçüm durur ve `olculmeyen`'e yazılır. Yeniden denemek için beklenir; farklı kimlikle denenmez.
- **Sayfa yapısı değişebilir.** Harita servisleri arayüzlerini sık değiştirir. Çok sayıda alan `okunamayan_alanlar`'a düştüyse araç eskimiş olabilir: bulgu yazılmaz, "araç bu alanları okuyamadı" notu düşülür.
- **`nap` buluşsaldır.** İletişim sayfasını bağlantı adından ve yolundan seçer; adresi metindeki "Mah. / Cad. / Sk." belirteçlerinden ve il adından çıkarır. Yanlış sayfa ya da eksik / fazla kesilmiş adres mümkündür: asıl kayıt ve fark bulguları sayfa açılarak doğrulanır.
- **Adres karşılaştırması kısaltma, sıra, büyük-küçük harf ve Türkçe karakter farklarını yok sayar** (D05). Mahalle adının, il adının, posta kodunun ya da iç kapı numarasının bir tarafta hiç yazılmaması ve bina adı farkı "not" olarak döner, FARK sayılmaz; farklı kapı numarası, sokak, mahalle, ilçe, farklı posta kodu ve bir tarafta hiç bulunmayan kapı numarası FARK'tır (D06). İl adı taşıyan cadde ("Ankara Caddesi", "İstanbul Yolu") adresin sonu sayılmaz.
- **Yandex ve Apple okuması yalnızca temel alanlardır**; kayıt bulunamadıysa ya da ad örtüşmüyorsa tabloya eklenmez ve elle kontrol edilir.

## Araçların ölçmediği kontroller

| Kontrol | Yöntem |
|---|---|
| Tabela, konum iğnesi (B07, B08) | Profil ekran görüntüsü, sokak görünümü, işletme fotoğrafları; görülemiyorsa "doğrulanamadı" |
| Sanal ofis (B06) | Adresi tırnak içinde ara: aynı adreste çok sayıda ilgisiz işletme var mı |
| Kopya profil (B09) | `seo-crew harita` aracını ad, telefon ve adresle ayrı ayrı çalıştır; `adaylar` listesini karşılaştır |
| Bing Haritalar (F03) | Sayfa çekme aracıyla okunabiliyorsa "kayıt var / yok"; sayfa tarayıcısız okunamıyorsa "ölçülmedi" |
| Yapay zekâda yerel öneri (K03) | seo-ai-arama kuruluysa `seo-crew yz-sor <motor> "<soru>" --tekrar 1 --klasor kanit` (girişsiz çalışan motorlar o skill'in `olgu-defteri.md` dosyasında); değilse "ölçülmedi", seo-ai-arama'ya devredilir |
| Sektör platformları, sosyal profiller (F04, F09, E18) | Sayfayı çek ve oku; bilgileri `--kaynaklar` dosyasına satır olarak ekle |
| Şikâyet platformu (E19) | Marka adıyla arama; şikâyet sayısı, yanıt durumu, son tarih. Arama aracı Türkiye sonuçlarını vermediyse "ölçülmedi" |
| Resmî kayıtlar (F05, A06) | Kullanıcının verdiği unvanla; giriş gerektiren sistemlere girilmez |
| Site dışı eski bilgi (D13, F06) | Tırnaklı arama; sonuç "bulunanlar" diye sunulur. **Arama aracı Türkiye konumlu olmayabilir:** sonuçlar işletmeyle açıkça ilgili değilse "ölçülmedi (arama aracı Türkiye sonuçlarını vermedi)" yazılır, "kayıt yok" denmez |
| Tatil saatleri (C04) | Bugün dahil 30 takvim günündeki resmî / dinî tatiller ↔ profildeki saat notu; tatil tarihleri için `islemler.md` 3.12 |
| Sitedeki yorum bölümü (E17, J01-J03) | `nap` çıktısındaki `yorum_vitrini` işaretinden başla; sayfayı oku: yalnızca övgü mü, tarih ve kaynak var mı, ekran görüntüsüyle taşınmış yorum var mı, yorumlar tüketiciden mi ticari müşteriden mi |
| Sahibin verisi (L, C02, B11) | Kullanıcının verdiği panel ekran görüntüsü / dışa aktarım; yoksa "ölçülmedi" |
| Search Console yerel sorguları (G12) | Kullanıcının verdiği dışa aktarım; yoksa "ölçülmedi" |
