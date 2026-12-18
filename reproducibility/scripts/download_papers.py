"""Download open-access PDFs for citing works; tries several sources, validates PDF bytes."""
import json, sys, re, time, os, requests, urllib.parse
data_path, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
d = json.load(open(data_path))
H = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36",
     "Accept": "application/pdf,*/*"}
def slug(r, i):
    first = (r.get('authors') or 'unknown').split(';')[0].split()[-1] if r.get('authors') else 'unknown'
    t = re.sub(r'[^A-Za-z0-9]+', '_', r['title'])[:60].strip('_')
    return f"{i:03d}_{r.get('year') or 'nd'}_{re.sub(r'[^A-Za-z]', '', first)}_{t}.pdf"
def candidates(r):
    c = list(r.get('oa_urls') or [])
    doi = r.get('doi')
    if doi:
        try:
            u = requests.get(f"https://api.unpaywall.org/v2/{doi}", params={"email": "unpaywall@example.org"}, timeout=20).json()
            for loc in u.get('oa_locations') or []:
                for k in ('url_for_pdf', 'url'):
                    if loc.get(k): c.append(loc[k])
        except Exception: pass
        if doi.startswith('10.1007/'): c.append(f"https://link.springer.com/content/pdf/{doi}.pdf")
        if doi.startswith('10.48550/arxiv.'): c.append("https://arxiv.org/pdf/" + doi.split('arxiv.')[1])
        if doi.startswith('10.3233/'): pass
    # arXiv title search
    try:
        q = urllib.parse.quote(f'ti:"{r["title"][:200]}"')
        x = requests.get(f"http://export.arxiv.org/api/query?search_query={q}&max_results=3", timeout=20).text
        for e in re.findall(r'<entry>(.*?)</entry>', x, re.S):
            t = re.search(r'<title>(.*?)</title>', e, re.S).group(1)
            if re.sub(r'[^a-z0-9]','',t.lower()) == re.sub(r'[^a-z0-9]','',r['title'].lower()):
                c.append(re.search(r'<id>(.*?)</id>', e).group(1).replace('/abs/', '/pdf/'))
        time.sleep(3)
    except Exception: pass
    seen = []; [seen.append(u) for u in c if u not in seen]; return seen
for i, r in enumerate(d, 1):
    if r.get('dl_pass1'): continue  # already attempted in an earlier run
    r['dl_pass1'] = True
    r['local_pdf'] = None; r['download_url'] = None
    fn = os.path.join(outdir, slug(r, i))
    if os.path.exists(fn):
        r['local_pdf'] = fn; r['download_url'] = r.get('download_url') ; continue
    cands = candidates(r); r['candidate_urls'] = cands
    for u in cands:
        try:
            resp = requests.get(u, headers=H, timeout=60, allow_redirects=True)
            if resp.status_code == 200 and resp.content[:5] == b'%PDF-':
                open(fn, 'wb').write(resp.content); r['local_pdf'] = fn; r['download_url'] = u; break
        except Exception: pass
    if not r['download_url'] and cands: r['download_url'] = cands[0]
    print(i, 'OK ' if r['local_pdf'] else '-- ', r['title'][:70], file=sys.stderr, flush=True)
json.dump(d, open(data_path, 'w'), indent=1, ensure_ascii=False)
print(sum(1 for r in d if r['local_pdf']), 'downloaded of', len(d), file=sys.stderr)
