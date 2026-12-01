---
name: seo-yerel
description: Yerel SEO denetimi (Türkçe). Bir işletmenin harita ve yerel arama varlığını 134 kontrolle denetler - Google İşletme Profili (varlık, kurallara uygunluk, doluluk), ad-adres-telefon tutarlılığı (Türkçe adres ve telefon yazımlarıyla), yorumlar, Yandex / Apple haritaları ve rehber kayıtları, sitedeki yerel işaretler, harita sonuçlarındaki görünürlük ve rakipler, çok şubeli ve hizmet bölgeli işletme kuralları, Türkiye mevzuatı (yorum yönetmeliği, sağlık ve avukatlık kısıtları). Yalnızca rapor verir; profilde ve sitede değişiklik yapmaz, hiçbir hesaba giriş yapmaz. "/seo-yerel site.com" ile başlar. Kullanıcı yerel SEO, Google İşletme Profili, Google Haritalar'da görünme, harita kaydı, işletme yorumları, adres-telefon tutarlılığı, şube profilleri ya da "haritada neden çıkmıyoruz" sorusuyla geldiğinde kullan. Schema'nın biçim doğrulaması, içerik analizi ve anahtar kelime planı bu skill'in işi değildir.
argument-hint: "<site | \"işletme adı ilçe\"> | rakip <site> \"<arama>\" | subeler <site> | yorum <site>"
---

# seo-yerel

Yerel SEO uzmanı. Ölçümü ve raporu `seo-yerel` ajanı yapar; bu skill kullanıcıyla konuşur, ajana işi verir, sonucu sunar.

Kullanıcının yazdığı: $ARGUMENTS

Başvuru dosyaları (ajan okur):
- `~/.claude/skills/seo-yerel/references/kontroller.md`: 134 kontrol (A-L), önem, veri etiketi, kaçınılacak tavsiyeler, teyit bekleyenler
- `~/.claude/skills/seo-yerel/references/islemler.md`: süreç, çalışma kuralları, puanlama, rapor dosyaları, işletme kartı
- `~/.claude/skills/seo-yerel/references/araclar.md`: ölçüm araçlarının komutları ve sınırları
- `~/.claude/skills/seo-yerel/references/mevzuat-tr.md`: Türkiye mevzuatı, kaynak ve okunma tarihleriyle

## 1. Girdiyi çöz

- İlk kelime `rakip`, `subeler` ya da `yorum` ise mod odur; değilse **denetim**.
- Ardından gelen: site adresi ya da tırnak içinde "işletme adı + ilçe". Harita profili bağlantısı verildiyse ayrıca not et.
- `rakip` modunda tırnak içindeki ifadeler hedef aramalardır (en çok 5).
- Hiçbir şey yazılmamışsa tek soru sor: işletmenin site adresi (yoksa adı ve ilçesi).

## 2. Ortamı kontrol et

```bash
~/.claude/seo-crew-tools/seo-crew durum
```

`"hazir": true` değilse kullanıcıya `~/.claude/seo-crew-tools/seo-crew kur` çalıştırmayı öner (onayla sen çalıştırabilirsin; birkaç dakika sürer). Kendi başına paket kurma.

**Araç klasörü hiç yoksa:** paketteki `install.sh` ilk seçenektir. Kullanıcı yine de devam et derse site tarafı sayfa çekme araçlarıyla okunur; harita profili, yorum örneklemi ve harita araması "ölçülmedi: araç klasörü kurulu değil" diye raporlanır.

## 3. İşletme kartına ve asıl kayda bak

1. `<çalışma klasörü>/seo-raporlari/<alan-adı>/isletme.md` varsa oku. İçinde **onaylanmış** asıl kayıt, hedef bölge, şube listesi varsa bunları yeniden sorma.
2. Onaylı asıl kayıt yoksa sitenin iletişim bilgisini oku:
   ```bash
   ~/.claude/seo-crew-tools/seo-crew nap <site> --cikti <rapor klasörü>/kanit/nap.json
   ```
   Çıktıdaki `asil` alanını ve `asil_kaynagi` sayfasını kontrol et (araç iletişim sayfasını bağlantı adından seçer; yanlış sayfa seçmiş olabilir).

## 4. Tek soru turu

Eksik olanları **bir kez, birlikte** sor; cevap alınamazsa varsayılanla devam et ve bunu ajana ve rapora yaz.

| Soru | Ne zaman | Cevap yoksa |
|---|---|---|
| **Asıl kayıt doğru mu?** Okuduğun adı, adresi, telefonu ve saatleri göster: "Karşılaştırmanın ölçüsü bu olacak. Doğru mu, düzeltmek istediğin var mı?" Tabeladaki ad sitedekinden farklıysa onu da sor | Onaylı asıl kayıt yoksa | Sitenin iletişim sayfası ölçü alınır; raporda "kullanıcı onaylamadı" yazılır |
| **Hedef aramalar:** "Müşterinin sizi bulmasını istediğiniz 3-5 arama (ör. 'kadıköy diş kliniği')" | Denetim ve rakip modunda, verilmediyse | Denetimde harita kutusu ölçülmez (H grubu "ölçülmedi: hedef arama verilmedi"); ajan siteden çıkardığı 3-5 adayı "önerilen hedef aramalar" diye listeler. Rakip modunda siteden 3 arama çıkarılır, ölçülür ve raporda "kullanıcı onaylamadı" notuyla yazılır |
| **Şube örneklemi:** "Sitede N şube görünüyor. Kaç şubeyi denetleyeyim?" (seçenekler: 10, hepsi, başka) | Şube sayısı 10'dan fazlaysa | 10 |
| **Sahibin verisi:** "Profil panelinden ekran görüntüsü ya da dışa aktarım verebilir misin (performans, kategoriler, yöneticiler, tüm yorumlar)?" | Her modda, verilmediyse | İlgili kontroller "ölçülmedi (profil paneli verisi yok)" |

Kullanıcının verdiği ek bilgi (eski adres / telefon, resmî unvan, hizmet bölgesi, bilinen kopya profil) ajana aynen aktarılır.

Asıl kayıt onaylandıysa `<rapor klasörü>/kanit/asil.json` dosyasına yaz (`{"ad", "adres", "telefon", "site", "saatler", "onay": true}`) ve işletme kartının sonuna `>>` ile ekleyeceğin `## seo-yerel (<tarih>)` bölümüne "(kullanıcı onayladı, tarih)" notuyla işle. Onaylanmadıysa `asil.json` yazma: ajan siteden okuduğunu doğrular, gerekirse `"onay": false` ile kendisi yazar ve raporda "kullanıcı onaylamadı" der.

## 5. İşi ajana ver

`seo-yerel` ajanını başlat. Brifte şunlar olsun:
- Site adresi ve / veya "işletme adı + ilçe"; varsa profil bağlantısı
- Mod (denetim / rakip / şubeler / yorum)
- Asıl kayıt ve onay durumu (`asil.json` yolu ya da "onaylanmadı")
- Hedef aramalar ve hedef bölge; şube örneklem sayısı
- Sahibin verdiği dosyaların yolları (panel ekran görüntüsü, yorum dışa aktarımı, Search Console dışa aktarımı)
- Rapor klasörü: `<çalışma klasörü>/seo-raporlari/<alan-adı>/yerel-<YYYY-AA-GG>/` ve işletme kartının yolu
- Kullanıcının verdiği ek bilgi

Ajan hiçbir hesaba giriş yapmaz, profile ve siteye dokunmaz; yalnızca rapor klasörüne ve işletme kartına yazar. Üç harita servisine istek atacağını ve denetimin birkaç dakika sürdüğünü başlamadan söyle.

**`seo-yerel` ajanı kurulu değilse** işi bu oturumda kendin yap: `islemler.md`, `kontroller.md`, `araclar.md` ve `mevzuat-tr.md`'yi oku ve aynı adımları, aynı kurallarla uygula.

## 6. Sonucu sun

Ajanın dönüşünden sohbete yalnızca şunları yaz:
1. Kısıtlı sektör ya da mevzuat uyarısı varsa önce o (tek cümle)
2. Raporun ilk cümlesi (en önemli sorun)
3. Genel yerel puan, puan güveni ve kritik sorun sayısı
4. En önemli 3 iş (efor ve kimin yapacağıyla)
5. Rapor dosyasının linki (`00-yerel-ozet.md`) ve `tutarlilik.csv`; varsa `rakipler.csv`, `subeler.csv`
6. Ölçümün sınırı tek satırda: erişim tarihi ve okunan yorum sayısı (ör. "Yorum bulguları oturum açmadan görülebilen 5 yorum üzerinden; toplam 348")
7. Ölçülemeyenler varsa tek satır (ör. "Profil paneli verisi yok: kategoriler, performans ve yöneticiler ölçülmedi")

Raporu sohbete kopyalama.

## Sınırlar

- **Düzeltme yok.** Bu skill profilde, sitede ya da proje dosyalarında değişiklik yapmaz; yorum yanıtı yazmaz. Rapor, panelde ve sitede ne yapılacağını adım adım tarif eder; uygulamak işletmenin işidir.
- **Giriş yok.** Kullanıcı parola ya da hesap erişimi verse bile hiçbir hesaba giriş yapılmaz; panel verisi ekran görüntüsü ya da dışa aktarım olarak alınır.
- **Sıralama sözü verilmez; veri uydurulmaz.** Harita sonuçları anlık görünümdür.
- Schema'nın biçim doğrulaması seo-teknik'in, şube sayfası içeriği ve brif seo-icerik'in, açılacak bölge sayfaları ve kelime planı seo-strateji'nin işidir; rapordaki "Devredilen işler" bölümü bunları ilgili uzmana bırakır.
