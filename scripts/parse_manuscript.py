"""Makaleyi (docx) bloklara ve cümlelere ayırır.

Kullanım:
  pandoc makale.docx -t html5 --mathjax --extract-media=media -o makale.html
  python3 parse_manuscript.py makale.html --out-dir work/

Çıktılar:
  work/blocks.json  — sayfanın okuduğu blok listesi (h, p, li, front, table, eq, fig, refs)
  work/sents.tsv    — "id<TAB>İngilizce cümle"; çeviri bu kimliklerle yazılır
Kimlikler (s1, s2, …) çeviri, öneri ve Word düzeltmesi boyunca sabit kalır:
parse sonrası çeviri başladıysa betiği yeniden çalıştırmayın.
"""
import re, json, sys, argparse
from bs4 import BeautifulSoup, NavigableString, Tag

ap = argparse.ArgumentParser()
ap.add_argument('html'); ap.add_argument('--out-dir', default='.')
ap.add_argument('--front-until', default='Highlights|Abstract',
                help='Ön kısmı (başlık, yazarlar) bitiren ilk başlık metni (regex)')
a = ap.parse_args()

s = BeautifulSoup(open(a.html, encoding='utf-8').read(), 'html.parser')
top = [c for c in s.children if isinstance(c, Tag)]
ABBR = ['et al.', 'e.g.', 'i.e.', 'No.', 'vs.', 'U.S.', 'cf.', 'Fig.', 'Eq.']

def inner(el):
    out = []
    for c in el.children:
        if isinstance(c, NavigableString): out.append(str(c))
        elif c.name in ('sub', 'sup', 'em', 'strong'): out.append(f'<{c.name}>{inner(c)}</{c.name}>')
        elif c.name == 'span' and 'math' in (c.get('class') or []): out.append(c.get_text())
        else: out.append(inner(c))
    return re.sub(r'\s+', ' ', ''.join(out)).strip()

def split_sents(h):
    p = h
    for ab in ABBR: p = p.replace(ab, ab.replace('.', '§'))
    maths = []
    def mm(m): maths.append(m.group(0)); return f'¤{len(maths)-1}¤'
    p = re.sub(r'\\\(.*?\\\)', mm, p)
    parts = re.split(r'(?<=[.?!])\s+(?=[A-Z"“(\[¤<ΔΣ])', p)
    res = []
    for x in parts:
        x = x.replace('§', '.')
        x = re.sub(r'¤(\d+)¤', lambda m: maths[int(m.group(1))], x)
        if x.strip(): res.append(x.strip())
    return res

blocks, sid, state = [], 0, 'front'
def add_para(h, kind='p'):
    global sid
    m = []
    for x in split_sents(h):
        sid += 1; x = {'id': f's{sid}', 'en': x}
        if m and m[-1]['en'] in ('Note.',): x['en'] = 'Note. ' + x['en']; m[-1] = x
        else: m.append(x)
    if m: blocks.append({'type': kind, 'sents': m})

head_re = re.compile(r'^(\d+(?:\.\d+)*)\.\s+\S')
front_re = re.compile(r'^(' + a.front_until + r')$')
for el in top:
    txt = re.sub(r'\s+', ' ', el.get_text(' ', strip=True))
    if state == 'front':
        if front_re.match(txt): state = 'body'
        else:
            if el.name != 'table' and txt: blocks.append({'type': 'front', 'html': inner(el)})
            continue
    if state == 'refs':
        if el.name == 'ol':
            blocks.append({'type': 'refs', 'items': [re.sub(r'\s+', ' ', li.get_text(' ', strip=True)) for li in el.find_all('li', recursive=False)]})
        elif txt: blocks.append({'type': 'front', 'html': inner(el)})
        continue
    if el.name in ('p', 'blockquote') and el.find('img'):
        blocks.append({'type': 'fig', 'src': el.find('img')['src'].split('/')[-1]}); continue
    if el.name == 'table':
        m = el.select('span.math.display')
        if m:
            tex = re.sub(r'^\\\[|\\\]$', '', m[0].get_text().strip()).strip()
            nums = re.findall(r'\((\d+)\)\s*$', txt)
            blocks.append({'type': 'eq', 'tex': tex, 'num': nums[-1] if nums else ''})
        else:
            for t in [el] + el.find_all(True):
                for at in ('style', 'class', 'width'):
                    if t.has_attr(at): del t[at]
            html = re.sub(r'<colgroup>.*?</colgroup>', '', str(el), flags=re.S)
            blocks.append({'type': 'table', 'html': re.sub(r'\s+', ' ', html)})
        continue
    if el.name in ('ul', 'ol'):
        for li in el.find_all('li', recursive=False): add_para(inner(li), 'li')
        continue
    if el.name == 'blockquote': add_para(inner(el)); continue
    if txt in ('References', 'Kaynakça', 'Kaynaklar'):
        blocks.append({'type': 'h', 'level': 1, 'sents': [{'id': 'hRef', 'en': txt}]}); state = 'refs'; continue
    if el.name == 'p':
        if head_re.match(txt) and len(txt) < 90 and not txt.endswith('.'):
            sid += 1
            blocks.append({'type': 'h', 'level': txt.split(' ')[0].count('.'), 'sents': [{'id': f's{sid}', 'en': txt}]}); continue
        st = el.find('strong')
        if txt in ('Highlights', 'Abstract', 'Abbreviations') or txt.startswith('Please indicate') or \
           (st and el.get_text(strip=True) == st.get_text(strip=True) and len(txt) < 140 and txt.endswith('?')):
            sid += 1
            blocks.append({'type': 'h', 'level': 1 if txt in ('Highlights', 'Abstract', 'Abbreviations') else 3,
                           'sents': [{'id': f's{sid}', 'en': txt}]}); continue
        add_para(inner(el))

import os
os.makedirs(a.out_dir, exist_ok=True)
json.dump(blocks, open(os.path.join(a.out_dir, 'blocks.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
with open(os.path.join(a.out_dir, 'sents.tsv'), 'w', encoding='utf-8') as f:
    for b in blocks:
        for x in b.get('sents', []): f.write(f"{x['id']}\t{x['en']}\n")
print('blocks', len(blocks), 'sentences', sum(len(b.get('sents', [])) for b in blocks),
      'figures', sum(b['type'] == 'fig' for b in blocks), 'tables', sum(b['type'] == 'table' for b in blocks),
      'equations', sum(b['type'] == 'eq' for b in blocks))
