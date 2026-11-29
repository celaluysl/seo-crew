# seo-teknik: Türkiye Schema Şablonları

Güncellendi: 2026-11-29

Kullanım kuralları:
- Yalnızca sayfada **görünen ve doğrulanabilir** bilgi yazılır. Bilinmeyen alan `[BİLGİ GEREKİYOR: …]` olarak bırakılır, uydurulmaz.
- JSON-LD ilk sunucu HTML'inde olmalı (JavaScript ile eklenmez). Özellikle fiyat ve müsaitlik.
- Tüm URL'ler mutlak (`https://…`). `@context` tam olarak `https://schema.org`.
- Aynı işletme her sayfada aynı `@id` ile anılır (`https://site.com/#isletme`). Site geneli bloklar ilgisiz sayfa tiplerine kopyalanmaz; sırf bulgu kapatmak için genel tip eklenmez.
- İşletmenin kendi sitesinde kendisi için `AggregateRating` / `Review` yazmak Google'da yıldız göstermez (kendine hizmet eden yorum); eklenmez.
- **Kaldırılmış tipler kullanılmaz:** `VehicleListing` (Haziran 2025), `HowTo`, sitelinks arama kutusu için `SearchAction` (Kasım 2024). `FAQPage` artık zengin sonuç vermez (7 Mayıs 2026); gerçek soru-cevap varsa kalabilir, yenisi zengin sonuç için önerilmez.
- Araç kiralama için Google'ın özel bir zengin sonucu yok. Araç sayfası için `Product` + `Offer` en yakın seçenek; zengin sonuç garantisi verilmez.

Türkiye biçimi:
| Alan | Biçim |
|---|---|
| `addressCountry` | `"TR"` |
| `addressRegion` | İl (ör. `"İstanbul"`) |
| `addressLocality` | İlçe (ör. `"Bakırköy"`) |
| `postalCode` | 5 hane (ör. `"34149"`) |
| `telephone` | `"+90 212 000 00 00"` |
| `priceCurrency` | `"TRY"` |
| `inLanguage` | `"tr-TR"` |
| `geo` | En az 5 ondalık hane |

---

## 1. Ana sayfa: işletme + site (`@graph`)

```json
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "AutoRental",
      "@id": "https://www.ornek.com/#isletme",
      "name": "[İşletme adı]",
      "url": "https://www.ornek.com/",
      "logo": "https://www.ornek.com/logo.png",
      "image": "https://www.ornek.com/kapak.jpg",
      "telephone": "+90 212 000 00 00",
      "email": "[BİLGİ GEREKİYOR: e-posta]",
      "priceRange": "₺₺",
      "address": {
        "@type": "PostalAddress",
        "streetAddress": "[Cadde, no]",
        "addressLocality": "[İlçe]",
        "addressRegion": "[İl]",
        "postalCode": "[34000]",
        "addressCountry": "TR"
      },
      "geo": { "@type": "GeoCoordinates", "latitude": 40.97851, "longitude": 28.82134 },
      "openingHoursSpecification": [
        {
          "@type": "OpeningHoursSpecification",
          "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"],
          "opens": "08:00",
          "closes": "22:00"
        }
      ],
      "areaServed": ["İstanbul"],
      "sameAs": [
        "[Google İşletme Profili linki]",
        "https://www.instagram.com/[hesap]"
      ]
    },
    {
      "@type": "WebSite",
      "@id": "https://www.ornek.com/#site",
      "url": "https://www.ornek.com/",
      "name": "[İşletme adı]",
      "inLanguage": "tr-TR",
      "publisher": { "@id": "https://www.ornek.com/#isletme" }
    }
  ]
}
```

Kiralama dışı işletmede `AutoRental` yerine uygun `LocalBusiness` alt tipi kullanılır (ör. `AutoDealer`, `AutoRepair`, `TravelAgency`). Fiziksel adresi olmayan işletmede `Organization`.

## 2. Şube / şehir sayfası

Her şube kendi `@id`'si ile; ana işletmeye `parentOrganization` ile bağlanır.

```json
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "AutoRental",
      "@id": "https://www.ornek.com/antalya/#sube",
      "name": "[İşletme adı] Antalya Havalimanı",
      "url": "https://www.ornek.com/antalya/",
      "telephone": "+90 242 000 00 00",
      "address": {
        "@type": "PostalAddress",
        "streetAddress": "[Adres]",
        "addressLocality": "Muratpaşa",
        "addressRegion": "Antalya",
        "postalCode": "[07000]",
        "addressCountry": "TR"
      },
      "geo": { "@type": "GeoCoordinates", "latitude": 36.89870, "longitude": 30.80050 },
      "openingHoursSpecification": [
        { "@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"], "opens": "00:00", "closes": "23:59" }
      ],
      "parentOrganization": { "@id": "https://www.ornek.com/#isletme" }
    },
    {
      "@type": "BreadcrumbList",
      "itemListElement": [
        { "@type": "ListItem", "position": 1, "name": "Ana sayfa", "item": "https://www.ornek.com/" },
        { "@type": "ListItem", "position": 2, "name": "Antalya", "item": "https://www.ornek.com/antalya/" }
      ]
    }
  ]
}
```

## 3. Araç sayfası (`Product` + `Offer`)

Fiyat sayfada görünen fiyatla aynı olmalı. Günlük fiyat `UnitPriceSpecification` ile.

```json
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Product",
      "@id": "https://www.ornek.com/araclar/bmw-320i/#urun",
      "name": "BMW 320i Kiralama",
      "description": "[Sayfadaki kısa açıklama]",
      "image": ["https://www.ornek.com/gorseller/bmw-320i.webp"],
      "brand": { "@type": "Brand", "name": "BMW" },
      "sku": "[araç kodu]",
      "category": "Lüks sedan",
      "offers": {
        "@type": "Offer",
        "url": "https://www.ornek.com/araclar/bmw-320i/",
        "priceCurrency": "TRY",
        "price": "4500.00",
        "priceSpecification": {
          "@type": "UnitPriceSpecification",
          "price": "4500.00",
          "priceCurrency": "TRY",
          "unitCode": "DAY",
          "referenceQuantity": { "@type": "QuantitativeValue", "value": 1, "unitCode": "DAY" }
        },
        "availability": "https://schema.org/InStock",
        "seller": { "@id": "https://www.ornek.com/#isletme" }
      }
    },
    {
      "@type": "BreadcrumbList",
      "itemListElement": [
        { "@type": "ListItem", "position": 1, "name": "Ana sayfa", "item": "https://www.ornek.com/" },
        { "@type": "ListItem", "position": 2, "name": "Araçlar", "item": "https://www.ornek.com/araclar/" },
        { "@type": "ListItem", "position": 3, "name": "BMW 320i", "item": "https://www.ornek.com/araclar/bmw-320i/" }
      ]
    }
  ]
}
```

Fiyat sayfada yoksa (yalnızca "teklif alın") `offers` yazılmaz; yerine `Service` (bölüm 4).

## 4. Hizmet sayfası (`Service`)

Havalimanı teslimi, şoförlü kiralama, uzun dönem kiralama gibi.

```json
{
  "@context": "https://schema.org",
  "@type": "Service",
  "@id": "https://www.ornek.com/soforlu-kiralama/#hizmet",
  "name": "Şoförlü Araç Kiralama",
  "serviceType": "Şoförlü araç kiralama",
  "description": "[Sayfadaki kısa açıklama]",
  "provider": { "@id": "https://www.ornek.com/#isletme" },
  "areaServed": [{ "@type": "City", "name": "İstanbul" }],
  "url": "https://www.ornek.com/soforlu-kiralama/"
}
```

## 5. Araç listesi / kategori

```json
{
  "@context": "https://schema.org",
  "@type": "ItemList",
  "name": "Lüks Araçlar",
  "itemListElement": [
    { "@type": "ListItem", "position": 1, "url": "https://www.ornek.com/araclar/bmw-320i/" },
    { "@type": "ListItem", "position": 2, "url": "https://www.ornek.com/araclar/mercedes-c200/" }
  ]
}
```

Yanına bölüm 2'deki gibi `BreadcrumbList`.

## 6. Blog yazısı

Google `Article` / `BlogPosting` için zorunlu alan listelemez; aşağıdakiler önerilir.

```json
{
  "@context": "https://schema.org",
  "@type": "BlogPosting",
  "headline": "[Başlık]",
  "image": ["https://www.ornek.com/blog/gorsel-1200x675.webp"],
  "datePublished": "2026-11-29T09:00:00+03:00",
  "dateModified": "2026-11-29T09:00:00+03:00",
  "author": { "@type": "Person", "name": "[Yazar adı]", "url": "https://www.ornek.com/yazar/[ad]/" },
  "publisher": { "@id": "https://www.ornek.com/#isletme" },
  "mainEntityOfPage": "https://www.ornek.com/blog/[yazi]/",
  "inLanguage": "tr-TR"
}
```

`dateModified`, `datePublished`'dan önce olamaz; içerik esaslı değişmeden güncellenmez.

## 7. İletişim ve hakkımızda

```json
{
  "@context": "https://schema.org",
  "@type": "ContactPage",
  "url": "https://www.ornek.com/iletisim/",
  "about": { "@id": "https://www.ornek.com/#isletme" }
}
```

```json
{
  "@context": "https://schema.org",
  "@type": "AboutPage",
  "url": "https://www.ornek.com/hakkimizda/",
  "about": { "@id": "https://www.ornek.com/#isletme" }
}
```

## 8. Sayfa tipi → beklenen schema

| Sayfa tipi | Beklenen |
|---|---|
| Ana sayfa | İşletme (`AutoRental` / `LocalBusiness` / `Organization`) + `WebSite` |
| Şube / şehir | Şube `AutoRental` + `BreadcrumbList` |
| Araç | `Product` + `Offer` (fiyat görünüyorsa) veya `Service` + `BreadcrumbList` |
| Araç listesi | `ItemList` + `BreadcrumbList` |
| Hizmet | `Service` + `BreadcrumbList` |
| Blog | `BlogPosting` + `BreadcrumbList` |
| İletişim | `ContactPage` |
| Hakkımızda | `AboutPage` |
