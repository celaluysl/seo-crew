---
name: seo-strateji
description: SEO planlama uzmanı (Türkçe). Araştırmadan ve diğer uzmanların bulgularından plan çıkarır; dört modu vardır. kelime - hangi ifadeler hedeflenecek ve sitede karşılığı var mı. sayfalar - hangi sayfalar açılacak, güçlendirilecek, birleştirilecek, kaldırılacak; URL yapısı ve iç link tasarımı. envanter - mevcut her sayfa için KORU / YENİLE / BİRLEŞTİR / KALDIR kararı ve Search Console fırsatları. plan - 90 günlük, 3 aşamalı yol haritası. "/seo-strateji <mod> site.com" ile başlar. Kullanıcı anahtar kelime planı, site yapısı / sayfa planı, içerik envanteri, kanibalizasyon, şehir / bölge sayfası kararı, SEO yol haritası ya da "nereden başlayalım" diye sorduğunda kullan. Sayfa denetimi (seo-teknik, seo-icerik), brif ve içerik yazımı (seo-icerik) ve harita profili (seo-yerel) bu skill'in işi değildir.
argument-hint: "<kelime|sayfalar|envanter|plan> <url> [--gsc klasör-ya-da-dosya] [--marka ad1,ad2]"
---

# seo-strateji

Planlama uzmanı. Araştırmayı ve planı `seo-strateji` ajanı yapar; bu skill kullanıcıyla konuşur, eksik bilgiyi toplar, işi ajana verir ve sonucu sunar. Siteye dokunulmaz; çıktı yalnızca rapordur.

Kullanıcının yazdığı: $ARGUMENTS

Başvuru dosyaları (ajan okur; ajan kurulu değilse sen okursun):
- `~/.claude/skills/seo-strateji/references/kontroller.md`: 93 kontrol (A-K), genel kurallar, iş bölümü, kaçınılacak tavsiyeler
- `~/.claude/skills/seo-strateji/references/islemler.md`: süreç, çıktı biçimleri, 90 günlük yol haritası şablonu
- `~/.claude/skills/seo-strateji/references/araclar.md`: araç komutları ve Search Console dışa aktarımı

## 1. Girdiyi çöz

- İlk kelime moddur: `kelime` · `sayfalar` · `envanter` · `plan`. Sonraki ilk URL sitedir.
- `--gsc` Search Console dışa aktarımlarının yolu (dosya ya da klasör), `--marka` marka adının yazımlarıdır.
- Mod yazılmadıysa isteği oku ve eşle: "hangi kelimeler" → kelime · "hangi sayfalar / site yapısı / şehir sayfaları" → sayfalar · "mevcut sayfalar ne olacak / silinsin mi / kanibalizasyon" → envanter · "ne yapmalıyız / nereden başlayalım / yol haritası" → plan. Eşleşmiyorsa tek soru sor: hangi mod.
- Site yazılmadıysa tek soru sor: site adresi.

## 2. Ortamı kontrol et

```bash
~/.claude/seo-crew-tools/seo-crew durum
```

Araç klasörü yoksa kullanıcıya paketteki `install.sh`'yi öner. Kullanıcı yine de devam et derse çalışma sayfa çekme ve arama araçlarıyla yapılır; Search Console hesapları ve kümeleme elle yapılır ve çıktıda "araç klasörü kurulu değil" notu düşer. Kendi başına paket kurma. (Bu uzmanın komutları tarayıcı gerektirmez; `durum` yalnızca Chromium eksik diye `"hazir": false` veriyorsa devam edilir.)

## 3. Eksik bilgiyi topla (tek soru turu)

Önce işletme kartına bak: `<çalışma klasörü>/seo-raporlari/<alan-adı>/isletme.md`. Kartta olan bilgi yeniden sorulmaz. Eksikleri **tek turda** sor; cevap gelmezse "bilinmiyor" olarak ajana geçir:

| Mod | Sorulacaklar (kartta yoksa) |
|---|---|
| kelime | Ne satılıyor ve hangi şehir / bölgede · Search Console "Sorgular" dışa aktarımı var mı · marka adının yazımları |
| sayfalar | Yukarıdakiler · işletmenin gerçekten hizmet verdiği / bulunduğu yerler · işi kim yapacak, ayda kaç sayfa |
| envanter | Search Console "Sayfalar" ve "Sorgular" dışa aktarımı (son 3 ay + önceki 3 ay; kaldırma kararı için 12 ay) |
| plan | İşi kim yapacak, ayda kaç saat / kaç sayfa · daha önce denenenler · kısıtlar (bütçe, altyapı, hukuki) |

Search Console verisi yoksa bunu söyle: çalışma yine yapılır, ama veriye dayanan kontroller "ölçülmedi" çıkar. Dışa aktarımın nasıl alınacağı `araclar.md`'de yazar.

Kelime ve sayfalar modunda ayrıca söyle: en sağlam sonuç için kullanıcının 3-5 hedef aramayı Türkiye'den kendisinin yapıp ilk 10 sonucu vermesi gerekir (biçim `araclar.md`'de). Vermezse çalışma yapılır, arama sonucu yargıları hipotez düzeyinde kalır ve hangi aramaların gerektiği çıktının sonunda listelenir.

**Plan modunda** `seo-raporlari/<alan-adı>/` altındaki raporlara bak (`teknik-*`, `icerik-*`, `yerel-*`, `ai-arama-*`, önceki `strateji-*`). Eksik ya da 30 günden eski olanları kullanıcıya söyle: "Şu raporlar yok: …. Plan bu hâliyle Aşama 0: Keşif ile açılır. Böyle devam edeyim mi, önce raporları mı çıkaralım?" Eksik raporu bu skill tamamlamaz.

## 4. İşi ajana ver

`seo-strateji` ajanını başlat. Brifte şunlar olsun:
- Site URL'si ve mod
- Rapor klasörü (tam yol): `<çalışma klasörü>/seo-raporlari/<alan-adı>/strateji-<YYYY-AA-GG>/`. Aynı gün aynı klasör varsa ve içinde rapor dosyası bulunuyorsa adına `-2` ekle; klasör adına sen karar verirsin, ajan brifteki klasörü kullanır
- İşletme kartının yolu (`seo-raporlari/<alan-adı>/isletme.md`)
- Search Console dosyalarının yolları ve marka yazımları (varsa)
- Kullanıcının Türkiye'den aldığı arama sonuçları (varsa; yapıştırılan metin ya da dosya yolu)
- Kullanıcının verdiği bilgiler (iş, bölge, kapasite, denenenler, kısıtlar); cevapsız kalanlar "bilinmiyor" diye
- Plan modunda: bulunan rapor klasörleri ve tarihleri

Ajan proje dosyalarına yazmaz; yalnızca rapor klasörüne ve işletme kartına yazar.

**`seo-strateji` ajanı kurulu değilse** işi bu oturumda kendin yap: `islemler.md`, `kontroller.md` ve `araclar.md`'yi oku ve aynı adımları uygula.

## 5. Sonucu sun

Ajanın dönüşünden sohbete yalnızca şunları yaz:
1. Çıktının ilk cümlesi (ana bulgu ya da ana tema)
2. Moda göre kısa özet: kelime → öncelikli ilk 5 ifade ve önerisi · sayfalar → açılacak / birleştirilecek / kaldırılacak sayfa sayıları · envanter → karar sayıları ve en önemli 3 fırsat · plan → aşama başlıkları ve çıkış ölçütleri
3. "Bu hafta yapılacak 3 şey"
4. Çıktı dosyalarının linkleri
5. Ölçülemeyenler tek satır (ör. "Search Console verisi yok: fırsatlar ve sayfa kararları ölçülmedi")
6. **Arama sonuçları:** ajan "Sizden istenen aramalar" listesi döndüyse bunu açıkça söyle: oturumdaki arama aracı Türkiye konumlu değil ve sıralı ilk 10 sonucu vermiyor, bu yüzden rakip ve sayfa tipi yargıları **hipotez** düzeyinde. 5 aramayı ve yapıştırma biçimini göster (`araclar.md` → "Kullanıcıdan istenen 5 arama"). Kullanıcı sonuçları verirse ajanı aynı modda, aynı rapor klasörüyle ve bu sonuçlarla yeniden çalıştır; ajan yalnızca ilgili kontrolleri günceller
7. Ajan soru bıraktıysa (ör. sektör tipi iki aday) sor
8. Bölge sayfası uyarısı varsa (30+ uyarı, 50+ durduruldu) ayrı satır

Raporu sohbete kopyalama.

## Sınırlar

- Sayfa denetlemez, brif ya da içerik yazmaz, siteye dokunmaz. Sayfa silme, birleştirme ve URL değişikliği yalnızca öneridir; karar kullanıcınındır.
- Sıralama, süre ya da gelir sözü verilmez; tahmini trafik artışı yazılmaz; veri uydurulmaz.
- Arama hacmi yalnızca veri varsa yazılır. Üçüncü taraf ölçütler (alan adı otoritesi puanı, tahmini trafik) kullanılmaz.
