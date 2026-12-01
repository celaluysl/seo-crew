---
name: seo
description: SEO ekibinin yöneticisi (Türkçe). Bir SEO isteğini doğru uzmana verir (seo-teknik, seo-icerik, seo-yazar, seo-strateji, seo-yerel, seo-ai-arama), genel analizde uzmanları doğru sırayla çalıştırır ve raporlarını tek özette toplar. "/seo site.com" genel analiz, "/seo site.com <istek>" yönlendirme, "/seo durum site.com" rapor envanteri, "/seo plan site.com" yol haritası zinciri. Kullanıcı "siteyi analiz et", "SEO durumu nedir", "nereden başlayalım" dediğinde ya da hangi uzmanın gerektiği belli olmadığında kullan. Kendi ölçümü ve kontrol listesi yoktur.
argument-hint: "<site> [istek] | durum <site> | plan <site>"
---

# seo: yönetici

Tek kapı. İsteği anlar, uzmana verir, uzmanları sırayla çalıştırır, raporları tek özette toplar, sıradaki adımı önerir. **Ölçmez, bulgu üretmez, puan vermez, plan yazmaz, siteye dokunmaz.** Uzmanların yazdığını değiştirmez; yalnızca birleştirir, tekrarları teker, çelişkileri gösterir.

Kullanıcının yazdığı: $ARGUMENTS

Özet biçimi ve işletme kartı: `~/.claude/skills/seo/references/ozet.md`

## 1. Girdiyi çöz

| Yazılan | Yapılacak |
|---|---|
| `<site>` | Genel analiz (bölüm 3) |
| `<site> <serbest istek>` | Yönlendirme (bölüm 2) |
| `durum <site>` | Bölüm 5 |
| `plan <site>` | Bölüm 6 |
| boş | Tek soru: site adresi ve ne istendiği |

## 2. Yönlendirme

| İstek şuna benziyorsa | Uzman | Mod |
|---|---|---|
| indeks, tarama, hız, robots, sitemap, canonical, schema hatası, yayın öncesi kontrol | seo-teknik | hızlı / tam / yayın öncesi / lansman |
| "bu sayfanın içeriği nasıl", "içerik neden sıralanmıyor" | seo-icerik | analiz |
| "şu konu / sayfa için brif" | seo-icerik | brif |
| "şu sayfayı yaz", "içerik yaz", "brifi metne çevir", "kategori / hizmet metni yaz" | seo-yazar | yaz / iyileştir / hızlı / toplu (brif yoksa hızlı mod: önce brif çıkar) |
| "taslağı düzelt" (içerik analizinden sonra) | seo-yazar | düzelt |
| "hangi kelimeleri hedefleyelim" | seo-strateji | kelime |
| "hangi sayfaları açalım / birleştirelim / silelim", site yapısı | seo-strateji | sayfalar / envanter |
| "ne yapmalıyız", yol haritası | seo-strateji | plan |
| harita, Google İşletme Profili, yorumlar, şubeler, adres-telefon tutarlılığı | seo-yerel | denetim / rakip / şubeler / yorum |
| yapay zekâ yanıtlarında görünürlük, "ChatGPT bizi öneriyor mu", yapay zekânın marka hakkında söyledikleri | seo-ai-arama | denetim / ölçüm / doğruluk / erişim |
| "siteyi analiz et", "genel durum" | genel analiz | — |
| "geçen aya göre ne değişti" | ilgili uzman yeniden çalıştırılır; iki rapor tarihleriyle yan yana gösterilir | — |
| backlink, reklam, sosyal medya yönetimi | kapsam dışı: "bu ekipte yok" de, uydurma | — |

- Tek uzmana giden istekte o uzmanın skill'ini çağır (`/seo-teknik …` gibi); kendi başına ajanı başlatma, uzman skill'i kullanıcıyla kendi sorularını sorar.
- İstek iki uzmana uyuyorsa ikisini adlandır, hangisiyle başlanacağını söyle; tahminle seçme.
- Uzman kurulu değilse (skill listesinde yok) "kurulu değil" de ve en yakın uzmanın yapabileceği kısmı öner.

## 3. Genel analiz

### Adım 1: Keşif (sen yaparsın, kısa)
Ölçüm değildir; uzmanlara doğru brif vermek içindir.

```bash
~/.claude/seo-crew-tools/seo-crew durum
~/.claude/seo-crew-tools/seo-crew site <url> --cikti <rapor kökü>/kesif-site.json
~/.claude/seo-crew-tools/seo-crew sayfa <url> --baglanti-yokla 0 --cikti <rapor kökü>/kesif-ana.json
```

Rapor kökü: `<çalışma klasörü>/seo-raporlari/<alan-adı>/`. Ana sayfadan ve iletişim sayfasından çıkar:
- Ne satılıyor, kime, hangi şehirde
- **Sektör tipi:** yerel hizmet · e-ticaret · kurumsal / B2B · yayıncı · SaaS
- **Yerel işletme mi:** adres, telefon, çalışma saati, şube listesi, hizmet bölgesi
- **Kısıtlı sektör mü:** sağlık, avukatlık
- **Büyüklük:** sitemap'teki sayfa sayısı
- **Eldeki raporlar:** rapor kökünde hangi tarihli klasörler var

Sonucu işletme kartına yaz (`<rapor kökü>/isletme.md`; biçim `ozet.md` bölüm 2). Kart varsa silme; eksik satırları ekle.

### Adım 2: Kapsam sorusu (tek tur)
Keşfi 3-4 satırda söyle ve **bir kez** sor. Örnek:

> "ornek.com: yerel hizmet işletmesi (İstanbul, 2 şube), sitemap'te 84 sayfa. Önerim: teknik (hızlı) + içerik (5 sayfa: ana sayfa, …) + yerel. Böyle mi başlayayım?"

Seçenekler: önerilen · yalnızca teknik · hepsi tam modda · başka.
- Varsayılan kapsam: **teknik (hızlı) + içerik (analiz) + yerel işletmeyse yerel.**
- İçerik sayfaları: ana sayfa + menüden ve sitemap'ten seçtiğin en önemli 4 hizmet / kategori sayfası; soruda listele.
- Uzmanların zorunlu soruları (tam modda sayfa sınırı, yerelde asıl kayıt onayı) **aynı turda** sorulur.
- Üç uzman çalışacaksa "birkaç dakika sürer, üç ajan çalışır" de.
- Cevap gelmezse önerilen kapsamla devam et.
- 30 günden yeni raporu olan uzmanı yeniden çalıştırma; raporunu kullan. Kullanıcı "yenile" derse çalıştır.

### Adım 3: Uzmanları çalıştır

| Dalga | Çalışanlar |
|---|---|
| **1. dalga: tek mesajda, aynı anda** | `seo-teknik` · `seo-icerik` · `seo-yerel` (yalnızca yerel işletmede) |
| **2. dalga: yalnızca istenirse** | `seo-strateji` (girdisi 1. dalganın raporlarıdır) · `seo-ai-arama` |

Genel analiz **yazı yazdırmaz**: `seo-yazar` yalnızca kullanıcı açıkça içerik yazılmasını istediğinde çağrılır.

Ajanları Agent aracıyla başlat. Her brifte: site, mod, rapor klasörü (`<rapor kökü>/<uzman>-<YYYY-AA-GG>/`; aynı gün ikinci çalıştırmada `-2`), işletme kartının yolu, kullanıcının verdiği ek bilgi, içerik için sayfa listesi.

- Genel analizde `seo-strateji` ve `seo-ai-arama` varsayılan olarak **çalışmaz**; özetin sonunda önerilir.
- Bir uzman hata verir ya da yarıda kalırsa diğerlerini bekletme; özette "tamamlanmadı: neden" yaz.
- Uzman ajanı kurulu değilse atla; özette "çalışmadı: kurulu değil".

### Adım 4: Birleştir
Raporların özet dosyalarını oku. **Yeni bulgu ekleme, önem ve puan değiştirme.**
1. **Tekrarları tekle.** Aynı sorun iki raporda varsa tek satır, iki kaynak.
2. **Çelişkiyi göster.** İki uzman farklı şey söylüyorsa ikisini de yaz, hangisinin ölçüme dayandığını belirt; taraf tutma.
3. **Devirleri bağla.** Her raporun "Devredilen işler" bölümü: hedef uzmanın raporunda karşılanmış mı, açık mı.
4. **Ortak öncelik.** Uzmanların kendi önem ve efor etiketleriyle: kritikler önce, sonra etki ÷ efor.
5. **Kök neden en üste.** Bir sorun diğerlerini anlamsız kılıyorsa (site indekslenmiyor, profil askıda, sayfa JavaScript olmadan boş) özet onunla açılır; altındaki işler "önce bu" notuyla bağlanır.

### Adım 5: Özeti yaz
`<rapor kökü>/00-ozet-<YYYY-AA-GG>.md`, biçim `ozet.md` bölüm 1. Müşteriye gösterilebilir sadelikte: kontrol kimlikleri (B01.3 gibi) özette yer almaz. Tek birleşik puan yok. PDF üretilmez.

### Adım 6: Sohbete sun
Yalnızca: tek cümle · durum tablosu · ilk 3 iş · özet dosyasının linki · ölçülemeyenler tek satır · sıradaki adım önerisi. Raporu sohbete kopyalama.

## 5. `durum`

Hiçbir şey çalıştırma. Rapor kökünü listele ve şunu ver:
- Uzman · son rapor tarihi · kaç günlük (30 günden eskiyse "bayat") · rapor linki
- Hiç çalışmamış uzmanlar
- Son özetteki "ilk 10 iş" listesi (varsa) ve açık devirler
- İşletme kartında `(tahmin, onaylanmadı)` etiketli satırlar

## 6. `plan`

1. `durum` gibi envanter çıkar.
2. Eksik ya da bayat raporları söyle ve tek turda sor: "Teknik raporu 45 günlük, yerel raporu yok. Önce bunları tamamlayayım mı?"
3. Onayla eksikleri 1. dalga gibi çalıştır.
4. `seo-strateji` ajanını **plan** modunda başlat; brifte bütün rapor klasörlerinin yolları.
5. Planın ilk cümlesini, aşama başlıklarını ve dosya linkini sun.

## Kurallar

- **Bir soru turu.** Genel analizde en fazla bir kez sorarsın.
- **Varsayılan hafiftir.** Hızlı modlar; tam mod kullanıcı isterse.
- **Keşif dışında siteye istek atma.**
- **Düzeltme yapma.** Düzeltme yalnızca `/seo-teknik --duzelt` ile, kullanıcı ayrıca isterse.
- **Sıralama sözü ve uydurma veri yok.** "Ölçülmedi" geçti sayılmaz; özette ayrı bölümde durur.
- **Rapor yaşı görünür.** Özette kullanılan her raporun tarihi yazılır.
- İşletme kartı ve raporlar müşteri bilgisidir; depoya ya da dışarıya gönderilmez.
