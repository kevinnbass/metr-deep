"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --papers FOLDER  (needs pdftotext)"""
import hashlib,html,json,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
# the sentences of the page and of its limits, in their order
README=['# A scientist asked the Senate for AI licenses in 2023. When Anthropic\'s CEO named the group METR as a checker of AI companies, he called that "a form of regulatory capture"', "Gary Marcus is a scientist, an emeritus professor at New York University, and he has founded AI companies. He's one of the loudest voices for rules on AI. Regulatory capture is what people call it when companies end up running those who are supposed to watch them.", '| Day | What |', '| May 16, 2023 | in the Senate, "The other obvious peril is regulatory capture" ([source', '| September 12, 2026 | Dario Amodei writes "such as METR" ([source', '| September 13, 2026 | "Dropping METR\'s name is a form of regulatory capture" ([source', '| September 18, 2026 | Anthropic announces its work with Accenture ([source', '| September 19, 2026 | "speaks volumes about Amodei\'s insincerity" ([source', '| December 15, 2026 | Anthropic: companies that choose their own testers "may shop for lenient ones" ([source', '## May 16, 2023: in the Senate', 'He sat next to the CEO of OpenAI. Senator Lindsey Graham wanted "an agency" that gives out licenses for AI. [From the Senate\'s record', 'Later he was asked what could go wrong with rules:', "## September 12, 2026: Anthropic's CEO names a group", '[Dario Amodei', 'wrote that each big AI company should let testers in:', 'METR is an example there, "such as". It\'s the only tester that he names in the essay.', '## September 13, 2026: the answer', '[Marcus', 'the next day, in an essay with the title "Two cheers (out of three) for Dario Amodei":', '"Dropping" the name means that Amodei brought it up. Between these two sentences and behind them he shows posts of other people. Then:', 'On David Sacks, who had written about the essay: "', '## September 19, 2026: Accenture', 'On September 18 [Anthropic announced', 'that it works with Accenture on tests: "', '" In December 2025 the two companies had announced a partnership in business. More on that is on [our page about it', '[Marcus', ', one day later:', '## What Anthropic writes about it itself', 'On December 15, 2026 [Anthropic', 'wrote what a law on such testers should look like. It calls them IVOs, independent verification organizations:', 'So on the question who should pick the tester, it agrees with him in principle. For now it picks its own.', '## What speaks for METR and for Anthropic', '- **He likes a lot of the plan.** Two cheers out of three. On outside testers, right in front of the name: "That makes some sense".', '- **He calls METR good:** "as good as they are".', '- **METR says that it takes no money from AI companies.** [Its own page', '- **"The same orbit" is his opinion.** The essay gives no paper for it.', "- **He wants a government agency.** Many people who don't like the plan don't want that either.", '## What is in this folder', '- **The tables:** [the days', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', '> **Who wrote this.** Claude, which is made by Anthropic, read the hearing and the essays and wrote this. The page is about a critic of Anthropic. Please read his essays yourself.', '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', 'The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder and counts how often "regulatory capture" and "METR" stand in the hearing and in the two essays. Its last line is `recount: PASS`. This is what it has to find:', '| Where | Words | Times |', '| the hearing of 2023 | regulatory capture | 1 |', '| the hearing of 2023 | METR | 0 |', '| his essay of September 13 | regulatory capture | 2 |', '| his essay of September 13 | METR | 5 |', '| his essay of September 19 | regulatory capture | 0 |', '| his essay of September 19 | METR | 1 |']
LIMITS=['# What this page does not show', '- **That METR is bad at its work,** or that Gary Marcus says so. He says the opposite.', "- **That METR belongs to Anthropic** or gets money from it. METR says that it doesn't.", '- **That Dario Amodei wants only METR.** He wrote "such as METR", and Anthropic has named others since then.', '- **That anybody broke a rule.** Nobody whom we read says so.', '- **That Gary Marcus is against rules.** He wants an agency that gives out licenses.', '- **A proof for "the same orbit".** It\'s an opinion.', '- **All that he wrote about it.** We read the hearing and these two essays.', "- **The posts of other people that he shows in his essays.** We don't quote them."]
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'the hearing', '-', '1a01c14184b1'), ('S1', 'Gary Marcus', '-', '10838bf788c5'), ('S2', 'Dario Amodei', '-', 'f1a6ac2d8749'), ('S3', 'Gary Marcus', '-', '56567fca760f'), ('S3', 'Gary Marcus', '-', '295349625d97'), ('S3', 'Gary Marcus', '-', 'b874baf83ae2'), ('S3', 'Gary Marcus', '-', '5ef290d6cdae'), ('S3', 'Gary Marcus', '-', '94a7ebee6ebd'), ('S5', 'Anthropic', '-', '18916d1aba45'), ('S4', 'Gary Marcus', '-', 'e3b23de0fcbf'), ('S6', 'Anthropic', '-', 'd21217517fea'), ('S6', 'Anthropic', '-', 'ec3fa7e314fa'), ('S6', 'Anthropic', '-', '32c527f278ad'), ('S7', 'METR', '-', '5179394e9c2f')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'the_days.tsv': [('May 16, 2023', 'in the Senate, "The other obvious peril is regulatory capture"', 'S1'), ('September 12, 2026', 'Dario Amodei writes "such as METR"', 'S2'), ('September 13, 2026', '"Dropping METR\'s name is a form of regulatory capture"', 'S3'), ('September 18, 2026', 'Anthropic announces its work with Accenture', 'S5'), ('September 19, 2026', '"speaks volumes about Amodei\'s insincerity"', 'S4'), ('December 15, 2026', 'Anthropic: companies that choose their own testers "may shop for lenient ones"', 'S6')], 'the_words.tsv': [('the hearing of 2023', 'regulatory capture', '1'), ('the hearing of 2023', 'METR', '0'), ('his essay of September 13', 'regulatory capture', '2'), ('his essay of September 13', 'METR', '5'), ('his essay of September 19', 'regulatory capture', '0'), ('his essay of September 19', 'METR', '1')]}
SHOWN={'the_days.tsv': ['day', 'what'], 'the_words.tsv': ['where', 'words', 'times']}
# files with their hashes
DATA={'data/recount.py': '6f9af9ba1316ea87d2410580724bee9c49bfeaf2e52fe30ec568edbc772be499'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(7)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(14)] or any(z['source_id'] not in AD for z in Q): bad('ids')
    if [(z['source_id'],z['who'],z['page'],hashlib.sha256(z['words'].encode()).hexdigest()[:12]) for z in Q]!=PLACES: bad('who, the page, or the words of a quotation')
    for n,W in TABLES.items():
        G=rows('tables/'+n)
        if [tuple(r.values()) for r in G]!=W: bad('tables/'+n)
        for r in G:
            for c in SHOWN[n]:
                if norm(r[c]) not in norm(Y): bad('tables/'+n+': not on the page: '+r[c][:60])
    if sorted(p.name for p in (O/'tables').iterdir())!=sorted(list(TABLES)+['quotations.tsv']): bad('the list of tables')
    for n,x in DATA.items():
        if hashlib.sha256((O/n).read_bytes()).hexdigest()!=x: bad('changed: '+n)
    pass
except (KeyError,ValueError,IndexError,TypeError,StopIteration,OSError) as x: bad('a cell: '+repr(x)[:90])
for z in Q:
    if z['words'] not in Y: bad(z['id']+' does not stand on the page')
for z in S:
    if z['address']!='-' and '('+z['address']+')' not in Y: bad('source without a link: '+z['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_saved_file']): bad('hash of '+z['source_id'])
for a in re.findall(r'\]\(([^)\s]+)\)',Y):
    if a.startswith('http'):
        if a not in AD.values() and a not in ['https://github.com/kevinnbass/ai-evaluator-ties/tree/main/figures/the_checker_that_anthropic_will_pay_is_its_business_partner']: bad('address '+a)
    elif a!='CARD.png' and not (O/a).exists(): bad('no file '+a)
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; G={z['source_id']:have.get(z['sha256_of_the_saved_file']) for z in S}
    for i,p in G.items():
        if not p: bad('no copy of '+i)
    if all(G.values()):
     try:
        def read(i):  # {page: text}; '-' is the whole paper
            b=G[i].read_bytes()
            if b[:4]==b'%PDF':
                r=subprocess.run(['pdftotext','-raw',str(G[i]),'-'],capture_output=True,check=True).stdout.decode('utf-8','replace').split('\f')
                d={str(k+1):norm(x) for k,x in enumerate(r)}; d['-']=norm(''.join(r)); return d
            t=b.decode('utf-8','replace')
            if b[:1]==b'{':
                out=[]
                def walk(o):
                    if isinstance(o,dict): [out.append(v) if k=='text' and isinstance(v,str) else walk(v) for k,v in o.items()]
                    elif isinstance(o,list): [walk(v) for v in o]
                walk(json.loads(t)); return {'-':norm(' '.join(out))}
            s=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',t)))); d={'-':norm(s)}
            m=[(x.start(),x[1]) for x in re.finditer(r'(\d{1,3}) Table of Contents',s)]
            if len(m)>200:  # the prospectus: a page's number stands before the page
                for k,(a,q) in enumerate(m): d[q]=d.get(q,'')+norm(s[a:m[k+1][0] if k+1<len(m) else None])
            return d
        R={i:read(i) for i in G}
        for z in Q:
            d=R[z['source_id']]; a=z['page'].split('-') if z['page']!='-' else ['-']; where=''.join(d.get(str(k),'') for k in range(int(a[0]),int(a[-1])+1)) if a[0].isdigit() else d['-']
            if norm(z['words']) not in where: bad(z['id']+' is not in the copy of '+z['source_id']+' as the table says')
        print(len(Q),'quotations looked up in',len(S),'papers')
     except (KeyError,ValueError,TypeError,IndexError,AttributeError,OSError,subprocess.SubprocessError) as x: bad('a paper: '+repr(x)[:120])
print(len(Q),'quotations,',len(TABLES),'other tables,',len(S),'sources')
for x in F[:30]: print('FAULT',x)
print('count: FAIL' if F else 'count: PASS'); sys.exit(1 if F else 0)
