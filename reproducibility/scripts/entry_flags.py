"""Filter flags: entry type, possible duplicates, and self-citations (author overlap with the cited seed paper).
TYPE_OVERRIDES and DUPLICATES were written by an LLM (Claude Opus 5.5) and are NOT human-verified.
Self-citations are computed automatically by name matching."""
import re, unicodedata
SEED_AUTHORS = {
    'heyvaert2018yarrrml': ['Pieter Heyvaert', 'Ben De Meester', 'Anastasia Dimou', 'Ruben Verborgh'],
    'iglesias2023humanfriendly': ['Ana Iglesias-Molina', 'David Chaves-Fraga', 'Ioannis Dasoulas', 'Anastasia Dimou'],
    'debruyne2025rmlcc': ['Christophe Debruyne', 'Souail Jaadari', 'David Chaves-Fraga'],
}
# Seeds that were collected but later dropped from the analysis (human decisions, 25 November 2026):
# - debruyne2025rmlcc is about RML collections and containers; none of its 4 citing works mentions YARRRML.
# - iglesias2023humanfriendly compares several human-friendly mapping languages; only the initial YARRRML demo paper is kept
#   as seed. Only 5 works cite it without citing the initial YARRRML demo paper.
# Works that cite only dropped seeds are left out of the CSV (they stay in citations_raw.json), unless the keyword
# search found them: then they are kept as works found by keyword. Self-citations are computed against the kept seed only.
EXCLUDED_SEEDS = {'debruyne2025rmlcc', 'iglesias2023humanfriendly'}
ALL_SEED_AUTHORS = sorted({a for k, v in SEED_AUTHORS.items() if k not in EXCLUDED_SEEDS for a in v})
def _n(s): return re.sub(r'[^a-z ]', ' ', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()).split()
def same_person(a, b):
    """Match on full surname (all but first token) + first initial; tolerant to 'B. De Meester' style."""
    ta, tb = _n(a), _n(b)
    if not ta or not tb: return False
    sa, sb = ' '.join(ta[1:]) or ta[0], ' '.join(tb[1:]) or tb[0]
    sa, sb = sa.replace('molina', 'molina'), sb
    return (sa == sb or sa.endswith(sb) or sb.endswith(sa)) and ta[0][0] == tb[0][0]
def self_citation(authors, cited_seeds):
    names = [x.strip() for x in (authors or '').split(';') if x.strip()]
    of_cited = sorted({s for k in cited_seeds for s in SEED_AUTHORS[k] if any(same_person(n, s) for n in names)})
    any_seed = sorted({s for s in ALL_SEED_AUTHORS if any(same_person(n, s) for n in names)})
    return of_cited, any_seed

# entry_type overrides (title prefix -> type). Default derives from OpenAlex type / DOI shape.
TYPE_OVERRIDES = {
    'Preface for the 7th Edition': 'front-matter',
    'SEMANTiCS 2026': 'front-matter / other',
    'Technical report on the 4th edition': 'workshop-report',
    'Big Data for Next Generation Energy D4.2': 'project-deliverable',
    'Big Data for Next Generation Energy D4.3': 'project-deliverable',
    'The RapiD and SecuRe AI enhAnced DiaGnosis': 'project-deliverable',
    'Improving and assessing data quality of knowledge graphs': 'thesis',
    'Sistema de extracción automática de reglas de mapeo YARRRML': 'thesis',
    'Mitigation of hallucination in response to mental health': 'thesis',
    'Knowledge Graphs and Big Data Processing': 'book (whole volume)',
    'Open Research Online': 'unclear-metadata',
    'Management in': 'unclear-metadata',
    'Universidad Politécnica de Madrid': 'unclear-metadata',
    'Technische Universität Chemnitz': 'unclear-metadata',
    # added 27 November 2026 after the OpenAlex / Semantic Scholar keyword search
    'Visual notations for viewing RDF constraints with UnSHACLed': 'false keyword hit (no YARRRML in full text)',
    'TGDK, Volume 3, Issue 3, Complete Issue': 'journal issue (whole issue)',
    'From Tabular Data to the Semantic Web: Jupyter Notebooks': 'preprint',
    'Mapeathor: Simplifying the Specification': 'paper',  # ISWC 2020 demo paper; OpenAlex types it as software
    'Declarative rules for linked data generation at your fingertips!': 'seed paper itself',
    '=YARRRML': 'specification (YARRRML spec)',
    'Papers (no peer review)': 'unclear-metadata',
    'Kaliyaperumal R, Wilkinson MD': 'unclear-metadata',
    'MYAMR_TGDK': 'unclear-metadata',
    'DARIAH ERIC': 'unclear-metadata',
    'Submission date: 27 October 2021': 'project-deliverable',
    'Software and protocol releases-v. 1': 'project-deliverable',
    'Spatial Linked Data Infrastructures': 'unclear-metadata',
    'KlevR and DeepR': 'thesis',
    'Data integration tool for transform existing data sources': 'thesis',
    'Asistente para la transformación de datos tabulares': 'thesis',
    'Creación de un Grafo de Conocimientos para Datos Abiertos': 'thesis',
    'Desarrollo del módulo de comunicación entre sistemas': 'thesis',
    'PHCAT: Photocatalysis Ontology': 'thesis',
    'Applying deep semantics to the representation of clinical data': 'thesis',
    'FAIR metadata, models, and interfaces to support machine-readable': 'thesis',
    'SISTEMA de RECOMENDACIÓN': 'thesis',
    'Publishing linked open data from spreadsheets': 'thesis',
    'Implementation of guidelines and best practices for technology-aided': 'thesis',
    'Семантичне управління озерами': 'thesis',
    'Quality Improvement in the Mapping Process required for Linked Data': 'thesis',
    'Modeling and using Finnish legislative change history': 'thesis',
    'Proceedings of the 6th International Workshop on Knowledge Graph Construction': 'proceedings volume (whole book)',
    'BioHackSWAT4HCLS25 report': 'workshop-report',
    'Improving Effectiveness of Knowledge Graph Generation Rule Creation': 'thesis',
    'Improving the Efficiency of Knowledge Graph Construction from Heterogeneous': 'thesis',
    'A Metadata Application Profile Framework for Actionable Profiling': 'thesis',
    'Facilitating Reuse on the Web of Data': 'thesis',
    'Evaluación de Herramientas para la Construcción': 'thesis',
    'Integración de datos meteorológicos': 'thesis',
    'YARRRML2RML: Transformación': 'thesis',
    'Automatic generation of R2RML and RML mappings': 'thesis',
    'Event Extraction from Spanish Workers': 'thesis',
    'A semantic approach for constructing knowledge graphs extracted from tables': 'thesis',
    'Semantic data integration for forest observatory applications': 'thesis',
    'Knowledge graphs and large language models for intelligent applications in the tourism': 'thesis',
}
# possible duplicates / other versions (title prefix -> title prefix of the other entry)
DUPLICATES = {
    '=Rx-PETaL: A Reactive Data Publishing': 'Rx-PETaL: A Reactive Data Publishing Framework (other version, truncated Scholar title)',
    'Improving Quality in the Publication of LD': 'Quality Improvement in the Mapping Process required for Linked Data publication (probably same thesis, title variant)',
    'Kali aperumal': 'The FAIR Data Point: Interfaces and Tooling (garbled Scholar metadata, same paper)',
    '=Human-Friendly RDF Graph': 'Human-Friendly RDF Graph Construction: Which One Do You Chose? (truncated Scholar title)',
    'Semantic data management in data lakes': 'A survey on semantic data management as intersection... (arXiv version)',
    'Towards a theory of Fa': 'Towards a Theory of Façade-X Data Access (TGDK version; this is the arXiv preprint)',
    'ANCORP: Procedure for information retrieval': 'ANCORP: Procedimiento para la recuperación... (English version of same article)',
    'A Protocol for KG Generation Tasks Involving Users': 'A Protocol for KG Construction Tasks Involving Users (arXiv version)',
    'Towards the Construction of an RNA-based Knowledge Graph': 'Towards the Construction of an RNA-centered Knowledge Graph (probably same paper, title variant)',
    'RNA-KG: An ontology-based knowledge graph for': 'An ontology-based knowledge graph for representing interactions involving RNA (ResearchGate copy)',
    'Mapping language analysis of comparative characteristics': "Mapping languages analysis of comparative characteristics (other version)",
    'SAD Generator: Eating Our Own Dog': 'SAD Generator: Eating Our Own Dog Food... (truncated Scholar title)',
    'Facilitating Reuse on the Web of Data': 'Facilitating reuse on the web data (same thesis, title variant)',
    'Not Everybody Speaks RDF: From Knowledge Graph Construction': 'Not Everybody Speaks RDF: Knowledge Conversion... (extended journal version of the KGCW paper; separate work but same study)',
    'Knowledge Graph Construction with a façade: a unified method':'Knowledge Graph Construction with a Façade : A Unified Method (ACM TOIT version)',
    'R2RML and RML Comparison for RDF Generation': 'High-Quality Knowledge Graphs Generation: R2RML and RML Comparison (SSW chapter; this is the arXiv preprint)',
    'Path-based and triplication approaches to mapping data into RDF: usability':'Path-based and triplification approaches to mapping data into RDF: User behaviours (SWJ version)',
    'A FORMAL LANGUAGE FOR THE ANALYSIS OF GRAPH MODELS': 'Formal Language for the Analysis of Graph Models and its Software Implementation',
    'Semantic Systems. In the Era of Knowledge Graphs': 'EcoDaLo: Federating Advertisement Targeting with Linked Data (volume contains it)',
    'New Trends in Databases and Information Systems: ADBIS 2020': 'Consistency and Certain Answers in Relational to RDF Data Exchange (volume contains it)',
    'The Semantic Web: ESWC 2020 Satellite Events': 'Assessing the Quality of RDF Mappings with EvaMap (volume contains it)',
    'Current Trends in Web Engineering: ICWE 2020': 'Velopark: A Linked Open Data Platform for Bicycle Parkings (volume contains it)',
    # added 20 November 2026 after download pass 3 (the PDFs showed these are the same work)
    '=Connecting the Dots: Transparent FAIRiﬁcation of Restricted Data': 'Connecting the Dots: Transparent FAIRification of Restricted Data (same CEUR paper, ligature in Scholar title)',
    'Technische Universität Chemnitz, 09111 Chemnitz': 'Streamlining Vocabulary Conversion to SKOS: A YAML-Based Approach... (garbled Scholar metadata, same paper)',
    'Exploring Adverse Outcome Pathways for Nanomaterials': 'From papers to RDF-based integration of physicochemical data and adverse outcome pathways for nanomaterials (probably its ChemRxiv preprint, different title)',
    '=Management in': 'A survey on semantic data management as intersection... (garbled Scholar title of the arXiv version)',
    # added 3 December 2026 after the interlibrary-loan copy of #271 arrived
    'MYAM: LLM-Supported Mapping Generation for Semantic': 'LLM-Supported Mapping Generation for Semantic Manufacturing Treasure Hunting (ESWC 2025 poster accompanying the in-use paper; separate work but same study)',
}
OA_TYPE_MAP = {'article': 'paper', 'conference-paper': 'paper', 'review': 'paper (review/survey)', 'book-chapter': 'paper (book chapter)',
               'data-paper': 'paper', 'software-paper': 'paper', 'preprint': 'preprint', 'dissertation': 'thesis', 'other': 'other',
               'dataset': 'dataset', 'software': 'software'}
def entry_type(title, doi, oa_type):
    t = title.replace('ﬁ', 'fi')
    for k, v in TYPE_OVERRIDES.items():
        if (k.startswith('=') and t == k[1:]) or (not k.startswith('=') and t.startswith(k)): return v  # '=' = exact title
    if doi and re.fullmatch(r'10\.1007/978-[\d-]+', doi): return 'proceedings volume (whole book)'
    if oa_type in OA_TYPE_MAP: return OA_TYPE_MAP[oa_type]
    return 'paper (workshop/other, type not in index)'
def duplicate_of(title):
    t = title.replace('ﬁ', 'fi')
    for k, v in DUPLICATES.items():
        # '=' = exact title (also compared before ﬁ-normalisation, to tell apart records that differ only by the ligature)
        if (k.startswith('=') and k[1:] in (t, title)) or (not k.startswith('=') and t.startswith(k)): return v
    return ''
