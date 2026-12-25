"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --papers FOLDER  (needs pdftotext)"""
import hashlib,html,json,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,D=(rows('tables/'+n+'.tsv') for n in('quotations','who_did_what')); S=rows('sources.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
# the sentences of the page and of its limits, in their order
README=['# METR tested Anthropic\'s AI, and that AI helped draft, fact-check and edit the report on it. The report is called "Independent Assessment"', 'METR is a nonprofit that checks how dangerous AI models are. Its [report of December 22, 2026', 'has the title "', '". Between October 8 and December 11, 2026 two of METR\'s "', '" (page 1) Of the two, "', '" (page 70).', '## Page 76', 'Under "Limitations" stands a paragraph with the title "Reliance on AI assistance". This is all of it:', 'An agent is an AI that works through a job by itself. "Agent ensembles" are, page 4, "', '". So it\'s a team of AI agents, page 88: "', 'In METR\'s own checklist stands, page 74: "', '" Fulfilled: "Partially". See "Reliance on AI assistance".', '## What the report found', '- **Page 8:** "', '". "If motivated to do so": METR didn\'t look here at whether the AI wants to.', '- **How sure is it?** It calls that plausible. And page 2: "', '", there has been quick progress on parts of it.', '## What Anthropic wants', 'On December 15, 2026, a week before the report, Anthropic put out [seven principles', 'for a law: "', '". It has METR in its house already: "', '". And: "', '## What speaks for METR', '- **It says all of this itself.** Nobody had to find it out.', '- **"Helped" isn\'t "wrote".** The three authors on page 1 are people: David Rein, Asa Cooper-Stickland and Hjalmar Wijk.', "- **Most isn't all.** The agents implemented most of the experiments.", "- **The agents didn't cheat, by METR's account.** They left things out because they weren't sure if METR was allowed to see them.", '- **METR had the last word on its text,** page 74: "', '" the results. Fulfilled: "Yes".', '- **It wasn\'t paid,** page 73: "', "- **The report isn't kind to Anthropic.** See page 8.", 'METR put out a second report on Anthropic on the same day. There the AI ran all of the experiments. We have [a page on that one', '- **The tables:** [the four questions', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', "> **Who wrote this.** Claude, which is made by Anthropic, read the report and wrote this page. So an AI of Anthropic's wrote this, too. Please read page 76 yourself, the address is here.", '## Check it', 'python3 -IB build/count.py --check', 'It holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources, the report by its page. That needs the program `pdftotext`.']
LIMITS=['# What this page does not show', "- **That the AI wrote the report.** It helped. How much, METR doesn't say.", '- **That the AI changed a finding,** or that a finding is wrong.', '- **That Anthropic told the agents what to write.** Nothing in the report says so.', '- **That the agents lied to METR.** METR says that they left things out, and why.', '- **That any sabotage happened** in the way that page 8 describes.', '- **That METR hid it.** It has a paragraph of its own for it.', "- **That it's unusual to use AI for a report** in 2026. This AI was also the one that was tested, and that's the point."]
# the four questions, cell by cell
COLUMNS=['question', 'who', 'words', 'page']
ROWS=[('Who was tested?', "Anthropic's AI", 'which we were also assessing', '76'), ('Who ran most of the experiments?', "Anthropic's AI", 'implemented most of our experiments', '76'), ('Who helped write the report?', "Anthropic's AI", 'helped draft, fact-check, and edit this report', '76'), ('Who helped fact-check it?', "Anthropic's AI", 'helped draft, fact-check, and edit this report', '76')]
PLACES=[('S1', 'METR', '76'), ('S1', 'METR', '1'), ('S1', 'METR', '1'), ('S1', 'METR', '70'), ('S1', 'METR', '4'), ('S1', 'METR', '88'), ('S1', 'METR', '8'), ('S1', 'METR', '2'), ('S1', "METR's checklist, 3.3", '74'), ('S1', "METR's checklist, 3.4", '74'), ('S1', "METR's checklist, 2.1", '73'), ('S2', 'Anthropic', '-'), ('S2', 'Anthropic', '-'), ('S2', 'Anthropic', '-')]
def table(R): return '\n'.join(['| Question | Answer | METR\'s words, page 76 |','|---|---|---|']+[f"| {r['question']} | **{r['who']}** | \"{r['words']}\" |" for r in R])
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(2)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(14)] or any(z['source_id'] not in AD for z in Q): bad('ids')
    if [(z['source_id'],z['who'],z['page']) for z in Q]!=PLACES: bad('who, or the page')
    if list(D[0])!=COLUMNS or [tuple(r.values()) for r in D]!=ROWS: bad('the four questions')
    whole=next(z['words'] for z in Q if z['words'].startswith('We relied on AI agents'))
    if any(r['words'] not in whole or r['page']!='76' for r in D): bad('page 76 does not say so')
    if T.count(table(D))!=1 or len(re.findall(r'(?m)^\|.*\|$',T))!=len(D)+2: bad('the table on the page')
except (KeyError,ValueError,IndexError,TypeError,StopIteration) as x: bad('a cell: '+repr(x)[:90])
for z in Q:
    if z['words'] not in T: bad(z['id']+' does not stand on the page')
for z in S:
    if z['address']!='-' and '('+z['address']+')' not in Y: bad('source without a link: '+z['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_saved_file']): bad('hash of '+z['source_id'])
for a in re.findall(r'\]\(([^)\s]+)\)',Y):
    if a.startswith('http'):
        if a not in AD.values() and a not in ['https://github.com/kevinnbass/metr-deep/tree/main/figures/anthropics_ai_ran_the_independent_test_of_anthropics_ai']: bad('address '+a)
    elif a!='CARD.png' and not (O/a).exists(): bad('no file '+a)
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; G={z['source_id']:have.get(z['sha256_of_the_saved_file']) for z in S}
    for i,p in G.items():
        if not p: bad('no copy of '+i)
    if all(G.values()):
     try:
        def read(i):  # one text a page
            p=G[i]; b=p.read_bytes()
            if b[:4]==b'%PDF':
                r=subprocess.run(['pdftotext','-raw',str(p),'-'],capture_output=True,check=True).stdout.decode('utf-8','replace').split('\f')
                return [norm(x) for x in r]
            t=b.decode('utf-8','replace')
            if b[:1]==b'{':
                out=[]
                def walk(o):
                    if isinstance(o,dict): [out.append(v) if k=='text' and isinstance(v,str) else walk(v) for k,v in o.items()]
                    elif isinstance(o,list): [walk(v) for v in o]
                walk(json.loads(t)); return [norm(' '.join(out))]
            return [norm(html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',t))))]
        R={i:read(i) for i in G}; m=0
        for z in Q:
            w,pg=norm(z['words']),R[z['source_id']]; m+=1
            if z['page']=='-': where=''.join(pg)
            else: a=[int(x) for x in z['page'].split('-')]; where=''.join(pg[a[0]-1:a[-1]])
            if w not in where: bad(z['id']+' is not in the copy of '+z['source_id']+' as the table says')
            if '-' in z['page'][1:] and any(w in x for x in pg): bad(z['id']+' stands on one page')
        for n,w in((1,'Date: Dec 22, 2026'),(1,'Between October 8 and December 11, 2026'),(1,'Authors: David Rein , Asa Cooper-Stickland , Hjalmar Wijk'),(76,'Reliance on AI assistance'),(74,'3.3'),(74,'Partially')):
            m+=1
            if norm(w) not in R['S1'][n-1]: bad(f'page {n} does not say: '+w)
        m+=2
        if norm('Dec 15, 2026') not in R['S2'][0]: bad('the day of the principles')
        if len(R['S1'])-1!=136: bad('the pages of the report')
        print(len(Q),'quotations,',m,'look-ups in the papers')
     except (KeyError,ValueError,TypeError,IndexError,AttributeError,StopIteration,OSError,subprocess.SubprocessError) as x: bad('a paper: '+repr(x)[:120])
print(len(D),'questions,',len(Q),'quotations,',len(S),'sources')
for x in F[:30]: print('FAULT',x)
print('count: FAIL' if F else 'count: PASS'); sys.exit(1 if F else 0)
