"""python3 -IB build/count.py --check   adds up the three counts again and compares them with the page."""
import csv,sys
from pathlib import Path
P=Path(__file__).resolve().parents[1]; T=lambda n:list(csv.DictReader(open(P/'tables'/n,encoding='utf-8'),delimiter='\t')); bad=[]
R=T('on_record_for_2026.tsv'); a=[int(r['amount_in_dollars']) for r in R]; W=int(T('total.tsv')[0]['dollars'])
want=[sum(a[:1]),sum(a[:2]),sum(a)]; C=T('three_counts.tsv')
if [int(c['dollars']) for c in C]!=want: bad.append('three_counts: dollars')
if [c['percent_of_71_million'] for c in C]!=[f'{100*w/W:.1f}' for w in want]: bad.append('three_counts: percent')
if [r['fits_the_six_months'] for r in R]!=['yes','may','may']: bad.append('which rows fit')
page=(P/'README.md').read_text(encoding='utf-8')
for w in want:
    if f'| ${w:,} | {100*w/W:.1f}% |' not in page: bad.append(f'README: {w:,}')
S=T('supporters_metr_names.tsv')
if len(S)!=17 or any(s['amount_on_that_page']!='none' for s in S) or len({s['supporter'] for s in S})!=17: bad.append('17 supporters')
if 'has 17 of them' not in page: bad.append('README: 17')
if not 100-100*want[2]/W>96: bad.append('96 of every 100')
ids={s['source_id'] for s in csv.DictReader(open(P/'sources.tsv',encoding='utf-8'),delimiter='\t')}
if {r['source_id'] for r in R}|{w['source_id'] for w in T('words.tsv')}-ids: 
    if not ({r['source_id'] for r in R}|{w['source_id'] for w in T('words.tsv')})<=ids: bad.append('a source without a row')
print(f'${want[0]:,} of around ${W:,} is {100*want[0]/W:.1f}%, in the widest count {100*want[2]/W:.1f}%'); print('count: PASS' if not bad else 'count: FAIL '+'; '.join(bad)); sys.exit(bool(bad))
