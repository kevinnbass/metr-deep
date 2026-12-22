"""python3 -IB build/count.py --check            checks the tables against the page
python3 -IB build/count.py --page SAVED.html   looks up every passage of S1 in a saved copy of METR's report"""
import csv,html,re,sys
from pathlib import Path
P=Path(__file__).resolve().parents[1]; T=lambda n:list(csv.DictReader(open(P/n,encoding='utf-8'),delimiter='\t')); bad=[]
q=lambda s:re.sub(r'\s+',' ',s.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"')).strip()
R,W=T('tables/rows.tsv'),T('tables/words.tsv'); page=q((P/'README.md').read_text(encoding='utf-8')); allwords=' '.join(q(w['words']) for w in W)
if len(R)!=5 or [r['whose'] for r in R]!=["Anthropic's"]*4+['Independent']: bad.append('five rows, four of them Anthropic\'s')
for r in R:
    if f"| {r['thing']} | {r['whose']} |" not in page: bad.append('README: '+r['thing'])
if {w['source_id'] for w in W}-{s['source_id'] for s in T('sources.tsv')}: bad.append('a source without a row')
OK=['Independent Assessment of Plausible Worst-Case Misalignment in Anthropic Models','Partially']
plain=re.sub(r'\]\([^)]*\)','',page).replace('[','')
for s in re.findall(r'"([^"]{8,})"',plain):
    s=s.rstrip('.')
    if s not in allwords and s not in OK: bad.append('a quotation without a row: '+s[:60])
if len(sys.argv)>2 and sys.argv[1]=='--page':
    t=q(html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>',' ',open(sys.argv[2],encoding='utf-8',errors='replace').read()))))
    for w in [w['words'] for w in W if w['source_id']=='S1']+[r['words_on_the_page'] for r in R]:
        if q(w) not in t: bad.append('not on the page: '+w[:60])
print(f"{sum(r['whose']!='Independent' for r in R)} of {len(R)} rows are Anthropic's, {len(W)} passages"); print('count: PASS' if not bad else 'count: FAIL '+'; '.join(bad)); sys.exit(bool(bad))
