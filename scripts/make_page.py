"""Şablondan okuma sayfasını üretir.

Kullanım:
  python3 make_page.py --template ../assets/index.template.html --out site/index.html \
     --title "Makale okuma masası: <kısa konu>" --h1 "Okuma masası: <kısa konu>" \
     --journal-html "<i>Hedef Dergi</i>" --journal-text "Hedef Dergi" \
     --store-key "kisaAd" --terms "ARDL, ERPT, Model 1" \
     --presets "Daha kısa ve net yaz" "Nedensel dili yumuşat" "Akademik üsluba çek, deyimleri kaldır" "'we' sesine geçir" \
     --search "Sayfanın 2-4 cümlelik tarifi (claude:search)"
store-key her makale için farklı olmalı (tarayıcı kaydı karışmasın).
"""
import argparse, json, html
ap = argparse.ArgumentParser()
for k in ('template', 'out', 'title', 'h1', 'journal-html', 'journal-text', 'store-key', 'terms', 'search'):
    ap.add_argument('--' + k, required=True)
ap.add_argument('--presets', nargs='+', required=True)
a = ap.parse_args()
p = open(a.template, encoding='utf-8').read()
rep = {'{{TITLE}}': html.escape(a.title), '{{H1}}': html.escape(a.h1), '{{JOURNAL_HTML}}': a.journal_html,
       '{{JOURNAL_TEXT}}': a.journal_text.replace("'", "\\'"), '{{STORE_KEY}}': a.store_key,
       '{{PRESETS_JSON}}': json.dumps(a.presets, ensure_ascii=False), '{{TERMS}}': a.terms.replace("'", "\\'"),
       '{{SEARCH}}': html.escape(a.search, quote=True)}
for k, v in rep.items(): p = p.replace(k, v)
assert '{{' not in p, 'doldurulmamış yer tutucu kaldı'
open(a.out, 'w', encoding='utf-8').write(p); print('yazıldı', a.out)
