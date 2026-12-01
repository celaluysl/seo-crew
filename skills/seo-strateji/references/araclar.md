# seo-strateji: Araçlar

Güncellendi: 2026-12-01

Ölçüm araçları `~/.claude/seo-crew-tools/` altındadır. Bu belgede `seo-crew` diye yazılan komut şudur:

```bash
~/.claude/seo-crew-tools/seo-crew
```

Kurulum / onarım: `seo-crew kur` · Durum: `seo-crew durum`. Bu uzmanın kullandığı komutlar tarayıcı gerektirmez. Her komut JSON üretir; `--cikti dosya.json` ile dosyaya yazılır ve kanıt klasörüne kaydedilir.

**Yollar:** komutlar arasında çalışma klasörü korunmayabilir. `--cikti` ve girdi dosyaları için **tam yol** ver (`<rapor klasörü>/kanit/site.json`); bu belgedeki `kanit/…` kısaltmadır.

**Hata çıktısı kanıt değildir:** komut `hata` döndürdüyse (çıkış kodu 1) `--cikti` dosyası yazılmaz ve hata ekrana basılır. Çıktı dosyasının varlığı tek başına ölçüm yapıldığını göstermez; ekrandaki özet satırında `hata` var mı bakılır.

## Komutlar

Bu uzman yalnızca aşağıdaki komutları kullanır. Araç kutusundaki diğer komutlar (hız, tarayıcı, harita, yapay zekâ ölçümleri) başka uzmanların işidir.

| Komut | Ne verir |
|---|---|
| `seo-crew site <url> --cikti kanit/site.json` | Site geneli. Bu uzmanın kullandığı anahtarlar aşağıda |
| `seo-crew sayfa <url> --baglanti-yokla 0 --cikti kanit/sayfalar/<ad>.json` | Tek sayfanın durum kodu, title, description, H1 ve başlıkları, kelime sayısı, çıkan iç bağlantıları (sitedeki karşılığı ve title / H1 grupları için). **Gövde metnini vermez** |
| `seo-crew metin <url> --cikti kanit/metin-<ad>.json` | Sayfanın ana içerik metni ölçümü: başlık ağacı, bölüm boyutları, düzyazı kelime sayısı. İş tanımı (A01) ve "sayfa dolu mu, boş mu" sorusu (C06) için. İçerik değerlendirmesi yapılmaz; o seo-icerik'in işidir |
| `seo-crew gsc <sorgular.csv> [--sayfalar f] [--onceki f] [--onceki-sayfalar f] [--sorgu-sayfa f] [--marka a,b] --cikti kanit/gsc.json` | Search Console dışa aktarımlarından fırsatlar, dönem farkı, sayfa kararı ön girdileri |
| `seo-crew kume <sonuclar.json> --cikti kanit/kume.json` | İfadelerin arama sonuçlarındaki ortak adres sayısına göre kümeleri. **Yalnızca gerçek, sıralı arama sonuçlarıyla** (bkz. "Arama sonucu verisi") |

### `site` çıktısında kullanılan anahtarlar

| Anahtar | İçerik |
|---|---|
| `sitemap_urlleri` | Sitemap'teki adreslerin **tam listesi**. Sayfa dökümü buradan alınır |
| `sitemap.url_sayisi` | Adres sayısı |
| `sitemap.ornek_urller` | Yalnızca 20 adreslik örnek; tam liste değildir |
| `robots`, `host` | robots.txt durumu ve host yönlendirmeleri (bilgi için) |

`site` ve `sayfa` çıktılarındaki `bulgular` teknik bulgulardır ve bu uzmanın işi değildir: **rapora alınmaz, puanlanmaz.** Tek istisna: `onem` değeri `kritik` olan ve eldeki seo-teknik raporunda bulunmayan bir bulgu görülürse, çıktının "Devredilen işler" bölümüne tek satır not düşülür ("seo-teknik: araç şunu gösterdi, denetimde bakılmalı").

### Toplu sayfa çekme

- **Hangi sayfalar:** kelime ve sayfalar modunda hizmet / kategori / bölge sayfaları ile menüden bağlantı verilen sayfalar; envanter modunda sitemap'teki bütün sayfalar. Sitemap 300 adresten büyükse 300'ü çekilir (önce menüdekiler, sonra sitemap sırası) ve kalan sayı "çekilmedi" diye yazılır.
- **Nezaket sınırı:** aynı anda en çok 3 istek. Site 429 ya da 5xx döndürmeye başlarsa durulur, kalan sayfalar "çekilemedi" yazılır.
- **Nereye:** her sayfa `kanit/sayfalar/<ad>.json`; özet tablo `kanit/sayfa-ozeti.csv` (url, durum, title, h1, kelime).
- 404 dönen adres hata değildir; `durum: 404` olarak kaydedilir.

### Türetilen sayılar

"Sayılar elle yeniden hesaplanmaz" kuralı araç çıktısındaki hesaplar içindir. Aracın vermediği bir sayı birden çok araç çıktısından **betikle** türetilebilir; raporda **"türetildi"** etiketiyle ve yöntemiyle yazılır. İzin verilen türetmeler:

| Sayı | Nasıl |
|---|---|
| Sayfaya gelen iç bağlantı sayısı (G01) | Çekilen bütün `sayfa` çıktılarındaki çıkan iç bağlantılar ters çevrilir. Yalnızca çekilen sayfalar arasındaki bağlantıları sayar; menü ve altbilgi bağlantıları dahildir |
| Aynı title / H1'i paylaşan sayfa grupları (G04) | `sayfa-ozeti.csv` üzerinden |
| 404'e giden iç bağlantıların kaynak sayfa sayısı | Aynı ters çevirme |

seo-teknik raporunda `sayfa-tablosu.csv` varsa ve iç bağlantı sütunu içeriyorsa önce o kullanılır.

## Arama sonucu verisi

Bu uzmanın birçok kontrolü Türkiye'deki arama sonuçlarına dayanır: B01-B05, C01'in üçüncü kaynağı, C05, D01, D03, D07, G04. Oturumdaki arama aracı bu veriyi **güvenilir biçimde veremez**: konumu Türkiye olmayabilir, sonuçları sıralı ilk 10 olarak vermez, aynı siteyi iki kez döndürebilir; "Diğer kullanıcılar şunları da sordu" ve ilgili aramalar kutularını hiç göstermez.

### Kanıt düzeyi

Arama sonucuna dayanan her kontrolün yanında kanıt düzeyi yazılır:

| Kaynak | Düzey | Raporda nasıl yazılır |
|---|---|---|
| Kullanıcının Türkiye'den aldığı sıralı sonuç listesi (aşağıdaki biçimde) | **Kesin** (o an için) | "ölçüldü: kullanıcı araması, tarih" |
| Oturumdaki arama aracı | **Hipotez** | "kısmen ölçüldü: arama aracı Türkiye konumlu değil, sıra güvenilir değil" |
| Hiç sonuç alınamadı | — | "ölçülmedi: neden" |

Oturumdaki arama aracıyla:
- **B01-B03, C05:** "kısmen ölçüldü", düzey Hipotez. Görülen siteler "arama aracında görülenler" diye listelenir; "ilk sayfada şunlar var" denmez.
- **B04, B05:** yalnızca rakip listesi kullanıcıdan geldiyse ya da en az iki ayrı aramada tekrar eden rakipler varsa yapılır; yoksa "ölçülmedi: doğrulanmış rakip listesi yok".
- **C01 üçüncü kaynak** (soru kutuları, ilgili aramalar): "ölçülmedi: arama aracı bu kutuları göstermiyor". Rakip başlıkları aday kaynağı olarak kullanılabilir ve kaynağı öyle yazılır.
- **D01, D03, D07, G04'ün örtüşme kısmı:** "ölçülmedi: sıralı ilk 10 sonuç yok". `seo-crew kume` **çalıştırılmaz**.
- **Kümeleme yedek yöntemi:** ifadeler niyete ve ana ifadeye (baş terim) göre gruplanır; çıktıda "kümeler arama sonucu örtüşmesiyle değil, niyet ve ana ifadeyle kuruldu (Hipotez)" notu yer alır. Farklı niyetler yine aynı kümeye girmez.

Arama aracının verdiği her arama `kanit/aramalar.md`'ye yazılır: sorgu, tarih, dönen adresler, "sıra güvenilir değil" notu. Bot denetimi ya da doğrulama sayfası çıkan kaynak aşılmaz; "ölçülmedi" yazılır.

### Kullanıcıdan istenen 5 arama

Çıktının sonunda, "Ölçülemeyenler"den önce, **"Sizden istenen aramalar"** başlığı altında en önemli 5 arama listelenir (öncelik sırasının ilk ifadeleri; kararı en çok değiştirecek olanlar). Her biri için tek satır: ifade ve neden gerekli. Yönerge aynen şöyle yazılır:

> Bu aramaları Türkiye'den, gizli pencerede, google.com.tr'de yapın. Her arama için ilk 10 **organik** sonucun adresini sırasıyla kopyalayın (reklamlar, harita kutusu, video ve soru kutuları hariç). "Diğer kullanıcılar şunları da sordu" kutusundaki soruları da ekleyin. Ekran görüntüsü de olur.

Yapıştırma biçimi (düz metin; her arama bir blok):

```
ARAMA: seo ajansı istanbul
TARİH: 2026-12-01
1. https://ornek.com/istanbul-seo/
2. https://baska.com/seo-ajansi/
…
10. https://onuncu.com/
SORULAR: seo ajansı ne yapar? | seo fiyatları ne kadar?
```

Kullanıcı bu sonuçları verdiğinde (skill brife ekler ya da dosya yolunu verir):
1. Yapıştırılan metin `kanit/kullanici-aramalari.md`'ye aynen kaydedilir; ekran görüntüsü verildiyse adresler ondan okunur ve "ekran görüntüsünden okundu" notu düşülür.
2. Bloklar aşağıdaki kümeleme girdisine çevrilir (`ARAMA` → ifade, numaralı satırlar → adres listesi) ve `kanit/kume-girdi.json`'a yazılır.
3. B01-B03, C05, D01, D03 ve `SORULAR` satırıyla C01 **yalnızca bu aramalar için** yeniden yapılır; düzey "Kesin (kullanıcı araması, tarih)" olur. Diğer ifadeler Hipotez kalır.
4. `seo-crew kume` yalnızca bu girdiyle çalıştırılır.

## Kümeleme girdisi

`seo-crew kume` iki biçimi de kabul eder:

```json
{
  "sonuclar": {
    "araç kiralama istanbul": ["https://ornek.com/istanbul/", "https://baska.com/kiralama/"],
    "istanbul rent a car": ["https://ornek.com/istanbul/"]
  },
  "haric": ["hepsinde-cikan-site.com"]
}
```

ya da yalın biçim (hariç listesi olmadan):

```json
{"araç kiralama istanbul": ["https://ornek.com/istanbul/"], "istanbul rent a car": ["https://ornek.com/istanbul/"]}
```

Adresler **sıralı ilk 10 organik sonuç** olmalıdır; reklam, öne çıkan kutu ve soru kutuları alınmaz.

Eşikler: **7-10** ortak adres aynı sayfa · **4-6** aynı küme, ayrı sayfa olabilir · **2-3** komşu, çapraz bağlantı · **0-1** ayrı.

Çıktıyı okuma:
- `olgular.kumeler`: kümeler ve içlerindeki sayfa grupları.
- `olgular.ciftler`: **yalnızca 2 ve üzeri ortak adresi olan çiftler.** 0-1 ortak adresli çiftler "ayrı"dır, listelenmez; sayıları `ayri_cift_sayisi`, toplam çift sayısı `cift_sayisi` içindedir. `ciftler` boşsa hiçbir çift 2 ortak adrese ulaşmamıştır (hesap yapılmıştır).
- `olgular.sinirdaki_ciftler`: 3 ya da 4 ortak adresli çiftler. Sınırdaki çift **kendi bant etiketini korur** (3 → "komşu", 4 → "aynı küme"); `sinirda` işareti yalnızca "bu karar niyete ve `ortak_alan` sayısına bakılarak gözden geçirilmeli" demektir. Emin olunamazsa aynı küme, ayrı sayfa.
- `olgular.sayim_disi_alanlar`: sayım dışı bırakılan alanlardan **girdide gerçekten görülenler**. Ansiklopedi ve video sitesi her zaman sayım dışıdır. İfadelerin %80'inde görülen alanlar yalnızca **en az 5 ifade** verildiğinde otomatik sayım dışı kalır (`otomatik_sayim_disi`); daha az ifadede bu kural çalışmaz, gerekiyorsa `haric` ile elle verilir.
- `uyarilar`: 8'den az sonuç verilen ifadeler (örtüşme düşük çıkabilir).

## Search Console dışa aktarımı

Kullanıcıdan istenecek dosyalar (Search Console → Performans → Dışa aktar → CSV):

| Dosya | Ne için |
|---|---|
| Sorgular (son 3 ay) | Fırsat aralıkları (H01, H02), aday ifadeler (C01) |
| Sayfalar (son 3 ay) | Tıklama oranı düşük sayfalar (H04), sayfa kararı girdileri (G02) |
| Aynı tabloların karşılaştırmalı hâli ya da önceki 3 ay | Zayıflayan sorgu ve sayfalar, teşhis (H05) |
| Sayfalar (son 12 ay) | KALDIR kararı (12 ayda tıklama yok) |
| Sorgu × sayfa tablosu (isteğe bağlı; standart dışa aktarımda yoktur) | Aynı sorguda birden çok sayfa (G03) |

Türkçe ve İngilizce başlıklar, ondalık virgül, yüzde işaretli tıklama oranı, noktalı virgülle ayrılmış dosya okunur. Karşılaştırmalı dışa aktarımda iki dönem aynı dosyadan alınır. İlk dosya olarak Sayfalar tablosu verilirse araç bunu tanır.

`--marka` ile marka adının yazımları verilir (virgülle); marka sorguları fırsat ve fark hesaplarından çıkarılır. Verilmezse çıktı "marka sorguları ayrılmadı" der.

### Çıktıyı okuma

- **Yazım varyantları birleştirilir (C03).** Aynı sorgunun Türkçe karakterli ve karaktersiz yazımları ("seo ajansı" / "seo ajansi") tek satırdır: tıklama ve gösterim toplanır, konum gösterimle ağırlıklı ortalamadır, tıklama oranı toplamdan yeniden hesaplanır. Görünen yazım en çok gösterim alandır; ayrı yazımlar `varyantlar` içindedir. Kaç grubun birleştiği `olgular.sorgular.birlestirilen_yazim_grubu`'ndadır. Dönem karşılaştırması ve sorgu × sayfa tablosu da aynı birleştirmeyle yapılır. Ekli biçimler (*kiralama / kiralık*) araçta birleştirilmez; onları ajan aynı ifade grubuna koyar, sayılarını toplamaz.
- `olgular.sorgular`: `satir` (birleştirme sonrası), `marka_disi_satir`, `toplam_tiklama`, `toplam_gosterim`, `marka_disi_tiklama`, `marka_disi_gosterim`, `marka_filtresi`, `karsilastirmali`.
- `olgular.sayfalar`: `satir`, toplamlar, `gosterim_esigi`.
- `olgular.sorgu_firsatlari`: `baslik_firsatlari` (konum 4-10) ve `icerik_firsatlari` (11-20, `sira_puani` = gösterim × ((21 − konum) / 10), en az 0,1 en çok 1). `esik` en az gösterim eşiğidir (toplam gösterimin on binde ikisi, en az 10, en çok 100).
- `olgular.dusuk_tiklama_orani`: sitenin kendi eğrisine göre beklenenin %60'ından düşük olanlar. Eğri için en az 4 konumda, her birinde en az 5 satır gerekir. `durum` "veri yetersiz" ise kontrol ölçülmemiştir; hazır bir eğriyle doldurulmaz.
- `olgular.sorgu_farki` / `sayfa_farki`: `zayiflayan` (tıklama ≥ %20 düştü; önceki dönemde en az `en_az_onceki_tiklama` = 10 tıklama) ve `teshis`: *konum kaybı* · *tıklama oranı kaybı* · *talep / gösterim kaybı* · *belirsiz*. `yeni`: önceki dönemde olmayanlar. `kaybolan`: önceki dönemde en az 10 tıklama alıp bu dönemde tabloda olmayanlar.
- `olgular.ayni_sorguya_cok_sayfa`: sorgu ≥ 50 gösterim ve marka dışı; en az 2 sayfa, her biri ≥ 10 gösterim ve ≥ %10 pay; en büyük pay ≤ %80.
- `olgular.sayfa_karar_girdileri`: **ön karar**; `sayfa_karar_notu` koşulları yazar. KALDIR için dönemin 12 ay olması, iç bağlantı gelmemesi ve içeriğin kurtarılamaması; BİRLEŞTİR için niyetin aynı olması ayrıca doğrulanır. Araç dosyanın dönemini bilemez; 12 ay olduğunu ajan brife bakarak doğrular.
- `bulgular`: her biri `kontrol` (ör. `H02`), `onem`, `kod`, `mesaj`, `kanit`.
- `olculmeyen`: verisi olmayan kontroller. Raporda "ölçülmedi" diye yazılır.
- `uyarilar`: örn. "dosya 1.000 satır sınırında: tablo kesilmiş olabilir".

Araç çıktısındaki sayılar elle yeniden hesaplanmaz. Tahmini tıklama artışı hiçbir yerde yazılmaz.

## Araçların ölçmediği kontroller

| Kontrol | Yöntem |
|---|---|
| Arama sonuçlarında kim var, hangi sayfa tipi (B01-B03, C05) | "Arama sonucu verisi" bölümü: arama aracıyla Hipotez, kullanıcı aramasıyla Kesin |
| Rakip sayfa haritası (B04), konu boşluğu (B05) | Doğrulanmış rakip listesi varsa: rakip sitemap'i `seo-crew site` ile, başlıklar `seo-crew sayfa` ile |
| Mevsimsellik (C09) | Varsayılan **"ölçülmedi"**: Google Trends sayfası araçla okunamıyor. Çıktıya kullanıcının bakacağı adres yazılır: `https://trends.google.com/trends/explore?geo=TR&q=<ifade>&date=today%2012-m`. Kullanıcı ekran görüntüsü ya da dışa aktarım verirse oradan okunur |
| İndekslenme oranı, 60 günde gösterim (F07) | Search Console; dışa aktarım yoksa "ölçülmedi" |
| Gelen iç bağlantı sayısı (G01) | "Türetilen sayılar" bölümü |
