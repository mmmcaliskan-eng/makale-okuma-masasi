"""blocks.json + çeviri dosyaları + öneriler → data.json (okuma sayfasının verisi).

Kullanım:
  python3 build_data.py --work work/ --tr work/tr1.txt work/tr2.txt ... --issues work/issues.py \
      [--table-dict work/tablo_sozluk.json] --out site/data.json

Çeviri dosyası biçimi: her satır "s123|||Türkçe cümle" (başlıklar dahil; kaynakça başlığı için "hRef|||Kaynakça").
issues.py biçimi: references/platform.md içindeki add(...) çağrıları.
Betik eksik çeviriyi, fazladan kimliği ve öneri kimliği hatalarını yazar; hepsi 0 olmadan yayımlamayın.
"""
import json, re, argparse, os
from bs4 import BeautifulSoup
ap = argparse.ArgumentParser()
ap.add_argument('--work', required=True); ap.add_argument('--tr', nargs='+', required=True)
ap.add_argument('--issues', required=True); ap.add_argument('--table-dict'); ap.add_argument('--out', required=True)
a = ap.parse_args()

ns = {}; exec(open(a.issues, encoding='utf-8').read(), ns); I = ns['I']
blocks = json.load(open(os.path.join(a.work, 'blocks.json'), encoding='utf-8'))
tr = {}
for f in a.tr:
    for line in open(f, encoding='utf-8'):
        line = line.rstrip('\n')
        if '|||' in line: k, v = line.split('|||', 1); tr[k.strip()] = v.strip()
fi = 0
for b in blocks:
    if b['type'] == 'front': b['id'] = f'f{fi}'; fi += 1
ids, missing = [], []
for b in blocks:
    for s in b.get('sents', []):
        ids.append(s['id'])
        if s['id'] in tr: s['tr'] = tr[s['id']]
        else: missing.append(s['id'])
allids = set(ids) | {b['id'] for b in blocks if 'id' in b}
print('eksik çeviri:', len(missing), missing[:15])
print('fazla çeviri kimliği:', [k for k in tr if k not in ids][:15])
print('öneri:', len(I), '| hatalı öneri kimliği:', [i['id'] for i in I if i['id'] not in allids])

# Tablo çevirisi: genel sözlük + makaleye özgü sözlük
D = {'Variable': 'Değişken', 'Definition': 'Tanım', 'Source': 'Kaynak', 'Coverage': 'Kapsam', 'Countries': 'Ülke',
     'Country': 'Ülke', 'Observations': 'Gözlem', 'Mean': 'Ortalama', 'Median': 'Medyan', 'Min': 'Min', 'Max': 'Maks',
     'Model': 'Model', 'Specification': 'Spesifikasyon', 'Yes': 'Evet', 'No': 'Hayır', 'Within R²': 'Grup içi R²',
     'Main model': 'Ana model', 'Standard errors': 'Standart hatalar', 'Clustered by country': 'Ülkeye göre kümelenmiş',
     'Country and year fixed effects': 'Ülke ve yıl sabit etkileri', 'Year effects': 'Yıl etkileri',
     'Instruments': 'Araçlar', 'Hypothesis': 'Hipotez', 'Result': 'Sonuç', 'Reference': 'Referans',
     'No controls': 'Kontrolsüz', 'Year dummies': 'Yıl kuklaları', 'Standard deviation': 'Standart sapma',
     'Standard error': 'Standart hata', 'Gross domestic product': 'Gayri safi yurt içi hasıla'}
if a.table_dict: D.update(json.load(open(a.table_dict, encoding='utf-8')))
def tcell(t):
    k = re.sub(r'\s+', ' ', t).strip()
    if k in D: return D[k]
    k2 = re.sub(r'(\d+) countries', r'\1 ülke', k).replace(' obs.', ' gözlem').replace(' only', ' yalnızca').replace(' and ', ' ve ')
    return k2 if k2 != k else None
untr = set()
for b in blocks:
    if b['type'] == 'table':
        s = BeautifulSoup(b['html'], 'html.parser')
        for c in s.find_all(['td', 'th']):
            v = tcell(c.get_text(' ', strip=True))
            if v: c.clear(); c.append(v)
            elif re.search(r'[a-z]{4,} [a-z]{3,}', c.get_text()): untr.add(c.get_text(' ', strip=True))
        b['html_tr'] = str(s)
if untr: print('çevrilmemiş tablo hücreleri (tablo_sozluk.json\'a ekleyin):', sorted(untr)[:40])
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
json.dump({'blocks': blocks, 'issues': I}, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('data.json KB', os.path.getsize(a.out) // 1024, '| düzeltilebilir öneri', sum(i['fix_en'] is not None for i in I))
