"""python3 -IB build/count.py --check   holds the tables against README.md and LIMITS.md.
python3 -IB build/count.py --web     does the same, loads the pages of METR and Anthropic, looks up every passage, and counts the sentence in the three reports."""
import csv, html, re, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]
def rd(n):
    with open(P / n, encoding='utf-8') as f: return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
def ok(c, w):
    if not c: raise SystemExit('count: FAIL ' + w)
R, L = ((P / n).read_text(encoding='utf-8') for n in ('README.md', 'LIMITS.md')); A = R + L
def on(t, x=None): ok(t in (R if x is None else x), 'not on the page: ' + t[:110])
ok('PICTURE LINE' not in R and R.splitlines()[2].startswith('![') and R.splitlines()[2].endswith('](CARD.png)'), 'the picture line')
Q = rd('tables/quotations.tsv'); K = {x['id']: x['words'] for x in Q}; S = {z['source_id']: z for z in rd('sources.tsv')}; SENT = K['Q05']; ok(len(Q) == 33 and K['Q05'] == K['Q06'] == K['Q07'], 'one sentence three times'); ok(R.count(SENT) == 1 and '\n> ' + SENT + '\n' in R, 'the sentence on the page')
for x in Q: ok(x['address'] == S[x['source']]['address'], 'the address of ' + x['id'])
rest = re.sub(r'!\[[^\]]*\]', '', A)
for i, w in sorted(K.items(), key=lambda x: -len(x[1])):
    if w == SENT: continue
    ok('"' + w + '"' in A, i + ' is not on the page'); rest = rest.replace('"' + w + '"', '')
for t in re.findall(r'"([^"]+)"', rest): ok(any(t in w for w in K.values()) or t in ('too critical', 'too critical of', 'redaction rights'), 'words that the table has not: ' + t[:60])
T = rd('tables/reports.tsv'); ok([(t['source'], t['times_the_sentence']) for t in T] == [('S2', '1'), ('S3', '1'), ('S4', '1')], 'the three reports')
for t in T: on('| {} | [{}]({}) | {} | {} |'.format(t['published'], t['subject'], t['address'], t['work_at_anthropic'], t['where_it_stands'])); ok(t['address'] == S[t['source']]['address'], 'the address of a report')
O = rd('tables/other_posts_searched.tsv'); c = sum(1 for o in O if int(o['control_redaction_rights'])); ok(all(o['sentence'] == '0' for o in O) and len({o['address'] for o in O}) == len(O) and c >= 3, 'the other posts'); ok(min(o['date'] for o in O)[:7] == '2025-06' and max(o['date'] for o in O) == '2026-12-22', 'their days')
on('[the {} other posts of METR that were searched]'.format(len(O))); on('It does not stand in the {} other posts on METR\'s site from June 2025 to December 22, 2026 that were searched.'.format(len(O))); on('which it found in {} of them.'.format(c), L)
ok(R.splitlines()[0] == '# Anthropic says that an outside tester\'s "pay and access should never depend on its findings". METR, which tests Anthropic, wrote in three reports that being too critical could cost it access', 'the title')
on('| December 15, 2026 | Anthropic, on testers of AI companies.'); on('| December 22, 2026 | METR, on Anthropic ('); on('| November 5, 2026 | METR, on Anthropic ('); on('| the sentence of November 5, twice |'); on('METR wrote its sentence before Anthropic\'s page came out, and not as an answer to it.'); ok('"if we are too critical of Anthropic for access limitations or making particular redactions, this might make other companies or Anthropic itself less willing to work with us in the future" |' in R, 'the second warning')
ok(R.index(K['Q09']) < R.index('\n1. "' + K['Q10']) < R.index('\n2. "' + K['Q11']), 'the ranking')
for t in ('from August to December 2026 and wrote three reports', '**METR tells this itself, takes no pay from Anthropic, only free use of its models for the work, and stands by its findings.**', 'It is not about its findings on the models. Nothing here says that METR changed a finding.', 'METR is chosen by Anthropic and is not paid.', 'The report of November 5 has a list', 'if a neutral body chooses', 'In November METR wrote', 'on November 29, 2026', 'on September 16, 2026', 'X was not searched.', 'The {} are not METR\'s whole blog.'.format(len(O)), 'on its work at Anthropic from August to December 2026.', 'an AI model made by Anthropic', 'needs Python 3 and nothing else', 'addresses and SHA-256.', 'And in December, on the changes', 'python3 -IB build/count.py --check\npython3 -IB build/count.py --web'): on(t)
for t in ('**No finding is said to be softer for it.**', 'Access limitations and redactions, not the risk of the models.', 'METR gets free use of the models and no money.', 'is of November 5 only. The two reports of December have no such list.', 'METR had not come to a conclusion on it.', 'was declined, and the work was checked.', 'as their pages had them on December 23, 2026.', '[Anthropic, October 15, 2026]'): on(t, L)
on('**In December.** Both reports of December 22 say: "' + K['Q31'] + '"'); on('The person who led the writing of the first one wrote on X: "' + K['Q33'] + '"'); ok(K['Q31'] == K['Q32'], 'one sentence in both reports of December')
for z in S.values(): ok('](' + z['address'] + ')' in A, 'the address of ' + z['source_id'])
for x in re.findall(r'\]\((?!http)([^)#]+)\)', A): ok(x == 'CARD.png' or (P / x).exists(), 'link ' + x)
if '--web' in sys.argv:
    import urllib.request
    fix = lambda t: re.sub(r' ([.,;:])', r'\1', re.sub(r'\s+', ' ', t.replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"').replace('\u00a0', ' ')))
    def page(u):
        t = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) count'}), timeout=120).read().decode('utf-8', 'replace'); t = re.sub(r'(?s)<(script|style|noscript).*?</\1>', ' ', t); t = re.sub(r'(?i)</?(p|h\d|li|tr|td|div|ul|ol|br)\b[^>]*>', ' ', t); return fix(html.unescape(re.sub(r'<[^>]+>', '', t)))
    W = {s: page(S[s]['address']) for s in sorted({x['source'] for x in Q}) if s not in ('S6', 'S7', 'S10')}; n = 0
    for x in Q:
        if x['source'] in W: ok(fix(x['words']) in W[x['source']], x['id'] + ' is not on its page any more'); n += 1
    ok(all(W[t['source']].count(fix(SENT)) == 1 for t in T), 'the sentence in the three reports'); print(n, 'passages found on', len(W), 'live pages, the sentence once in each of the three reports')
print('{} passages, {} reports, {} other posts, {} of them with the control words'.format(len(Q), len(T), len(O), c)); print('count: PASS')
