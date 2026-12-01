# seo-icerik: Araçlar

Güncellendi: 2026-12-01

Ölçüm araçları `~/.claude/seo-crew-tools/` altındadır. Bu belgede `seo-crew` diye yazılan komut şudur:

```bash
~/.claude/seo-crew-tools/seo-crew
```

Kurulum / onarım: `seo-crew kur` · Durum: `seo-crew durum`. Ortam hazır değilse doğaçlama paket kurulmaz. `sayfa` ve `metin` komutları tarayıcı gerektirmez.

Her komut JSON üretir. `--cikti dosya.json` ile dosyaya yazılır ve ekrana yalnızca özet düşer; çıktı kanıt klasörüne kaydedilir. **Göreli yol çalışma klasörüne göredir:** komutu rapor klasöründen çalıştır ya da `--cikti` ve `--metin-yaz` için tam yol ver. `--cikti` aynı adlı dosyanın üzerine sessizce yazar; ikinci ölçümü (ör. `--ifade` ile) ayrı adla kaydet.

## Komutlar

| Komut | Ne verir |
|---|---|
| `seo-crew metin <url ya da dosya> --metin-yaz kanit/<sayfa>-metin.txt --cikti kanit/<sayfa>-metin.json` | **Ana içerik ölçümü ve metnin kendisi.** JSON: başlık ağacı ve bölüm boyutları, kelime sayıları, cümle ve paragraf dağılımı, Ateşman ve Çetinkaya-Uzun, ilk paragraf, blok dökümü, yer tutucu ve yabancı dil işaretleri, kalıp ve üstünlük ifadesi işaretleri, tekrar eden ifadeler, tarihler, yazar işaretleri, görsel alt metinleri, iç ve dış bağlantılar. **Metin dosyası:** ana içerik blok blok, her satırın başında blok tipi ve işaretleriyle. Sayfa bu dosyadan okunur ve alıntılanır |
| `seo-crew metin <url> --ifade "<hedef ifade>" --cikti kanit/<sayfa>-ifade.json` | Yukarıdakine ek: ifadenin title, H1, description ve ilk paragraftaki durumu; H2'lerde ve gövdede geçiş sayısı; Türkçe karaktersiz yazım |
| `seo-crew metin <url> --karsilastir <diger-url>` | İki sayfanın düzyazısının örtüşme oranı ve yalnızca birinde geçen kelimeler (lokasyon sayfası karşılaştırması, kopya içerik sınaması) |
| `seo-crew sayfa <url> --baglanti-yokla 0 --cikti kanit/<sayfa>-sayfa.json` | Durum kodu, yönlendirme, title, description, başlıklar, canonical, robots meta, görseller, JSON-LD (yazar, tarih), Open Graph. `--baglanti-yokla 0`: sayfadaki iç bağlantıların durum kodunu **yoklama** demektir (kırık bağlantı ölçümü teknik denetimin işidir; 0 vermek komutu hızlandırır). Verilmezse 60 bağlantı yoklanır |
| `seo-crew yz-sor <motor> "<soru>" --tekrar 1 --klasor kanit/ --cikti kanit/yz-<motor>.json` | (Kuruluysa) ChatGPT ya da Gemini'ye giriş yapmadan tek soru sorar; brifin "şu an kim kaynak gösteriliyor" bakışı için. Kullanım sınırı `islemler.md` → 2B |

`metin` girdisi yerel dosya da olabilir: `.html` sayfa olarak, `.txt` / `.md` düz metin olarak okunur (yazarın teslim ettiği taslağı ölçmek için).

## Sayfa nasıl okunur

- **Alıntı kaynağı metin dosyasıdır** (`--metin-yaz`). Müşteri sayfası da rakip sayfası da böyle okunur.
- Sayfa çekme aracı sayfayı küçük bir modele özetletir: genel bakış için kullanılabilir, **ondan alıntı yapılmaz**, "sayfada yazıyor" kanıtı sayılmaz.
- `seo-crew` araçlarının okuyamadığı sayfa için `curl` kullanılabilir (olağan bir tarayıcı kullanıcı ajanıyla). Engel, doğrulama ya da giriş sayfası aşılmaz; "bilinmiyor" yazılır.

Metin dosyasının biçimi:

```
# kaynak: https://www.ornek.com/
# tarih: 2026-12-01
# blok: 42 (çerez bandı hariç tutulan blok: 2)

[h2] Hizmetlerimiz
[p] Ornek, işletmelere …
[li] …
[p · kart] Blog yazısının özeti …
[p · en · yer tutucu] It is a long established fact …
[p · yer tutucu] John Doe
```

| İşaret | Anlamı |
|---|---|
| `kart` | Yazı kartı / özet kutusu (blog, haber listesi). Sayfanın kendi düzyazısı sayılmaz; içindeki yıllar ve iddialar sayfaya mal edilmez |
| `en`, `lorem` | Blok sayfa dilinden farklı (İngilizce ya da lorem ipsum). Okunabilirlik, tekrar ve üslup ölçümüne girmez |
| `yer tutucu` | Şablon metni işareti: lorem ipsum, bilinen doldurma cümleleri, örnek ad, "başlık buraya" türü ifade, 3+ kez yinelenen blok |

Çerez / izin bandı dosyaya hiç yazılmaz ve hiçbir sayıma girmez.

## Çıktıyı okuma

- `olgular`: ölçülen değerler. Elle yeniden sayılmaz.
- `bulgular`: her biri `kontrol` (ör. `F06`), `onem`, `kod`, `mesaj`, `kanit`. **İşarettir, hüküm değildir**: metin dosyası okunarak doğrulanır.
- `olculmeyen`: yapılamayan ölçümler (düzyazı 100 kelimenin altında, başlık etiketi yok, yabancı dil blokları dışarıda bırakıldı, okunabilirlik güvenilmez). Raporda "ölçülmedi" yazılır, geçti sayılmaz.
- `uyarilar`: ölçümü etkileyen kararlar (ör. kaç kelime yazı kartı sayıldı). Yanlışsa metin dosyasından kontrol edilir ve raporda belirtilir.
- `hata`: sayfa çekilemedi ya da 200 dönmedi. Ortam hatası sayfa hatası değildir.

Önemli alanlar:

| Alan | Anlamı |
|---|---|
| `olgular.kelime.ana_icerik` | Menü, üst / alt bilgi ve çerez bandı dışındaki bütün bloklar (başlıklar, listeler, yazı kartları dahil) |
| `olgular.kelime.duzyazi` | Sayfanın kendi dilindeki paragraf niteliğindeki bloklar. Ürün ızgarası, bağlantı listesi, kısa etiketler, yazı kartları ve yabancı dil blokları dışarıda |
| `olgular.kelime.kart_ozeti` · `yabanci_dil` · `cerez_bandi_haric` | Dışarıda bırakılan kelimeler, türüne göre |
| `olgular.bloklar[]` | Her blok: `sira`, `tip`, `kelime`, `duzyazi`, `kart`, `dil`, `yabanci`, `yer_tutucu`, `baslangic` (ilk 200 karakter). Tam metin metin dosyasındadır |
| `olgular.baslik_agaci[]` | Her başlık: `seviye` · `baslik` (metni) · `kelime` (doğrudan altındaki) · `alt_basliklarla_kelime` · `ilk_cumle` · `zamirle_basliyor` · `soru` · `etiket_baslik` · `bicimler` (altında liste / tablo hücresi var mı) · `gurultu` (başlık etiketine konmuş ama başlık olmayan metin: telefon, iki etikete bölünmüş slogan, 20 kelimeden uzun metin; yoksa `null`) |
| `olgular.baslik_gorunumlu[]` | Başlık etiketi hiç yoksa: başlık gibi biçimlenmiş ama etiketi olmayan öğeler |
| `olgular.ilk_paragraf` | Sayfanın kendi dilindeki ilk gerçek paragraf (çerez bandı, yazı kartı ve yabancı dil blokları atlanır) |
| `olgular.okunabilirlik` | Ateşman ve Çetinkaya-Uzun; ölçülen düzyazı 100 kelimenin altındaysa hesaplanmaz. `guvenilirlik: "düşük"` ise puan rapora yazılmaz |
| `olgular.yer_tutucu` · `olgular.yabanci_dil_blogu` | İşaretlenen blok sayısı ve örnekleri |
| `olgular.sayfa_dili` | `beyan` (html lang), `kullanilan` (ölçümde esas alınan dil), `beyan_icerikle_uyusmuyor`. Beyan içerikle uyuşmuyorsa içeriğin dili esas alınır ve `uyarilar`a yazılır. Sayfa Türkçe değilse okunabilirlik ve üslup işaretleri kullanılmaz (`olculmeyen`) |
| `olgular.cumle.yirmiden_uzun_orani` | 20 kelimeyi aşan cümlelerin oranı |
| `olgular.bicim_isaretleri` | Adım anlatan ifadeler ve ölçülü sayı (fiyat, süre, oran) geçen cümle sayısı; F03 işaretinin girdisi |
| `olgular.uslup` | Kalıp ifadeler, art arda "-maktadır" dizisi, üçlü sıralama sayısı |
| `olgular.ustunluk_iddialari` | "en iyi", "garantili", "%100" gibi ifadelerin geçtiği cümleler |
| `olgular.ifade` | Her yer için durum: `tam` (kelimeler bitişik; ek varyantı dahil) · `tum_kelimeler_var_bitisik_degil` · `yok`. Yoğunluk yüzdesi hesaplanmaz |
| `olgular.karsilastirma` | `oran` (0-1), `yalniz_a`, `yalniz_b` |

`sayfa` komutunun kelime ve görsel sayıları farklı kapsamı sayar; rapora `metin` komutunun sayıları yazılır. `sayfa` çıktısındaki `bulgular` teknik denetimin kimliklerini taşır ve bu uzman tarafından kullanılmaz.

Aynı sayfa iki kez ölçüldüğünde sayılar az farklı çıkabilir (dönen kartlar, rastgele sıralanan bloklar). Raporda tek ölçüm kullanılır ve saati yazılır.

## Aracın işaret ürettiği kontroller

| Kontrol | Araç ne söyler | Ajan neye bakar |
|---|---|---|
| B07 | Yer tutucu / şablon metni işaretli bloklar | Gerçekten yayında mı, hangi bölümde; müşteri yorumuysa P03 |
| D04 | Ana içerik 150 kelimenin altında; 100'ün altında "okunamadı" | JavaScript'le mi yükleniyor; gerçekten ince mi |
| E01, E02, E04 | İfadenin yerlerdeki durumu; H2'lerin çoğunda geçiyor mu; karaktersiz yazım. E01 işareti yalnızca kelimeler **hiç** geçmiyorsa çıkar | Kullanım doğal mı |
| F01 | Etiket başlıklar | Başlıklar cevabı söylüyor mu |
| F02 | İlk paragrafta erteleme kalıbı | İlk paragraf cevabı veriyor mu |
| F03 | Adım anlatılıyor ama numaralı liste yok; ölçülü sayılar var ama tablo yok; ya da 1.200+ kelimede hiç liste / tablo yok | Hangi bölüm liste ya da tablo olmalı |
| F04, F07 | Uzun paragraf ve uzun cümle oranı | Okumayı zorlaştırıyor mu |
| F06 | Ateşman 50'nin altında | Hedef kitleye göre sorun mu (bilgi notudur) |
| G01 | Bozuk karakter; sayfa dilinden farklı blok | Yazım ve dil bilgisi (elle); blok çevrilmemiş mi |
| G02, G03, P01, P02 | Üstünlük / garanti ifadesi geçen cümleler | Kanıtı sayfada var mı; yorum içinde mi |
| G04 | Kalıpların kümelenmesi | Dolgu mu; örnekleriyle |
| H03 | H1 sayısı | H1'in ifadesi |
| I01 | Zamirle başlayan bölümler | Bölüm tek başına anlaşılıyor mu |
| J03 | 3 yıldan eski yıllar (yazı kartlarındakiler hariç) | İstatistik / fiyat mı, tarihçe mi |
| C01 | Kimliksiz yazar adı | Yazar gerçek mi, sayfası var mı |
| K01 | İki sayfa %60+ aynı | Yalnızca yer adı mı değişiyor |

Araç işaret vermedi diye kontrol geçmiş sayılmaz. Diğer kontroller (niyet, sayfa tipi, bilgi kazancı, kaynak, olgu hatası, kapsam boşluğu, mevzuat) metin dosyası, arama sonuçları ve rakipler okunarak değerlendirilir; araç ölçmez. Yöntemi olmayanlar açıkça "ölçülmedi" yazılır: D05 arama sonuç vermediyse, O01 görsel incelenemediyse (bkz. `kontroller.md`).

## Arama sonuçları ve rakipler

Arama aracı çoğu ortamda Türkiye'den çalışmaz, sıralı ilk 10'u ve sonuç özelliklerini vermez. Ne yapılacağı `islemler.md` → "2A. Arama sonucu verisi" bölümündedir: kanıt düzeyi Hipotez yazılır, rakipler "arama aracının döndürdüğü rakipler" diye etiketlenir, kullanıcıdan istenen aramalar listelenir. Arama motorunun sonuç sayfası doğrudan çekilmez. Her arama tarihiyle `kanit/aramalar.md`'ye kaydedilir.

Rakip sayfaları `seo-crew metin <url> --metin-yaz kanit/rakip-<n>.txt --cikti kanit/rakip-<n>.json` ile okunur; rakipten yalnızca konu ve başlık listesi alınır.

## Yerel / test sunucusu

Araçlar `localhost` ve özel IP'lere istek atmaz. Yayınlanmamış sayfa için kullanıcı host'u kendisi tanımlar (ajan kendiliğinden ayarlamaz) ya da sayfayı dosya olarak verir:

```bash
SEO_CREW_YEREL="localhost:3000" ~/.claude/seo-crew-tools/seo-crew metin http://localhost:3000/hizmet/
```
