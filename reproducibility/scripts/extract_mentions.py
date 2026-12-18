"""Extract YARRRML mentions from downloaded PDFs and classify how YARRRML is used/mentioned (heuristic)."""
import json, sys, re, subprocess, csv
data_path, csv_path = sys.argv[1], sys.argv[2]
d = json.load(open(data_path))
def text_of(pdf):
    try: return subprocess.run(['pdftotext', '-q', '-layout', pdf, '-'], capture_output=True, text=True, timeout=120).stdout
    except Exception: return ''
def body_only(t):
    # cut off reference list (last occurrence of a References/Bibliography heading)
    m = list(re.finditer(r'\n\s*(References|REFERENCES|Bibliography|BIBLIOGRAPHY|Literature Cited)\s*\n', t))
    return t[:m[-1].start()] if m and m[-1].start() > len(t) * 0.4 else t
def sentences_with(t, pat):
    flat = re.sub(r'-\n\s*', '', t); flat = re.sub(r'\s+', ' ', flat)
    sents = re.split(r'(?<=[.!?])\s+(?=[A-Z(\[])', flat)
    return [s.strip() for s in sents if re.search(pat, s, re.I)]
SEED_PAT = r'fingertips|human-friendly rdf graph construction|collections and containers from heterogeneous'
def citation_context(full, body):
    """Find the in-text citation label of a seed paper and return body sentences containing it."""
    flat = re.sub(r'\s+', ' ', full)
    out = []
    for m in re.finditer(SEED_PAT, flat, re.I):
        pre = flat[max(0, m.start()-400):m.start()]
        num = re.findall(r'\[(\d+)\]|(?:^|\s)(\d{1,3})\.\s', pre)
        if num:
            n = [a or b for a, b in num][-1]
            pat = r'\[(?:\d+\s*[,\u2013-]\s*)*' + n + r'(?:\s*[,\u2013-]\s*\d+)*\]'
            out += sentences_with(body, pat)
        out += sentences_with(body, r'Heyvaert et al|Iglesias-Molina et al|Debruyne et al')
    return list(dict.fromkeys(out))[:5]
CATS = [
 ('uses YARRRML (own mappings/pipeline)', r'\b(we|our)\b[^.]{0,80}\b(use[sd]?|using|wr[io]te|written|define[sd]?|creat|employ|adopt|implement|translat|express|annotat)\w*[^.]{0,80}yarrrml|yarrrml[^.]{0,60}\b(we|our)\b|in yarrrml\b[^.]{0,40}(listing|figure|fig\.)|(listing|figure|fig\.)[^.]{0,60}yarrrml'),
 ('tool support / extends YARRRML', r'yarrrml[- ]?(parser|matey|editor|translator|support)|(support|translat|convert|generat|extend|serializ)\w*[^.]{0,50}yarrrml|yarrrml[^.]{0,50}(extension|extend)'),
 ('compares / evaluates YARRRML', r'(compar|evaluat|user study|usability|participants|versus|vs\.?)[^.]{0,80}yarrrml|yarrrml[^.]{0,80}(compar|evaluat|usability|participants)'),
]
rows = []
for r in d:
    pdf = r.get('local_pdf'); sn = []; cat = ''; n = 0
    if pdf:
        t = text_of(pdf); body = body_only(t)
        sn = sentences_with(body, r'yarrrml|yarrml'); n = len(sn)
        if not t.strip(): cat = 'PDF text not extractable'
        elif n == 0:
            cat = 'cited only (no "YARRRML" in body text)'
            sn = citation_context(t, body)
        else:
            joined = ' '.join(sn)
            hits = [c for c, p in CATS if re.search(p, joined, re.I)]
            cat = '; '.join(hits) if hits else 'mentioned (related work / background)'
    else:
        cat = 'not downloaded'
    snippet = ' || '.join(s[:400] for s in sn[:5])
    rows.append(dict(
        year=r.get('year'), title=r['title'], authors=r.get('authors'), venue=r.get('venue'), doi=('https://doi.org/'+r['doi']) if r.get('doi') else '',
        cites_seed='; '.join(r['cites']), keyword_hits='; '.join(r.get('keyword_hits', [])), found_in='; '.join(r['sources']),
        download_link=r.get('download_url') or '', local_pdf=r.get('local_pdf') or '',
        yarrrml_mentions=n, yarrrml_usage_category=cat, yarrrml_mention_snippets=snippet))
rows.sort(key=lambda x: (-(x['year'] or 0), x['title']))
with open(csv_path, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
json.dump(rows, open(csv_path.replace('.csv', '.json'), 'w'), indent=1, ensure_ascii=False)
from collections import Counter
print(Counter(r['yarrrml_usage_category'] for r in rows), file=sys.stderr)
