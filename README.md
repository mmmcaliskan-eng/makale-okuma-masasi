# makale-okuma-masasi

Bir iktisat ya da sosyal bilim makalesini (`.docx`) dergiye göndermeden önce inceleyen, iki dilli bir okuma ve düzenleme sayfası kuran, sonunda **izlenen değişiklikli Word** üreten bir **agent skill**.

*An agent skill for pre-submission manuscript review: checklist and numeric consistency checks, a bilingual sentence-aligned reading page with one-click fixes, and a tracked-changes Word file at the end.*

## Akış

1. **İnceleme raporu**: masa başı kontrol, sayısal tutarlılık, ekonometri ve üslup.
2. **Okuma masası**: solda özgün İngilizce, sağda cümle cümle hizalı Türkçe. Sorunlu cümleler kategoriye göre işaretlidir; öneri tek tıkla uygulanır.
3. **Düzenleme**: kendi metninizi yazın ya da sonraya yönlendirme bırakın.
4. **Word**: kelime düzeyinde izlenen değişiklikli dosya ve temiz nihai kopya. Doğrulama betiği, değişiklikler reddedildiğinde özgün metnin aynen geri geldiğini denetler.

## Kurulum

Gerekenler: Python 3.10+, [pandoc](https://pandoc.org), `pip install -r requirements.txt`

```bash
git clone https://github.com/mmmcaliskan-eng/makale-okuma-masasi ~/.claude/skills/makale-okuma-masasi   # Claude Code
git clone https://github.com/mmmcaliskan-eng/makale-okuma-masasi ~/.grok/skills/makale-okuma-masasi     # Grok Build
```

Sayfanın bulut kaydı ve sayfa içinden modele yazdırma özellikleri Claude artifact ortamına bağlıdır. Başka yerde sayfa açılır ve düzenlemeler tarayıcıda (localStorage) tutulur.

Üslup adımı için [humanizer-iktisat](https://github.com/mmmcaliskan-eng/humanizer-iktisat) önerilir.

## Betikler

| Betik | İş |
|---|---|
| `parse_manuscript.py` | Makaleyi blok ve cümlelere ayırır |
| `build_data.py` | Çeviri ve önerileri sayfa verisine dönüştürür |
| `make_page.py` | Okuma sayfasını üretir |
| `stat_checks.py` | t, p, güven aralığı, MDE, uzun dönem çarpanı |
| `resolve_edits.py` | Kaydedilen düzenlemelerden son metni çıkarır |
| `redline.py` | İzlenen değişiklikli Word |
| `accept_clean.py` | Denklemleri koruyarak temiz kopya |
| `verify_redline.py` | Word çıktılarını doğrular |

`references/` içindeki örnekler kurgusaldır.

## Gizlilik

Hakemlik için size gönderilmiş yayımlanmamış makaleleri, derginin yapay zekâ politikası izin vermiyorsa bir modele yüklemeyin.

Lisans: MIT.
