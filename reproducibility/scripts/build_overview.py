"""Build release/yarrrml_impact_overview.csv: one publishable table combining
(1) works citing a YARRRML seed paper, (2) works mentioning YARRRML without citing it,
(3) web evidence of use. No PDFs, local paths or quoted text from the papers."""
import csv, json, os

PAPERS = 'yarrrml_citing_papers.csv'
WEB = 'web_evidence/web_evidence.json'
OUT = 'release/yarrrml_impact_overview.csv'

COLS = ['id', 'evidence', 'title', 'year', 'authors_or_organisation', 'venue_or_source_type', 'doi', 'url',
        'entry_or_org_type', 'involves_yarrrml_authors',
        'in_clean_count', 'exclusion_reason', 'category', 'role', 'role_annotation', 'evidence_strength', 'sector', 'description',
        'related_ids']


# Categories shared by papers and web sources, as in the paper's impact table; `role` keeps the finer label.
CATEGORY = {
    'USES': 'Uses', 'PRODUCTION': 'Uses', 'DATA-PUBLICATION': 'Uses',
    'TOOLING': 'Tooling',
    'EVALUATES': 'Evaluates',
    'BACKGROUND': 'Mentions', 'MENTION': 'Mentions',
    'CITED-ONLY': 'Other', 'NOT-CHECKED': 'Other', 'EDUCATION': 'Other', 'COMMUNITY': 'Other',
}


# Web sources that are the code, data or tool behind a paper in the table (same project), so that a total over papers
# and web sources can count each project once. Web id -> title prefixes of the papers. Best effort, matched by an LLM
# (Claude Opus 5.5) on titles, organisations and descriptions, 16 December 2026; NOT human-verified.
# Not linked yet, to check: W055 pretty-yarrrml2rml / YARRRML2RML thesis; W129 BioMedIT workflow / Connecting the Dots;
# W038 AgrospAI rdf-generator-api / agriculture data-space paper; W120, W121 PERSEO, PERSEUS / CARE-SM papers;
# W116 MSEO / Mat-O-Lab papers; W066 IncRML blog / YARRRML+LDES demo.
WEB_PAPER_LINKS = {
    'W007': ['The FLAIR-GG federated network of FAIR germplasm'],
    'W135': ['The FLAIR-GG federated network of FAIR germplasm'],
    'W010': ['FAIR Data Cube, a FAIR data infrastructure'],
    'W030': ['Anomaly detection using knowledge graphs and synergistic'],
    'W031': ['Modeling and using Finnish legislative change history'],
    'W033': ['TEC: Transparent Emissions Calculation Toolkit'],
    'W034': ['Making heterogeneous smart home data interoperable', 'IoT Measurement Knowledge Graphs'],
    'W041': ['LLM-Supported Manufacturing Mapping Generation', 'LLM-Supported Mapping Generation for Semantic Manufacturing'],
    'W052': ['Morph-KGC: Scalable knowledge graph materialization'],
    'W053': ['Mapeathor: Simplifying the Specification'],
    'W054': ['RMLdoc: Documenting Mapping Rules'],
    'W056': ['SemanticBot: Intégration Semi-Automatique'],
    'W095': ['Automatic Extraction of RML-star Mappings from Property Graphs'],
    'W108': ['SAQI: An Ontology Based Knowledge Graph Platform'],
    'W145': ['Assessing the Quality of RDF Mappings with EvaMap'],
    # EJP RD / CARE-SM and CDE semantic model
    'W002': ['Take care of your patient data', 'Semantic modelling of common data elements for rare disease'],
    'W003': ['Take care of your patient data', 'Semantic modelling of common data elements for rare disease'],
    'W004': ['Semantic modelling of common data elements for rare disease', 'Applying deep semantics to the representation of clinical'],
    'W005': ['Take care of your patient data'],
    'W047': ['Semantic modelling of common data elements for rare disease', 'Applying deep semantics to the representation of clinical'],
    # Mat-O-Lab (BAM) toolchain
    'W048': ['Toward a digital materials mechanical testing lab', 'Enhancing reproducibility in precipitate analysis'],
    'W049': ['Semantic Representation of Low', 'Toward a digital materials mechanical testing lab', 'Enhancing reproducibility in precipitate analysis'],
    # Pairs where the web source or the paper involves IDLab or the YARRRML authors (matter for totals including that work)
    'W018': ['Leveraging Semantic Technologies for Digital Interoperability'],
    'W019': ['Leveraging Semantic Technologies for Digital Interoperability'],
    'W106': ['Leveraging Semantic Technologies for Digital Interoperability'],
    'W037': ['Velopark: A Linked Open Data Platform'],
    'W065': ['The vocabulary hub as a catalog for semantic artifacts'],
    'W103': ['The vocabulary hub as a catalog for semantic artifacts'],
    'W107': ['The Open Circularity Platform'],
    'W124': ['Extending RML to Support Permissioned Data Sharing'],
    'W043': ['Human-Friendly RDF Graph Construction: Which One'],
    'W118': ['Human-Friendly RDF Graph Construction: Which One'],
    'W044': ['AutoRML: Automated Declarative RDF Generation'],
    'W099': ['MLSea: A Semantic Layer for Discoverable'],
}


def clean_reason(p):
    t = p['entry_type']
    if not (t.startswith('paper') or t in ('preprint', 'thesis')):
        return 'not a paper (' + t + ')'
    if p['possible_duplicate_of']:
        return 'possible duplicate of: ' + p['possible_duplicate_of']
    return ''


rows = []
papers = list(csv.DictReader(open(PAPERS, encoding='utf-8')))
for p in papers:
    reason = clean_reason(p)
    cites = p['cites_seed_paper']
    human = p.get('human_verified_role', '').strip()
    rows.append({
        'id': p['id'],
        'evidence': 'citation' if cites else 'found-by-keyword',
        'title': p['title'], 'year': p['year'], 'authors_or_organisation': p['authors'],
        'venue_or_source_type': p['venue'], 'doi': p['doi'],
        'url': p['doi'] or (p['download_link'] if not p['local_pdf_path'].startswith('papers_lib/') else ''),
        'entry_or_org_type': p['entry_type'],
        'involves_yarrrml_authors': p['shares_author_with_any_seed'],
        'in_clean_count': 'no' if reason else 'yes', 'exclusion_reason': reason,
        'category': CATEGORY.get(human or p['llm_yarrrml_role'], ''),
        'role': human or p['llm_yarrrml_role'],
        'role_annotation': 'human-verified' if human else 'LLM (Claude Opus 5.5), not human-verified',
        'evidence_strength': '', 'sector': '',
        'description': p['llm_how_yarrrml_is_mentioned'],
    })

for w in json.load(open(WEB, encoding='utf-8')):
    rows.append({
        'id': w['id'], 'evidence': 'web', 'title': w['title'], 'year': w['date'] or '',
        'authors_or_organisation': w['organisation'], 'venue_or_source_type': w['source_type'], 'doi': '',
        'url': w['url'], 'entry_or_org_type': w['org_type'],
        'involves_yarrrml_authors': w['involves_yarrrml_authors'],
        'in_clean_count': 'yes', 'exclusion_reason': '', 'category': CATEGORY.get(w['use_type'], ''), 'role': w['use_type'],
        'role_annotation': 'LLM (Claude Opus 5.5), page checked by LLM, not human-verified',
        'evidence_strength': w['evidence_strength'], 'sector': w['sector'], 'description': w['description'],
    })

# Resolve the links to paper ids and fill related_ids in both directions
links = {}
for wid, prefixes in WEB_PAPER_LINKS.items():
    for pre in prefixes:
        hit = [x['id'] for x in rows if x['evidence'] != 'web' and x['title'].startswith(pre)]
        assert len(hit) == 1, (wid, pre, hit)
        links.setdefault(wid, set()).add(hit[0]); links.setdefault(hit[0], set()).add(wid)
for x in rows:
    x['related_ids'] = '; '.join(sorted(links.get(x['id'], ())))

os.makedirs('release', exist_ok=True)
with open(OUT, 'w', newline='', encoding='utf-8') as f:
    wr = csv.DictWriter(f, fieldnames=COLS)
    wr.writeheader()
    wr.writerows(rows)
print(f'{len(rows)} rows -> {OUT}')
