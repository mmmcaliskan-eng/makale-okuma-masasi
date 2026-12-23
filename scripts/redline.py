"""Özgün docx üzerine kelime düzeyinde izlenen değişiklik (w:ins / w:del) işler, Değişiklikleri İzle'yi açar.

Kullanım:
  python3 redline.py --orig makale.docx --data data_served.json --final final.json \
      --author "Revizyon" --out makale_revize.docx [--merge-runs /mnt/skills/public/docx/scripts/merge_runs.py]
Ardından mutlaka:
  python3 /mnt/skills/public/docx/scripts/office/validate.py makale_revize.docx --original makale.docx --author "Revizyon"
  python3 verify_redline.py ...   (reddet == özgün, kabul et içinde her yeni cümle)
Kurallar:
- Cümle büyük ölçüde değiştiyse (benzerlik < 0.6) eski cümle bütün olarak silinir, yeni bütün olarak eklenir;
  küçük değişikliklerde yalnızca değişen kelimeler işaretlenir.
- Silinen cümleyle birlikte bir bitişik boşluk da silinir.
- Etiketler (<strong>, <sub>) eklenen metinde düz metne iner; eşit kalan kısımların biçimi korunur.
- Matematik (OMML) içeren cümleler eşleşmez; bu betik onları atlar ve "missing" diye bildirir.
"""
import json, re, copy, sys, difflib, html, argparse, os, shutil, subprocess, zipfile, tempfile
from collections import defaultdict
from lxml import etree
ap = argparse.ArgumentParser()
ap.add_argument('--orig', required=True); ap.add_argument('--data', required=True); ap.add_argument('--final', required=True)
ap.add_argument('--author', default='Revizyon'); ap.add_argument('--out', required=True)
ap.add_argument('--merge-runs', default='/mnt/skills/public/docx/scripts/merge_runs.py')
ap.add_argument('--date', default='2026-01-01T00:00:00Z')
a = ap.parse_args()
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'; XML = 'http://www.w3.org/XML/1998/namespace'
q = lambda t: '{%s}%s' % (W, t)
tmp = tempfile.mkdtemp(); un = os.path.join(tmp, 'un')
zipfile.ZipFile(a.orig).extractall(un)
if os.path.exists(a.merge_runs): subprocess.run([sys.executable, a.merge_runs, un + '/'], check=True, stdout=subprocess.DEVNULL)
D = json.load(open(a.data, encoding='utf-8')); final = json.load(open(a.final, encoding='utf-8'))
S = {s['id']: s for b in D['blocks'] for s in b.get('sents', [])}
order = {s: i for i, s in enumerate(S)}
plain = lambda h: html.unescape(re.sub(r'<[^>]+>', '', h))
docp = os.path.join(un, 'word', 'document.xml')
tree = etree.parse(docp); body = tree.getroot().find(q('body'))
nid = [9000]
def newid(): nid[0] += 1; return str(nid[0])
def mk(tag):
    e = etree.Element(q(tag)); e.set(q('id'), newid()); e.set(q('author'), a.author); e.set(q('date'), a.date); return e
def runs_of(p):
    return [r for r in p.iter(q('r')) if r.getparent().tag != q('del') and r.getparent().tag in (q('p'), q('hyperlink'), q('ins'))]
def rtext(r):
    s = ''
    for c in r:
        if c.tag == q('t'): s += c.text or ''
        elif c.tag == q('tab'): s += '\t'
        elif c.tag in (q('br'), q('cr')): s += '\n'
    return s
def ptext(p): return ''.join(rtext(r) for r in runs_of(p))
def split_at(p, pos):
    acc = 0
    for r in runs_of(p):
        t = rtext(r); n = len(t)
        if acc == pos: return
        if acc < pos < acc + n:
            ts = [c for c in r if c.tag == q('t')]
            if len(ts) != 1 or any(c.tag in (q('tab'), q('br')) for c in r): raise RuntimeError('karmaşık run: ' + repr(t[:60]))
            k = pos - acc; r2 = copy.deepcopy(r)
            ts[0].text = t[:k]; ts[0].set('{%s}space' % XML, 'preserve')
            t2 = [c for c in r2 if c.tag == q('t')][0]; t2.text = t[k:]; t2.set('{%s}space' % XML, 'preserve')
            r.addnext(r2); return
        acc += n
def runs_in(p, x, y):
    split_at(p, x); split_at(p, y); out, acc = [], 0
    for r in runs_of(p):
        n = len(rtext(r))
        if acc >= x and acc + n <= y and n > 0: out.append(r)
        acc += n
    return out
def delete(p, x, y):
    for r in runs_in(p, x, y):
        d = mk('del'); r.addprevious(d); d.append(r)
        for t in r.findall(q('t')): t.tag = q('delText'); t.set('{%s}space' % XML, 'preserve')
def insert(p, pos, text):
    split_at(p, pos); acc, before, anchor = 0, None, None
    for r in runs_of(p):
        n = len(rtext(r))
        if acc == pos and n > 0: anchor = r; break
        acc += n; before = r
    src = before if before is not None else anchor
    nr = etree.Element(q('r'))
    if src is not None and src.find(q('rPr')) is not None: nr.append(copy.deepcopy(src.find(q('rPr'))))
    t = etree.SubElement(nr, q('t')); t.text = text; t.set('{%s}space' % XML, 'preserve')
    ins = mk('ins'); ins.append(nr)
    if anchor is not None: anchor.addprevious(ins)
    elif before is not None: (before if before.getparent().tag != q('ins') else before.getparent()).addnext(ins)
    else: p.append(ins)
# hazırlık: sayfa sonu işaretleri ve parçalı metin düğümleri
for e in list(body.iter(q('lastRenderedPageBreak'), q('proofErr'))): e.getparent().remove(e)
for r in body.iter(q('r')):
    ts = [c for c in r if c.tag == q('t')]
    if len(ts) > 1 and all(c.tag in (q('t'), q('rPr')) for c in r):
        ts[0].text = ''.join(t.text or '' for t in ts); ts[0].set('{%s}space' % XML, 'preserve')
        for t in ts[1:]: r.remove(t)
paras = list(body.iter(q('p')))
tok = lambda s: re.findall(r'\s+|[^\s]+', s)
loc, missing = {}, []
for k in sorted(final, key=lambda x: order[x]):
    old = plain(S[k]['en'])
    for pi, p in enumerate(paras):
        i = ptext(p).find(old)
        if i >= 0: loc[k] = (pi, i, old); break
    else: missing.append(k)
byp = defaultdict(list)
for k, (pi, i, old) in loc.items(): byp[pi].append((i, k, old))
for pi, items in byp.items():
    p = paras[pi]
    for i, k, old in sorted(items, reverse=True):
        new = plain(final[k])
        if new == '':
            pt = ptext(p); x, y = i, i + len(old)
            if y < len(pt) and pt[y] == ' ': y += 1
            elif x > 0 and pt[x - 1] == ' ': x -= 1
            delete(p, x, y); continue
        ot, nt = tok(old), tok(new)
        sm = difflib.SequenceMatcher(None, ot, nt, autojunk=False)
        ops = [('replace', 0, len(ot), 0, len(nt))] if sm.ratio() < 0.6 else sm.get_opcodes()
        offs = [0]
        for t_ in ot: offs.append(offs[-1] + len(t_))
        for tag, i1, i2, j1, j2 in reversed(ops):
            if tag == 'equal': continue
            x, y = i + offs[i1], i + offs[i2]; text = ''.join(nt[j1:j2])
            if tag in ('replace', 'delete'): delete(p, x, y)
            if tag in ('replace', 'insert') and text: insert(p, x, text)
tree.write(docp, xml_declaration=True, encoding='UTF-8', standalone=True)
sp = os.path.join(un, 'word', 'settings.xml'); s = open(sp, encoding='utf-8').read()
if 'trackRevisions' not in s:
    for t in ['doNotTrackMoves', 'doNotTrackFormatting', 'documentProtection', 'autoFormatOverride', 'styleLockTheme', 'styleLockQFSet', 'defaultTabStop']:
        m = re.search(r'<w:' + t + r'[ />]', s)
        if m: s = s[:m.start()] + '<w:trackRevisions/>' + s[m.start():]; break
    open(sp, 'w', encoding='utf-8').write(s)
if os.path.exists(a.out): os.remove(a.out)
with zipfile.ZipFile(a.out, 'w', zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(un):
        for f in files:
            full = os.path.join(root, f); z.write(full, os.path.relpath(full, un))
shutil.rmtree(tmp)
print('işlenen', len(loc), '| bulunamayan', missing)
