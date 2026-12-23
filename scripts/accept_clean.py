"""İzlenen değişiklikli docx'ten temiz nihai kopya üretir: w:del silinir, w:ins açılır, Değişiklikleri İzle kapanır.

Kullanım: python3 accept_clean.py --in makale_revize.docx --out makale_nihai.docx
NEDEN BU BETİK: LibreOffice ile kabul etmek (accept_changes.py) bazı dergi şablonlarındaki OMML denklemlerini SİLDİ.
Burada yalnızca revizyon işaretleri kaldırılır; denklemler, tablolar ve biçim olduğu gibi kalır.
"""
import argparse, os, zipfile, tempfile, shutil
from lxml import etree
ap = argparse.ArgumentParser(); ap.add_argument('--in', dest='inp', required=True); ap.add_argument('--out', required=True); a = ap.parse_args()
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'; q = lambda t: '{%s}%s' % (W, t)
tmp = tempfile.mkdtemp(); zipfile.ZipFile(a.inp).extractall(tmp)
dp = os.path.join(tmp, 'word', 'document.xml'); t = etree.parse(dp)
for d in list(t.iter(q('del'))):
    if d.getparent().tag != q('rPr'): d.getparent().remove(d)
for i in list(t.iter(q('ins'))):
    p = i.getparent(); idx = p.index(i)
    for c in list(i): p.insert(idx, c); idx += 1
    p.remove(i)
t.write(dp, xml_declaration=True, encoding='UTF-8', standalone=True)
sp = os.path.join(tmp, 'word', 'settings.xml'); s = open(sp, encoding='utf-8').read().replace('<w:trackRevisions/>', '')
open(sp, 'w', encoding='utf-8').write(s)
if os.path.exists(a.out): os.remove(a.out)
with zipfile.ZipFile(a.out, 'w', zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(tmp):
        for f in files:
            full = os.path.join(root, f); z.write(full, os.path.relpath(full, tmp))
math = open(dp, encoding='utf-8').read().count('<m:oMath'); shutil.rmtree(tmp)
print('yazıldı', a.out, '| denklem sayısı', math)
