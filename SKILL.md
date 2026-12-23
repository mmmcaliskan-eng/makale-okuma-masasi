---
name: makale-okuma-masasi
description: Bir iktisat/sosyal bilim makalesini (docx) hedef dergiye göre ön inceleme, sayısal tutarlılık ve humanize kontrolünden geçirip iki dilli okuma-düzenleme platformu kurar, sonunda izlenen değişiklikli ve temiz Word üretir. "Makaleyi incele", "okuma platformu/masası kur", "aynı sistemi bu makale için kur" istendiğinde kullan.
---

# Makale okuma masası

Kullanıcının makale inceleme işleyişi. Sırayla dört iş: **inceleme raporu → okuma platformu → kullanıcının düzenlemeleri → Word**. Kullanıcı Türkçe yazar; her şey Türkçe. Her aşamanın sonunda kullanıcıya bir sonraki adımı önerirsin; istemediği aşamaya geçmezsin.

## 0. Girişte netleştir (tek soru, gerekirse)

- **Hedef dergi** (şablona bakıp varsayma, kullanıcıya sor).
- Kullanıcının rolü: editör, hakem, gönderim öncesi yazar/danışman.
- Proje'deki editör kontrol raporu var mı? Sohbet Proje dışındaysa onu göremezsin: söyle, kullanıcı raporu eklerse karşılaştır.
- Veri seti/kod var mı? Yoksa "veri kontrolü" = raporlanan sayıların iç tutarlılığı; bunu açıkça söyle.

## 1. İnceleme raporu

1. Makaleyi oku: `pandoc makale.docx -t plain`. Derginin yazar yönergesini WebFetch ile al.
2. `references/inceleme.md` kontrol listesini uygula (masa başı, sayısal, ekonometri, kaynak).
3. Sayısal kontroller: `scripts/stat_checks.py` fonksiyonlarını Python ile çalıştır; hesapları kafadan yapma.
4. Humanize: `humanizer-iktisat` skill'i kuruluysa yükle; kalıp listesini çıkar.
5. Raporu `.md` olarak ver (biçim: inceleme.md §6). Kullanıcı başka modele (Gemini) sordurmak isterse `references/gemini-promptlari.md`; gelen raporun her iddiasını doğrula, kendi hatalarını açıkça düzelt, nihai birleşik .md ver.

## 2. Okuma platformu

`references/platform.md` ayrıntıları içerir. Özet:
1. `pandoc makale.docx -t html5 --mathjax --extract-media=media -o makale.html`
2. `python3 scripts/parse_manuscript.py makale.html --out-dir work/` → blocks.json, sents.tsv
3. sents.tsv'nin tamamını oku; çeviriyi `work/tr1.txt…` dosyalarına `s123|||çeviri` biçiminde yaz (metne sadık; sayılar özgün biçimde).
4. Önerileri `work/issues.py`'ye yaz (örnek: `references/ornek_issues.py`): her rapor bulgusu ilgili cümleye; düzeltilebilir olanlara fix_en/fix_tr.
5. `python3 scripts/build_data.py --work work --tr work/tr*.txt --issues work/issues.py [--table-dict work/tablo_sozluk.json] --out site/data.json` (eksik çeviri ve hatalı kimlik 0 olmalı; çevrilmeyen tablo hücrelerini sözlüğe ekle).
6. `python3 scripts/make_page.py --template assets/index.template.html --out site/index.html …` (store-key her makaleye farklı).
7. Playwright ile sahte Claude bağlantısıyla test et; sonra `publish_files` (index.html, data.json, image*.png), ardından `declare_capabilities` (db kuralları + sample + downloads). db kuralını `db_list(asLevel)` ile kontrol et.
8. Kullanıcıya bir paragrafta anlat: ne yapabildiği, kayıtların otomatik olduğu, Claude'a yazdırmanın kendi kullanımından düştüğü, test edemediğin şey.

## 3. Kullanıcı düzenlerken

- Kullanıcı sayfa içinden de Claude ile çalışabilir; dosyalar değişebilir. Bir şey yapmadan önce güncel `data.json` ve `edits` kaydını oku.
- "Yönlendirmelere bak" → `directives` koleksiyonunu oku, uygula, `status: tamam` yap.
- Senin platforma yazdığın her düzeltmede Türkçesini de güncelle.

## 4. Word

`references/word.md`. İzlenen değişiklikli (Değişiklikleri İzle açık) ve temiz nihai; `verify_redline.py` hepsi geçmeden gönderme. **Temiz kopyayı LibreOffice ile kabul ederek üretme** (denklemleri siliyor).

## Kalıcı kurallar

- Bir cümlenin sesini değiştirdiğinde (it → we) aynı paragraftaki bağlı cümleleri de değiştir; yeni hata üretme.
- Kullanıcının kendi yazdığı metinde terim kayması varsa uyar, sessizce bırakma.
- Kaydedilmiş düzenleme ile sayfa içi sohbetteki öneri farklıysa kaydı esas al, farkı bir cümleyle hatırlat.
- Sonuçları ve gönderilen dosyaları kısa yaz; dosyayı yol vermeden adıyla an.
