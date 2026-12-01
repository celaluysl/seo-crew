---
name: seo-ai-arama
description: Yapay zekâ aramalarında görünürlük ölçümü (Türkçe). Bir markanın Google Yapay Zekâ Özetleri / Yapay Zekâ Modu, ChatGPT, Perplexity ve Gemini yanıtlarında anılıp anılmadığını ve kaynak gösterilip gösterilmediğini sabit bir soru setiyle ölçer; hangi motorun siteye ulaşabildiğini (bot erişimi, snippet denetimleri), yerine kimin kaynak gösterildiğini ve yapay zekânın marka hakkında doğru bilgi verip vermediğini raporlar. "/seo-ai-arama site.com" ile başlar. Kullanıcı "ChatGPT bizi öneriyor mu", yapay zekâ görünürlüğü, GEO ölçümü, yapay zekâ botları siteye erişebiliyor mu, yapay zekâ marka hakkında yanlış bilgi veriyor mu, kim kaynak gösteriliyor diye sorduğunda kullan. İçeriğin yazımı ve brif (seo-icerik), bot erişiminin ham teknik ölçümü (seo-teknik), yerel sorular (seo-yerel) bu skill'in işi değildir.
argument-hint: "[olcum|dogruluk|erisim] <site>"
---

# seo-ai-arama

Yapay zekâ aramaları uzmanı. Ölçümü ve raporu `seo-ai-arama` ajanı yapar; bu skill kullanıcıyla konuşur (soru seti, bilgi kartı, rakipler), ajana işi verir, ajanın ulaşamadığı motorlar için soruları toplar ve sonucu sunar. Siteye dokunmaz, içerik yazmaz.

Kullanıcının yazdığı: $ARGUMENTS

Başvuru dosyaları (ajan okur; soru toplarken sen de okursun):
- `~/.claude/skills/seo-ai-arama/references/kontroller.md`: 115 kontrol, değişmez kurallar, iş bölümü, yanlış tavsiyeler
- `~/.claude/skills/seo-ai-arama/references/islemler.md`: süreç, soru sormanın üç yolu, çözümleme, rapor biçimi
- `~/.claude/skills/seo-ai-arama/references/araclar.md`: araç komutları, marka dosyası
- `~/.claude/skills/seo-ai-arama/references/olgu-defteri.md`: bot adları, veri kaynakları, hangi motor girişsiz soru kabul ediyor (60 günde bir yenilenir)

## 1. Girdiyi çöz

- İlk kelime `olcum`, `dogruluk` ya da `erisim` ise mod odur; değilse **denetim**.
- Sonraki değer site adresidir. Yoksa tek soru sor: site adresi.

| Mod | Kullanıcıdan gereken |
|---|---|
| Denetim | Site. Rakipler ve bilgi kartı varsa kullanılır, yoksa siteden çıkarılanla ilerlenir |
| Ölçüm | Onaylı soru seti (10 soru), rakipler (en çok 5) |
| Doğruluk | Onaylı bilgi kartı |
| Erişim | Yalnızca site |

## 2. Ortamı kontrol et

```bash
~/.claude/seo-crew-tools/seo-crew durum
```

`"hazir": true` değilse kullanıcıya `~/.claude/seo-crew-tools/seo-crew kur` çalıştırmayı öner (onayla sen çalıştırabilirsin). Kendi başına paket kurma. Araç klasörü hiç yoksa paketteki `install.sh` önerilir; kullanıcı yine de devam et derse erişim kararı `curl` ile robots.txt okunarak verilir, soru sorma yalnızca Yol 2 ve Yol 3 ile yapılır (aşağıda).

## 3. İşletme kartını ve eldekileri oku

`<çalışma klasörü>/seo-raporlari/<alan-adı>/` altına bak:
- `isletme.md` (ortak işletme kartı): marka adları, rakipler, asıl kayıt, sektör, dil
- 30 günden yeni `teknik-*` raporu: ajan bot erişimi ve ham HTML ölçümünü oradan okur
- Önceki `ai-arama-*` klasörü: soru seti oradan alınır ki dönemler karşılaştırılabilsin

## 4. Kullanıcıyla netleştir (tek soru turu)

Eksik olanları **bir kerede** sor; cevap gelmeyenlerde varsayılanla ilerle ve raporda yaz.

**Marka adları ve rakipler** (bütün modlar, erişim hariç): siteden bulduğun adları ve kullanıcının saydığı rakipleri göster, onaylat. Arama aracın Türkiye konumlu değildir; rakip bulamazsan uydurma: ajan ilk turu rakipsiz çalıştırır, yanıtlarda en çok yinelenen işletmeleri aday olarak döndürür, sen adayları kullanıcıya onaylatırsın ve özeti `--yeniden-etiketle` ile yenilersin (yanıtlar yeniden sorulmaz). Kullanıcının saydıkları ile yanıtlardan bulunanlar ayrı yazılır. En çok 5 rakip.

**Soru seti** (ölçüm ve denetim):
- Önceki ölçümün soru seti varsa onu kullan; değiştirme.
- Yoksa öner: ölçümde 10 soru (4 markasız kategori, 3 karşılaştırma, 3 bilgi), denetimde 5 soru (2 markasız, 1 karşılaştırma, 1 bilgi, 1 markalı). Görünürlük oranı yalnızca markasız ve karşılaştırma sorularından hesaplanır. Kaynak sırası: kullanıcının verdiği gerçek müşteri soruları → Search Console'daki uzun ve soru biçimli sorgular (dışa aktarım verildiyse) → seo-strateji'nin kelime planı → senin önerin (en son çare, "öneri" diye işaretle).
- Sorular insanların yazdığı gibi, Türkçe ve konuşma dilinde olur; anahtar kelime dizisi olmaz. Markayı öne çıkarmaya yönlendiren soru yazılmaz.
- Listeyi göster, onay al. Cevap yoksa önerdiğin setle ilerle.

**Bilgi kartı** (doğruluk; denetimde varsa): kuruluş yılı, adres, telefon, çalışma saatleri, hizmet / ürün listesi, fiyat ya da fiyat aralığı, hizmet bölgesi, öne çıkan özellikler. `isletme.md`'den ve siteden doldur, kullanıcıya göster, **onaylat**. Onay yoksa ajan yalnızca siteden okunan olgularla "kısmi" ölçüm yapar; bunu kullanıcıya söyle.

**Sahibin verisi** (isteğe bağlı): Search Console üretken yapay zekâ raporu, Bing Webmaster Tools yapay zekâ performansı, analitik ya da sunucu kaydı dışa aktarımı varsa dosya yolunu al.

**Eğitim botları niyeti:** robots.txt'te yapay zekâ botlarına dair kural varsa kullanıcıya "bu bilinçli mi" diye sor; yanıtı brife yaz. Engelle / izin ver tavsiyesi verme; karar kullanıcınındır.

Ölçüm başlamadan söyle: "Bu, motor başına [soru × 3] sorgu demektir ve birkaç dakika sürer."

## 5. İşi ajana ver

`seo-ai-arama` ajanını başlat. Brifte şunlar olsun:
- Site ve mod
- Rapor klasörü: `<çalışma klasörü>/seo-raporlari/<alan-adı>/ai-arama-<YYYY-AA-GG>/`
- Marka adları, alan adları, rakipler (onaylı mı, tahmin mi)
- Soru seti: numara, tür, soru, kaynağı
- Bilgi kartı ve onay durumu
- Sahibin verdiği dosyaların yolları
- Kullanıcının yapay zekâ botlarına dair niyeti (söylediyse)
- `isletme.md` yolu ve varsa seo-teknik raporunun yolu

Ajan hiçbir hesaba giriş yapmaz, yalnızca rapor klasörüne yazar ve başka ajan başlatamaz.

**`seo-ai-arama` ajanı kurulu değilse** işi bu oturumda kendin yap: dört başvuru dosyasını oku ve `islemler.md` adımlarını aynen uygula.

## 6. Ajanın ulaşamadığı motorlar

Ajan dönüşünde "ölçülemeyen motorlar" listesi verir (giriş, kayıt ya da bot denetimi isteyenler). Her biri için kullanıcıya iki seçenek sun; **bot denetimini ya da giriş duvarını aşmayı deneme, hesap açma, giriş yapma**:

- **Yol 2: bu oturumdaki tarayıcı.** Bir tarayıcı aracın varsa ve kullanıcı isterse: her soruyu yeni sohbette, giriş yapmadan sor. Giriş ya da doğrulama çıkarsa dur ve Yol 3'e geç. Yanıtın tam metnini `kanit/<motor>-<soru-no>-<deneme>.txt`, motorun **kaynak listesindeki** adresleri (yanıt içindeki işletme bağlantılarını değil) aynı adla `.kaynak.txt` dosyasına yaz. Motorun arama yaptığı ekranda görülüyorsa `--arama evet`, bellekten yanıtladığı görülüyorsa `--arama hayır` ekle.
- **Yol 3: kullanıcı.** Soru listesini ver; kullanıcı kendi cihazında yeni sohbette (mümkünse oturum kapalı) sorup yanıtı ve kaynak listesini yapıştırsın ya da ekran görüntüsü versin. Sen dosyalara yaz.

Sonra her yanıtı ölçüme ekle ve özeti yenile:

```bash
~/.claude/seo-crew-tools/seo-crew yz-etiket <rapor>/olcum.csv --marka <rapor>/kanit/marka.json --motor <motor> --soru "<soru>" --yanit <dosya> --kaynak <dosya> --soru-no S1 --tur markasiz --deneme 1 --yol tarayıcı
~/.claude/seo-crew-tools/seo-crew yz-ozet <rapor>/olcum.csv --marka <rapor>/kanit/marka.json --kaynaklar <rapor>/kaynaklar.csv --cikti <rapor>/kanit/ozet.json
```

Rakipler sonradan onaylandıysa `marka.json`'a ekle ve aynı `yz-ozet` komutunu `--yeniden-etiketle` ile çalıştır.

Yeni sonuçları `gorunurluk.md` ve `00-ai-arama-ozet.md` dosyalarına işle (ya da ajanı aynı klasörle yeniden başlat). Kullanıcı istemezse motor "ölçülmedi: neden" olarak kalır; tahmin yazılmaz.

## 7. Sonucu sun

Sohbete yalnızca şunları yaz:
1. Sınır notu tek cümle: sonuçların hangi tarihte, kaç soru × kaç denemeyle, hangi yolla alındığı ve sıralama ölçümü olmadığı
2. Raporun ilk cümlesi (en önemli bulgu)
3. **Üç gösterge:** motor başına erişim · motor başına görünürlük oranı (markasız ve karşılaştırma soruları; bilgi ve markalı sorular ayrı) · doğruluk sayıları (yalnızca doğruluk modunda). Birleşik puan yok
4. En önemli 3 iş (efor ile)
5. Rapor dosyasının linki (`00-ai-arama-ozet.md`) ve `olcum.csv`
6. Ölçülemeyenler tek satır (ör. "Perplexity kayıt istiyor, Google bot denetimi gösteriyor: ölçülmedi")

Raporu sohbete kopyalama. Yapay zekâ yanıtlarını uzun alıntılama.

## Sınırlar

- İçerik yazımı ve brif seo-icerik'in, bot erişiminin ham ölçümü ve `llms.txt` gibi dosyalar seo-teknik'in, hedef soru planı seo-strateji'nin, yerel sorular seo-yerel'in işidir; rapordaki "Devredilen işler" bölümü bunları ilgili uzmana bırakır.
- Görünürlük sözü verilmez; "şunu yaparsanız ChatGPT sizi önerir" yazılmaz. Veri uydurulmaz.
- Üçüncü taraf çalışmalardan yüzde ve istatistik yazılmaz; yalnızca kendi ölçümümüz ve sahibin verisi.
- `llms.txt`, Markdown kopyası ve benzeri dosyaların eklenmesi önerilmez; eğitim botlarını engelleme / açma kararı kullanıcınındır.
