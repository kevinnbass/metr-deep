"""Checks this page.  python3 -IB build/count.py --check   or  --web, which also loads METR's three reports"""
import html,re,sys,urllib.request
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    for i,r in enumerate(L):
        if len(r)!=len(L[0]): bad(f'{n} line {i+1}: {len(r)} cells')
    return [dict(zip(L[0],r)) for r in L[1:]]
def norm(t): return re.sub(r'\s+',' ',t.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"')).strip()
Q=rows('tables/quotations.tsv'); S={r['source_id']:r for r in rows('sources.tsv')}; B=rows('tables/the_form_in_three_reports.tsv'); R=(O/'README.md').read_text(); LM=(O/'LIMITS.md').read_text(); ALL=R+LM
q={r['id']:r['words'] for r in Q}
if len(q)!=len(Q) or len(Q)!=19: bad('the ids of the quotations')
for r in Q:
    if r['source_id'] not in S: bad(r['id']+' has no source')
    if r['words'] not in R: bad(r['id']+' is not whole on the page')
D=('May 19, 2026','November 5, 2026','December 22, 2026'); I=['2.1','2.2','2.3','2.4']+['2.4.%d'%i for i in range(1,7)]+['2.5','2.6']; by={(r['report'],r['item']):r for r in B}
if [(r['report'],r['item']) for r in B]!=[(d,i) for d in D for i in I]: bad('the 36 rows of the form')
else:
    for i in I:
        if len({by[(d,i)]['question'] for d in D})!=1: bad('the question of '+i)
    for i in ('2.3','2.4.1','2.4.4','2.4.6'):
        w=f"| {by[(D[0],i)]['question'].replace('Requirement: ','')} | "+' | '.join(by[(d,i)]['answer'] for d in D)+' |'
        if R.split('\n').count(w)!=1: bad('row of the form '+i)
    if by[(D[0],'2.4.6')]['answer']!=q.get('Q01') or f"> **{by[(D[0],'2.4.6')]['question']}**" not in R: bad('the first answer')
    if [by[(d,'2.3')]['answer'] for d in D]!=['No','Yes','Yes'] or 'the answer is **No**' not in R: bad('the policy')
    if [by[(d,'2.4.1')]['answer'] for d in D]!=['No']*3 or [by[(d,'2.4.4')]['answer'] for d in D]!=['No','Yes','No']: bad('pay or shares')
    if q.get('Q04','x') not in by[(D[0],'2.4.2')]['answer'] or q.get('Q04','x') not in by[(D[0],'2.6')]['note']: bad('the cordial relationship')
    for d,s in zip(D,('S1','S4','S5')):
        if any(by[(d,i)]['source_id']!=s for i in I): bad('source of '+d)
words=norm(' '.join(list(q.values())+[r['question'] for r in B]+[r['answer'] for r in B]+[r['what'] for r in S.values()])).lower()
inner=lambda t:re.sub(r'["\'](qualified|no-fault exit)["\']',r'\1',t)
for name,t in (('README',R),('LIMITS',LM)):
    for l in t.split('\n'):
        for w in re.findall(r'"([^"]{4,})"',inner(norm(re.sub(r'\]\([^)]*\)',']',l)).replace('"No"','No'))):
            k=w.strip().rstrip('.:,').lower()
            if k not in inner(words) and w not in ('this','the live policy at the start of this project','since the summer'): bad(f'{name}: not among the quotations: {w[:70]}')
if 'the live policy at the start of this project' not in q.get('Q33',''): bad('the live policy')
P=[l for l in R.split('\n') if l.startswith('> ')]
if P!=[f"> **{by.get((D[0],'2.4.6'),{}).get('question')}**"]+['> '+str(x) for x in (q.get('Q01'),q.get('Q02'),q.get('Q03'),' '.join(str(q.get(i)) for i in ('Q10','Q11','Q12')),q.get('Q20'),q.get('Q30'))]: bad('a passage is not whole')
pic=[l for l in R.split('\n') if l.startswith('![')]
if pic:                                                   # the words under the picture say what the form says
    w=pic[0]; g=lambda i,k:by.get((D[0],i),{}).get(k,'?')
    if len(pic)!=1 or not w.endswith('](CARD.png)') or not w.startswith('![A large "At least 6" over the words: people who helped test the AI of Anthropic, Google, Meta and OpenAI had'): bad('the picture line')
    for k in (g('2.4.6','question')+'" METR\'s answer: "'+g('2.4.6','answer')+'"',g('2.3','question').replace('Requirement: ','')+'" METR\'s answer: "'+g('2.3','answer')+'".','its report of May 19, 2026','three days after the report'):
        if k not in w: bad('the picture line: '+k[:60])
days={'May 19, 2026','May 22, 2026','November 5, 2026','December 22, 2026','August 28, 2026','October 9, 2026','October 29, 2026','December 23, 2026'}
for d in re.findall(r'(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, 20\d\d',ALL):
    if d not in days: bad('date '+d)
for a,s in (('May 19, 2026','S1'),('May 22, 2026','S3'),('November 5, 2026','S4'),('December 22, 2026','S5'),('August 28, 2026','S6'),('October 9, 2026','S7'),('pages 67 to 70','S2')):
    if a not in S.get(s,{}).get('what','') : bad(s+' '+a)
for a,i in (('page 69','Q01'),('page 67','Q02'),('page 5','Q10'),('page 57','Q13')):
    if a not in next((r['place'] for r in Q if r['id']==i),''): bad(i+' '+a)
if '## The footnote on page 5' not in R or 'PDF, page 67]' not in R or 'began on August 12.' not in LM or '. All 12 items' not in R: bad('a page or a number')
T=R.split('\n')[0]
if not all(n in T for n in ('Anthropic','Google','Meta','OpenAI','At least 6 ','close personal relationships with AI company staff')): bad('the title')
A={s['address'] for s in S.values()}
for u in re.findall(r'\]\(([^)]+)\)',ALL):
    if u.startswith('http'):
        if u not in A: bad('address '+u)
    elif not u.startswith('../') and u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
for s in S.values():
    if s['address'] not in ALL: bad('source without a link '+s['source_id'])
if '--web' in sys.argv:
    for s in ('S1','S4','S5'):
        t=urllib.request.urlopen(urllib.request.Request(S[s]['address'],headers={'User-Agent':'Mozilla/5.0'}),timeout=50).read().decode('utf-8','replace')
        t=norm(html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style|svg)\b.*?</\1>','',t)))); k=[r for r in Q if r['source_id']==s]; b=[r for r in B if r['source_id']==s]
        for r in k:
            if norm(r['words']) not in t: bad(r['id']+' is not on the page today')
        for r in b:
            for c in ('question','answer','note'):
                if norm(r[c]) not in t: bad(s+' '+r['item']+' '+c+' is not on the page today')
        print(s,len(k),'passages and',len(b),'rows of the form looked up on the page of today')
for m in F: print(m)
print(len(Q),'passages,',len(B),'rows of the form'); print('count:','FAIL' if F else 'PASS'); sys.exit(bool(F))
