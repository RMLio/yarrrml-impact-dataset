"""Merge Google Scholar 'citing works' exports (Publish or Perish CSV) into citations_raw.json.
Usage: python3 scripts/merge_scholar.py citations_raw.json SEED_KEY export1.csv [export2.csv ...]
SEED_KEY is a seed paper key (citing-works export) or 'keyword:<TERM>' (Scholar keyword search export,
e.g. keyword:YARRRML). Keyword hits are recorded in 'keyword_hits' and do NOT count as citations.
Files without a 'Title' column (PoP metric summaries) are skipped."""
import csv, json, re, sys, requests, time
def nt(t):
    t = (t or '').replace('\\c {c}', 'c').replace('Fa\\c {c} ade', 'Facade')  # Scholar LaTeX escapes
    import unicodedata
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]', '', t.lower())
data_path, seed, files = sys.argv[1], sys.argv[2], sys.argv[3:]
is_kw = seed.startswith('keyword:')
d = json.load(open(data_path))
UA = {"User-Agent": "yarrrml-impact-study/0.1 (research script)"}
def find(t):
    for r in d:
        o = nt(r['title'])
        if t == o or (len(t) > 30 and (o.startswith(t[:40]) or t.startswith(o[:40]))): return r
rows = []
for f in files:
    R = list(csv.DictReader(open(f, encoding='utf-8-sig')))
    if not R or 'Title' not in R[0]: print('skip (no result rows):', f, file=sys.stderr); continue
    rows += [(f, r) for r in R]
added = matched = 0
for f, g in rows:
    t = nt(g['Title']); r = find(t)
    if r:
        matched += 1
        if not is_kw and 'googlescholar' not in r['sources']: r['sources'].append('googlescholar')  # keyword hits are not citations
        if is_kw:
            r.setdefault('keyword_hits', [])
            if seed not in r['keyword_hits']: r['keyword_hits'].append(seed)
        elif seed not in r['cites']: r['cites'].append(seed)
        if g.get('FullTextURL') and g['FullTextURL'] not in r['oa_urls']: r['oa_urls'].append(g['FullTextURL'])
        continue
    rec = dict(title=g['Title'].replace('Fa\\c {c} ade', 'Façade'), doi=(g.get('DOI') or '').lower() or None,
               year=int(g['Year']) if g.get('Year', '').isdigit() else None, venue=g.get('Source') or g.get('Publisher'),
               authors='; '.join(a.strip() for a in g['Authors'].split(',') if a.strip()),
               oa_urls=[u for u in (g.get('FullTextURL'), g.get('ArticleURL')) if u], cites=[] if is_kw else [seed],
               keyword_hits=[seed] if is_kw else [], sources=['googlescholar-keyword' if is_kw else 'googlescholar'],
               scholar_export=f)
    # enrich from OpenAlex by title search (DOI, full author names, type)
    try:
        j = requests.get("https://api.openalex.org/works", params={"search": g['Title'][:200], "per-page": 3}, headers=UA, timeout=30).json()
        for x in j.get('results', []):
            if nt(x.get('title')) == t or (len(t) > 30 and nt(x.get('title')).startswith(t[:40])):
                rec['doi'] = rec['doi'] or (x.get('doi') or '').replace('https://doi.org/', '').lower() or None
                rec['oa_type'] = x.get('type')
                rec['authors'] = '; '.join(a['author']['display_name'] for a in x.get('authorships', [])) or rec['authors']
                rec['year'] = rec['year'] or x.get('publication_year')
                if (x.get('best_oa_location') or {}).get('pdf_url'): rec['oa_urls'].insert(0, x['best_oa_location']['pdf_url'])
                break
        time.sleep(0.3)
    except Exception: pass
    d.append(rec); added += 1
json.dump(d, open(data_path, 'w'), indent=1, ensure_ascii=False)
print(f'{len(rows)} scholar rows: {matched} matched existing, {added} new; total now {len(d)}', file=sys.stderr)
