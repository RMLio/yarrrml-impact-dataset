"""Flag downloaded PDFs whose first pages do not contain the expected title (possible wrong file)."""
import json, re, subprocess, sys, unicodedata
def n(t): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', t or '').encode('ascii', 'ignore').decode().lower())
d = json.load(open(sys.argv[1])); bad = []
for r in d:
    if not r.get('local_pdf'): continue
    txt = n(subprocess.run(['pdftotext', '-q', '-l', '3', r['local_pdf'], '-'], capture_output=True, text=True).stdout)
    t = n(r['title']); ok = t[:35] in txt or t[-35:] in txt
    r['pdf_title_check'] = 'ok' if ok else 'MISMATCH'
    if not ok: bad.append(r)
json.dump(d, open(sys.argv[1], 'w'), indent=1, ensure_ascii=False)
for r in bad: print('MISMATCH |', r['title'][:70], '|', r['local_pdf'][7:70])
print(len(bad), 'possible mismatches', file=sys.stderr)
