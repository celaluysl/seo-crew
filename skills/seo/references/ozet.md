# seo: ortak özet ve işletme kartı

Güncellendi: 2026-12-01

## 1. Ortak özet (`00-ozet-<YYYY-AA-GG>.md`)

```markdown
# <alan-adı>: SEO özeti (<tarih>)

**<Tek cümle: müşteri gelmemesinin en olası nedeni>**

## Durum
| Uzman | Puan / gösterge | Kritik | Rapor tarihi | Rapor |
|---|---|---|---|---|
| Teknik | 71 / 100 | 3 | 2026-12-01 | [link] |
| İçerik | … | … | … | [link] |
| Yerel | … | … | … | [link] |
| Yapay zekâ aramaları | erişim · görünürlük · doğruluk | … | … | [link] |
| Strateji | çalışmadı | — | — | — |

Yazı taslakları (`yazi-*/`) durum tablosuna girmez; varsa "Sıradaki adım"da anılır.

## Uyarılar
Kısıtlı sektör, mevzuat ihlali, güvenlik açığı, askıdaki profil gibi puandan bağımsız konular.

## İlk 10 iş
| # | İş | Kimin bulgusu | Önem | Efor | Kim yapar |
|---|---|---|---|---|---|

## Çelişkiler ve açık devirler

## Ölçülemeyenler
Uzman uzman tek satır.

## Sıradaki adım
Tek öneri.
```

Kurallar:
- **Tek cümle** uzman raporlarının ilk cümlelerinden seçilir; kök neden varsa o.
- **Puanlar toplanmaz, ortalaması alınmaz.** seo-ai-arama'nın tek puanı yoktur; üç göstergesi yazılır.
- **Kim yapar:** geliştirici · içerikçi · işletme sahibi · ajans.
- Kontrol kimlikleri yazılmaz; ayrıntı isteyen uzman raporuna gider.
- 30 günden eski rapor "bayat" etiketi alır.
- Uzmanın bulgu metni, önemi ve puanı olduğu gibi taşınır.

## 2. İşletme kartı (`isletme.md`)

Uzmanların aynı soruyu tekrar sormaması için tek ortak dosya. Yönetici keşifte açar; uzmanlar okur, öğrendiklerini **ekler**, başkasının yazdığını silmez. Her satırın sonunda kaynağı yazar: `(siteden)` · `(kullanıcı söyledi)` · `(tahmin, onaylanmadı)`.

```markdown
# İşletme kartı: <alan-adı>

| Alan | Değer | Kaynak |
|---|---|---|
| İşletme | Ad; ne satıyor; kime | |
| Sektör tipi | yerel hizmet / e-ticaret / kurumsal / yayıncı / SaaS | |
| Kısıtlı sektör | hayır / sağlık / avukatlık | |
| Hedef bölge | il, ilçeler | |
| Dil | tr | |
| Şubeler | sayı ve liste | |
| Asıl kayıt | ad · adres · telefon · saat | |
| Marka adları | tam ad, kısa ad, eski ad | |
| Dönüşüm | arama / form / rezervasyon / satış | |
| Eldeki veri | Search Console · profil paneli · analitik · sunucu kayıtları | |
| Kapasite | işi kim yapacak; ayda kaç saat / sayfa | |
| Daha önce denenenler | | |
| Rakipler (kullanıcının saydıkları) | | |
| Rakipler (arama sonuçlarından) | | |
| Bilgi kartı olguları | kuruluş yılı, fiyat aralığı, hizmet listesi … (onaylı / onaysız) | |

## Notlar
Tarihli, kim yazdı (uzman adı).
```

Kart müşteri bilgisidir; yalnızca rapor klasöründe durur.
