"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --papers FOLDER  (needs pdftotext)"""
import hashlib,html,json,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q,D,WO=(rows('tables/'+n+'.tsv') for n in('quotations','the_numbers','what_the_report_says')); S=rows('sources.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
# the sentences of the page and of its limits, in their order
README=["# The first name on METR's worst-case report on Anthropic's AI is Ryan Greenblatt. In July he was one of six authors of a plan to put off superintelligence until 2040, and he gave AI a 45 percent chance of taking over if the companies race on. The report doesn't mention it", 'METR is a nonprofit that checks how dangerous AI models are. Its [report of December 22, 2026', 'is about the question whether Anthropic\'s models could work against people. It begins: "', "It's the same man, by his own word. On [September 27, 2026", '". On [July 10, 2026', ', from the same account: "', "## The authors' numbers", "How likely is it that AI takes over? This is what the authors of the plan say, on [the plan's own page", '- **How to read it.** The page prints the chance that it goes well: "', '" For Greenblatt that\'s 55 and 81. We print 100 minus that. The sixth author, Brendan Halstead, gave no numbers. Daniel Kokotajlo heads the group behind the plan, as "', '" ([summary', '- **"The companies race on"** is the page\'s plan D: "', '- **"A slowdown plan like theirs"** is the page\'s plan A, and that\'s a class of plans: "', '". For Greenblatt the plan as they wrote it carries less risk than that: "', '- **When.** On [July 12, 2026', 'he linked to these numbers: "', '". We saved the page on December 25, 2026. The plan\'s [list of changes', 'says of a repair of typing errors in September: "', '" It lists no change of the numbers.', '## The plan', "AI 2040 came out in July 2026. It's by the people behind AI 2027.", '- **Who wrote what:** "', '" ([authors', '- **What it\'s for:** "', '" ([the scenario', '- **The pause:** "', '" ([summary', '- **After that:** "', '- **The goal:** "', '" ([the scenario', '- **The deal with China,** in the scenario: "', '- **The switch in the chips:** we have [a page on it', '- **Greenblatt on the plan,** [July 9, 2026', '" And: "', '## What the report says', '- **When METR was there:** "', '" That\'s from the day after he announced that he\'s joining METR. "', '" And: "', '- **Its answer is a judgment:** "', '" And: "', '". And: "', '- **On its own people** it has a part called "COI disclosures", in Appendix H, with private ties, a former manager and who owns stock. We don\'t repeat the private ones. That part ends: "', "The plan isn't in it. We searched the whole report, with all appendices and footnotes:", "The last two show that the search works. [METR's page on Greenblatt", "doesn't mention the plan, either.", "## METR's rule", '[The rule', 'has a key test: "', '**Its examples are about something else.** They\'re ties to the company that gets checked, such as a job, money, stock, a relationship or a close friend. A plan that somebody has written isn\'t among them. But the rule leaves room: "', '## What speaks for him and for METR', '- **He never hid it.** He said it on X under his own name.', "- **He doesn't agree with all of the plan.** On [July 17, 2026", "- **He's the calmest of the five** who gave numbers.", '- **He worked somewhere else then.** METR: "', "- **Somebody else led the writing.** Five people stand on the report, he's the first, and the report doesn't say what the order means.", "- **The report says itself how unsure it is,** and that Anthropic's researchers see it differently.", "- **An opinion isn't among the examples** in METR's rule.", '- **The tables:** [the numbers', ', [the words in the report', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', "> **Who wrote this.** Claude, which is made by Anthropic, read the plan and the report and wrote this page. The report is about Anthropic's AI. Please read both yourself, the addresses are here.", '## Check it', 'python3 -IB build/count.py --check', 'It holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation and every number in your own copies of the sources and counts the words in the report again. That needs the program `pdftotext`.']
LIMITS=['# What this page does not show', '- **That the plan or the number changed anything in the report.** Nothing here says so.', "- **That METR knew or didn't know of the plan.** The report doesn't say.", "- **That he hid it.** He didn't.", "- **That METR broke its rule.** The rule's examples are ties to the company.", '- **That he wrote the report,** or which part of it is his.', '- **That he sat inside Anthropic himself.** The report says "a team".', '- **That the number is wrong or odd.** Many people who work on AI have given such numbers.', '- **That he works for a government,** ours or another one.', "- **That METR's findings are right or wrong.**", '- **How the table looked on the day it came out.** We have it as it stood on December 25, 2026.']
# the numbers of the five, and the words in the report
COLUMNS=['author', 'plan', 'chance_of_avoiding_a_takeover', 'chance_of_a_takeover', 'full_name', 'what_it_means']
NUMBERS=[('Ryan', 'D', '55', '45', 'Ryan Greenblatt', 'the companies race on'), ('Ryan', 'A', '81', '19', 'Ryan Greenblatt', 'a slowdown plan like theirs'), ('Eli', 'D', '32', '68', 'Eli Lifland', 'the companies race on'), ('Eli', 'A', '70', '30', 'Eli Lifland', 'a slowdown plan like theirs'), ('Thomas', 'D', '20', '80', 'Thomas Larsen', 'the companies race on'), ('Thomas', 'A', '80', '20', 'Thomas Larsen', 'a slowdown plan like theirs'), ('Romeo', 'D', '20', '80', 'Romeo Dean', 'the companies race on'), ('Romeo', 'A', '80', '20', 'Romeo Dean', 'a slowdown plan like theirs'), ('Daniel', 'D', '10', '90', 'Daniel Kokotajlo', 'the companies race on'), ('Daniel', 'A', '80', '20', 'Daniel Kokotajlo', 'a slowdown plan like theirs')]
WORDS=[('AI 2040', '0', 'the plan'), ('2040', '0', 'the plan'), ('Plan A', '0', 'the plan'), ('AI 2027', '0', 'the group behind it'), ('AI Futures', '0', 'the group behind it'), ('Kokotajlo', '0', 'the head of the group'), ('takeover', '0', 'what the numbers are about'), ('Greenblatt', '1', 'control'), ('conflict', '17', 'control')]
PLACES=[('S2', 'METR', '-'), ('S11', 'Ryan Greenblatt', '-'), ('S9', 'Ryan Greenblatt', '-'), ('S1', 'the plan', '-'), ('S1', 'the plan', '-'), ('S1', 'the plan', '-'), ('S1', 'Ryan Greenblatt', '-'), ('S12', 'Ryan Greenblatt', '-'), ('S12', 'Ryan Greenblatt', '-'), ('S3', 'the plan', '-'), ('S3', 'the plan', '-'), ('S5', 'the plan', '-'), ('S4', 'the plan', '-'), ('S4', 'the plan', '-'), ('S5', 'the plan', '-'), ('S5', 'the plan', '-'), ('S4', 'the plan', '-'), ('S8', 'Ryan Greenblatt', '-'), ('S8', 'Ryan Greenblatt', '-'), ('S2', 'METR', '-'), ('S2', 'METR', '-'), ('S2', 'METR', '-'), ('S2', 'METR', '-'), ('S2', 'METR', '-'), ('S2', 'METR', '-'), ('S2', 'METR', '-'), ('S7', 'METR', '-'), ('S7', 'METR', '5'), ('S6', 'METR', '-'), ('S10', 'Ryan Greenblatt', '-')]
def table(R):
    A=[]; [A.append(r['full_name']) for r in R if r['full_name'] not in A]; g={(r['full_name'],r['plan']):r['chance_of_a_takeover'] for r in R}
    return '\n'.join(['| Author of the plan | If the companies race on | With a slowdown plan like theirs |','|---|---|---|']+[(f"| **{a}** | **{g[a,'D']} percent** | **{g[a,'A']} percent** |" if a=='Ryan Greenblatt' else f"| {a} | {g[a,'D']} percent | {g[a,'A']} percent |") for a in A])
def words(R): return '\n'.join(['| Words | How often in the report |','|---|---|']+[f"| {r['words']} | {r['times_in_the_report']} |" for r in R])
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(12)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(30)] or any(z['source_id'] not in AD for z in Q): bad('ids')
    if [(z['source_id'],z['who'],z['page']) for z in Q]!=PLACES: bad('who, or the page')
    if list(D[0])!=COLUMNS or [tuple(r.values()) for r in D]!=NUMBERS or any(int(r['chance_of_avoiding_a_takeover'])+int(r['chance_of_a_takeover'])!=100 for r in D): bad('the numbers')
    if [tuple(r.values()) for r in WO]!=WORDS: bad('the words')
    g={r['plan']:(r['chance_of_avoiding_a_takeover'],r['chance_of_a_takeover']) for r in D if r['full_name']=='Ryan Greenblatt'}
    if f"a {g['D'][1]} percent chance of taking over if the companies race on" not in T.split('\n')[0] or f"For Greenblatt that's {g['D'][0]} and {g['A'][0]}. We print 100 minus that." not in T: bad('his numbers on the page')
    if any(int(r['chance_of_a_takeover'])<int(g[r['plan']][1]) for r in D): bad('somebody is calmer')
    if T.count(table(D))!=1 or T.count(words(WO))!=1 or len(re.findall(r'(?m)^\|.*\|$',T))!=len(D)//2+len(WO)+4: bad('a table on the page')
except (KeyError,ValueError,IndexError,TypeError,StopIteration) as x: bad('a cell: '+repr(x)[:90])
for z in Q:
    if z['words'] not in T: bad(z['id']+' does not stand on the page')
for z in S:
    if z['address']!='-' and '('+z['address']+')' not in Y: bad('source without a link: '+z['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_saved_file']): bad('hash of '+z['source_id'])
for a in re.findall(r'\]\(([^)\s]+)\)',Y):
    if a.startswith('http'):
        if a not in AD.values() and a not in ['https://github.com/kevinnbass/chip-rules-record/tree/main/figures/a_chip_that_needs_a_message_from_china']: bad('address '+a)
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
                    if isinstance(o,dict): [out.append(v) if k in('text','markdown') and isinstance(v,str) else walk(v) for k,v in o.items()]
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
        for r in D:
            m+=1
            if R['S1'][0].count(norm(f"{r['author']} Plan {r['plan']} {r['chance_of_avoiding_a_takeover']}%")+norm(r['author']))!=1: bad('the plan does not say so: '+r['author']+', '+r['plan'])
        vis=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',G['S2'].read_text(encoding='utf-8')))))
        for r in WO:
            m+=1
            if len(re.findall(re.escape(r['words']),vis,re.I))!=int(r['times_in_the_report']): bad('the report has it another number of times: '+r['words'])
        for i,w in(('S3','Thomas Larsen , Romeo Dean , Brendan Halstead , Eli Lifland , Ryan Greenblatt , Daniel Kokotajlo'),('S3','alongside AI 2027'),('S2','DATE December 22, 2026'),('S2','No one working on this project held equity in Anthropic'),('S7','Close friendship with any employee of the'),('S12','https://ai-2040.com/supplements/comparing-possible-plans#outcomes'),('S6','Redwood Research'),('S2','COI disclosures'),('S2','Other disclosures'),('S4','Daniel Kokotajlo')):
            m+=1
            if norm(w) not in ''.join(R[i]): bad(i+' does not say: '+w[:80])
        if '2040' in R['S6'][0] or 'halsteadplan' in R['S1'][0] or 'brendanplan' in R['S1'][0]: bad('the page on him, or the sixth author')
        for i,w in(('S8','Jul 09'),('S9','Jul 10'),('S10','Jul 17'),('S11','Sep 27')):
            k={'S8':'2075254312260055307','S9':'2075703049117687893','S10':'2078226837243928603','S11':'2104268596553957477'}[i]; m+=1; ok=[]
            def day(o):
                if isinstance(o,dict): ok.extend([1] if str(o.get('id'))==k and w in str(o.get('created_at')) else []); [day(v) for v in o.values()]
                elif isinstance(o,list): [day(v) for v in o]
            day(json.loads(G[i].read_text(encoding='utf-8')))
            if not ok: bad('the day of the post '+i)
        print(len(Q),'quotations,',m,'look-ups in the papers')
     except (KeyError,ValueError,TypeError,IndexError,AttributeError,StopIteration,OSError,subprocess.SubprocessError) as x: bad('a paper: '+repr(x)[:120])
print(len(D),'numbers,',len(Q),'quotations,',len(S),'sources')
for x in F[:30]: print('FAULT',x)
print('count: FAIL' if F else 'count: PASS'); sys.exit(1 if F else 0)
