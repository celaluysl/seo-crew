# seo-crew

A crew of Turkish-language SEO specialist agents for Claude Code. Each agent does one job: technical audits, content analysis and briefs, strategy, local SEO.

Claude Code için Türkçe SEO uzman ekibi. Her ajan tek bir işi yapar ve kendi alanı dışındaki bulguları ilgili ajana devreder.

## Ekip

| Ajan | İşi | Durum |
|---|---|---|
| **seo-teknik** | Teknik SEO denetimi: 222 kontrol, 818 alt madde. Önce site geneli, sonra sayfa sayfa rapor; istenirse düzeltmeleri onayla koda uygular | ✅ Kurulabilir |
| **seo-icerik** | İçerik analizi ve yazara gidecek brif (yeni sayfa / iyileştirme). Her brifte GEO bölümü. İçerik yazmaz | 📝 Tanımı tamam, skill yazılmadı |
| **seo-strateji** | Anahtar kelime ve sayfa planı, içerik envanteri, yol haritası | 📝 Tanımlanıyor |
| **seo-yerel**, **seo-ai-arama**, **seo-izleme** | Yerel SEO, AI arama görünürlüğü, değişiklik izleme | ⏳ Başlanmadı |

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

Sonra Claude Code'da yeni bir oturum açın. Kaldırmak için `bash seo-crew/uninstall.sh`.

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

## Ölçüm araçları

`tools/` altındaki araçlar bu depo için yazılmıştır ve tek başına da kullanılabilir:

```bash
~/.claude/seo-crew-tools/seo-crew site https://site.com        # robots.txt, sitemap, TLS, yönlendirmeler, 404 testi
~/.claude/seo-crew-tools/seo-crew sayfa https://site.com/      # tek sayfa denetimi
~/.claude/seo-crew-tools/seo-crew tarayici https://site.com/   # render, mobil görünüm, laboratuvar hız
~/.claude/seo-crew-tools/seo-crew hiz https://site.com/        # PageSpeed Insights
```

Çıktı JSON'dur; her bulgu kontrol listesindeki bir kimliğe bağlıdır. Gerçek kullanıcı hız verisi için `SEO_CREW_GOOGLE_ANAHTARI` ortam değişkeni önerilir. Search Console bağlantısı henüz yoktur; onu gerektiren kontroller "ölçülmedi" olarak raporlanır.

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
