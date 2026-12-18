"""Third pass: download preprints / author copies found by a web search
(author homepages, research-group pages, institutional repositories, HAL, Zenodo, arXiv).

Input: a JSON list of {"idx": <1-based position in citations_raw.json>, "pdf_url": ..., "source": ..., "note": ...}.
Only URLs that return a real PDF (or an HTML page with a citation_pdf_url / .pdf link to one) are saved.
The URL and where it was found are stored in `download_url` and `download_source`.
Run check_pdf_titles.py afterwards to catch wrong files.

Usage: python3 scripts/download_pass3.py citations_raw.json papers found_urls.json
"""
import json, os, re, sys, urllib.parse
import requests

data_path, outdir, found_path = sys.argv[1:4]
d = json.load(open(data_path))
found = json.load(open(found_path))
# Honest, non-browser User-Agent: some repositories (e.g. oa.upm.es with Anubis) challenge clients
# that claim to be a browser, but serve PDFs to identified scripts.
H = {"User-Agent": "yarrrml-impact-research/1.0 (python-requests; bibliometric study)",
     "Accept": "text/html,application/pdf,*/*"}


def slug(r, i):  # same file naming as download_pass2.py
    first = r['authors'].split(';')[0].split()[-1] if r.get('authors') else 'unknown'
    t = re.sub(r'[^A-Za-z0-9]+', '_', r['title'])[:60].strip('_')
    return f"{i:03d}_{r.get('year') or 'nd'}_{re.sub(r'[^A-Za-z]', '', first)}_{t}.pdf"


def try_get(u, depth=0):
    try:
        resp = requests.get(u, headers=H, timeout=60, allow_redirects=True)
    except Exception:
        return None, None
    if resp.status_code == 200 and resp.content[:5] == b'%PDF-':
        return resp.content, u
    if depth == 0 and resp.status_code == 200 and 'html' in resp.headers.get('content-type', ''):
        html = resp.text
        links = re.findall(r'<meta[^>]+name=["\']citation_pdf_url["\'][^>]+content=["\']([^"\']+)', html, re.I)
        links += re.findall(r'content=["\']([^"\']+)["\'][^>]+name=["\']citation_pdf_url', html, re.I)
        # No generic .pdf links: on publisher landing pages they often point to a different paper.
        for l in links:
            c, src = try_get(urllib.parse.urljoin(resp.url, l.replace('&amp;', '&')), 1)
            if c:
                return c, src
    return None, None


n_ok = 0
for f in found:
    u = (f.get('pdf_url') or '').strip()
    if not u:
        continue
    i = int(f['idx']); r = d[i - 1]
    if r.get('local_pdf'):
        continue
    c, src = try_get(u)
    if c:
        fn = os.path.join(outdir, slug(r, i)); open(fn, 'wb').write(c)
        r['local_pdf'] = fn; r['download_url'] = src
        r['download_source'] = 'pass3: ' + (f.get('source') or 'web search') + (f" ({f['note']})" if f.get('note') else '')
        n_ok += 1
    print(i, 'OK ' if c else '-- ', r['title'][:70], '|', u, file=sys.stderr, flush=True)
json.dump(d, open(data_path, 'w'), indent=1, ensure_ascii=False)
print(n_ok, 'new PDFs;', sum(1 for r in d if r.get('local_pdf')), 'downloaded of', len(d), file=sys.stderr)
