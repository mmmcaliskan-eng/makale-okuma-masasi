# Okuma platformu: veri biçimleri, yetenekler, yayın, test

## Çalışma klasörü

```
work/   blocks.json, sents.tsv, tr1.txt… (çeviri), issues.py, tablo_sozluk.json
site/   index.html (make_page.py), data.json (build_data.py), image1.png… (pandoc --extract-media)
```
Kaynak docx'i ve indirilenleri ayrı, boş bir klasöre kopyala; betikleri oradan değil kendi klasöründen çalıştır.

## Çeviri kuralları (kullanıcının isteği: "metne sadık kal")

- Her cümle kendi kimliğiyle: `s123|||çeviri`. Başlıklar dahil; `hRef|||Kaynakça`. Kaynakça çevrilmez.
- **Sadakat**: yazarın gevşek/gazeteci tonu çeviride de korunur ("prices took off" → "fiyatlar uçuşa geçti"), terim kaymaları da korunur (pass-through = geçişkenlik; transmission = aktarım). Böylece sorunlar Türkçede de görünür.
- Sayılar özgün biçimde (nokta ondalık) bırakılır; sayfa başlığında bu yazar.
- \( \) matematik, <sub>, <strong> etiketleri aynen korunur.
- 600+ cümle için 3–4 dosyaya böl (≈180–250 cümle/dosya). Önce sents.tsv'nin tamamını oku.
- build_data.py "eksik çeviri: 0", "hatalı öneri kimliği: []" vermeden ilerleme.

## Öneriler (issues.py)

```python
I = []
def add(id, cat, sev, title, note, fix_en=None, fix_tr=None, pair=None):
    I.append(dict(id=id, cat=cat, sev=sev, title=title, note=note, fix_en=fix_en, fix_tr=fix_tr, pair=pair))
add("s13", "uslup", "o", "Gazeteci üslubu: 'took off'", "Açıklama…",
    "Yeni İngilizce cümle.", "Yeni Türkçe cümle.")        # Düzelt düğmesi çıkar
add("s15", "uslup", "d", "…", "…", "", "")                 # Sil düğmesi çıkar
add("s232", "ekon", "y", "…", "Yalnızca not; düzeltme yok")  # fix_en=None
add("f2", "sablon", "y", "Yazar bilgileri…", "…")           # ön kısım blokları f0, f1, …
```
- `cat`: celiski, sayi, ekon, neden, uslup, terim, sablon, sistem, kaynak. `sev`: y / o / d.
- Tablo ve şekil sorunlarını başlık cümlesine (ör. "<strong>Table 9.</strong> …" cümlesinin kimliği) bağla.
- fix_en'de sayıları, atıfları birebir koru; yeni bilgi ekleme (makaleden hesaplanan değerler hariç, kaynağını notta söyle).
- Bir cümlenin sesini/öznesini değiştiriyorsan aynı paragraftaki bağlı cümleler için de öneri yaz.
- Örnek: `ornek_issues.py` (kurgusal bir makale üzerinde birkaç öneri).
- İki cümle birlikte düzeltilmeliyse `pair="s16"` ver: ilk öneri uygulanınca eşin silme önerisi de uygulanır.

## Sayfa ve yetenekler

- `list_types` çağır (Docs/Design uymaz; bu el yapımı sayfa). `guide(topic="pages")` oku.
- make_page.py ile şablonu doldur (store-key her makale için farklı).
- Yeni artifact: `publish_files` ile index.html, data.json, image*.png; `capabilities` parametresine db/downloads verilebilir, ama sample için ayrıca `declare_capabilities` gerekir. Önerilen sıra: önce yayınla, sonra declare:
  ```json
  {"db": {"rules": [{"path": "edits", "read": "admin", "write": "admin"},
                    {"path": "directives", "read": "admin", "write": "admin"}]},
   "sample": {}, "downloads": true}
  ```
  Var olan sayfaya yetenek eklerken önce declare, sonra kodu yayınla. Sonra `db_list(edits)` ve `asLevel: "interact"` ile kuralın gizlediğini kontrol et.
- Sayfanın yaptıkları: iki sütun hizalı okuma; kategori filtresi; Öneriler sekmesi (Düzelt/Sil/Geri al); Yönlendir sekmesi (Claude'a talimat → JSON {en,tr,why} önizleme; kendi metnim; sonraya yönlendirme); Düzenleme masası (#masa: bölüme talimat, genel yönlendirme, listeler, .md indirme); otomatik kayıt (db + localStorage yedeği).

## Bulut kaydı şeması

- `edits/<sid>`: `{kind: "fix"|"own"|"ai", issue?: index, en, tr, ins?, ts}`. Boş `en` = silinmiş cümle.
- `directives/<id>`: `{target: "s12" | "genel" | "bolum:<ad>", text, status: "açık"|"tamam", ts}`.
- Kullanıcı "yönlendirmelere bak" derse: `db_list(directives)` oku, açık olanları uygula, uygulananları `status: "tamam"` yap (db_write, ifVersion ile).
- Claude'un düzenlemeleri platforma yazarken: `db_write` set, var olan belgede `ifVersion` zorunlu; önce `db_list(as_file)` ile sürümleri al ve kullanıcının yeni bir değişiklik yapıp yapmadığını kontrol et.

## Sayfa içi değişiklikler

Kullanıcı sayfanın içinden Claude ile konuşup dosyaları değiştirebilir (ör. bir önerinin fix_en'i). Word üretmeden önce **daima** `read_file(paths=["data.json"])` ile sunulan güncel data.json'u al (başkası yazdıysa `path` ile tek dosya; büyükse `paths` dosyaya kaydeder) ve yerel kopyayla farkını çıkar.

## Test (Playwright)

- `python3 -m http.server` ile sun (ölürse yeniden başlat); `/usr/bin/google-chrome` ile aç.
- Claude bağlantısı yerine sahte `window.claude = {use: async n => n==='sample' ? fakeSample : null}` enjekte eden bir test kopyası kullan; `fakeSample.json` sahte {en,tr,why} döndürsün.
- Kontrol: Düzelt → yeşil; Claude'a yazdır → Uygula → mor; kendi metnim → mavi; yönlendirme → ✎; yeniden yüklemede kalıcılık; masa görünümü; 390px telefon görünümü.
- Gerçek db ve sample'ı test edemezsin; kullanıcıya "Buluta kaydedildi" göstergesini kontrol etmesini söyle.
