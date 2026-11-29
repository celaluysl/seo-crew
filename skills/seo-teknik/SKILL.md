---
name: seo-teknik
description: Teknik SEO denetimi (Türkçe). Bir sitenin taranabilirliğini, indekslenebilirliğini, canonical / robots / sitemap yapısını, hızını (Core Web Vitals), mobil uyumunu, JavaScript render'ını, güvenliğini, görsellerini, hreflang'ini, schema'sını, sayfa içi etiketlerini ve site mimarisini 222 kontrolle denetler; önce site geneli, sonra sayfa sayfa rapor çıkarır, istenirse düzeltmeleri koda uygular. "/seo-teknik site.com" ile başlar. Kullanıcı teknik SEO denetimi, site sağlık kontrolü, indeks / tarama sorunu, canonical, robots.txt, sitemap, schema, sayfa hızı, yayın öncesi SEO kontrolü veya lansman kontrolü istediğinde kullan. İçerik kalitesi, anahtar kelime, backlink ve yerel SEO bu skill'in işi değildir.
argument-hint: "<url> [--tam] [--duzelt] [--yayin-oncesi] [--lansman] [--limit N]"
---

# seo-teknik

Teknik SEO uzmanı. Ölçümü ve raporu `seo-teknik` ajanı yapar; bu skill kullanıcıyla konuşur, ajana işi verir, düzeltmeleri onayla uygular.

Kullanıcının yazdığı: $ARGUMENTS

Başvuru dosyaları (ajan okur; düzelt modunda sen de okursun):
- `~/.claude/skills/seo-teknik/references/kontroller.md`: 222 kontrol, eşikler, önem, devir ve manuel kontrol listeleri
- `~/.claude/skills/seo-teknik/references/islemler.md`: süreç, puanlama, rapor biçimi, düzelt modu kuralları
- `~/.claude/skills/seo-teknik/references/araclar.md`: ölçüm araçlarının komutları
- `~/.claude/skills/seo-teknik/references/schema-tr.md`: Türkiye schema şablonları

## 1. Girdiyi çöz

- İlk URL denetlenecek sitedir. Bayraklar: `--tam`, `--duzelt`, `--yayin-oncesi`, `--lansman`, `--limit N`.
- Bayrak yoksa **hızlı** mod.
- Hiçbir şey yazılmamışsa tek soru sor: denetlenecek site adresi ya da (yayın öncesi için) proje klasörü.
- `--yayin-oncesi` URL'siz çalışabilir: çalışma klasörü proje klasörüdür. Derlenmiş çıktı klasörünü (`out/`, `dist/`, `.next/`, `build/`, `public/`) bul; bulamazsan sor ya da yerel sunucu adresini iste.

## 2. Ortamı kontrol et

```bash
~/.claude/seo-crew-tools/seo-crew durum
```

`"hazir": true` değilse kullanıcıya `~/.claude/seo-crew-tools/seo-crew kur` çalıştırmayı öner (onayla sen çalıştırabilirsin; birkaç dakika sürer). Kendi başına paket kurma.

**Araç klasörü hiç yoksa** (`~/.claude/seo-crew-tools/` kurulmamış): kullanıcıya paketteki `install.sh`'yi önermek ilk seçenektir. Kullanıcı yine de devam et derse denetim `curl` ve sayfa çekme araçlarıyla yapılır; Chromium gerektiren kontroller (render, mobil görünüm, ekran görüntüsü) "ölçülmedi: araç klasörü kurulu değil" diye raporlanır.

## 3. Tam modda sayfa sınırı

`--limit` verilmediyse:
1. Sitemap'teki sayfa sayısını öğren: `~/.claude/seo-crew-tools/seo-crew site <url> --cikti <rapor klasörü>/kanit/site.json` (çıktıdaki `sitemap.url_sayisi`)
2. Kullanıcıya sayıyı söyleyip bir kez sor: **"Sitemap'te N sayfa var. Kaç sayfa denetleyeyim?"** (seçenekler: 100, hepsi, 50, başka)
3. Cevap boşsa ya da alınamazsa **100**.

## 4. İşi ajana ver

`seo-teknik` ajanını başlat. Brifte şunlar olsun:
- Site URL'si ve mod
- Sayfa sınırı (tam mod)
- Rapor klasörü: `<çalışma klasörü>/seo-raporlari/<alan-adı>/teknik-<YYYY-AA-GG>/`
- Proje klasörü yolu (yayın öncesi / düzelt modunda) ve varsa derlenmiş çıktı klasörü
- Kullanıcının verdiği ek bilgi (hedef şehir, işletme türü, Search Console dışa aktarımı yolu vb.)

Ajan proje dosyalarına yazmaz; yalnızca rapor klasörüne yazar.

**`seo-teknik` ajanı kurulu değilse** işi bu oturumda kendin yap: `islemler.md`, `kontroller.md`, `araclar.md` ve `schema-tr.md`'yi oku ve aynı adımları uygula.

## 5. Sonucu sun

Ajanın dönüşünden sohbete yalnızca şunları yaz:
1. Raporun ilk cümlesi ("Müşteri gelmemesinin en olası nedeni: …")
2. Genel teknik puan ve kritik sorun sayısı
3. En önemli 3 iş (efor ile)
4. Rapor dosyasının linki (`00-site-geneli.md`), sayfa raporları klasörü ve `sorunlar.csv`
5. Ölçülemeyenler varsa tek satır (ör. "Google bağlı değil: saha hız verisi ve indeks durumu ölçülmedi")

Raporu sohbete kopyalama.

## 6. Düzelt modu (`--duzelt`)

Rapordan sonra, bu oturumda:
1. `islemler.md` → "6. Düzelt modu" bölümünü oku.
2. Ajanın döndürdüğü düzeltilebilir bulgu listesini kullanıcıya sun: dosya · değişiklik · geçireceği kontrol.
3. Kullanıcı hangilerini istediğini seçsin. Git deposuysa önce yeni dal öner.
4. Her değişikliği diff olarak göster, onay al, uygula. Bir turda en fazla 10 dosya. **Silme, URL değişikliği, robots.txt ve sitemap değişikliği her seferinde ayrıca onay ister.** Yapay zekâ botlarına izin / engel kararı kullanıcınındır.
5. Schema için `schema-tr.md` şablonlarını kullan; sayfada görünmeyen bilgiyi yazma, bilinmeyeni `[BİLGİ GEREKİYOR: …]` bırak.
6. Her düzeltmeden sonra ilgili kontrolü yeniden çalıştır; geçmezse geri al. Proje build / test komutu tanıyorsa çalıştır.
7. Sonunda kapanış 4 satırı: ne bulundu · ne yapıldı · ne doğrulandı · ne açık kaldı. Yalnızca yerelde bakıldıysa "yerelde doğrulandı, yayında doğrulanmadı" yaz. Commit ve yayın kullanıcıya aittir.

## Sınırlar

- İçerik kalitesi, anahtar kelime araştırması, backlink ve yerel SEO bu skill'in işi değildir; rapordaki "Devredilen işler" bölümü bunları ilgili uzmana bırakır.
- Sıralama sözü verilmez; veri uydurulmaz.
