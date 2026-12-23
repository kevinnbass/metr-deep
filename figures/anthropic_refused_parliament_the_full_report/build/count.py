"""Checks this page.  python3 -IB build/count.py --check   or  --web, which also loads the letters, the reports, the paper and the transcript of today"""
import base64,hashlib,html,json,re,sys,urllib.request
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    for i,r in enumerate(L):
        if len(r)!=len(L[0]): bad(f'{n} line {i+1}: {len(r)} cells')
    return [dict(zip(L[0],r)) for r in L[1:]]
def norm(t): return re.sub(r'\s+',' ',t.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"')).strip()
Q=rows('tables/quotations.tsv'); LT=rows('tables/letters.tsv'); S={r['source_id']:r for r in rows('sources.tsv')}; R=(O/'README.md').read_text(); LM=(O/'LIMITS.md').read_text(); ALL=R+LM; q={r['id']:r['words'] for r in Q}
def need(w,n=1,t=R,name='README'):
    if t.count(w)!=n: bad(f'{name}: {t.count(w)} times and not {n}: {w[:90]}')
if len(q)!=len(Q) or len(Q)!=19: bad(f'{len(Q)} quotations')
for r in Q:
    if r['source_id'] not in S: bad(r['id']+' has no source')
    need(r['words'],1+(r['id']=='P1' and '![' in R),R,r['id'])
# the letters, whole and in order
D=[('S1','November 27, 2026','The committee to Anthropic',8),('S2','December 4, 2026','Anthropic to the committee: no',9),('S3','December 4, 2026','The committee to Anthropic, the same day',11),('S4','December 11, 2026','Anthropic to the committee: no again',9),('S5','December 16, 2026','The committee to Anthropic',8)]
blocks=re.split(r'^### ',R.split('## The five letters, whole\n')[-1].split('\n## Check it')[0],flags=re.M)[1:]; by={s:[r for r in LT if r['source_id']==s] for s,_,_,_ in D}
if len(blocks)!=5 or len(LT)!=sum(d[3] for d in D): bad(f'{len(blocks)} letters, {len(LT)} paragraphs')
for i,((s,day,who,n),b) in enumerate(zip(D,blocks),1):
    p=by[s]
    if [int(r['paragraph']) for r in p]!=list(range(1,n+1)) or {(r['day'],r['letter']) for r in p}!={(day,who)}: bad('the paragraphs of letter '+str(i))
    if b.strip()!=f"{i}. {day}: {who}\n\n[The letter on the committee's pages]({S.get(s,{}).get('address')})\n\n"+'\n>\n'.join('> '+r['words'] for r in p): bad('letter '+str(i)+' is not whole or not in its place')
whole={s:' '.join(r['words'] for r in p) for s,p in by.items()}
for w,s in (('we are not able to provide the Committee with the unredacted report or with the omitted information','S2'),('on a confidential basis','S3'),('Unfortunately, we are not able to provide it.','S4'),("We accept that this makes it hard for others to verify METR's work. This is a trade-off, and one that we continue to assess.",'S2'),('As set out in our letter of 4 December, the redacted material could accelerate other AI developers. This is a safety concern as well as a commercial one.','S4'),('on the published report, and on why the redacted information is especially sensitive','S4')):
    if w not in whole.get(s,''): bad('not in letter '+s+': '+w[:60])
    need('"'+w+'"',1+(w.startswith('Unfortunately') and '![' in R))
head=R.split('## The five letters, whole')[0]; pool=norm(' '.join(list(q.values())+list(whole.values()))).lower()
for name,t in (('README',head),('LIMITS',LM)):
    t=re.sub(r'\]\([^)]*\)',']',norm(t.replace('\n','\u00b6')).replace('\u00b6','\n'))
    for k in list(q.values()): t=t.replace('"'+k+'"','').replace(k,'')
    for w in re.findall(r'(?<!\w)"([^"\n]{3,}?)[.,?]?"(?!\w)',t):
        if w.lower().strip(' .,?') not in pool and w not in ('[redacted]','[this graph was redacted by Anthropic]','None published','none sent','refusing','your refusal'): bad(f'{name}: not among the passages: {w[:70]}')
if 'refusing' not in whole.get('S5','') or 'your refusal' not in whole.get('S5',''): bad('the chair on refusing')
T=[('October 13, 2026',"Anthropic's head of policy for Europe, the Middle East and Africa answers questions before [the same committee]("+S.get('S8',{}).get('address','')+')'),('November 5, 2026',"METR's report comes out with redactions"),('November 27, 2026','The committee asks for the full report, or for what was taken out'),('December 4, 2026','Anthropic: "we are not able to provide the Committee with the unredacted report or with the omitted information"'),('December 4, 2026','The committee asks again, "on a confidential basis"'),('December 11, 2026','Anthropic: "Unfortunately, we are not able to provide it."'),('December 15, 2026','Anthropic publishes its paper on outside testers'),('December 16, 2026','The committee asks for a private reading room and calls Anthropic for February 2, 2027')]
need('| Day | What happened |\n| --- | --- |\n'+'\n'.join(f'| {a} | {b} |' for a,b in T)+'\n')
for w,s in (('Friday 4 December','S1'),('Friday 11 December','S3'),('Tuesday 2 February 2027','S5'),('Tuesday 22 December','S5'),('private reading room','S5')):
    if w not in whole.get(s,''): bad(f'{s}: {w}')
need('by December 22, 2026. On December 23, 2026 at 6 AM Central time it had published none.'); need('Four days after the second no'); need('October was about new problems with the models',1,LM,'LIMITS'); need('three weeks later',1,LM,'LIMITS')
for a,b,c in (('F1','No','F2'),('F4','No','F5')): need(f"| {'4.1' if a=='F1' else '4.6'} {q.get(a)} | {b} | {q.get(c)} |")
need(f"| 4.4 {q.get('F3')} | Yes | As of the extended deadline (November 3). |")
need(f"> **Chair:** {q.get('H2')}\n>\n> **Lord Booth-Smith:** {q.get('H1')}\n"); need('question 38:'); need('in six places')
if R.split('\n')[0]!='# Anthropic refused twice to show a committee of the British Parliament what it cut out of an outside report on its AI': bad('the title')
from datetime import date
DY=rows('tables/the_days.tsv'); long=lambda x:f'{date.fromisoformat(x):%B} {date.fromisoformat(x).day}'
if [(r['who'],r['what'],r['source_id']) for r in DY]!=[('committee','asks','S1'),('Anthropic','no','S2'),('committee','asks','S3'),('Anthropic','no','S4'),('Anthropic','paper','S7'),('committee','asks','S5')]: bad('the six days')
for r in DY:
    if long(r['day'])+', 2026' not in S.get(r['source_id'],{}).get('what',''): bad('the day of '+r['source_id'])
pic=[l for l in R.split('\n') if l.startswith('![')]
if pic:
    if len(pic)!=1 or not pic[0].endswith('](CARD.png)') or len(DY)!=6: bad('the picture line')
    else:
        g=[long(r['day']) for r in DY]; w=pic[0]
        for k in (f'A row of days from {g[0]} to {g[5]}, 2026. A committee of the British Parliament asks on {g[0]}, on {g[2]} and on {g[5]}. Anthropic says no on {g[1]} and on {g[3]} and publishes its paper on the law that it wants on {g[4]}.',f'{g[1]}, "We accept that this makes it hard for others to verify METR\'s work."',f'{g[3]}, "Unfortunately, we are not able to provide it."',f'{g[4]}, "{q.get("P1")}"',f'"{str(q.get("P4")).split(" There should")[0]}"'): need(k,1,w,'the picture line')
days={'October 13, 2026','November 5, 2026','November 27, 2026','December 4, 2026','December 11, 2026','December 15, 2026','December 16, 2026','February 2, 2027','December 22, 2026','December 23, 2026'}
for d in re.findall(r'(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, 20\d\d',ALL):
    if d not in days: bad('date '+d)
for i,w in (('S1','November 27, 2026'),('S2','December 4, 2026'),('S3','December 4, 2026'),('S4','December 11, 2026'),('S5','December 16, 2026'),('S6','November 5, 2026'),('S7','December 15, 2026'),('S8','October 13, 2026'),('S9','December 22, 2026')):
    if w not in S.get(i,{}).get('what',''): bad(i+' '+w)
need('On November 5, 2026 METR, a nonprofit'); need('On October 13, 2026 the committee heard'); need('came out on December 22, 2026, and'); need('of December 15 wants outside testers'); need('December 4: "We accept'); need('December 11: "As set out')
A={s['address'] for s in S.values()}
for u in re.findall(r'\]\(([^)]+)\)',ALL):
    if u.startswith('http'):
        if u not in A: bad('address '+u)
    elif not u.startswith('#') and u!='CARD.png' and not (O/u).exists(): bad('no file '+u)
for s in S.values():
    if s['address'] not in ALL: bad('source without a link '+s['source_id'])
    if not re.fullmatch(r'[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
if '--web' in sys.argv:
    get=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0','Accept':'*/*'}),timeout=50).read(); api='https://committees-api.parliament.uk/api/'
    plain=lambda t:norm(html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style|svg)\b.*?</\1>','',t))))
    for s,_,_,_ in D:
        p,d=re.search(r'/publications/(\d+)/documents/(\d+)/',S[s]['address']).groups(); b=base64.b64decode(json.loads(get(f'{api}Publications/{p}/Document/{d}/OriginalFormat'))['data']); same=hashlib.sha256(b).hexdigest()==S[s]['sha256_of_the_saved_file']; print(s,'the letter of today is','the same file' if same else 'ANOTHER FILE'); same or bad(s+' is another file today')
    for s in ('S6','S7','S8','S9'):
        t=get(S[s]['address']).decode('utf-8','replace') if s!='S8' else base64.b64decode(json.loads(get(api+'OralEvidence/18134/Document/Html'))['data']).decode('utf-8','replace'); t=plain(t); k=[r for r in Q if r['source_id']==s]
        for r in k:
            if norm(r['words']) not in t: bad(r['id']+' is not on the page today')
        print(s,len(k),'passages looked up on the page of today')
for m in F: print(m)
print(len(Q),'passages, 5 letters,',len(LT),'paragraphs'); print('count:','FAIL' if F else 'PASS'); sys.exit(bool(F))
