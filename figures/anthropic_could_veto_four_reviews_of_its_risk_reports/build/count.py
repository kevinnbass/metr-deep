"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder (needs pdftotext): python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
RV,TV,Q=(rows('tables/'+n+'.tsv') for n in('reviews','two_versions','quotations')); S=rows('sources.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
def need(w,t=T,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
norm=lambda t:re.sub(r'[\s\u200b-]+','',t.replace('\u2019',"'").replace('\u2018',"'").replace('\u201c','"').replace('\u201d','"')).lower()
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(28)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(64)] or any(z['source_id'] not in AD for z in Q): bad('ids of the sources or quotations')
    if [(r['published'],r['who']) for r in RV]!=[('2025-10-28','METR'),('2026-03-12','METR'),('2026-05-08','METR'),('2026-07','SecureBio'),('2026-10-20','METR'),('2026-11-05','METR'),('2026-12-14','SecureBio')]: bad('days or names of the reviews')
    veto=[r for r in RV if 'veto' in r['the_words_on_anthropics_right']]
    if len(veto)!=4 or [r['published'] for r in veto]!=['2026-03-12','2026-05-08','2026-07','2026-10-20']: bad('the four reviews with a veto')
    M='January February March April May June July August September October November December'.split(); page=[l.split(' | ') for l in T.split('\n') if re.match(r'\| \[(\*\*)?[A-Z][a-z]+ (\d+, )?20\d\d',l) and l.count(' | ')==4]
    if len(page)!=7: bad(f'{len(page)} reviews on the page')
    for r,l in zip(RV,page):
        y,m,*d=r['published'].split('-'); day=M[int(m)-1]+(f' {int(d[0])}, ' if d else ' ')+y; w=re.match(r'\| \[(?:\*\*)?([^*\]]+)',l[0])[1]
        if w!=day or (l[0].count('**')==2)!=(r in veto) or l[1]!=r['who']: bad('the page on the review of '+r['published'])
        if l[0].split('](')[1].rstrip(')')!=r['address']: bad('address of the review of '+r['published'])
        x=l[3].strip('"').rstrip('.'); b=r['the_words_on_anthropics_right'].rstrip('.')
        if x not in b and b not in x: bad('the words of the review of '+r['published'])
        if any(z.rstrip('.') not in l[4]+l[3] for z in r['what_was_cut_by_its_own_words'].split(' [...] ')): bad('what was cut, '+r['published'])
    for r in TV:
        if [AD[r['source_of_the_first']].split('/')[2],AD[r['source_of_the_second']]]!=['techcrunch.com' if 'TechCrunch' in r['on'] else 'thezvi.substack.com','https://www.anthropic.com/news/an-update-on-independent-evaluators']: bad('sources of the two versions')
        if '"'+r['first_version_october_15']+'" | "'+r['page_of_december_24']+'"' not in T: bad('the page on the two versions, '+r['on'])
    if [r['on'] for r in TV]!=['what Anthropic can black out','what METR may say about it','SecureBio, the first by TechCrunch'] or 'narrow' not in TV[0]['first_version_october_15'] or 'narrow' in TV[0]['page_of_december_24']: bad('the two versions')
except (KeyError,ValueError,IndexError,TypeError) as x: bad('a cell: '+repr(x)[:90])
for z in Q:
    k={'Q2':2,'Q4':2,'Q10':4,'Q25':2,'Q26':2}.get(z['id'],1)
    if T.count(z['words'])!=k: bad(f"{z['id']} stands {T.count(z['words'])} times on the page and not {k}")
for w in ('# Anthropic could veto four outside reviews of its own risk reports, the reviews say so themselves. Now it wants a law that lets testers publish "without the developer\'s editorial control"\n','On October 15, 2026 Anthropic put online [how it works with outside testers](','Five days later METR, a nonprofit that tests the big AI models, published [a review](','**Both are true.** The first sentence is about the new contract. METR says on the same page that this review was still done under the old terms:','The first one and the last two don\'t have the word veto, the four between them do.','- **March and May have two versions each,** and the sentence on the veto stands in both ([March, first](','- **METR wanted to get rid of it** back then:','- **"Editorial control" is METR\'s own term** for what Anthropic had:','It stands in the reviews of May, too.','- **The first review,** of October 2025, went to Anthropic before it came out, too.','That these reviews had been under a veto isn\'t on that page.','- **Its [risk report of August 2026](','The word veto isn\'t in it, and neither is it in our copy of the report of February.','- **TechCrunch** wrote [on the day of the announcement](','| | First version, October 15 | The page today |\n','| **What it can black out** |','| **What METR may say about it** |','| **SecureBio** | in the first group, by [TechCrunch](','No group is named |','SecureBio [wrote on October 16](','And about its review of the August report:','- **November 5, 2026:** METR published two texts on Anthropic. For both Anthropic could black things out, neither one names a veto. In [the longer one](','- **Anthropic\'s reason,** by METR, is that the cuts were','- **November 9, 2026:** METR\'s short summary on the model Claude Mythos 5.2 is another kind of text. "','- **December 14, 2026:** SecureBio\'s review of the August report has no veto any more, "','But Anthropic could black things out, and it did. It "','So some of what Anthropic\'s own people had told the reviewers was cut. SecureBio writes that cutting such things "','pages 41, 48 and 49)','- **December 22, 2026:** "',') But it could put it off. "','## What its own policy says\n','counts from February 24, 2026. Section 3.6.3, page 15:','The same sentence stands in every version since then, also in the one of today,','effective July 8, 2026, page 16. So the policy said that when the reviews of May, July and October came out, and by their own words Anthropic could veto those three. The review of March was begun on February 11, before that version counted.','**What speaks for Anthropic here:** it calls these reviews pilots, and it writes in its report of August 2026 that the policy didn\'t ask for any since April,','The policy asks for a full outside review when a risk report "','(version 3.0, page 13). So this page doesn\'t say that Anthropic broke its policy.','| Risk Report of August 2026, the parts on chemical and biological weapons |','**Corrected on Dec. 25, 2026:** a fifth review of 2026 is in the table now,','On December 15, 2026 Anthropic put online [what should be in a law on such testers](','**California\'s bill would forbid terms like the old ones,** for the testers that the state would send into the companies. AB 1 was introduced on December 7, 2026 and isn\'t a law. It says ([copy of its sponsors](','section 22757.12.7, (g)(1)):','- **All four reviews came out,** and by their own words next to nothing was cut. Nobody says that Anthropic used the veto or had a conclusion changed. In October METR wrote:','- **The testers told it themselves.**','- **A stopped review wouldn\'t have been a secret in March and May.**','- **The term "editorial control" is METR\'s alone.** SecureBio writes:','- **OpenAI had to approve METR\'s reports, too,** on [GPT-5](',') in August 2025 and on [GPT-5.1-Codex-Max](',') in November 2025. On the first one:','And on a text of [October 22, 2026](','- **In METR\'s [report on four companies](',')** of May 19, 2026 none of them could stop it.','The Carnegie Endowment wrote [on November 10, 2026](',') about METR\'s review of the Opus 4.6 report:','One of that paper\'s 13 authors is one of the five who wrote the review.','**It does not show that Anthropic ever stopped a review.**','Claude, which is made by Anthropic, read the reviews and wrote this page.','These are the reviews of Anthropic\'s risk reports by METR and SecureBio that we know.','pilot report on Claude Opus 4 and 4.1 |','report on sabotage by Claude Opus 4.6 |','| Risk Report of February 2026, the part on automated AI research |','| Risk Report of February 2026, the parts on chemical and biological weapons |','| Risk Report of August 2026, the part on misalignment |','| Risk Report of August 2026, the part on automated AI research |'): need(w)
for w in ('**That Anthropic broke its own policy.** The policy says that external reviewers won\'t be restricted in what they can publish.','**That Anthropic ever used the veto.** We don\'t know of a review that it stopped, and nobody says that there was one.','**That Anthropic hid it.**','**That METR\'s or SecureBio\'s findings are wrong,**','**Why Anthropic had that right.**','**That these are all the reviews.**','**That the first review had no veto.**','**What stood on Anthropic\'s page hour by hour.**','**That the law Anthropic wants would have forbidden the old terms word for word.**','**What METR\'s other contracts say.**'): need(w,LI)
bare=re.sub(r'\]\([^)]*\)','',Y)
if set(re.findall(r'\b20\d\d\b',bare))!={'2025','2026','2027'} or T.count('2027')!=1 or set(re.findall(r'(?:January|February|March|April|May|June|July|August|September|October|November|December) \d\d?(?:, 20\d\d)?\b',bare))!={'October 15, 2026','October 28, 2025','March 12, 2026','May 8, 2026','October 20, 2026','November 5, 2026','October 15','October 16','December 22, 2026','December 15, 2026','December 7, 2026','October 22, 2026','May 19, 2026','November 10, 2026','November 9, 2026','December 14, 2026','February 24, 2026','July 8, 2026','February 11','December 14','December 18','December 21','December 22'}: bad('a day or a year on the page')
for z in S:
    if '('+z['address']+')' not in Y: bad('source without a link: '+z['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_saved_file']): bad('hash of '+z['source_id'])
OWN=('../anthropic_refused_parliament_the_full_report','../metr_on_being_too_critical_of_anthropic','../anthropics_ai_ran_the_independent_test_of_anthropics_ai')
for a in re.findall(r'\]\(([^)\s]+)\)',Y):
    if a.startswith('http'):
        if a not in AD.values(): bad('address '+a)
    elif a!='CARD.png' and a not in OWN and not (O/a).exists(): bad('no file '+a)
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; G={z['source_id']:have.get(z['sha256_of_the_saved_file']) for z in S}
    for i,p in G.items():
        if not p: bad('no copy of '+i)
    if all(G.values()):
     try:
        C={}; m=0
        def text(i):
            if i not in C:
                p=G[i]; C[i]=[subprocess.run(['pdftotext',*o,str(p),'-'],capture_output=True,text=True).stdout for o in(['-layout'],[])] if p.suffix=='.pdf' else [html.unescape(re.sub(r'<[^>]+>',s,re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',p.read_text(encoding='utf-8',errors='replace')))) for s in('',' ')]
            return C[i]
        N={}
        def inn(w,i):
            if i not in N: N[i]=[norm(t) for t in text(i)]
            return any(norm(w) in t for t in N[i])
        at={z['address']:z['source_id'] for z in S}; by=lambda n:next(z['source_id'] for z in S if n in z['address']); flat=lambda n:re.sub(r'\s+',' ',text(by(n))[1])
        def eq(what,x,y):
            global m
            m+=1
            if x!=y: bad(f'{what}: {x} on the page, {y} in the paper')
        k=0
        for z in Q:
            if inn(z['words'],z['source_id']): k+=1
            else: bad(z['id']+' is not in the copy of '+z['source_id'])
        print(k,'of',len(Q),'quotations found in the papers')
        for r in RV:
            i=at[r['address']] if '2026-05-08' not in r['address'] else by('Original%20Review')
            for c in('the_words_on_anthropics_right','what_was_cut_by_its_own_words'):
                for w in r[c].split(' [...] '): eq('table of reviews, '+r['published']+', '+c,inn(w,i),True)
        v="Anthropic also had the general ability to veto the publication of METR's review"
        for n in('review-feb-2026.pdf','review-mar-2026.pdf','Original%20Review','Updated%20Review'): eq('both versions, '+n,(True,True),(inn(v,by(n)),inn("Anthropic's editorial control was primarily in place",by(n))))
        eq('the policy, version 3.0 and 3.4, page of the sentence',([15],[16]),tuple([j+1 for j,x in enumerate(text(by(n))[0].split('\f')) if norm('will not be restricted in what they can publish') in norm(x)] for n in('rsp-v3-0','0bacdc8440ea')))
        eq('the policy, page of the experiment',[13],[j+1 for j,x in enumerate(text(by('rsp-v3-0'))[0].split('\f')) if norm('we are approaching it as an experiment') in norm(x)])
        eq('the start of the review of March',True,'We began our official review on February 11, 2026' in flat('review-mar-2026.pdf'))
        for n,x in(('Risk%20Report%20August%202026',0),('anthropic_aug_2026_risk_review',0),('rsp-v3-0',0),('an-update-on-independent-evaluators',1),('2025_pilot',0),('2026-11-05-rd-section',0),('2026-11-05-anthropic-ai-rd',0),('policy-principles',0),('gpt-5-report',0),('gpt-5-1-codex',0)): eq('the word veto, '+n,x,len(re.findall(r'\bveto',text(by(n))[0],re.I)))
        for n,p in(('review-feb-2026.pdf',[21]),('review-mar-2026.pdf',[19]),('Original%20Review',[13]),('Updated%20Review',[12]),('anthropic_feb_2026_risk_review',[4,21,22,23])): eq('pages with the word veto, '+n,p,[j+1 for j,x in enumerate(text(by(n))[0].split('\f')) if 'veto' in x])
        for n,d in(('2026-10-20','DATE October 20, 2026'),('2026-11-05-rd-section','DATE November 5, 2026'),('2026-11-05-anthropic-ai-rd','DATE November 5, 2026'),('2026-12-22','DATE December 22, 2026'),('2026-11-09','DATE November 9, 2026'),('anthropic_aug_2026_risk_review','December 14, 2026'),('rsp-v3-0','Effective February 24, 2026'),('2026-05-08','DATE May 8, 2026'),('2026-05-19','DATE May 19, 2026'),('2026-10-22','DATE October 22, 2026'),('2026-10-14','DATE October 14, 2026'),('an-update-on-independent-evaluators','Published Oct 15, 2026'),('policy-principles','Dec 15, 2026'),('securebio.org/blog','October 16, 2026'),('techcrunch','October 15, 2026'),('carnegieendowment','Nov 10, 2026'),('gpt-5-report','year = {2025} , month = {08}'),('gpt-5-1-codex','year = {2025} , month = {11}')): eq('the day, '+n,True,d in flat(n))
        a=flat('assureact'); q=a.index('shall not direct, control, approve, modify'); eq('the place in the bill',True,a[:q].endswith('(g) (1) A large frontier developer ')); eq('the section of the bill','22757.12.7',re.findall(r'SEC\. \d+\. Section ([\d.]+\d) is ',a[:q])[-1])
        a=flat('carnegieendowment'); i=a.index('Scott Singer'); a=a[i:a.index('Published on',i)]; eq('authors of the paper by Carnegie',13,len([x for x in a.split(',') if x.strip()]))
        print(m,'entries read again in the papers')
     except (KeyError,ValueError,TypeError,IndexError,AttributeError,StopIteration) as x: bad('a paper: '+repr(x)[:120])
print(len(Q),'quotations,',len(S),'sources,',len(RV),'reviews,',sum('veto' in r.get('the_words_on_anthropics_right','') for r in RV),'with a veto')
for x in F[:30]: print('FAULT',x)
print('count: FAIL' if F else 'count: PASS'); sys.exit(1 if F else 0)
