"""Platformun bulut kaydındaki düzenlemelerden her cümlenin son İngilizce metnini çıkarır.

Önce: db_list(slug, collection="edits", limit=1000, as_file=true) → kaydedilen .txt (JSON satırları)
      read_file(slug, paths=["data.json"]) → sayfa içinde Claude ile yapılan değişiklikler de dahil güncel veri
Kullanım:
  python3 resolve_edits.py --data data_served.json --edits edits.txt --out final.json
Kural: kind=="fix" ise metin data.json'daki önerinin fix_en'inden alınır (sayfa içi düzeltmeler oraya yazılır);
kind "own"/"ai" ise kayıttaki en kullanılır. Boş dize = cümle silinecek.
"""
import json, argparse
from collections import Counter
ap = argparse.ArgumentParser(); ap.add_argument('--data', required=True); ap.add_argument('--edits', required=True); ap.add_argument('--out', required=True)
a = ap.parse_args()
D = json.load(open(a.data, encoding='utf-8'))
S = {s['id']: s for b in D['blocks'] for s in b.get('sents', [])}
E = {}
for line in open(a.edits, encoding='utf-8'):
    line = line.strip()
    if line: o = json.loads(line); E[o['id']] = o['data']
final = {}
for k, e in E.items():
    if k not in S: print('atlandı (cümle değil):', k); continue
    if e.get('kind') == 'fix':
        iss = D['issues'][e['issue']]
        if iss['id'] != k or iss['fix_en'] is None: print('UYARI: öneri eşleşmedi', k); continue
        final[k] = iss['fix_en']
    else: final[k] = e.get('en', '')
json.dump(final, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('düzenleme', len(final), Counter(E[k]['kind'] for k in final), '| silinen', sum(v == '' for v in final.values()))
