# Değişiklik kaydı

## 2026-12-01 (2)

- Yeni uzman: seo-yazar (125 kural; yaz, iyileştir, düzelt, hızlı, toplu). Brifi metne çevirir, bilgi uydurmaz, yayınlamaz
- Yeni araç komutu: `taslak` (taslağın brife, izinli etiketlere ve Türkçe yazım kurallarına uyumu; kardeş taslaklar arası örtüşme)
- `/seo` yönetici komutu içerik yazma isteklerini seo-yazar'a yönlendirir

## 2026-12-01

- Dört yeni uzman: seo-icerik (75 kontrol; analiz ve brif), seo-strateji (93; kelime, sayfalar, envanter, plan), seo-yerel (134; denetim, rakip, şubeler, yorum), seo-ai-arama (115; denetim, ölçüm, doğruluk, erişim)
- `/seo` yönetici komutu: yönlendirme, genel analiz, ortak özet, `durum` ve `plan`
- Ortak işletme kartı (`isletme.md`): uzmanlar aynı bilgiyi yeniden sormaz
- Yeni araç komutları: `metin`, `gsc`, `kume`, `harita`, `nap`, `yz-erisim`, `yz-olgu`, `yz-sor`, `yz-etiket`, `yz-ozet`
- Dört uzman gerçek bir sitede uçtan uca denendi; çıkan araç ve belge sorunları düzeltildi (adres çıkarımı, yanıt tamamlanma tespiti, kaynak / bağlantı ayrımı, yer tutucu içerik tespiti, Türkiye dışı arama sonuçları için yedek yol)
- Bir komut hiç çalışamazsa kanıt dosyası yazılmaz; hata ekrana düşer
- Türkiye mevzuatı maddeleri Resmî Gazete metinlerinden okunarak yazıldı (1 Ara 2026)

## 2026-11-30

- Depo ekip yapısına göre kuruldu: `skills/`, `agents/`, `tools/`
- seo-teknik: 222 kontrol, 5 mod, Türkçe rapor (site geneli + sayfa sayfa), Türkiye schema şablonları
- Ölçüm araçları yazıldı: `site`, `sayfa`, `tarayici`, `hiz`, `robots` komutları; her bulgu kontrol listesindeki kimliğe bağlı
