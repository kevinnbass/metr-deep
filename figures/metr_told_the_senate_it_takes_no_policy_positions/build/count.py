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
README=['# The group that tests the big AI models told the Senate under oath, "we don\'t take policy positions". The man who said it was its Policy Director when it sent the White House a list of things to get ready to require', 'The group is called METR. It tests the AI of Anthropic, OpenAI and others from the outside. The man is Chris Painter, its president since this spring.', '## What the senator asked, and the whole answer', "September 30, 2026, a hearing of the Senate's homeland security committee on AI that breaks into computers. Senator Ashley Moody asks:", 'Chris Painter:', "That's from the [transcript of Tech Policy Press", '. It says of itself: "', '" Daniel is Daniel Kokotajlo, another witness.', 'He was under oath. Senator Josh Hawley, at the start: "', '" And after they\'d stood up: "', 'He says it in his [written testimony', ', too, twice in the footnotes. Page 1: "', '" Page 7: "', '" And in his first words to the senators: "', '## His job in those years', "| METR's page on | Chris Painter's title |", '| [December 31, 2024', '| Policy Director |', '| [December 16, 2025', '| Policy Director |', '| [April 6, 2026', '| Policy Director |', '| [April 13, 2026', '| President |', '| [December 25, 2026', '| President |', "The first four are METR's own page as the Internet Archive saved it on that day. So he was still the Policy Director on April 6, 2026, and a week later he was the president.", 'On February 9, 2025 FAR.AI put out [a talk of his', '. It starts with "', '". And then:', "The talk is about the promises that AI companies make for themselves. [METR's page on him", 'says today that he "', '## The list for the White House, March 15, 2025', 'Five weeks after that talk METR answered [a call for ideas', 'for the government\'s AI Action Plan. The call was made "', '", that\'s the President\'s own science office in the White House. [METR\'s answer', 'has 15 pages. Page 2: "', '". This is the third one, whole:', 'The chapter on it, page 11, has the condition in its heading: "', '" It starts with an emergency, in which "', '". Then it says what to do now, to be ready. These sentences don\'t have the condition:', "So the senator asked if companies should have to report big incidents. METR's list has a rule for them to report big training runs. That isn't the same thing. It's a rule to report, though, and METR had recommended that the White House consider one.", "The list doesn't say who at METR wrote it.", '## The letter of October 2024', 'The Commerce Department wanted to make AI companies report their biggest training runs and their safety tests. [METR wrote to it', 'And at the end:', 'It also sent its own wording for a part of the rule.', '## The letter of 2023', 'Back then the group was part of the Alignment Research Center and was called ARC Evals. [It wrote to the Commerce Department', ', page 6:', 'And who tested AI from the outside at the time? Page 1:', 'Page 1 also says what the tests were made for:', 'On METR\'s page on him, this letter stands under "By Chris Painter", as "', '", June 11, 2023.', 'In September 2023 the group wrote on [its website', 'about rules that are built on tests like its own: "', "## What the senators didn't get to hear", 'Claude searched the whole transcript and his written testimony for the list:', '| Words | In the transcript | In his written testimony |', '| White House | 0 | 0 |', '| Action Plan | 0 | 0 |', '| Policy Director | 0 | 0 |', '| policy positions | 1 | 2 |', 'The last line is there to show that the search finds something. The one "policy positions" in the transcript is his.', '## Why it matters', 'In September 2026, two and a half weeks before the hearing, Anthropic\'s CEO Dario Amodei asked for testers inside every big AI company, "', '". One of [his reasons', 'METR\'s list for the White House had said on page 11, a year and a half earlier: "', '## What speaks for METR', '- **"We don\'t take" is about today.** A group can change its rule. We found no page on which METR says that it did, but we read only the pages named here and not its whole website.', '- **The list is careful.** "Prepare", "consider", "as future circumstances may warrant". On page 15 it says: "', '" And it speaks of "', '- **He told the senators one wish openly.** In writing he says that "', '". And just before that: "', '- **He answered the question.** He said what he thinks should come first.', "- **The companies don't pay it.** [METR", 'says: "', "- **The letters aren't hidden.** All three are on METR's own website.", '- **In 2023 not everybody there thought the same.** The group wrote: "', "- **There's nothing wrong with wanting outside checks.** This page is about telling the Senate that you take no positions.", '- **The tables:** [his job', ', [the search', ', [every quotation', '- **The sources:** [sources.tsv', ', with addresses and SHA-256.', '- **What this page does not show:** [LIMITS.md', '> **Who wrote this.** Claude, which is made by Anthropic, read the letters, the testimony and the transcript and wrote this. METR tests Claude. Please open the list yourself, page 2 and page 11.', '## Check it', 'python3 -IB build/count.py --check', 'python3 -I data/recount.py FOLDER', 'The first program holds this page against its tables. Its last line is `count: PASS`. `--papers FOLDER` looks up every quotation in your own copies of the sources. The second one takes the same folder and looks up his job and the searched words again (needs pdftotext). Its last line is `recount: PASS`.']
LIMITS=['# What this page does not show', '- **That he lied or broke his oath.** Nothing here says so. "We don\'t take" can be true of the day on which he said it.', "- **That he wrote the list of 2025.** It has no author and no signature. He was the Policy Director then, by METR's own page and by his own words five weeks earlier.", "- **That he wrote the letter of 2023 alone.** METR's website has it under his name. The letter itself doesn't name a writer.", "- **That he or METR hid the list.** It's on METR's website. It didn't come up in the hearing, and it isn't in the written testimony.", '- **The exact sound.** The transcript is "lightly edited", that\'s its own word. The written testimony has nearly the same sentence.', '- **That METR wanted all of it at once.** The heading of the chapter says "as future circumstances may warrant". The sentences on a reporting framework and on public transparency don\'t repeat it, and they begin with "Consider".', '- **That the senator asked about the same rule.** The question was about big incidents. The list has big training runs.', '- **That METR earns money from such rules.** It says that it takes none from AI companies.', "- **That METR's test results are right or wrong.** This page isn't about them.", "- **When METR stopped taking positions, if it did.** We don't know.", '- **On which day he became president.** It was between April 6 and April 13, 2026, by the saved pages.']
# who says each quotation, in which source, on which page, and the first 12 signs of the SHA-256 of its words
PLACES=[('S1', 'Senator Ashley Moody', '-', '57b1622687bf'), ('S1', 'Chris Painter', '-', '6072aaa0429d'), ('S1', 'Senator Josh Hawley', '-', '85e4af649aa5'), ('S1', 'Senator Josh Hawley', '-', 'c350bf7f37e6'), ('S1', 'Chris Painter', '-', 'a4c6f2941e8d'), ('S1', 'Tech Policy Press', '-', '00846fac868c'), ('S2', 'Chris Painter, written testimony, footnote 2', '1', 'f74f62f555f3'), ('S2', 'Chris Painter, written testimony, footnote 37', '7', '9271d7d3c8d1'), ('S2', 'Chris Painter, written testimony', '7', 'f2912f191152'), ('S2', 'Chris Painter, written testimony', '7', 'a5c6bf86cf35'), ('S9', 'Chris Painter', '-', '1686e0aefe6b'), ('S9', 'Chris Painter', '-', '3be9d9cfdb59'), ('S8', 'METR', '-', '5f26eee6c36d'), ('S8', 'METR', '-', 'c562d43ef4c1'), ('S4', 'the request', '1', '4694f1947ef3'), ('S3', 'METR', '2', '38ce9a37f71c'), ('S3', 'METR', '2', 'a672db02591b'), ('S3', 'METR', '11', '0e4af9fc91b6'), ('S3', 'METR', '11', 'e1d48c294be1'), ('S3', 'METR', '11', '4bc35b4b5e00'), ('S3', 'METR', '11', 'f6c7bbefeaef'), ('S3', 'METR', '12', '6cce4c373a5d'), ('S3', 'METR', '11', '555922282a9b'), ('S3', 'METR', '15', 'cbd57ab931b5'), ('S3', 'METR', '15', 'df331dbfab55'), ('S5', 'METR', '1', '20c0755908a0'), ('S5', 'METR', '5', '8740e2ce4393'), ('S6', 'the group in 2023', '1', 'd13352106136'), ('S6', 'the group in 2023', '1', 'a841c5a73614'), ('S6', 'the group in 2023', '6', '6fc2b4c124e6'), ('S6', 'the group in 2023', '6', '4da7a40bb2ca'), ('S7', 'the group in 2023', '-', '67ccee32de3d'), ('S7', 'the group in 2023', '-', '0bf24ab0bb60'), ('S14', 'METR', '-', '5c9f9ac3f462'), ('S15', 'Dario Amodei', '-', '4f082ba02bc4'), ('S15', 'Dario Amodei', '-', '2c75ba8f0bd5')]
# the other tables, cell by cell, and the columns that stand on the page
TABLES={'his_job.tsv': [('December 31, 2024', 'S10', 'Policy Director'), ('December 16, 2025', 'S11', 'Policy Director'), ('April 6, 2026', 'S12', 'Policy Director'), ('April 13, 2026', 'S13', 'President'), ('December 25, 2026', 'S14', 'President')], 'the_search.tsv': [('White House', '0', '0'), ('Action Plan', '0', '0'), ('Policy Director', '0', '0'), ('policy positions', '1', '2')]}
SHOWN={'his_job.tsv': ['day', 'title_on_METRs_page'], 'the_search.tsv': ['words', 'times_in_the_transcript', 'times_in_his_written_testimony']}
# files with their hashes
DATA={'data/recount.py': 'de7567b5b149e7fb4a371e47c5a94c9032695e5516c94342f929344023c2da37'}
S=rows('sources.tsv'); Q=rows('tables/quotations.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"'}); norm=lambda t:re.sub(r'[\W_]+','',t.translate(fix)).lower()
for name,t,W in(('README.md',T,README),('LIMITS.md',LI,LIMITS)):
    p=0
    for w in W:
        q=t.find(w,p)
        if q<0: bad(name+': missing or out of order: '+w[:90])
        else: p=q+len(w)
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(15)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(36)] or any(z['source_id'] not in AD for z in Q): bad('ids')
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
        if a not in AD.values() and a not in []: bad('address '+a)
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
