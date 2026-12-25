"""Counts the words "regulatory capture" and "METR" in the hearing and in the two essays.
python3 -I data/recount.py FOLDER"""
import csv,html,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; rd=lambda n:list(csv.DictReader(open(O/n,encoding='utf-8'),delimiter='\t')); bad=[]; P=Path(sys.argv[1]); S=[r['file'] for r in rd('sources.tsv')]
W={'the hearing of 2023':S[0],'his essay of September 13':S[2],'his essay of September 19':S[3]}
for r in rd('tables/the_words.tsv'):
    t=(P/W[r['where']]).read_text(encoding='utf-8',errors='replace'); t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',t)))); n=t.count(r['words']); print(r['where'],'|',r['words'],n)
    if str(n)!=r['times']: bad.append(r['where'])
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
