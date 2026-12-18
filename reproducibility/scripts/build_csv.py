"""Merge auto-extracted mentions with LLM annotations into the final CSV (human verification columns left empty)."""
import json, csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from llm_annotations import A
from entry_flags import entry_type, duplicate_of, self_citation, EXCLUDED_SEEDS
src, out = sys.argv[1], sys.argv[2]
raw = {x['title']: x for x in json.load(open(src.replace('yarrrml_citing_papers.json', 'citations_raw.json')))}
rows = json.load(open(src)); base = os.path.dirname(os.path.abspath(out))
# keep human verification columns from an existing CSV so reruns never overwrite them
prev = {}
if os.path.exists(out):
    with open(out, encoding='utf-8') as f:
        for x in csv.DictReader(f): prev[x['title']] = (x.get('human_verified_role', ''), x.get('human_notes', ''))
final = []
dropped = 0
for r in rows:
    seeds = [k for k in r['cites_seed'].split('; ') if k]
    if seeds and all(k in EXCLUDED_SEEDS for k in seeds) and not r.get('keyword_hits'):
        dropped += 1; continue  # cites only a dropped seed paper
    r['cites_seed'] = '; '.join(k for k in seeds if k not in EXCLUDED_SEEDS)
    hit = [v for k, v in A.items() if r['title'].replace('ﬁ', 'fi').startswith(k.replace('ﬁ', 'fi'))]
    role, how = hit[0] if hit else (('NOT-CHECKED', 'PDF not openly downloadable; check manually') if not r['local_pdf'] else ('', ''))
    rr = raw.get(r['title'], {})
    of_cited, any_seed = self_citation(r['authors'], [k for k in r['cites_seed'].split('; ') if k])
    final.append({
        'id': f'P{len(final) + 1:03d}',  # same id as in release/yarrrml_impact_overview.csv (position in this table)
        'year': r['year'], 'title': r['title'], 'authors': r['authors'], 'venue': r['venue'], 'doi': r['doi'],
        'cites_seed_paper': r['cites_seed'], 'found_in_index': r['found_in'],
        'entry_type': entry_type(r['title'], rr.get('doi'), rr.get('oa_type')),
        'possible_duplicate_of': duplicate_of(r['title']),
        'found_via_keyword_search': r.get('keyword_hits', '') or '',
        'is_self_citation': ('n/a (cites no seed paper)' if not r['cites_seed'] else
                             'yes' if of_cited else ('no' if r['authors'] else 'unknown (no authors)')),
        'self_citation_authors': '; '.join(of_cited),
        'shares_author_with_any_seed': 'yes' if any_seed else 'no',
        'download_link': r['download_link'],
        'local_pdf_path': r['local_pdf'] or '',  # relative to the repository root
        'llm_yarrrml_role': role, 'llm_how_yarrrml_is_mentioned': how,
        'annotation_source': 'LLM (Claude Opus 5.5), unverified' if hit else '',
        'human_verified_role': prev.get(r['title'], ('', ''))[0], 'human_notes': prev.get(r['title'], ('', ''))[1],
        'n_yarrrml_mentions_in_text': r['yarrrml_mentions'] if r['local_pdf'] else '',
        'auto_category': r['yarrrml_usage_category'], 'mention_snippets': r['yarrrml_mention_snippets']})
with open(out, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(final[0])); w.writeheader(); w.writerows(final)
from collections import Counter
print(dropped, 'works left out (cite only excluded seeds:', ', '.join(sorted(EXCLUDED_SEEDS)) + ')')
print(Counter(x['llm_yarrrml_role'] for x in final)); print(Counter(x['entry_type'] for x in final)); print(Counter(x['is_self_citation'] for x in final)); print(sum(1 for x in final if x['possible_duplicate_of']), 'possible duplicates'); print(Counter(x['year'] for x in final))
