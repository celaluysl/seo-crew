# seo-ai-arama: Araçlar

Güncellendi: 2026-12-01

Ölçüm araçları `~/.claude/seo-crew-tools/` altındadır. Bu belgede `seo-crew` diye yazılan komut şudur:

```bash
~/.claude/seo-crew-tools/seo-crew
```

Kurulum / onarım: `seo-crew kur` · Durum: `seo-crew durum`. `yz-erisim`, `yz-olgu`, `yz-etiket` ve `yz-ozet` tarayıcı gerektirmez; `yz-sor` ve `tarayici` Chromium ister. Göreli `--cikti` / `--klasor` yolları komutun çalıştığı klasöre göredir: komutları **rapor klasöründen** çalıştır ya da tam yol ver. Her komut JSON üretir; `--cikti dosya.json` ile dosyaya yazılır ve ekrana yalnızca özet düşer.

## Komutlar

| Komut | Ne yapar |
|---|---|
| `seo-crew yz-erisim <site> [<url> …] --cikti kanit/erisim.json` | **Motor başına erişim kararı** (B grubu ve C'nin açık kısmı): robots.txt'i okur; her satıcının botlarını üç işe ayrı ayrı değerlendirir (arama dizini / model eğitimi / kullanıcı isteğiyle çekme); "hepsini yasakla, şunlara izin ver" kalıbını, `*` grubundaki kuralların adlı gruplara ulaşmamasını, bot adı yazım hatalarını, `YandexAdditional` engelini, Google-Extended → Gemini sonucunu bulur. Verilen adreslerde `noindex`, `nosnippet`, `max-snippet`, `data-nosnippet` ve ham HTML'deki ana içerik kelime sayısına bakar; 50 kelimenin altındaki sayfayı "ince" diye not eder (karar değişmez). `--js-bagimli <url>` (yinelenebilir): render ölçümüyle JavaScript'e bağlı olduğu **ölçülmüş** adresler; yalnızca bunlar JavaScript çalıştırmayan botların kararını "kısmen"e çeker (ana sayfa ya da sayfaların yarısından fazlası bağımlıysa). `--render-olculdu`: render ölçüldü, bağımlı sayfa çıkmadı. Adres verilmezse yalnızca ana sayfa |
| `seo-crew yz-olgu <url> [<url> …] --olgu "<değer>" [--olgu …] --cikti kanit/olgular.json` | **Bilgi kartındaki olgular sitede mi** (D01, D02, D04) ve **`sameAs` bağlantıları** (E04): her sayfanın ham HTML'indeki ana metni (`ana_metin`), olgu başına hangi sayfada geçtiğini (kısa alıntıyla), yapılandırılmış verideki işletme kimliğini (`schema_kimligi`) ve bütün `sameAs` adreslerini durum koduyla verir |
| `seo-crew yz-sor <motor> "<soru>" --tekrar 3 --klasor kanit/ --soru-no S1 --tur markasiz --cikti kanit/S1-<motor>.json` | **Bir motora giriş yapmadan soru sorar.** Motorlar: `chatgpt`, `gemini`, `perplexity`, `google-mod`, `google-ozet`. Her deneme temiz oturumdur. Yanıt metnini, tam sayfa ekran görüntüsünü, kaynak adreslerini (`kaynaklar`) ve yanıt içi bağlantıları (`yanit_baglantilari`) kaydeder. Giriş, kayıt ya da bot denetimi çıkarsa, yanıt bitmeden kesilirse ya da motor hata verirse deneme "okunamadı" döner; denetim aşılmaz. `--olcum olcum.csv --marka kanit/marka.json` verilirse denemeler etiketlenip ölçüme eklenir (önerilen). Aynı motora istekler arasında araç kendisi en az 20 saniye bekler; motorlar sırayla çalıştırılır |
| `seo-crew yz-etiket <olcum.csv> --marka kanit/marka.json --motor <motor> --soru "<soru>" --yanit <dosya> [--kaynak <dosya>] --soru-no S1 --tur markasiz --deneme 1 --yol tarayıcı` | **Kayıtlı yanıtı etiketleme:** elle toplanmış bir yanıtı (ana oturumdaki tarayıcı ya da kullanıcı) etiketleyip ölçüme ekler. `--kaynak` dosyasında satır başına bir adres; verilmezse yanıt metnindeki adresler alınır. Yanıt alınamadıysa `--durum okunamadı` ya da `--durum "yanıt çıkmadı"` ve `--not "<neden>"`. Arama yapılıp yapılmadığı biliniyorsa `--arama evet` / `--arama hayır` (verilmezse "bilinmiyor") |
| `seo-crew yz-ozet <olcum.csv> --marka kanit/marka.json --kaynaklar kaynaklar.csv --cikti kanit/ozet.json` | **Denemeleri tablolara toplar:** soru × motor tablosu, motor başına oran, rakip karşılaştırması, kaynak gösterilen sayfalarımız, en çok gösterilen siteler, sahiplik haritası, yanıt çıkmayan sorular; `kaynaklar.csv` dosyasını yazar. `--yeniden-etiketle`: önce kayıtlı yanıt dosyalarını güncel `marka.json` ile yeniden tarar ve `olcum.csv`'yi günceller (rakipler yanıtlardan sonra belirlendiğinde ya da marka adı listesi değiştiğinde) |
| `seo-crew robots <url> <yol> …` | Verilen yollar için bot × yol tablosu ve eşleşen kural (ayrıntı gerektiğinde) |
| `seo-crew sayfa <url> --baglanti-yokla 0` | Tek sayfanın etiketleri, başlıkları, schema tipleri ve kelime sayıları (metnin kendisini vermez; metin için `yz-olgu` ya da `metin`) |
| `seo-crew metin <url>` | Ana içeriğin başlık ağacı, ilk paragrafı ve ölçüleri (D03 tanım cümlesi, E05 için) |
| `seo-crew tarayici <url> --cikti kanit/render-<sayfa>.json` | Ham / render farkı (B16): içerik JavaScript'e bağlıysa `icerik_js_bagimli` bulgusu. Yalnızca ince çıkan sayfalarda ve seo-teknik raporu ölçmediyse çalıştırılır |

## Marka dosyası (`kanit/marka.json`)

```json
{
  "marka": {
    "ad": "Örnek Oto",
    "adlar": ["Örnek Oto", "Örnek Otomotiv", "ornekoto"],
    "alanlar": ["ornek.com"]
  },
  "rakipler": [
    { "ad": "Rakip A", "adlar": ["Rakip A"], "alanlar": ["rakip-a.com"] },
    { "ad": "Rakip B", "adlar": ["Rakip B", "RakipB"], "alanlar": [] }
  ]
}
```

- `adlar`: markanın bütün yazımları (tam ad, kısa ad, eski ad). Ekli biçimler ("Örnek Oto'nun", "Örnek Otoda"), büyük-küçük harf (İ/ı dahil) ve Türkçe karaktersiz yazım kendiliğinden eşleşir; ayrıca yazılmaz.
- `alanlar`: markaya ait alan adları. Alt alan adları (`blog.ornek.com`) aynı site sayılır.
- Dosya yerine kısa yol: `--marka "Örnek Oto" --alan ornek.com --rakip "Rakip A=rakip-a.com" --rakip "Rakip B"`.

## Çıktıyı okuma

**`yz-erisim`**
- `motorlar`: her motor için `karar` (açık / kapalı / kısmen / bilinmiyor), `neden`, `kontrol` (B01-B08) ve `notlar`.
- `saticilar`: satıcı × iş tablosu; her bot için durum, uyduğu grup ve engelleyen kural.
- `bulgular`: `kontrol`, `onem` (kritik / yuksek / orta / dusuk / bilgi), `kod`, `mesaj`, `kanit`.
- `sayfalar`: adres başına `noindex`, `nosnippet`, `max_snippet`, `data_nosnippet_ogesi`, `ham_ana_kelime`, `ince`, `js_bagimli` (bilinmiyor / ölçüldü) ve `sonuc`.
- İnce sayfa (`sayfa_ince`, B16, orta) motor kararını değiştirmez; motorun `notlar` alanına "JavaScript bağımlılığı bilinmiyor" diye düşer. Karar yalnızca `--js-bagimli` ile verilen ölçülmüş bağımlılıkla "kısmen" olur.
- `olculmeyen`: aracın bakmadığı kontroller: B14 (CDN / güvenlik duvarı), B15, C02 (Search Console denetimi), B06 (Bing dizini), B07 (Yandex dizini) ve render verilmediyse B16. Raporda "ölçülmedi" yazılır.
- robots.txt okunamadıysa (5xx, 401 / 403, 429, HTML döndü) kararlar "kapalı" ya da "bilinmiyor" olur ve nedeni `olgular.robots.neden` içindedir.

**`yz-sor`**
- `denemeler`: her biri `durum` (`okundu` · `okunamadı` · `yanıt çıkmadı`), `yanit`, `kaynaklar`, `yanit_baglantilari`, `kaynak_adlari`, `kaynak_paneli` (okundu / yok / okunamadı), `arama_izi`, `aramasiz`, `yanit_dosyasi`, `ekran`, `not`.
- `olculmeyen`: motor ve neden (ör. "giriş / kayıt isteniyor", "bot denetimi: …"). Bu motor o çalıştırmada yeniden denenmez.
- `kaynaklar`: yalnızca motorun kaynak olarak gösterdiği adresler (ChatGPT'de yanıtın işlem menüsündeki "Kaynakları görüntüle" penceresi, Gemini'de kaynak çipleri). `yanit_baglantilari`: yanıt içindeki diğer bağlantılar; kaynak sayılmaz. `not` her birinden kaç adres geldiğini yazar.
- `kaynak_paneli = okunamadı` ise `not` "kaynak paneli okunamadı: ekran görüntüsünden doğrula" der ve satır `elle_dogrula` olur. `yok` ise motor o yanıtta kaynak göstermemiştir (harita kartlı yerel yanıtlarda olağandır).
- Yanıt metni dosyaya arayüz satırları (oturum açma çağrıları, harita düğmeleri, alt bilgi) ayıklanarak yazılır. Ekran görüntüsü tam sayfadır.
- `olgular.ara_sn`: aynı motora iki istek arasında aracın beklediği süre (20 sn).
- Araç motorun yaptığı arama sorgularını okuyamaz; `sorgular` boş gelir.

**`olcum.csv` sütunları:** tarih · motor · dil · ülke · soru_no · soru_turu (`markasiz` / `karsilastirma` / `bilgi` / `markali`) · soru · deneme · yol (`araç` / `tarayıcı` / `kullanıcı`) · etiket · kaynak_gosterildi · anildi · baglantili (marka yalnızca yanıt içi bağlantıyla geçiyor) · konum · kaynak_sirasi · aramasiz (`evet` / `hayır` / `bilinmiyor`) · arama_izi · elle_dogrula · anildi_kaynak_baskasi · rakipler · kaynak_sayfalari · kaynaklar · yanit_baglantilari · sorgular · yanit_dosyasi · ekran (ikisi de `olcum.csv`'nin klasörüne göreli) · not

**`kaynaklar.csv` sütunları:** site · sayfa · kac_kez · soru_sayisi · motorlar · kimin (`marka` / rakibin adı / boş = üçüncü taraf) · tur (elle) · marka_aniliyor (elle)

**`yz-ozet`**
- `gorunurluk`: motor başına `oran` ("4/18"; **yalnızca markasız ve karşılaştırma soruları**, H02), `bilgi_sorulari` ve `markali_sorular` (ayrı oranlar), `kaynak`, `anildi`, `baglantili_anilma`, `olculmeyen`, `aramasiz`, `arama_bilinmiyor`. Okunamayan / yanıt çıkmayan denemeler hiçbir orana girmez. Yüzde verilmez.
- `rakip_notu`: rakip verilmediyse H03'ün ölçülmediğini söyler. `yanit_icinde_baglantisi_verilen_siteler`: yanıtlarda bağlantısı verilen siteler (rakip adayları; kaynak değil).
- `soru_motor_tablosu`, `rakip_karsilastirmasi`, `sayfalarimiz`, `en_cok_gosterilen_siteler`, `anildi_kaynak_baskasi`, `sahiplik_haritasi` (bizde ≥ 2/3 · çekişmeli > 0 · yokuz = 0), `yanit_cikmayanlar`, `elle_dogrulanacak`.

## Araçların ölçmediği kontroller

| Kontrol | Yöntem |
|---|---|
| Bing / Yandex dizin durumu (B06, B07) | Kesin veri sahibin panelindedir. Ajanın arama aracı Türkiye konumlu değildir ve `site:` sayımı vermez: sonuç açıkça ilgili değilse "ölçülmedi" |
| CDN / güvenlik duvarı (B14) | Sahibin paneli ya da sunucu kayıtları; yoksa "ölçülmedi" |
| Search Console denetimi (C02) | Sahibin ekran görüntüsü; yoksa "ölçülmedi" |
| Bilgi kartındaki olgular sitede mi (D01-D04) | `seo-crew yz-olgu <sayfalar> --olgu "<değer>" …`: olgu ham HTML'deki ana metinde geçiyorsa `bulundu`; geçmiyorsa D01 bulgusu. D02 (JavaScript / görsel / sekme) için ince sayfada `seo-crew tarayici`. D03 için `seo-crew metin <url>` çıktısındaki `ilk_paragraf` ve `yz-olgu` çıktısındaki `ana_metin`. D04 için aynı olgunun farklı değerleri ayrı `--olgu` olarak aranır |
| Marka araması, bilgi paneli (E02) | Ajanın arama aracı bilgi panelini göstermez: "ölçülmedi"; kullanıcı ekran görüntüsü verirse ondan |
| Vikiveri / Vikipedi kaydı (E03) | Açık arama uçları: `https://www.wikidata.org/w/api.php?action=wbsearchentities&search=<ad>&language=tr&format=json` ve `https://tr.wikipedia.org/w/api.php?action=opensearch&search=<ad>&format=json` |
| `sameAs` bağlantıları (E04) | `seo-crew yz-olgu <ana sayfa> <hakkımızda>` çıktısındaki `sameas` listesi: adres, durum kodu, yönlendirme. Sosyal ağlar otomatik isteği sık reddeder; 4xx "bozuk" diye yazılmaz, "elle doğrula" diye yazılır |
| Site dışı kaynak envanteri (F01) | `"marka" -site:alan-adi` araması. Arama aracı Türkiye konumlu olmadığından çoğu zaman eksik döner: bulunanlar "kısmen ölçüldü" diye yazılır, sonuç çıkmaması "kayıt yok" sayılmaz. Asıl kaynak, ölçümde motorların gösterdiği sayfalardır (F03) |
| Kaynak gösterilen sayfaları açma (F03, F04) | Sayfa çekme aracı ya da `curl -sL <adres>`; yalnızca okuma |
| Sahibin verisi (J) | Verilen dışa aktarım dosyaları okunur; araç yok |

## Yerel / test sunucusu

Araçlar `localhost` ve özel IP'lere istek atmaz. Bu uzman yalnızca yayındaki siteyle çalışır.
