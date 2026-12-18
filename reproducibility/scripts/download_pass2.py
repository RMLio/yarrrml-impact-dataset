"""Second pass: resolve landing pages (citation_pdf_url / .pdf links) and title lookups for missing PDFs."""
import json, sys, re, os, time, requests, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
data_path, outdir = sys.argv[1], sys.argv[2]
d = json.load(open(data_path))
H = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36", "Accept": "text/html,application/pdf,*/*"}
def slug(r, i):
    first = r['authors'].split(';')[0].split()[-1] if r.get('authors') else 'unknown'
    t = re.sub(r'[^A-Za-z0-9]+', '_', r['title'])[:60].strip('_')
    return f"{i:03d}_{r.get('year') or 'nd'}_{re.sub(r'[^A-Za-z]', '', first)}_{t}.pdf"
def try_get(u, depth=0):
    try:
        resp = requests.get(u, headers=H, timeout=60, allow_redirects=True)
    except Exception: return None, None
    if resp.status_code == 200 and resp.content[:5] == b'%PDF-': return resp.content, u
    if depth == 0 and resp.status_code == 200 and 'html' in resp.headers.get('content-type', ''):
        html = resp.text
        links = re.findall(r'<meta[^>]+name=["\']citation_pdf_url["\'][^>]+content=["\']([^"\']+)', html, re.I)
        links += re.findall(r'content=["\']([^"\']+)["\'][^>]+name=["\']citation_pdf_url', html, re.I)
        links += [l for l in re.findall(r'href=["\']([^"\']+\.pdf[^"\']*)["\']', html, re.I)][:5]
        links += [l for l in re.findall(r'href=["\']([^"\']*/bitstream/[^"\']+)["\']', html, re.I)][:3]
        for l in links:
            l = urllib.parse.urljoin(resp.url, l.replace('&amp;', '&'))
            c, src = try_get(l, 1)
            if c: return c, src
    return None, None
def s2_title(title):
    for _ in range(4):
        r = requests.get("https://api.semanticscholar.org/graph/v1/paper/search/match", params={"query": title, "fields": "title,openAccessPdf,externalIds"}, timeout=30)
        if r.status_code == 200:
            p = (r.json().get('data') or [{}])[0]; urls = []
            if (p.get('openAccessPdf') or {}).get('url'): urls.append(p['openAccessPdf']['url'])
            if (p.get('externalIds') or {}).get('ArXiv'): urls.append('https://arxiv.org/pdf/' + p['externalIds']['ArXiv'])
            return urls
        time.sleep(4)
    return []
for i, r in enumerate(d, 1):
    if r.get('local_pdf') or r.get('dl_pass2'): continue
    r['dl_pass2'] = True
    cands = list(r.get('candidate_urls') or [])
    if r.get('doi'): cands.append('https://doi.org/' + r['doi'])
    cands += s2_title(r['title']); time.sleep(1.2)
    for u in dict.fromkeys(cands):
        c, src = try_get(u)
        if c:
            fn = os.path.join(outdir, slug(r, i)); open(fn, 'wb').write(c)
            r['local_pdf'] = fn; r['download_url'] = src; break
    if not r.get('download_url') and cands: r['download_url'] = cands[0]
    print(i, 'OK ' if r.get('local_pdf') else '-- ', r['title'][:70], file=sys.stderr, flush=True)
json.dump(d, open(data_path, 'w'), indent=1, ensure_ascii=False)
print(sum(1 for r in d if r.get('local_pdf')), 'downloaded of', len(d), file=sys.stderr)
