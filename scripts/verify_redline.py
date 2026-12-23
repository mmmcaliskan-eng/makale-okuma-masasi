"""Word çıktılarını doğrular (pandoc gerekir).

Kullanım:
  python3 verify_redline.py --orig makale.docx --revize makale_revize.docx [--nihai makale_nihai.docx] \
      --data data_served.json --final final.json
Geçmesi gerekenler: reddet == özgün, her yeni cümle kabul görünümünde, silinenler yok, nihai == kabul, denklem sayısı korunmuş.
"""
import argparse, subprocess, re, json, html, zipfile
ap = argparse.ArgumentParser()
for k in ('orig', 'revize', 'data', 'final'): ap.add_argument('--' + k, required=True)
ap.add_argument('--nihai'); a = ap.parse_args()
def txt(f, mode=None):
    cmd = ['pandoc', f, '-t', 'plain', '--wrap=none'] + ([f'--track-changes={mode}'] if mode else [])
    return re.sub(r'\s+', ' ', subprocess.run(cmd, capture_output=True, text=True).stdout)
plain = lambda h: html.unescape(re.sub(r'<[^>]+>', '', h))
D = json.load(open(a.data, encoding='utf-8')); F = json.load(open(a.final, encoding='utf-8'))
S = {s['id']: s for b in D['blocks'] for s in b.get('sents', [])}
orig, acc, rej = txt(a.orig), txt(a.revize, 'accept'), txt(a.revize, 'reject')
ok = True
def chk(name, cond, extra=''):
    global ok; ok &= bool(cond); print(('GEÇTİ ' if cond else 'KALDI ') + name, extra)
chk('reddet == özgün', rej == orig)
miss = [k for k, v in F.items() if plain(v) and plain(v) not in acc]; chk('yeni cümleler kabul görünümünde', not miss, miss)
left = [k for k, v in F.items() if not plain(v) and plain(S[k]['en']) in acc]; chk('silinen cümleler gitmiş', not left, left)
mc = lambda f: zipfile.ZipFile(f).read('word/document.xml').decode('utf-8').count('<m:oMath')
chk('denklem sayısı (revize)', mc(a.revize) == mc(a.orig), f'{mc(a.revize)}/{mc(a.orig)}')
if a.nihai:
    chk('nihai == kabul', txt(a.nihai) == acc); chk('denklem sayısı (nihai)', mc(a.nihai) == mc(a.orig))
print('SONUÇ:', 'hepsi geçti' if ok else 'düzeltilmesi gereken var')
