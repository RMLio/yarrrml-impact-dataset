# YARRRML GitHub footprint (measured 2026-11-24)

Method: authenticated `gh` CLI. Repository search used `gh search repos`. Code search used the REST endpoint `gh api -X GET search/code -f q=<query>`, which covers the legacy code-search index: default branches, files under 384 KB, and at most 1,000 retrievable results per query. Counts are GitHub's `total_count`. Owners and repos were deduplicated from the retrieved result pages. Raw TSVs are in `scratchpad/gh/r2/`.

## 1. Repository search

| Query | Result |
|---|---|
| `gh search repos yarrrml --limit 100` | **55 repositories** whose name, description or README matches "yarrrml" |

The top repos by stars are RMLio/yarrrml-parser (58), opendatasoft/semantic-bot (48), oeg-upm/mapeathor (33), citiususc/yatter (32), citiususc/owl2yarrrml (10), RMLio/matey (9), dtai-kg/AutoRML (9), Mat-O-Lab/RDFConverter (7) and MaastrichtU-IDS/build-a-kg-example (6). Of the 55, 9 are IDLab-owned (RMLio, ghsnd, kg-construct fork). The remaining 46 belong to other owners.

## 2. Code search: file counts (`total_count`)

| Query | Files | Notes |
|---|---|---|
| `yarrrml` | 2,540 | any file mentioning the word |
| `filename:yarrrml` | 776 | file name contains "yarrrml" (e.g. `*.yarrrml.yml`, `yarrrml/` folders) |
| `yarrrml-parser` | 361 | references to the parser (docs, docker-compose, package.json, CI) |
| `extension:yarrrml` | 245 | files with the `.yarrrml` extension |
| `mappings prefixes sources extension:yarrrml` | 210 | `.yarrrml` files with YARRRML structure |
| `morph_kgc yarrrml` | 227 | Morph-KGC configs and code that use YARRRML |
| `yatter yarrrml` | 208 | Yatter-based conversions |
| `yarrrml language:YAML` | 127 | YAML files that mention yarrrml |
| `@rmlio/yarrrml-parser` | 124 | npm dependency/usage of the parser |
| `yarrrml extension:yml` | 86 | |
| `prefixes mappings language:YAML yarrrml` | 55 | |
| `yarrrml extension:yaml` | 40 | |
| `mappings po: s: language:YAML` | 17,152 | **Unreliable.** Code search ignores the colons. A sample of the first 1,000 hits is mostly unrelated YAML (CI, mkdocs, k8s), with only ~124/1,000 paths named *mapping/rml/yarrrml*. Treat it only as a loose upper bound. |

The `path:*.yarrrml.yml` and `yarrrml path:*.yml mappings` forms return 0 on the legacy API, which does not support globs. Use `filename:` instead.

## 3. Repository and owner estimate

Pages were retrieved for these YARRRML-specific queries: `yarrrml language:YAML`, `extension:yarrrml`, `filename:yarrrml` (953 hits retrieved), `yarrrml extension:yml`, `yarrrml extension:yaml`, `prefixes mappings language:YAML yarrrml`, `morph_kgc yarrrml` and `yatter yarrrml`.

- **Union: 232 distinct public repositories from 150 distinct owners** (73 organisations, 77 users).
- **About 203 of the 232 repos are not owned by IDLab/UGent accounts.** Excluded accounts: RMLio, KNowledgeOnWebScale, IDLabResearch, TREEcg, rdf-connect, SolidLabResearch, OpenLDES, kg-construct, the actions-marketplace mirror and known IDLab personal accounts.
- The 6 file-format queries alone (excluding the morph_kgc/yatter queries) give 185 repos from 120 owners.
- **Conservative estimate: about 200-250 public GitHub repos contain YARRRML mapping files or YARRRML tooling.** The legacy index undercounts: it skips forks and non-default branches, has a 1,000-result cap, and misses YARRRML files named plainly `mapping.yml` without the word "yarrrml". The real number is plausibly higher, perhaps 300-500. GitHub mirrors of GitLab projects (e.g. ERA) are not counted.

## 4. Notable non-IDLab owners (organisations), with number of matching files

**Companies**
- **UiPath** (7): its ontology skill uses `{name}-mapping.yarrrml.yml` as the mapping artifact type
- **WordLift** (220): SEO/KG company; graph-sync, worph, python-sdk
- **Meaningfy** (17): mapping toolchain for EU TED
- **Opendatasoft** (5)
- **Bosch Research** (3)
- **Semantic Partners** (4)
- **Matdata** (4)
- **cefriel** (7)
- **Xomics** (6)
- **MetaCoding-io** (9)
- **reclear-io** (1)

**Government / public sector**
- **Publications Office of the EU (OP-TED)** (14)
- **MITRE D3FEND** (3)
- **Digitaal Vlaanderen / Informatievlaanderen** (9)
- **KBR Royal Library of Belgium** (12)
- **publiq / cultuurnet** (8)
- **EJPSoil** (8)
- **Health-RI** (2)

**Research and academia**
- **CiTIUS USC** (243)
- **Morph-KGC** (215)
- **UPM FacultadInformatica-LinkedData** (67)
- **EJP-RD Virtual Platform** (57)
- **Maastricht IDS** (44)
- **wilkinsonlab** (33)
- **OEG-UPM** (25)
- **Mat-O-Lab, Fraunhofer/BAM** (22)
- **usc-gria** (18)
- **linked-data-python** (17)
- **ProyectoPIONERA** (16)
- **TEC-Toolkit** (12)
- **TU Munich DE-TUM** (8)
- **tecnomod-um** (8)
- **CNR-ILC** (7)
- **KU Leuven DTAI** (4)
- **LinkML** (4)
- **TheWorldAvatar** (3)
- **LUMC** (1)
- **AKSW** (1)
- **ISI KnowledgeCaptureAndDiscovery** (2)
- **h2020-sbd4nano** (3)
- **MareGraph-EU** (1)
- **CARE-SM** (2)
- **FAIR-Data-Systems** (2)

**Community / education**
- **i-Learn-SKOS** (9)
- **osoc-es** (open summer of code, 3)
- **lod4hss-projects** (3)
- **CAIRNepal** (6)

The most active individual (User) owners include fkarg (116 files), Rxcthefirst (45, RdfMap engine), pabloalarconm (38), TobbyMax (36), pdosquet (32), carloshernanic (24) and markwilkinson (23).

## 5. Package and other usage signals (same date)

- **npm `@rmlio/yarrrml-parser`**: 760 downloads/week, 2,682/month, 55,599/year. ecosyste.ms lists 7 dependent packages and 14 dependent repos, including `@pldn/ldwizard` (Kadaster/Triply). The GitHub repo has 58 stars, 18 forks, 138 issues, 82 PRs and 10 contributors.
- **npm `@rmlio/matey`**: 232/week, 3,014/year.
- **Docker Hub**: `rmlio/yarrrml-parser` 4,345 pulls; `markw/yarrrml-parser-ejp` (EJP-RD) 27,501 pulls.
- **PyPI** (pypistats, recent):
  - morph-kgc: 8,073/week, 55,937/month. YARRRML is one of several input formats, so this is not YARRRML-only.
  - yatter: 204/week, 609/month
  - pretty-yarrrml2rml: 145/month
  - owl2yarrrml: 14/month
- **RubyGems `yarrrml_template_builder`**: 1,200 downloads total.
- **Stack Overflow**: only 2 questions mention YARRRML (IDs 75683978 and 77687405, 2023, about 550-650 views each). There is no `yarrrml` tag, and the `rml-rdf` tag has 20 questions.
- **GitLab**: topic `YARRRML` has 1 project, the ERA RDFisation Masterclass (EU Agency for Railways).
