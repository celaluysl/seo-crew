# seo-crew

A crew of Turkish-language SEO specialist agents for Claude Code. Each agent does one job: technical audits, content analysis and briefs, writing from briefs, planning, local SEO, AI search visibility.

Claude Code için Türkçe SEO uzman ekibi. Her uzman tek bir işi yapar, kendi alanı dışındaki bulguyu ilgili uzmana devreder ve yalnızca rapor yazar.

## Ekip

| Komut | İşi | Kontrol |
|---|---|---|
| `/seo` | **Yönetici.** İsteği doğru uzmana verir; genel analizde uzmanları sırayla çalıştırır ve raporlarını tek özette toplar. Kendi ölçümü yoktur | — |
| `/seo-teknik` | Teknik SEO denetimi. Önce site geneli, sonra sayfa sayfa rapor; istenirse düzeltmeleri onayla koda uygular | 222 |
| `/seo-icerik` | İçerik analizi ve yazara gidecek brif (yeni sayfa / iyileştirme). Her brifte yapay zekâ aramaları (GEO) bölümü. İçerik yazmaz | 75 |
| `/seo-yazar` | Brifi metne çevirir: hizmet, kategori, blog, bölge ve ana sayfa metni. Bilgi uydurmaz; taslağı araçla ve brifle denetler; yayınlamaz | 125 kural |
| `/seo-strateji` | Kelime planı, sayfa planı, içerik envanteri, 90 günlük yol haritası | 93 |
| `/seo-yerel` | Harita ve yerel arama: Google İşletme Profili, ad-adres-telefon tutarlılığı, yorumlar, Yandex / Apple kayıtları, Türkiye mevzuatı | 134 |
| `/seo-ai-arama` | Yapay zekâ yanıtlarında görünürlük: motor başına erişim, soru setiyle ölçüm, yapay zekânın marka hakkında söylediklerinin doğruluğu | 115 |

## Kurulum

Gereken: [Claude Code](https://claude.com/product/claude-code), Python 3.10 ya da üstü, bash.

```bash
git clone https://github.com/celaluysl/seo-crew.git
bash seo-crew/install.sh
```

`install.sh` şunları yapar:
- `skills/` altındaki her skill → `~/.claude/skills/`
- `agents/` altındaki her ajan → `~/.claude/agents/`
- `tools/` → `~/.claude/seo-crew-tools/`; kendi yalıtılmış Python ortamını ve Chromium'u kurar (sistem Python'una paket yüklemez)

Sonra Claude Code'da yeni bir oturum açın ve şunu yazın:

```
/seo https://siteniz.com
```

Yönetici siteye kısaca bakar, hangi uzmanların çalışacağını bir kez sorar, raporları tek özette toplar. Tek bir işe ihtiyacınız varsa uzmanı doğrudan çağırın (ör. `/seo-teknik https://siteniz.com`).

Aynı adlı `/seo` komutunu kullanan başka bir eklentiniz varsa önce onu kapatın. Kaldırmak için `bash seo-crew/uninstall.sh`.

## seo-teknik

```
/seo-teknik https://site.com                 hızlı: ana sayfa + site geneli kontroller
/seo-teknik https://site.com --tam           tam: kaç sayfa denetleneceğini sorar (cevap yoksa 100)
/seo-teknik https://site.com --duzelt        rapordan sonra onayla kodu düzeltir
/seo-teknik --yayin-oncesi                   canlıya çıkmadan proje klasörünü tarar
/seo-teknik https://site.com --lansman       yayından sonra canlı kontrol
```

| Grup | Konu |
|---|---|
| A | Taranabilirlik: robots.txt, yapay zekâ botları, Yandex, WAF / Cloudflare, Türkiye'den erişim |
| B | İndekslenebilirlik: canonical, kopya içerik, yumuşak 404, Search Console, site taşıma, alan adı geçmişi |
| C | Güvenlik: TLS, başlıklar, hacklenmiş içerik, bahis spam'i, hacklink, spam politikaları |
| D | URL yapısı ve Türkçe karakterler |
| E | Mobil ve sayfa deneyimi, KVKK / çerez bandı, formlar |
| F | Hız: Core Web Vitals, sunucu, DNS, fontlar, üçüncü taraf scriptler |
| G | JavaScript render, AMP |
| H | Doğrulama, IndexNow, analitik, Search Console yapay zekâ ayarı, Google Haberler / Discover |
| I | Sitemap |
| J | Görseller ve video |
| K | Hreflang |
| L | Schema (Türkiye şablonlarıyla) |
| M | Yapay zekâ ajanı sinyalleri |
| N | Sayfa içi SEO: title, description, H1, Open Graph, site adı, favicon |
| O | Site mimarisi, toplu sayfalar, kanibalizasyon, eksik sayfalar |

Oturumu sitenin proje klasöründe açmanız önerilir. Rapor `seo-raporlari/<alan-adı>/teknik-<tarih>/` altına yazılır: site geneli rapor, sayfa başına raporlar, iki CSV tablo, önerilen JSON-LD ve ham kanıtlar.

## Diğer uzmanlar

```
/seo https://site.com                              genel analiz: keşif, kapsam sorusu, uzmanlar, ortak özet
/seo durum https://site.com                        hangi raporlar var, kaç günlük
/seo plan https://site.com                         eksik raporları tamamlatır, yol haritası çıkarır

/seo-icerik https://site.com/sayfa                 içerik analizi
/seo-icerik brif "hedef ifade" https://site.com    yeni sayfa brifi
/seo-icerik brif https://site.com/sayfa            mevcut sayfayı iyileştirme brifi

/seo-yazar brif-dosyasi.md                         brifi taslağa çevirir (HTML + üst bilgi + notlar)
/seo-yazar hizli "hedef ifade" https://ornek.com/kaynak   tek komut: önce brif, sonra taslak
/seo-yazar iyilestir brif-dosyasi.md               mevcut sayfayı yeniden yazar, eski → yeni listesi verir
/seo-yazar duzelt taslak.html analiz.md            içerik analizinin bulgularını düzeltir
/seo-yazar toplu brif-klasoru/                     önce örnek sayfa, onaydan sonra kalanlar

/seo-strateji kelime https://site.com              hedeflenecek ifadeler
/seo-strateji sayfalar https://site.com            açılacak / birleştirilecek / kaldırılacak sayfalar
/seo-strateji envanter https://site.com            sayfa sayfa karar (Search Console dışa aktarımıyla güçlenir)
/seo-strateji plan https://site.com                90 günlük, 3 aşamalı yol haritası

/seo-yerel https://site.com                        yerel denetim
/seo-yerel rakip https://site.com "arama"          harita sonuçlarında rakip karşılaştırması
/seo-yerel subeler https://site.com                şube şube tablo
/seo-yerel yorum https://site.com                  yorum sağlığı

/seo-ai-arama https://site.com                     erişim + kısa ölçüm
/seo-ai-arama olcum https://site.com               soru × motor ölçümü
/seo-ai-arama dogruluk https://site.com            yapay zekâ marka hakkında doğru mu söylüyor
/seo-ai-arama erisim https://site.com              hangi motor siteyi görebiliyor
```

Raporlar `seo-raporlari/<alan-adı>/<uzman>-<tarih>/` altına yazılır. Uzmanlar aynı klasördeki `isletme.md` işletme kartını paylaşır; böylece aynı soru iki kez sorulmaz.

Sınırlar, açıkça:
- **Hiçbir hesaba giriş yapılmaz**, doğrulama ya da bot denetimi aşılmaz. Giriş isteyen kaynak "ölçülmedi" yazılır.
- Açık harita sayfası oturum açmadan sınırlı sayıda yorum gösterir (1 Ara 2026 ölçümü: profil başına 5); rapor kaç yorum okuduğunu yazar. Tam yorum analizi için profil sahibinin dışa aktarımı gerekir.
- Yapay zekâ motorlarının bir kısmı girişsiz soru kabul etmez (1 Ara 2026: ChatGPT ve Gemini yanıt veriyor; Perplexity kayıt istiyor, Google bot denetimi gösteriyor). O motorlar için yanıtı kullanıcı yapıştırır, araç etiketler.
- Arama aracı Türkiye konumlu değilse arama sonuçlarına dayanan kontroller "hipotez" olarak etiketlenir ve rapor, Türkiye'de yapmanız gereken aramaları listeler; sonuçları yapıştırdığınızda yalnızca o kontroller yenilenir.
- Yapay zekâ yanıtları her soruşta değişir: sonuçlar tarihli anlık görünümdür ve oran olarak yazılır.
- Yazar bilgi uydurmaz: fiyat, yorum, referans, ekip gibi bilgiler verilmediyse `[BİLGİ GEREKİYOR]` olarak kalır ve taslak "yayına hazır değil" etiketi alır. Siteye yazmaz, yayınlamaz.
- Mevzuat notları bilgi amaçlıdır, hukuki görüş değildir.

## Ölçüm araçları

`tools/` altındaki araçlar bu depo için yazılmıştır ve tek başına da kullanılabilir. Bu bölümde `seo-crew` diye yazılan komut `~/.claude/seo-crew-tools/seo-crew`'dur.

```bash
seo-crew site https://site.com            # robots.txt, sitemap, TLS, yönlendirmeler, 404 testi
seo-crew sayfa https://site.com/          # tek sayfa denetimi
seo-crew tarayici https://site.com/       # render, mobil görünüm, laboratuvar hız
seo-crew hiz https://site.com/            # PageSpeed Insights
seo-crew metin https://site.com/sayfa     # ana içerik, Türkçe okunabilirlik, ifade yerleşimi
seo-crew taslak taslak.html --brif brif.md   # taslak brife ve yazım kurallarına uyuyor mu
seo-crew gsc sorgular.csv                 # Search Console dışa aktarımından fırsatlar
seo-crew kume sonuclar.json               # arama sonucu örtüşmesine göre kümeleme
seo-crew harita "İşletme Adı İlçe"        # açık harita profili, yorum örneklemi
seo-crew nap https://site.com             # ad-adres-telefon çıkarımı ve tutarlılık tablosu
seo-crew yz-erisim https://site.com       # yapay zekâ motoru başına erişim kararı
seo-crew yz-olgu https://site.com --olgu "değer"   # bir bilgi sitede metin olarak geçiyor mu
seo-crew yz-sor chatgpt "soru"            # bir motora giriş yapmadan soru sor
seo-crew yz-etiket olcum.csv --marka "Ad" --motor gemini --soru "soru" --yanit yanit.txt   # elle alınmış yanıtı ekle
seo-crew yz-ozet olcum.csv --marka "Ad"   # ölçümleri tablolara topla
```

Çıktı JSON'dur; her bulgu ilgili kontrol listesindeki bir kimliğe bağlıdır. Gerçek kullanıcı hız verisi için `SEO_CREW_GOOGLE_ANAHTARI` ortam değişkeni önerilir. Search Console'a doğrudan bağlantı yoktur; dışa aktarım dosyası okunur, o da yoksa ilgili kontroller "ölçülmedi" olarak raporlanır.

## Çalışma kuralları (tüm ajanlar)

- Veri uydurulmaz: trafik, sıralama, arama hacmi yalnızca gerçek veri varsa yazılır.
- Her bulgunun kanıtı vardır; ölçülemeyen "ölçülmedi" diye yazılır, geçti sayılmaz.
- Sıralama ya da yapay zekâda alıntılanma sözü verilmez.
- Siteye yazan her değişiklik önce gösterilir ve onaylanır.
- Sahibi olunmayan siteye yalnızca normal ziyaretçi istekleri gönderilir; ücretli servis kullanılmaz.

## Depo yapısı

```
skills/     her ajan için komut skill'i (SKILL.md + references/)
agents/     ajan tanımları
tools/      ölçüm araçları (Python)
install.sh, uninstall.sh
```

## Lisans

MIT. Bkz. [LICENSE](LICENSE).
