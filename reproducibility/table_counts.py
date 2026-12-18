"""Print the counts reported in the paper and in the dataset README from yarrrml_impact_overview.csv.
Usage: python3 table_counts.py [path/to/yarrrml_impact_overview.csv]   (Python 3 standard library only)"""
import csv, sys
from collections import Counter

path = sys.argv[1] if len(sys.argv) > 1 else '../yarrrml_impact_overview.csv'
rows = list(csv.DictReader(open(path, encoding='utf-8')))
CATS = ['Uses', 'Tooling', 'Evaluates', 'Mentions', 'Other']


def sel(evidence=None, clean=None, independent=None, rs=rows):
    return [r for r in rs
            if (evidence is None or r['evidence'] == evidence)
            and (clean is None or r['in_clean_count'] == 'yes')
            and (independent is None or r['involves_yarrrml_authors'] == 'no')]


cit = sel('citation')
cit_clean = sel('citation', clean=True)
cit_indep = sel('citation', clean=True, independent=True)
not_paper = [r for r in cit if r['exclusion_reason'].startswith('not a paper')]
duplicate = [r for r in cit if r['exclusion_reason'].startswith('possible duplicate')]
with_text = [r for r in cit_indep if r['role'] != 'NOT-CHECKED']
applied = [r for r in with_text if r['role'] in ('USES', 'TOOLING')]
per_year = Counter(r['year'] for r in cit_indep if r['year'])

print('Scientific uptake')
print(f'  citing papers found                         {len(cit)}')
print(f'  ... duplicates removed                      {len(duplicate)}')
print(f'  ... non-papers removed                      {len(not_paper)}')
print(f'  ... after filtering                         {len(cit_clean)}')
print(f'  ... not by the YARRRML authors              {len(cit_indep)}')
print(f'  ... of which theses                         {sum(r["entry_or_org_type"] == "thesis" for r in cit_indep)}')
print(f'  independent with full text                  {len(with_text)}')
print(f'  ... applying or extending YARRRML (Uses + Tooling) {len(applied)}')
print(f'  papers found by keyword, after filtering    {len(sel("found-by-keyword", clean=True))}')
print(f'  ... not by the YARRRML authors              {len(sel("found-by-keyword", clean=True, independent=True))}')
print('  independent citing papers per year         ', dict(sorted(per_year.items())))
print('Use in practice')
print(f'  web sources                                 {len(sel("web"))}')
print(f'  ... not involving IDLab or the YARRRML authors {len(sel("web", independent=True))}')

# Table 1: YARRRML evidence per type. Papers: clean rows; web: all rows.
base = [r for r in rows if r['evidence'] == 'web' or r['in_clean_count'] == 'yes']
groups = [('Citing papers', 'citation'), ('Keyword papers', 'found-by-keyword'), ('Other web evidence', 'web')]


def counts(rs):
    c = Counter(r['category'] for r in rs)
    return [c[k] for k in CATS] + [len(rs)]


def per_project(rs):
    # Count a paper and its related web sources once: drop web sources linked to a paper in the same selection.
    papers = {r['id'] for r in rs if r['evidence'] != 'web'}
    return [r for r in rs if not (r['evidence'] == 'web' and papers & set(r['related_ids'].split('; ')))]


excl, incl = sel(independent=True, rs=base), base
print('\nTable 1: excluding author work (including it)')
print(f'  {"":20}' + ''.join(f'{k:>12}' for k in CATS + ['Total']))
for name, ev in groups + [('Total (per project)', None)]:
    a = counts(per_project(excl) if ev is None else sel(ev, rs=excl))
    b = counts(per_project(incl) if ev is None else sel(ev, rs=incl))
    print(f'  {name:20}' + ''.join(f'{f"{x} ({y})" if (x or y or ev != "web") else "–":>12}' for x, y in zip(a, b)))
