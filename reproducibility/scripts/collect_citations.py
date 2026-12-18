"""Collect papers citing the YARRRML papers from OpenAlex, Semantic Scholar and OpenCitations."""
import json, time, sys, requests, re
SEED = {
 "heyvaert2018yarrrml": "10.1007/978-3-319-98192-5_40",
 "iglesias2023humanfriendly": "10.1007/978-3-031-34444-2_19",
 "debruyne2025rmlcc": "10.3233/SSW250007",
}
UA = {"User-Agent": "yarrrml-impact-study/0.1 (research script)"}
def norm_doi(d):
    if not d: return None
    d = d.lower().strip(); d = re.sub(r'^https?://(dx\.)?doi\.org/', '', d); return d
def norm_title(t): return re.sub(r'[^a-z0-9]', '', (t or '').lower())
records = {}  # key -> rec
def key_of(doi, title): return ('doi:'+doi) if doi else ('t:'+norm_title(title))
def add(seed, src, doi, title, year, venue, authors, oa_url, extra=None):
    doi = norm_doi(doi)
    k = key_of(doi, title)
    # merge by title if doi missing/differs
    tk = norm_title(title)
    for kk, r in records.items():
        if kk != k and tk and norm_title(r['title']) == tk: k = kk; break
    r = records.setdefault(k, dict(title=title, doi=doi, year=year, venue=venue, authors=authors, oa_urls=[], cites=set(), sources=set()))
    r['cites'].add(seed); r['sources'].add(src)
    if not r['doi'] and doi: r['doi'] = doi
    if not r['year'] and year: r['year'] = year
    if not r['venue'] and venue: r['venue'] = venue
    if not r['authors'] and authors: r['authors'] = authors
    for u in (oa_url if isinstance(oa_url, list) else [oa_url]):
        if u and u not in r['oa_urls']: r['oa_urls'].append(u)

def openalex(seed, doi):
    w = requests.get(f"https://api.openalex.org/works/doi:{doi}", headers=UA).json()
    wid = w['id'].split('/')[-1]; print(seed, 'openalex cited_by_count', w.get('cited_by_count'), file=sys.stderr)
    cursor = '*'
    while cursor:
        j = requests.get("https://api.openalex.org/works", params={"filter": f"cites:{wid}", "per-page": 200, "cursor": cursor}, headers=UA).json()
        for x in j['results']:
            urls = []
            for loc in [x.get('best_oa_location')] + (x.get('locations') or []):
                if loc and loc.get('pdf_url'): urls.append(loc['pdf_url'])
            if x.get('open_access', {}).get('oa_url'): urls.append(x['open_access']['oa_url'])
            add(seed, 'openalex', x.get('doi'), x.get('title') or x.get('display_name'), x.get('publication_year'),
                ((x.get('primary_location') or {}).get('source') or {}).get('display_name'),
                '; '.join(a['author']['display_name'] for a in x.get('authorships', [])), urls)
        cursor = j['meta'].get('next_cursor') if j['results'] else None

def s2(seed, doi):
    off = 0
    while off is not None:
        for attempt in range(6):
            resp = requests.get(f"https://api.semanticscholar.org/graph/v1/paper/DOI:{doi}/citations",
                params={"fields": "title,year,venue,externalIds,authors,openAccessPdf", "limit": 100, "offset": off}, headers=UA)
            if resp.status_code == 200: break
            time.sleep(5)
        j = resp.json()
        for c in j.get('data', []):
            p = c['citingPaper']
            if not p.get('title'): continue
            ext = p.get('externalIds') or {}
            urls = []
            if (p.get('openAccessPdf') or {}).get('url'): urls.append(p['openAccessPdf']['url'])
            if ext.get('ArXiv'): urls.append(f"https://arxiv.org/pdf/{ext['ArXiv']}")
            add(seed, 'semanticscholar', ext.get('DOI'), p['title'], p.get('year'), p.get('venue'),
                '; '.join(a['name'] for a in p.get('authors', [])), urls)
        off = j.get('next'); time.sleep(1.5)

def opencit(seed, doi):
    j = requests.get(f"https://opencitations.net/index/api/v2/citations/doi:{doi}", headers=UA).json()
    for c in j:
        dois = re.findall(r'doi:(\S+)', c['citing'])
        if not dois: continue
        d = dois[0]
        if any(r['doi'] == norm_doi(d) for r in records.values()):
            add(seed, 'opencitations', d, next(r['title'] for r in records.values() if r['doi']==norm_doi(d)), None, None, None, None)
        else:
            m = requests.get(f"https://api.openalex.org/works/doi:{d}", headers=UA)
            t = m.json().get('title') if m.status_code == 200 else None
            add(seed, 'opencitations', d, t or d, m.json().get('publication_year') if m.status_code==200 else None, None, None, None)

for seed, doi in SEED.items():
    for f in (openalex, s2, opencit):
        try: f(seed, doi)
        except Exception as e: print('ERR', seed, f.__name__, e, file=sys.stderr)
out = []
for r in records.values():
    r['cites'] = sorted(r['cites']); r['sources'] = sorted(r['sources']); out.append(r)
json.dump(out, open(sys.argv[1], 'w'), indent=1, ensure_ascii=False)
print(len(out), 'unique citing works', file=sys.stderr)
