"""Holds this page against its tables.  python3 -IB build/count.py --check   (--web also asks METR, Hugging Face, the transcript and the podcast)"""
import html,re,sys,urllib.request
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text().rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
Q=rows('tables/quotations.tsv'); S=rows('sources.tsv'); W=rows('tables/words_in_the_senate.tsv')
RAW=(O/'README.md').read_text(); PIC='\n'.join(re.findall(r'^!\[.*$',RAW,re.M)); R=re.sub(r'^!\[.*$','',RAW,flags=re.M); X=(O/'LIMITS.md').read_text(); A=R+X
def need(w,t=R,n=1):
    if t.count(w)!=n: bad(f'{t.count(w)} times and not {n}: {w[:90]}')
if [s['source_id'] for s in S]!=[f'S{i}' for i in range(1,10)] or [q['id'] for q in Q]!=[f'Q{i}' for i in range(1,33)]: bad('ids of the sources or passages')
if [q['source_id'] for q in Q]!='S2 S3 S1 S1 S1 S1 S1 S1 S1 S1 S1 S1 S1 S1 S1 S1 S1 S1 S4 S4 S4 S4 S5 S5 S5 S7 S7 S7 S6 S8 S9 S1'.split(): bad('a passage with another source')
P={q['id']:q['place'] for q in Q}
if [P.get(k) for k in ('Q15','Q16','Q17','Q18','Q19','Q20','Q21','Q22','Q31')]!=['note 60']*4+['page 6','page 6','page 6, note 34','page 1, note 4','checklist, row 3.3']: bad('the place of a passage')
for q in Q: need('"'+q['words'],A)
for s in S:
    if '('+s['address']+')' not in A: bad('source without a link: '+s['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',s['sha256_of_the_saved_file']): bad('hash of '+s['source_id'])
for w in W: need(f"| {w['word']} | {w['in_the_eight_pages']} | {w['in_the_spoken_answers_of_metrs_president']} |")
if [w['word'] for w in W]!=['GPT-5.6','Sol','credits','tokens','relied','message board'] or [(w['in_the_eight_pages'],w['in_the_spoken_answers_of_metrs_president']) for w in W][:3]!=[('0','0')]*3: bad('the words in the Senate')
flat=lambda t:t.replace('("analysis agents")','(analysis agents)')
words=[flat(q['words']) for q in Q]+['independent','analysis agents','Rogue AI']
for x in re.findall(r'"([^"\n]+)"',flat(A)+'\n'+PIC):
    if not any(x.rstrip('.') in w for w in words): bad('a passage that is in no table: '+x[:80])
for w in ('In July 2026 AI models of OpenAI broke into Hugging Face','Two people from METR and one from Redwood Research got about 1,300 transcripts, and they had GPT-5.6 Sol read them.',"By OpenAI's own account GPT-5.6 Sol took part in the break-in.","On September 30, 2026 METR's president spoke about the case in the Senate",'[OpenAI, July 21, 2026]','[OpenAI, August 26, 2026]','**METR, August 26, 2026.**','[One of the investigators, September 1, 2026]','They were other copies of the model, not the runs that had attacked.','Note 60 of the report has an example.','September 30, 2026. Page 6: "','That GPT-5.6 Sol was the AI, and that it had taken part in the break-in, is not in the eight pages.','Note 32 names METR\'s report and links it.',"comes up in no answer of METR's president",'GLM-5.2 is an open model of the Chinese company Z.ai.','On December 22, 2026 METR put out','Both reports have the word "independent" in the title.','](../anthropics_ai_ran_the_independent_test_of_anthropics_ai/)','an AI model made by Anthropic. This page touches Anthropic twice'): need(w)
for w in ('**METR says it itself.**','the testimony links that report in a note','**It does not show that the AI lied.**','**It says nothing on what METR found.**','**GPT-5.6 Sol was the smaller part.**','**They were copies.**','**Without an AI it could not be done in that time.**','**METR took no pay.**','**The two investigations are not the same.**','**The transcript of the hearing is lightly edited.**','**It was reported.**'): need(w,X)
L1=PIC.split('\n')
if len(L1)!=1 or not L1[0].endswith('](CARD.png)') or RAW.split('\n')[2]!=L1[0]: bad('the picture line')
for w in ('The same robot twice, with a mask, GPT-5.6 Sol.','On the left it broke in and holds a sack of papers.','On the right it reads the evidence with a magnifying glass, on about $400,000 of free credits from OpenAI.','Below, METR told the Senate that its people relied heavily on AI.',"The eight pages don't say which one, a footnote names the report."): need(w,PIC)
if '~$400K' not in {q['id']:q['words'] for q in Q}.get('Q10',''): bad('the sum under the picture')
need('The print on the card begins behind the first four words, with "my colleagues".')
if ' '.join(next(q['words'] for q in Q if q['id']=='Q19').split()[4:6])!='my colleagues': bad('the first four words of page 6')
if '--web' in sys.argv:
    n=lambda t:re.sub(r'\s+([.,);:])',r'\1',re.sub(r'\(\s+','(',re.sub(r'\s+',' ',t.replace('’',"'").replace('‘',"'").replace('“','"').replace('”','"').replace('\u2011','-').replace('\xa0',' '))))
    ad={s['source_id']:s['address'] for s in S}
    for k in ('S1','S5','S6','S7','S8','S9'):
        t=n(html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'<(script|style)[^>]*>.*?</\1>',' ',urllib.request.urlopen(urllib.request.Request(ad[k],headers={'User-Agent':'Mozilla/5.0'}),timeout=50).read().decode('utf8','replace'),flags=re.S))))
        for q in Q:
            if q['source_id']==k and n(q['words']) not in t: bad('not on the page today: '+q['id'])
    print('asked METR twice, Hugging Face twice, the transcript and the podcast')
print('\n'.join('WRONG '+f for f in F) if F else f'{len(Q)} passages, {len(S)} sources, {len(W)} words in the Senate'); print('count: FAIL' if F else 'count: PASS'); sys.exit(bool(F))
