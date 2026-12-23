"""Checks this page.  python3 -IB build/count.py --check   or  --web, which also loads three of the sources"""
import html,re,sys,urllib.request
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    for i,r in enumerate(L):
        if len(r)!=len(L[0]): bad(f'{n} line {i+1}: {len(r)} cells')
    return [dict(zip(L[0],r)) for r in L[1:]]
def norm(t): return re.sub(r'\s+',' ',t.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"')).strip()
Q=rows('tables/quotations.tsv'); S={r['source_id']:r for r in rows('sources.tsv')}; P=rows('tables/metr_pages_searched.tsv'); Z=rows('tables/every_sentence_on_pausing_or_slowing.tsv'); R=(O/'README.md').read_text(); LM=(O/'LIMITS.md').read_text(); ALL=R+LM
q={r['id']:r['words'] for r in Q}
if len(q)!=len(Q) or len(Q)!=18: bad('the ids of the quotations')
for r in Q:
    if r['source_id'] not in S: bad(r['id']+' has no source')
    if r['words'] not in R: bad(r['id']+' is not whole on the page')
plain=lambda t:re.sub(r"(?<!\w)'|'(?!\w)",'',norm(t).replace('"','')).lower(); allw=plain(' '.join(q.values())+' '+' '.join(r['what'] for r in S.values()))
strip=lambda t:t                                              # quotations inside quotations: compare without the marks
for i,w in q.items():
    if '"' in w: strip=(lambda f,w:lambda t:f(t).replace(w,w.replace('"','')))(strip,w)
for name,t in (('README',R),('LIMITS',LM)):
    for l in strip(t).split('\n'):
        for w in re.findall(r'"([^"]{4,})"',norm(re.sub(r'\]\([^)]*\)',']',l))):
            if not re.search(r'(?<!\w)'+re.escape(plain(w).rstrip('.:,'))+r'(?!\w)',allw) and w!='Pace': bad(f'{name}: not among the quotations: {w[:70]}')
B=[l[2:] for l in R.split('\n') if l.startswith('> ')]
if B!=[q.get(i) for i in ('Q01','Q20','Q21','Q29','Q30','Q31','Q40','Q41')]: bad('a passage is not whole')
pic=[l for l in R.split('\n') if l.startswith('![')]
if pic:                                                   # the words under the picture say what the passages say
    w=plain(pic[0])
    if len(pic)!=1 or not pic[0].endswith('](CARD.png)'): bad('the picture line')
    for i,a in (('Q01','Given this, if I personally ran the world I would not be open-sourcing or scaling up current systems.'),('Q21','IMO, any "reasonable" civilization would clearly be taking things much more slowly and carefully with AI.'),('Q30',"Risk assessors are subject to their own selection effects, too \u2014 you probably don't get into this line of work if you think risk is really small."),('Q41','Each frontier AI company commits to giving ongoing, employee-like access to a team of embedded third-party evaluators (such as METR),')):
        if a not in q.get(i,'') or plain(a) not in w: bad('the picture line and '+i)
    if [d for d in re.findall(r'(?:October 27, 2023|May 22, 2026|December 22, 2026|September 2026)',pic[0])]!=['October 27, 2023','May 22, 2026','December 22, 2026','September 2026']: bad('the days in the picture line')
n=re.search(r'\[the (\d+) pages of METR that were searched\]',R); k=re.search(r'went through (\d+) pages of METR',LM)
if not n or not k or int(n[1])!=len(P) or int(k[1])!=len(P) or len({r['address'] for r in P})!=len(P): bad('the pages searched')
for r in P:
    if int(r['sentences_with_these_words'])!=sum(z['address']==r['address'] for z in Z): bad('sentences of '+r['address'])
W=r'(?i)\b(paus(e|es|ed|ing)|pacing|slow(ing|ed)? down|slowdowns?|moratoriums?|halt(ing|ed)?)\b'
for z in Z:
    if z['address'] not in {r['address'] for r in P} or not (re.search(W,z['sentence']) or z['sentence'].endswith('[...]')): bad('a sentence without the words: '+z['sentence'][:50])
if S['S2']['address'] not in {r['address'] for r in P}: bad('the article of 2023 is not among the pages searched')
for a,s in (('October 27, 2023','S1'),('June 2, 2025','S3'),('May 22, 2026','S4'),('December 22, 2026','S5'),('September 2026','S6'),('December 15, 2026','S7'),('September 26, 2023','S2'),('episode 217','S3'),('March 18, 2023','S8'),('GPT-4','S8')):
    if a not in S.get(s,{}).get('what',''): bad(s+' '+a)
days={'June 2, 2025','October 27, 2023','May 22, 2026','December 22, 2026','December 15, 2026'}
for d in re.findall(r'(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, 20\d\d',ALL):
    if d not in days: bad('date '+d)
if [l for l in R.split('\n') if re.match(r'## [A-Z][a-z]+ 20\d\d$',l)]!=['## October 2023','## May 2026','## December 2026']: bad('the order of the years')
if R.split('\n')[0]!='# The head of METR in October 2023: "if I personally ran the world I would not be open-sourcing or scaling up current systems"' or 'if I personally ran the world I would not be open-sourcing or scaling up current systems' not in q.get('Q01',''): bad('the title')
if 'at 4:43:03 PM Central time' not in R or 'three seconds later' not in R or not any('4:43:03 PM' in r['place'] for r in Q if r['id']=='Q29') or not any('4:43:06 PM' in r['place'] for r in Q if r['id']=='Q31'): bad('the hour of the two posts')
for x in ('These are the personal opinions of two people.',"METR's test reports do not call for a pause."):
    if x not in R: bad('missing: '+x)
A={s['address'] for s in S.values()}
for u in re.findall(r'\]\(([^)]+)\)',ALL):
    if u.startswith('http'):
        if u not in A: bad('address '+u)
    elif u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
for s in S.values():
    if s['address'] not in ALL: bad('source without a link '+s['source_id'])
if '--web' in sys.argv:
    for s in ('S2','S3','S6'):
        t=urllib.request.urlopen(urllib.request.Request(S[s]['address'],headers={'User-Agent':'Mozilla/5.0'}),timeout=50).read().decode('utf-8','replace')
        if s=='S2' and S['S1']['address'] not in html.unescape(t): bad("METR's article does not link to the comment today")
        t=norm(html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style|svg)\b.*?</\1>',' ',t)))); k=[r for r in Q if r['source_id']==s]
        for r in k:
            if norm(r['words']) not in t: bad(r['id']+' is not on the page today')
        print(s,len(k),'passages looked up on the page of today')
for m in F: print(m)
print(len(Q),'passages,',len(P),'pages of METR,',len(Z),'sentences'); print('count:','FAIL' if F else 'PASS'); sys.exit(bool(F))
