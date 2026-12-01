# seo-yazar: Araçlar

Güncellendi: 2026-12-01

Araçlar `~/.claude/seo-crew-tools/` altındadır. Bu belgede `seo-crew` diye yazılan komut şudur:

```bash
~/.claude/seo-crew-tools/seo-crew
```

Kurulum / onarım: `seo-crew kur` · Durum: `seo-crew durum`. Ortam hazır değilse doğaçlama paket kurulmaz. Bu skill'in komutları tarayıcı gerektirmez.

Her komut JSON üretir. `--cikti dosya.json` ile dosyaya yazılır ve ekrana yalnızca özet düşer; çıktı `kanit/` klasörüne kaydedilir. **Yollar tam verilir** (ya da komut çıktı klasöründen çalıştırılır): göreli yol çalışma klasörüne göredir.

## Komutlar

| Komut | Ne verir | Hangi adımda |
|---|---|---|
| `seo-crew metin <site-adresi> --metin-yaz kanit/site-<sayfa>.txt --cikti kanit/site-<sayfa>.json` | Müşteri sayfasının ana metni, blok blok ve **kesilmeden** (uzun blok dört boşlukla başlayan devam satırlarına bölünür). Görseller `[gorsel] alt="…" dosya="…"` satırlarıyla (logo ve referans adları buradadır); başlık etiketi olmayan ama başlık gibi biçimlenmiş bloklar "başlık görünümlü" işaretiyle. **Olgular buradan okunur ve alıntılanır** | Olgu çizelgesi (B01) |
| `seo-crew metin <taslak.html> --ifade "<hedef ifade>" --cikti kanit/<sayfa>-metin.json` | Taslağın ölçümü (ayrıntı: "`seo-crew metin` taslakta ne ölçer") | Öz denetim (K01) |
| `seo-crew taslak <taslak.html> --brif <brif.md> [--sitemap <adres listesi>] [--yer-adi <ad>]… --cikti kanit/<sayfa>-taslak.json` | Biçim ve brife uyum denetimi (aşağıda). `--yer-adi`: araç listesinde olmayan mahalle, semt ya da ilçe adı (yinelenebilir); ek uyumu o adda da kritik denetlenir | Öz denetim (K02) |
| `seo-crew taslak <taslak.html> --brif <brif.md> --kardes <diger-taslak.html> [--kardes …]` | Yukarıdakine ek: kardeş taslaklarla örtüşme ve birebir yinelenen parçalar | Toplu yazım (M03, M04) |
| `seo-crew metin <taslak.html> --karsilastir <diger-taslak.html>` | İki taslağın düzyazı örtüşmesi ve yalnızca birinde geçen kelimeler (ayrıntılı bakış) | Toplu yazım (M03) |
| `seo-crew site <site-adresi> --cikti kanit/site.json` | Sitenin adres listesi (`sitemap_urlleri`); bağlantı hedeflerinin var olduğunu doğrulamak için. Site klasöründe hazır bir `site.json` varsa o kullanılır, yeniden çekilmez | Bağlantılar (I01) |

Bu skill'in ajanı yukarıdaki komutları ve `seo-crew durum`'u kullanır; başkasını kullanmaz.

## `seo-crew metin` taslakta ne ölçer

- İfadenin title, H1, description ve ilk paragraftaki durumu. **Title ve description, taslakla aynı klasördeki `ust-bilgi-<sayfa>.md` dosyasından okunur;** dosya yoksa bu ikisi "ölçülmedi" yazılır, bulgu çıkmaz.
- Uzun cümle ve paragraf payı, dolgu kümesi, etiket başlık, erteleme ifadesi, zamirle açılan bölüm, bozuk karakter, tekrar eden ifadeler, liste / tablo işareti, okunabilirlik notu.
- **Açık yer tutucular** (`[BİLGİ GEREKİYOR: …]`) sayılır (`ozet.acik_yer_tutucu`); kelimeleri kelime sayısına, tekrar listesine ve okunabilirliğe **girmez**.
- `yer_tutucu_blok` başka bir şeydir: şablondan kalmış metni (lorem ipsum, örnek ad) sayar.
- Üçlü sıralama sayısı `seo-crew taslak` ile aynı işlevden gelir; iki araç aynı sayıyı verir.
- **Kimlikler:** bu komutun bulgularındaki `kontrol` kimlikleri **içerik kontrol listesine** aittir ve her bulguda `liste: icerik` yazar. Yazım kural listesindeki aynı harfli kimlikle aynı şey değildir (ör. buradaki bir "E01" yazım kuralı E01 değildir). Teslim dosyalarına hiçbir kimlik yazılmaz.

## `seo-crew taslak` ne denetler

| Konu | Kural | Not |
|---|---|---|
| İzinli etiketler (`blockquote`, `cite` dahil); stil, sınıf, betik (`data-korunan` dışındaki her öznitelik); Markdown kalıntısı (`**`, `#`, çizgiyle liste, kod çiti); blok etiketi dışında kalan metin | K07 | |
| **Korunan metin:** `<blockquote>` içindeki ve `data-korunan` taşıyan bloklar üslup, hitap, yazım, ek uyumu ve işaret denetimlerine **girmez**; yer tutucu ve biçim denetimine girer | L07 | Sayısı `olgular.korunan_blok` içinde |
| Tek H1 ve metnin H1 ile başlaması; seviye atlama; en çok 15 H2 | G01, C12 | |
| Boş başlık (kritik); **yalnızca yer tutucudan oluşan bölüm** (yer tutucu dışında tam cümle yok); altında 12 kelimeden az gerçek içerik olan başlık | C11 | Yer tutucunun kelimeleri içerik sayılmaz. Tek yer tutuculu soru-cevap bölümü istisnadır (`olgular.soru_cevap_istisnasi`). Üçüncüsü "elle doğrula" |
| `<!--more-->` var mı, ilk paragrafın hemen ardında mı | K07 | |
| Kalan `[BİLGİ GEREKİYOR: …]` yer tutucular, bölümleriyle | K05 | Varsa durum "yayına hazır değil" |
| Bozuk ve görünmez karakter | F01 | |
| Etiket başlık; başlıkta uzun cümle / telefon; başlıkta emoji; paragrafta birden çok kalın vurgu; ünlem sayısı | G03, G04, E15 | |
| Bağlantı metni ("tıklayın", "buraya"…); aynı bölümde aynı hedefe birden çok bağlantı; sayfada aynı hedefe ikiden çok bağlantı; H1'de bağlantı | I02 | |
| **Brifle karşılaştırma:** brifin yapı tablosundaki başlıklardan taslakta olmayan, taslakta olup brifte olmayan, sırası ya da seviyesi değişen | C01 | Eşleştirme Türkçe karakter ve büyük-küçük harf farkını yok sayar; yakın yazımlar eşleşir |
| Brifin iç bağlantı tablosunda olmayan hedef; brifte olup kullanılmayan hedef; brifin aynı hedefi birden çok bölümden istemesi | I01, I03 | Brifin başlık ağacı dışında bıraktığı blokların ("metin yazılmaz") bağlantıları beklenmez: `baglanti_karsilastirma.blok_disi_sayilmayan` |
| Adres listesi verildiyse: hedef sitede var mı (dış bağlantılar denetlenmez) | I01 | |
| İlk paragrafta erteleme ifadesi | D03 | |
| Üstünlük ifadeleri, cümleleriyle | E14 | Her biri: kanıtı yanında mı, değilse çıkar |
| Dolgu kalıpları; resmî dil ifadeleri ve art arda "-maktadır" cümleleri; çeviri kokulu ifadeler | E04, E05, E06 | |
| **Üçlü sıralama:** tek kelimelik sıfat / soyut ad üçlüleri, cümleleriyle (`olgular.uclu_siralama.kalip`). Özel ad, hizmet, adım ve sayı sıralamaları sayılmaz (`sayim_disi`) | E07 | Eşiği aşınca bulgu; "elle doğrula" |
| Diğer kalıp cümle biçimleri: "… değil, …", kendi sorusunu yanıtlama, soru biçiminde çağrı, "-arak / -erek" yorum kuyruğu | E07 | Sayıdır; "elle doğrula" |
| Metnin kendisinden söz etme: "bu yazıda anahtar kelime olarak…", "arama hacmi", "yakında eklenecek", araç ve uzman adları | E13 | Yüksek; "elle doğrula" |
| Konu olarak "anahtar kelime", "SEO uyumlu" | E13 | İşletme SEO satıyorsa ya da brif ifadeyi yan ifade olarak veriyorsa bulgu çıkmaz; değilse düşük, "elle doğrula" |
| Hitap: "siz" işaretleri (zamir, `-nız / -niz` ekli kelime, cümle sonunda çoğul emir) ve "sen" işaretleri (zamir, `-abilirsin` türü ek, yalın emir, "kargon" türü iyelik), **kelime kelime listelenir** (`olgular.hitap`) | E12 | İkisi birlikteyse bulgu. Sezgisel; "elle doğrula". Cümle ortasındaki emir ("doldurun ve…") sayılmayabilir |
| **Ek uyumu:** kesme işaretli özel adlarda ek ("İzmir'de", "Muş'ta", "Ağrı'ya") | F09 | Yer adlarında kritik: 81 il, üç büyük şehrin merkez ilçeleri ve `--yer-adi` ile verilen adlar. Marka ve yabancı adlarda düşük, "elle doğrula" (okunuşa göre ek alırlar: "Ads'te" yazımı doğru olabilir). Denetlenip uygun bulunanlar da listelenir (`olgular.ek_uyumu.uygun`). Tamamı büyük harfli kısaltmalar denetlenmez |
| Sayı biçimi (`20%`, `1,500`), ondalık nokta, "TL" ile "₺" karışık; uzun çizgi; düz ve kıvrık kesme işareti / tırnak birlikte | F05, F10 | |
| Taslakta ve yanındaki üst bilgi, notlar, değişiklikler dosyalarında kural kimliği, araç ya da uzman adı | K08 | "elle doğrula" (ör. "B12 vitamini" yanlış işaret verebilir) |
| Yanındaki `ust-bilgi-<sayfa>.md`: description uzunluğu; H1 taslaktakiyle aynı mı | H03, K06 | Dosya `taslak-<sayfa>.html` ile aynı klasörde ve aynı `<sayfa>` adıyla olmalı |
| Kardeş taslaklar: düzyazı örtüşmesi (%60 ve üzeri kritik); birebir aynı açılış cümlesi, kapanış paragrafı, soru başlığı, H1, title, description | M03, M04 | |

## Çıktıyı okuma

- `ozet.durum`: **bloke** (kritik bulgu var) · **yayına hazır değil** (açık yer tutucu var) · **yayına hazır** (araç denetiminden geçti). Bu yalnızca aracın sonucudur: yayın kararı değildir, "yayınlanmamalı" hükmünü araç vermez (J06 yazarın ve içerik denetiminin işidir).
- **Kritik bulgular (bloke eden kodlar):** `h1_sayisi` (tek H1 yok) · `bos_baslik` · `izinsiz_etiket` (yalnızca `script`, `style`, `iframe` varsa) · `bozuk_karakter` · `ek_uyumu` (yer adında) · `hedef_sitede_yok` (bağlantı hedefi adres listesinde yok) · `kardes_ortusmesi` (%60 ve üzeri). Brifteki başlığın eksik olması yüksektir, kritik değildir: gerekçesi notlarda yazılı bir çıkarma kalabilir.
- `bulgular`: her biri `kontrol` (kural kimliği), `onem` (kritik / yuksek / orta / dusuk), `kod`, `mesaj`, `kanit`; `elle_dogrula: true` ise işaret sezgiseldir, metni okuyup karar verilir.
- `olgular`: başlık ağacı (her başlığın altındaki kelime sayısıyla), bağlantılar, yer tutucular, `yapi_karsilastirma`, `baglanti_karsilastirma`, `kalip_cumle_bicimleri`, `uclu_siralama`, `hitap`, `ek_uyumu`, `korunan_blok`, `isaret_bicimi`, `kardesler`. Sayılar elle yeniden sayılmaz.
- `olculmeyen`: çalışmayan denetimler ve nedeni. "Ölçülmedi" geçti sayılmaz; notlar dosyasına yazılır.
- `hata`: komut çalışamadıysa nedeni (dosya yok, HTML değil). Bu durumda kanıt dosyası yazılmaz.

## Aracın görmedikleri (yazar kendi okur)

| Kural | Neden |
|---|---|
| B01-B12 (bilgi ve kaynak) | Bir sayının olgu çizelgesinde olup olmadığını araç bilemez: sadakat geçişi elle yapılır |
| D01, D04-D08 | Yanıtın ilk paragrafta olup olmadığı, bölümün tek başına anlaşılırlığı |
| E01, E08-E11 | Açıklık, yargı kelimesi, eş anlamlı döndürme, bağlaç yığılması |
| F02-F04, F06-F08 | Ayrı yazılan "de / da / ki / mi", kesme işaretinin yeri, başlık büyük harfi, tarih, düzeltme işareti |
| L07 | Korunan metnin harfi harfine aynı kaldığını araç karşılaştırmaz: eski sayfanın metin dosyasıyla elle karşılaştırılır |
| H01-H02, H04-H08 | Title seçimi, değiştirme testi, alt metinler |
| I04-I05 | Tek çağrı, telefon yazımı |
| J01-J08 | Mevzuat |

## Sayfa nasıl okunur

- Müşteri sitesi `seo-crew metin <url> --metin-yaz` ile okunur; olgu ve alıntı kaynağı o metin dosyasıdır.
- Sayfa çekme aracı sayfayı özetletir: genel bakış içindir, **ondan olgu alınmaz**.
- Araçların okuyamadığı sayfada `curl` kullanılabilir (olağan tarayıcı kullanıcı ajanı); engel ya da doğrulama sayfası aşılmaz.
- Sahibi olunmayan siteye yalnızca normal ziyaretçi istekleri atılır (saniyede bir istekten sık değil).

## Yerel / test sunucusu

Araçlar `localhost` ve özel IP'lere istek atmaz. Yayın öncesi bir siteyi okumak için kullanıcı host'u kendisi tanımlar (ajan kendiliğinden ayarlamaz):

```bash
SEO_CREW_YEREL="localhost:3000" ~/.claude/seo-crew-tools/seo-crew metin http://localhost:3000/hizmet/ --metin-yaz kanit/site-hizmet.txt
```
