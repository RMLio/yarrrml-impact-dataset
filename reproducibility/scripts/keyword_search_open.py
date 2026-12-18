"""Keyword search for "YARRRML" in the open indexes, merged into citations_raw.json.
Usage: python3 scripts/keyword_search_open.py citations_raw.json [--no-fetch]

- OpenAlex: `search=yarrrml` (title, abstract and, where OpenAlex has it, full text) and
  `filter=fulltext.search:yarrrml`; the union of both is kept (single relevance runs returned slightly different sets).
- Semantic Scholar: `/paper/search/bulk?query=yarrrml` (title and abstract) and `/snippet/search?query=yarrrml`
  (full-text snippets of open-access papers; this endpoint is often rate-limited without an API key, and
  the script records whether it succeeded).
- OpenCitations: not searchable by keyword. COCI holds only citation links; OpenCitations Meta holds titles
  but its SPARQL endpoint has no text index, and a full title scan times out.

Raw results are saved in keyword_exports/ (with the query date). Hits are recorded in 'keyword_hits' as
'keyword:YARRRML@openalex' or 'keyword:YARRRML@semanticscholar' (the Google Scholar search is 'keyword:YARRRML').
Keyword hits never count as citations, except that a NEW record whose OpenAlex reference list contains a seed
paper gets that seed in 'cites' (it is then a citing work the citation harvest missed, e.g. indexed later)."""
import json, os, re, sys, time, datetime, unicodedata, requests

UA = {"User-Agent": "yarrrml-impact-study/0.1 (research script)"}
OUT = 'keyword_exports'
SEED_DOIS = {"heyvaert2018yarrrml": "10.1007/978-3-319-98192-5_40",
             "iglesias2023humanfriendly": "10.1007/978-3-031-34444-2_19",
             "debruyne2025rmlcc": "10.3233/SSW250007"}


def nt(t):
    t = unicodedata.normalize('NFKD', t or '').encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]', '', t.lower())


def ndoi(d):
    return re.sub(r'^https?://(dx\.)?doi\.org/', '', (d or '').lower().strip()) or None


def get(url, params, tries=8, wait=15):
    for _ in range(tries):
        r = requests.get(url, params=params, headers=UA, timeout=120)
        if r.status_code == 200: return r.json()
        time.sleep(wait)
    return {'_error': r.status_code}


def fetch():
    os.makedirs(OUT, exist_ok=True)
    today = datetime.date.today().isoformat()
    oa = {}
    for p in ({"search": "yarrrml"}, {"filter": "fulltext.search:yarrrml"}):
        cur = '*'
        while cur:
            j = get("https://api.openalex.org/works", {**p, "per-page": 200, "cursor": cur, "sort": "publication_date:desc"})
            for x in j['results']: oa.setdefault(x['id'], x)
            cur = j['meta'].get('next_cursor') if j['results'] else None
    json.dump({'queried': today, 'queries': ['search=yarrrml', 'filter=fulltext.search:yarrrml'],
               'results': sorted(oa.values(), key=lambda x: x['id'])},
              open(f'{OUT}/openalex_YARRRML.json', 'w'), indent=1, ensure_ascii=False)
    f = "title,year,venue,externalIds,authors,openAccessPdf,publicationTypes"
    bulk = get("https://api.semanticscholar.org/graph/v1/paper/search/bulk", {"query": "yarrrml", "fields": f})
    snip = get("https://api.semanticscholar.org/graph/v1/snippet/search", {"query": "yarrrml", "limit": 1000})
    json.dump({'queried': today, 'bulk_title_abstract': bulk, 'snippet_fulltext': snip},
              open(f'{OUT}/semanticscholar_YARRRML.json', 'w'), indent=1, ensure_ascii=False)


def merge(path):
    d = json.load(open(path))
    seeds = {}
    for k, doi in SEED_DOIS.items():
        seeds[get(f"https://api.openalex.org/works/doi:{doi}", {})['id']] = k

    def find(doi, title):
        doi, t = ndoi(doi), nt(title)
        for r in d:
            if doi and ndoi(r.get('doi')) == doi: return r
        for r in d:
            o = nt(r['title'])
            if t == o or (len(t) > 30 and len(o) > 30 and (o.startswith(t[:40]) or t.startswith(o[:40]))): return r

    def hit(r, src):
        r.setdefault('keyword_hits', [])
        if src not in r['keyword_hits']: r['keyword_hits'].append(src)

    stats = {}
    oa = json.load(open(f'{OUT}/openalex_YARRRML.json'))['results']
    s2 = json.load(open(f'{OUT}/semanticscholar_YARRRML.json'))
    s2papers = list(s2['bulk_title_abstract'].get('data', []))
    s2papers += [x['paper'] for x in s2['snippet_fulltext'].get('data', []) if x.get('paper')]
    for x in oa:
        src = 'keyword:YARRRML@openalex'
        r = find(x.get('doi'), x.get('title'))
        if r:
            hit(r, src); stats['openalex matched'] = stats.get('openalex matched', 0) + 1; continue
        urls = [loc['pdf_url'] for loc in [x.get('best_oa_location')] + (x.get('locations') or []) if loc and loc.get('pdf_url')]
        if (x.get('open_access') or {}).get('oa_url'): urls.append(x['open_access']['oa_url'])
        d.append(dict(title=x.get('title') or x.get('display_name'), doi=ndoi(x.get('doi')), year=x.get('publication_year'),
                      venue=((x.get('primary_location') or {}).get('source') or {}).get('display_name'),
                      authors='; '.join(a['author']['display_name'] for a in x.get('authorships', [])),
                      oa_urls=list(dict.fromkeys(urls)), cites=[seeds[w] for w in x.get('referenced_works', []) if w in seeds],
                      keyword_hits=[src], sources=['openalex-keyword'], oa_type=x.get('type'), openalex_id=x['id']))
        stats['openalex new'] = stats.get('openalex new', 0) + 1
    for p in s2papers:
        src = 'keyword:YARRRML@semanticscholar'
        doi = (p.get('externalIds') or {}).get('DOI')
        r = find(doi, p.get('title'))
        if r:
            hit(r, src); stats['s2 matched'] = stats.get('s2 matched', 0) + 1; continue
        d.append(dict(title=p.get('title'), doi=ndoi(doi), year=p.get('year'), venue=p.get('venue'),
                      authors='; '.join(a['name'] for a in p.get('authors') or []),
                      oa_urls=[(p.get('openAccessPdf') or {}).get('url')] if (p.get('openAccessPdf') or {}).get('url') else [],
                      cites=[], keyword_hits=[src], sources=['semanticscholar-keyword']))
        stats['s2 new'] = stats.get('s2 new', 0) + 1
    json.dump(d, open(path, 'w'), indent=2, ensure_ascii=False)
    print(stats, 'snippet search:', 'ok' if 'data' in s2['snippet_fulltext'] else s2['snippet_fulltext'], file=sys.stderr)


if __name__ == '__main__':
    if '--no-fetch' not in sys.argv: fetch()
    merge(sys.argv[1])
