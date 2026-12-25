"""Looks up the job titles and the searched words again in your own copies of the sources (the files of sources.tsv).
python3 -I data/recount.py FOLDER   (needs pdftotext)"""
import csv,html,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; rd=lambda n:list(csv.DictReader(open(O/n,encoding='utf-8'),delimiter='\t')); bad=[]; P=Path(sys.argv[1]); S={r['source_id']:r for r in rd('sources.tsv')}
def text(f):
    if f.endswith('.pdf'): return re.sub(r'\s+',' ',subprocess.run(['pdftotext',str(P/f),'-'],capture_output=True,check=True).stdout.decode('utf-8','replace'))
    return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',(P/f).read_text(encoding='utf-8',errors='replace')))))
for r in rd('tables/his_job.tsv'):
    t=text(S[r['source_id']]['file']); i=t.find('Chris Painter '); print(r['day'],t[i:i+30])
    if not t[i+14:].startswith(r['title_on_METRs_page']): bad.append(r['day'])
H=[z['file'] for z in S.values() if 'transcript of the Senate' in z['what']][0]; T=[z['file'] for z in S.values() if 'written testimony' in z['what']][0]; h,t=text(H).lower(),text(T).lower()
for r in rd('tables/the_search.tsv'):
    w=r['words'].lower(); a,b=h.count(w),t.count(w); print(r['words'],a,b)
    if (str(a),str(b))!=(r['times_in_the_transcript'],r['times_in_his_written_testimony']): bad.append(r['words'])
print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
