# Word çıktısı: izlenen değişiklikli ve temiz nihai

`/mnt/skills/public/docx/...` yolları Claude'un docx skill'ine aittir; o skill yoksa validate.py adımlarını atla, verify_redline.py yeterlidir.

```bash
# 1. güncel veriyi ve kayıtları al
#    read_file(slug, paths=["data.json"])  → data_served.json
#    db_list(slug, "edits", limit=1000, as_file=true) → edits.txt
python3 scripts/resolve_edits.py --data data_served.json --edits edits.txt --out final.json
# 2. izlenen değişiklik
python3 scripts/redline.py --orig makale.docx --data data_served.json --final final.json --author "Revizyon" --out makale_revize.docx
python3 /mnt/skills/public/docx/scripts/office/validate.py makale_revize.docx --original makale.docx --author "Revizyon"
# 3. temiz nihai (LibreOffice ile DEĞİL)
python3 scripts/accept_clean.py --in makale_revize.docx --out makale_nihai.docx
python3 /mnt/skills/public/docx/scripts/office/validate.py makale_nihai.docx --original makale.docx
# 4. doğrula
python3 scripts/verify_redline.py --orig makale.docx --revize makale_revize.docx --nihai makale_nihai.docx --data data_served.json --final final.json
```

Kurallar:
- "Değişiklikleri izle açık olsun" → settings.xml'e `<w:trackRevisions/>` (redline.py ekler); nihai dosyada kaldırılır.
- Yazar adı varsayılan "Revizyon"; kullanıcı kendi adını isterse onu kullan. Hakemlik/editörlükte isim görünmesi istenmeyebilir.
- `accept_changes.py` (LibreOffice) bir dergi şablonunda OMML denklemlerini **sildi**; nihai kopyayı accept_clean.py ile üret ve denklem sayısını kontrol et.
- LibreOffice önizlemesi bu şablondaki denklemleri özgün dosyada da çizmiyor; önizlemede görünmemeleri hata değildir (XML'de `<m:oMath` say).
- Benzerlik < 0.6 olan cümleler bütün sil + bütün ekle; diğerleri kelime düzeyinde. Bu, ağır yeniden yazımlarda okunur bir izleme verir.
- Gönderimden önce görsel kontrol: `soffice --convert-to pdf` + `pdftoppm` ile değişiklik içeren 1–2 sayfayı oku.
- Platformda kaydedilmiş bir düzenlemede, sayfa içi sohbette önerilip uygulanmamış bir şey varsa kullanıcıya bir cümleyle hatırlat; kaydedilen hâli esas al.
- Sonradan elle düzeltme istenirse: önce `db_write` ile platform kaydını güncelle (Türkçesi dahil), sonra final.json'u güncelleyip iki dosyayı **baştan** üret (üst üste ekleme yapma).
