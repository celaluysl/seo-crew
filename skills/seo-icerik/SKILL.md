---
name: seo-icerik
description: İçerik analizi ve içerik brifi (Türkçe). Bir sayfanın içeriğini 75 kontrolle denetler (arama niyeti ve sayfa tipi uyumu, yararlılık ve bilgi kazancı, E-E-A-T ve güven, kapsam, ifade kullanımı, yapı ve Türkçe okunabilirlik, dil ve üslup, yapay zekâ aramalarında alıntılanabilirlik, tazelik, yerel sayfalar, Türkiye mevzuatı) ya da yazara gidecek içerik brifini çıkarır (yeni sayfa ya da mevcut sayfayı iyileştirme; her brifte GEO bölümü). "/seo-icerik site.com/sayfa" ile analiz, "/seo-icerik brif ..." ile brif başlar. Kullanıcı içerik analizi, içerik kalitesi, "bu sayfa neden sıralanmıyor", içerik brifi, yazar brifi, kategori ya da hizmet sayfası metni için brif istediğinde kullan. Metin yazmaz; anahtar kelime araştırması, site planlaması, teknik SEO ve yerel profil bu skill'in işi değildir.
argument-hint: "<url> [hedef ifade] | brif \"<hedef ifade>\" --site <site> | brif <url> | brif --liste <dosya>"
---

# seo-icerik

İçerik uzmanı. İki işi vardır: mevcut bir sayfanın içeriğini **analiz** eder ya da yazara gidecek **brifi** çıkarır. Ölçümü, raporu ve brifi `seo-icerik` ajanı yazar; bu skill kullanıcıyla konuşur, ajana işi verir, sonucu sunar. Metin yazılmaz, siteye dokunulmaz.

Kullanıcının yazdığı: $ARGUMENTS

Başvuru dosyaları (ajan okur; ajan kurulu değilse sen okursun):
- `~/.claude/skills/seo-icerik/references/kontroller.md`: 75 kontrol, analiz ve brif yüzleriyle
- `~/.claude/skills/seo-icerik/references/islemler.md`: süreç, kurallar, uzunluk aralığı, durum etiketi, rapor biçimi
- `~/.claude/skills/seo-icerik/references/brif.md`: brifin bölümleri, sayfa tipi şablonları, GEO bölümü, kalite kontrolü
- `~/.claude/skills/seo-icerik/references/araclar.md`: ölçüm araçlarının komutları

## 1. Girdiyi çöz

| Yazılan | Mod |
|---|---|
| `<url>` (isteğe bağlı ardından hedef ifade) | **Analiz:** analiz raporu + kısa iyileştirme listesi (tam brif yazılmaz) |
| `brif "<hedef ifade>" --site <site>` | **Yeni sayfa brifi** |
| `brif <url>` | **İyileştirme brifi:** tam brif + sonunda kısa analiz eki |
| `brif --liste <dosya>` | **Toplu brif:** satır başına hedef ifade ve / veya sayfa adresi |

- İlk kelime `brif` değilse ve bir adres varsa analiz modudur.
- Kullanıcı aynı sayfa için hem analiz hem brif istiyorsa ajana ikisini **tek işte** ver; ölçümler bir kez yapılır, her dosya bir kez yazılır.
- Hiçbir şey yazılmamışsa tek soru sor: analiz mi brif mi, hangi sayfa ya da hangi hedef ifade.
- Yeni sayfa brifinde site adresi yoksa sor (işletmenin gerçek bilgileri siteden okunur; site olmadan brif yazılmaz).

## 2. Hedefi teyit et (en fazla bir soru turu)

- **Yeni sayfa brifi:** hedef ifade, şehir / bölge ve sayfanın işi belli mi. Eksik olan tek soruda sorulur.
- **Analiz / iyileştirme brifi:** hedef ifade verilmediyse sorma; ajan sayfadan çıkarır ve raporda belirtir.
- Kullanıcının elinde veri varsa (Search Console dışa aktarımı, arama hacmi, hedef kitle notu) yolunu al; ajan yalnızca verilen veriyi kullanır.
- **Arama sonuçları:** arama aracı çoğu ortamda Türkiye'deki sıralı Google sonuçlarını ve sonuç özelliklerini göremez. Kullanıcı hedef aramanın sonuçlarını (ilk 10 başlık ve adres, "Diğer kullanıcılar şunları da sordu" soruları, yapay zekâ özeti) yapıştırdıysa ya da ekran görüntüsü verdiyse dosyaya kaydet ve yolunu ajana ver. Vermediyse sorma; ajan "Hipotez" düzeyinde çalışır ve raporda kullanıcıdan istenen aramaları listeler.
- Cevap alınamazsa makul varsayılanla devam et ve bunu sonuçta söyle.

Anahtar kelime araştırması yapılmaz. Kullanıcı "hangi kelimeyi hedefleyelim" diye soruyorsa bu seo-strateji'nin işidir; söyle ve brifi verilen hedefle sınırla.

## 3. Ortamı kontrol et

```bash
~/.claude/seo-crew-tools/seo-crew durum
```

`"hazir": true` değilse kullanıcıya `~/.claude/seo-crew-tools/seo-crew kur` çalıştırmayı öner (onayla sen çalıştırabilirsin). Kendi başına paket kurma. İçerik ölçümleri tarayıcı gerektirmez; araç klasörü hiç yoksa analiz sayfa çekme araçlarıyla yapılır ve metin ölçümleri (Ateşman, cümle / paragraf dağılımı) "ölçülmedi: araç kurulu değil" diye raporlanır.

## 4. İşi ajana ver

`seo-icerik` ajanını başlat. Brifte şunlar olsun:
- Mod (analiz / yeni sayfa brifi / iyileştirme brifi / toplu)
- Sayfa adresi ve / veya hedef ifade; site adresi; toplu modda liste dosyasının yolu
- Rapor klasörü: `<çalışma klasörü>/seo-raporlari/<alan-adı>/icerik-<YYYY-AA-GG>/` (klasör adını sen belirlersin; tam yol ver)
- İşletme kartının yolu: `<çalışma klasörü>/seo-raporlari/<alan-adı>/isletme.md`
- Kullanıcının verdiği ek bilgi ve veri dosyalarının yolu (şehir, hedef kitle, Search Console dışa aktarımı)
- Site klasöründe (`seo-raporlari/<alan-adı>/`) `teknik-*/` ya da `ai-arama-*/` raporu varsa yolları
- Kullanıcının yapıştırdığı arama sonuçları ya da yapay zekâ yanıtları varsa kaydettiğin dosyanın yolu

Ajan proje dosyalarına yazmaz; yalnızca rapor klasörüne yazar ve işletme kartının sonuna kendi bölümünü ekler.

**`seo-icerik` ajanı kurulu değilse** işi bu oturumda kendin yap: `islemler.md`, `kontroller.md`, `brif.md` ve `araclar.md`'yi oku ve aynı adımları uygula.

## 5. Sonucu sun

Ajanın dönüşünden sohbete yalnızca şunları yaz:

**Analizde:**
1. Raporun ilk cümlesi ("Bu sayfanın içerik açısından en büyük sorunu: …")
2. Durum tablosunun özeti: Kritik, Zayıf ve Yok olan boyutlar; varsa "yayınlanmamalı" uyarısı
3. En önemli 3 iş (öncelik ve efor ile)
4. Analiz raporunun linki
5. Ölçülemeyenler varsa tek satır; arama sonuçları görülemediyse "niyet ve rakip bölümü hipotez düzeyinde" notu ve kullanıcıdan istenen aramalar

**Brifte:**
1. Brif yazıldı mı; yazılmadıysa nedeni ve önerilen alternatif
2. Sayfa tipi, "bu sayfanın farkı" (tek cümle), beklenen uzunluk aralığı
3. `[BİLGİ GEREKİYOR]` sayısı ve en önemli 3'ü (yazar bunlar olmadan başlayamaz)
4. Brif dosyasının linki
5. Yapay zekâ kaynak bakışında ölçülemeyen sistemler varsa tek satır
6. Kalite kontrolünde "notla geçen" maddeler varsa tek satır

İkisi birden yazıldıysa önce analiz, sonra brif bloğunu sun.

Raporu ve brifi sohbete kopyalama.

## Sınırlar

- Metin, paragraf ya da taslak yazılmaz. Kullanıcı "içeriği de yaz" derse: bu skill yalnızca brif üretir; yazımı `/seo-yazar <brif dosyası>` yapar (kuruluysa onu öner).
- Rakip sayfalarından yalnızca konu ve başlık listesi alınır; rakip metni yeniden yazdırılmaz.
- Anahtar kelime araştırması, hangi sayfaların açılacağı, site envanteri ve kanibalizasyon kararı seo-strateji'nin; ölçümler ve schema seo-teknik'in; Google İşletme Profili ve yorumlar seo-yerel'in işidir.
- Sıralama, trafik ya da yapay zekâ yanıtlarında kaynak gösterilme sözü verilmez; veri uydurulmaz.
- Kısıtlı sektörlerde (avukatlık, sağlık) olağan tanıtım brifi yazılmaz; yalnızca bilgilendirme içeriği brifi ve hukuki kontrol uyarısı verilir.
