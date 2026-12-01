---
name: seo-yazar
description: İçerik yazarı (Türkçe). İçerik brifini yayına aday bir taslağa çevirir - hizmet sayfası, kategori metni, blog / rehber yazısı, bölge sayfası, ana sayfa / kurumsal sayfa. 125 kuralla çalışır (bilgi ve kaynak, yapı, açılış, Türkçe üslup ve yazım, başlık / liste / tablo, title ve description, iç bağlantı, Türkiye mevzuatı, öz denetim). Bilgi uydurmaz; yalnızca brifte, kaynak dosyasında ve sitede yazanı kullanır, eksiği [BİLGİ GEREKİYOR] diye bırakır. Beş mod - yaz, iyilestir, duzelt, hizli (hedef ifade + kaynak adres verilir; önce brif çıkar, sonra yazılır), toplu. "/seo-yazar <brif dosyası>" ile başlar. Kullanıcı "içeriği yaz", "bu brifi yazıya çevir", "kategori metni yaz", "hizmet sayfası metni", "blog yazısı yaz", "taslağı düzelt" dediğinde kullan. Brif çıkarmaz (seo-icerik), konu seçmez (seo-strateji), siteye yazmaz, yayınlamaz.
argument-hint: "<brif.md> | iyilestir <brif.md> | duzelt <taslak.html> <analiz.md> | hizli \"<hedef ifade>\" <kaynak adres> [--site <site>] | hizli <liste> | toplu <brif klasörü>"
---

# seo-yazar

İçerik yazarı. Brifi metne çevirir. Taslağı `seo-yazar` ajanı yazar; bu skill kullanıcıyla konuşur, eksik çekirdek bilgiyi sorar, gerekirse önce brifi çıkarttırır, ajana işi verir, sonucu sunar. Siteye yazılmaz, hiçbir şey yayınlanmaz.

Kullanıcının yazdığı: $ARGUMENTS

Başvuru dosyaları (ajan okur; ajan kurulu değilse sen okursun):
- `~/.claude/skills/seo-yazar/references/kurallar.md`: 125 kural, modlar, değişmez kurallar
- `~/.claude/skills/seo-yazar/references/islemler.md`: mod mod süreç, öz denetim, teslim dosyalarının biçimi
- `~/.claude/skills/seo-yazar/references/uslup-tr.md`: Türkçe üslup ve yazım; iyi / kötü örnekler, ifade listeleri
- `~/.claude/skills/seo-yazar/references/araclar.md`: ölçüm ve denetim komutları

## 1. Girdiyi çöz

| Yazılan | Mod |
|---|---|
| `<brif.md>` | **Yaz:** briften taslak |
| `iyilestir <brif.md>` | **İyileştir:** iyileştirme brifinden yeni taslak + eski → yeni listesi |
| `duzelt <taslak.html> <analiz raporu>` | **Düzelt:** yalnızca bulguların gösterdiği yerler değişir |
| `hizli "<hedef ifade>" <kaynak adres> [--site <site>]` | **Hızlı:** önce brif, sonra taslak (bölüm 4) |
| `hizli <liste dosyası>` | **Hızlı, liste:** satır başına `hedef ifade ; kaynak adres` |
| `toplu <brif klasörü>` | **Toplu:** önce örnek sayfa, onaydan sonra kalanlar (bölüm 5) |

- Brif dosyası verilmedi ama kullanıcı "şunu yaz" dediyse: site klasöründe (`seo-raporlari/<alan-adı>/icerik-*/brif-*.md`) uygun brif var mı bak. Varsa hangisini kullanacağını söyle ve devam et. Yoksa **yazma**: "önce brif gerekli" de ve hızlı modu ya da `/seo-icerik brif …` komutunu öner.
- Brifin türü "iyileştirme" ise ve kullanıcı mod yazmadıysa iyileştir modudur.
- Hiçbir şey yazılmamışsa tek soru sor: hangi brif, ya da hangi hedef ifade ve hangi site.

## 2. Brifi oku ve eşiği uygula (en fazla bir soru turu)

Brifi sen de oku; ajana vermeden önce şunlara bak:

1. **Yazılmaması gereken brif:** brifte "yayınlanmamalı" uyarısı ya da "brif yazılmamalıydı" notu varsa ajanı başlatma; nedeni kullanıcıya aktar.
2. **"Bu sayfanın farkı"** boşsa ya da yalnızca "daha ayrıntılı / kapsamlı" diyorsa brifi geri gönder (içerik uzmanına).
3. **Kısıtlı sektör:** avukat / hukuk bürosu için tanıtım metni yazılmaz; sağlıkta yalnızca bilgilendirme yazılır. Kullanıcıya baştan söyle.
4. **Çekirdek bilgi eşiği:** sayfa tipinin çekirdek bilgisi brifte, kaynak dosyasında ve sitede yoksa **tek turda** sor:
   - Hizmet sayfası: hizmetin ne olduğu ve hizmet bölgesi
   - Kategori metni: ürün grubu (bu kategoride ne satılıyor)
   - Bölge sayfası: gerçek adres ya da o bölgeye hizmet verildiğinin kanıtı
   - Ana sayfa / kurumsal: işletmenin ne yaptığı ve nerede olduğu
   - Blog / rehber: sorunun yanıtını taşıyan kaynak (brifte ya da kaynak dosyasında)
5. Diğer eksikleri (fiyat, referans, yorum, ekip, süre) **sorma**: ajan `[BİLGİ GEREKİYOR: …]` ile yazar ve taslak "yayına hazır değil" etiketi alır. Kullanıcı kendiliğinden bilgi ya da kaynak dosyası verdiyse dosyaya kaydet ve yolunu ajana ver.
6. Cevap gelmezse: çekirdek bilgi yoksa yazım başlamaz; bunu söyle ve dur.

Soruyu **sen** sorarsın; ajan soramaz. Ajan çekirdek bilgiyi yine bulamazsa "çekirdek bilgi eksik" diye döner: o zaman eksik bilgiyi kullanıcıya aktar, yeniden başlatma.

## 3. Ortamı kontrol et

```bash
~/.claude/seo-crew-tools/seo-crew durum
```

`"hazir": true` değilse kullanıcıya `~/.claude/seo-crew-tools/seo-crew kur` çalıştırmayı öner (onayla sen çalıştırabilirsin). Kendi başına paket kurma. Yazım tarayıcı gerektirmez. Araç klasörü hiç yoksa taslak yine yazılır, ama öz denetimin araç adımları "ölçülmedi: araç kurulu değil" diye notlara düşer ve taslak **en fazla "yayına hazır değil"** etiketi alır.

## 4. Hızlı mod

Bir ajan başka ajan başlatamaz; zinciri **sen** kurarsın.

1. Girdiyi çöz: hedef ifade + kaynak adres. Site adresi `--site` ile verilmediyse: kaynak adres müşterinin kendi sayfasıysa site odur; değilse **site adresini sor** (işletmenin gerçek bilgileri siteden okunur; site olmadan brif de taslak da yazılmaz).
2. Kaynak adresin kime ait olduğunu belirle:
   - **Müşterinin kendi sayfası** → `seo-icerik` ajanını **iyileştirme brifi** modunda başlat.
   - **Rakip ya da örnek sayfa** → `seo-icerik` ajanını **yeni sayfa brifi** modunda başlat; brifine şunu yaz: "kaynak adres yalnızca konu ve başlık fikri içindir; cümlesi, paragrafı ve verisi alınmaz".
3. Brif dönünce bölüm 2'yi uygula (eşik, kısıtlı sektör, ön koşullar). Brif "yazılmadı" döndüyse dur ve nedeni aktar.
4. `seo-yazar` ajanını **yaz** (ya da **iyileştir**) modunda başlat.
5. Sonuçta brifin ve taslağın linkini birlikte sun.

**Liste dosyası:** satır başına `hedef ifade ; kaynak adres` (CSV ya da düz metin; `#` ile başlayan satır yorumdur). Her satır ayrı brif ve ayrı taslaktır. Aynı sayfa tipinde 3 ve üzeri satır varsa bölüm 5'teki toplu kurallar geçerlidir: önce ilk satırın taslağı, onay, sonra kalanlar. Bir çalıştırmada en çok 10 satır; fazlasını söyle ve kalanını sonraki çalıştırmaya bırak.

`seo-icerik` skill'i ya da ajanı kurulu değilse hızlı mod çalışmaz: "brif uzmanı kurulu değil" de.

## 5. Toplu mod

1. Klasördeki brifleri listele; sayfa tipine göre grupla. Bir çalıştırmada en çok 10 sayfa.
2. Ajanı **yalnızca ilk brif** için başlat (örnek sayfa).
3. Örnek taslağı sun ve **dur**: "Örnek sayfa hazır. Onaylarsan kalan N sayfayı aynı kalıpla yazacağım." Onay gelmeden devam etme.
4. Onaydan sonra ajanı kalan brifler için başlat; brifine örnek taslağın yolunu ve kullanıcının düzeltme notlarını ekle.
5. Sonuçta `00-toplu-durum.md` linkini ve "önce bunlara bakın" üç sayfayı sun.

## 6. İşi ajana ver

`seo-yazar` ajanını başlat. Brifte şunlar olsun:
- Mod (yaz / iyileştir / düzelt / toplu-örnek / toplu-kalan)
- Brif dosyasının tam yolu (toplu modda liste); düzelt modunda taslağın ve analiz raporunun yolları
- Site adresi
- Çıktı klasörü: `<çalışma klasörü>/seo-raporlari/<alan-adı>/yazi-<YYYY-AA-GG>/` (klasör adını sen belirlersin; aynı gün ikinci çalıştırmada `-2` eklersin; tam yol ver)
- İşletme kartının yolu: `<çalışma klasörü>/seo-raporlari/<alan-adı>/isletme.md`
- Varsa kaynak dosyasının yolu ve kullanıcının bu turda verdiği bilgiler (kaydettiğin dosyanın yolu)
- Site klasöründe `teknik-*/kanit/site.json` ya da benzeri bir adres listesi varsa yolu (bağlantı hedeflerini doğrulamak için)
- Brifte ya da işletme kartında geçen mahalle, semt ve ilçe adları (ajan bunları ek uyumu denetimi için araca `--yer-adi` ile verir)
- Düzelt modunda kaçıncı tur olduğu (1 ya da 2)

Ajan proje dosyalarına ve siteye yazmaz; yalnızca çıktı klasörüne yazar ve işletme kartının sonuna kendi bölümünü ekler.

**`seo-yazar` ajanı kurulu değilse** işi bu oturumda kendin yap: `islemler.md`, `kurallar.md`, `uslup-tr.md` ve `araclar.md`'yi oku ve aynı adımları uygula.

## 7. Sonucu sun

Ajanın dönüşünden sohbete yalnızca şunları yaz:
1. **Durum:** yayına hazır / yayına hazır değil / yayınlanmamalı (ve nedeni tek cümle)
2. Taslağın linki; üst bilgi ve notlar dosyalarının linki
3. Seçilen title ve description
4. Açık soru sayısı (işletmeye sorulacak ayrı sorular), açık yer tutucu sayısı (metindeki işaretler) ve en önemli 3 soru
4b. Ajan "sitede çelişen bilgi" bildirdiyse tek satır: hangi bilgi, hangi iki sayfada
5. Brifte sapma varsa tek satır (hangi başlık çıkarıldı / eklendi, neden)
6. Öz denetimde ölçülemeyen varsa tek satır
7. İyileştir ve düzelt modunda değişiklik dosyasının linki

Taslağı sohbete kopyalama.

## 8. Denetim ve düzeltme turu

Teslimden sonra **bir kez** öner: "Taslağı içerik denetimine göndereyim mi? (`/seo-icerik <taslak dosyası>`)". Yazar kendi taslağını denetlemiş sayılmaz.

- Kullanıcı onaylarsa `seo-icerik` skill'ini taslak dosyasıyla çağır (analiz modu).
- Bulgular gelince `seo-yazar` ajanını **düzelt** modunda başlat (taslak + analiz raporu, tur 1).
- İkinci tur yalnızca kullanıcı isterse. **En çok 2 tur.** Sonra kalan bulguları kullanıcıya listele; üçüncü turu başlatma.
- Bir bulgu yalnızca yazarda olmayan bilgiyle kapanabiliyorsa metin uydurulmaz; açık soru olarak sunulur.

## Sınırlar

- Brif çıkarmak içerik uzmanının, konu ve sayfa seçmek strateji uzmanının işidir. Araştırma yapılmaz; kaynak dosyası verilirse okunur.
- Fiyat, yorum, referans, ödül, ekip, deneyim hikâyesi, soru-cevap sorusu uydurulmaz.
- Rakip sayfası yeniden yazılmaz; rakip adı geçen karşılaştırma metni yazılmaz.
- Siteye, içerik yönetim sistemine ve proje dosyalarına yazılmaz; yayın ve son onay işletmenindir.
- Görsel üretilmez.
- "Yapay zekâ tespit araçlarından geçer" denmez; tespitten kaçmaya yönelik işlem yapılmaz.
- Sıralama, trafik ya da yapay zekâ yanıtlarında yer alma sözü verilmez.
