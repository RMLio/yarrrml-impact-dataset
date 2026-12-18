# YARRRML impact dataset

Evidence of the scientific and practical uptake of [YARRRML](https://rml.io/yarrrml/), a human-friendly YAML-based syntax for declarative knowledge graph construction rules (RML).
The dataset lists the publications that cite or mention YARRRML and the public web sources that show its use, and classifies how each one engages with YARRRML.
It supports the impact section of the YARRRML resource paper and was collected up to **3 December 2026**.

- **Data:** [yarrrml_impact_overview.csv](yarrrml_impact_overview.csv) (456 rows, UTF-8, comma-separated, one header row)
- **Reproducibility:** raw data and scripts in [reproducibility/](reproducibility/README.md); `./reproducibility/reproduce.sh` rebuilds the table and the counts in the paper
- **Licence:** data [CC BY 4.0](LICENSE), code in `reproducibility/` (`reproduce.sh`, `table_counts.py`, `scripts/`) [MIT](LICENSE-CODE)
- **Cite as:** see [CITATION.cff](CITATION.cff) (DOI: *added on the first Zenodo release*)
- **Maintained by:** the [KNoWS team](https://knows.idlab.ugent.be), IDLab, Ghent University – imec

## Contents

Each row is one item. The column `evidence` splits the rows into three groups:

| `evidence` | Rows | Clean rows¹ | What |
|---|---|---|---|
| `citation` | 197 | 163 | Papers that cite the initial YARRRML demo paper² |
| `found-by-keyword` | 101 | 81 | Papers found by a keyword search: they mention YARRRML in their full text without citing the demo paper |
| `web` | 158 | 158 | Public web sources showing use: product documentation, repositories with YARRRML mappings, project deliverables, tutorials, package registries |

¹ `in_clean_count = yes`: duplicates and non-papers removed (see [Filtering](#filtering)).
² Heyvaert, De Meester, Dimou, Verborgh. *Declarative Rules for Linked Data Generation at your Fingertips!* The Semantic Web: ESWC 2018 Satellite Events, LNCS 11155. Springer, 2018. [doi:10.1007/978-3-319-98192-5_40](https://doi.org/10.1007/978-3-319-98192-5_40)

The dataset contains bibliographic metadata, links and short summaries written for this dataset. It contains **no full texts and no quoted text** from the papers, because publisher licences do not allow redistribution. Use the `doi` or `url` column to retrieve a paper.

## How the data was collected

### Citing papers (`citation`)

Papers that cite the initial YARRRML demo paper: Heyvaert, De Meester, Dimou, Verborgh. *Declarative Rules for Linked Data Generation at your Fingertips!* The Semantic Web: ESWC 2018 Satellite Events, LNCS 11155. Springer, 2018. [doi:10.1007/978-3-319-98192-5_40](https://doi.org/10.1007/978-3-319-98192-5_40)

- **Sources:** OpenAlex, Semantic Scholar and OpenCitations (COCI), queried through their APIs on 19 November 2026, and the Google Scholar "Cited by" list, exported with Harzing's Publish or Perish on the same day.
  Scholar blocks after about 100 results, so its list was exported in year ranges (2018–2019, 2020–2022, 2023–2024, 2025–2026), each one below that limit.
- **Merging:** the results were merged and deduplicated on DOI and normalised title. Papers found only in Google Scholar were looked up in OpenAlex for their DOI, full author names and type.
- **Coverage check:** Google Scholar reported 180 citing papers; the Scholar exports match 171 rows of this dataset. The gap is usual, because Scholar's count includes items it does not return in its result lists.

### Papers found by keyword (`found-by-keyword`)

- **Keyword search for "YARRRML"** in Google Scholar (full text; exported with Publish or Perish, 19 November 2026), OpenAlex (title, abstract and, where available, full text; 27 November 2026) and Semantic Scholar (titles and abstracts only; 27 November 2026). OpenCitations cannot be searched by keyword.
- A keyword hit never counts as a citation: these rows have `evidence = found-by-keyword`.
- One keyword hit turned out to cite the demo paper according to OpenAlex; it is listed as a `citation`.

### Classification of the papers

- The full texts were downloaded from open-access sources (publisher open access, institutional and preprint repositories, authors' websites), and twelve paywalled chapters were obtained through UGent library access. The full texts are not part of this dataset.
- From each full text, every sentence that mentions YARRRML was extracted (the reference list was cut off first). For papers that never name YARRRML, the sentence that contains the in-text citation was extracted.
- An LLM (Claude Opus 5.5) read these sentences and assigned each paper one role (its dominant engagement with YARRRML) and wrote the one-sentence `description`.

### Web evidence (`web`)

- Searched on 24 November 2026 by LLM agents (Claude Opus 5.5) on three scopes: companies and industry; government, EU projects, data spaces and research infrastructures; tooling, education and GitHub. They used web search, the GitHub CLI and the npm, PyPI and Docker Hub APIs.
- Extended on 28 November 2026 with:
  - 42 repositories from the dataset of *A Mikrokosmos of Mappings: An Empirical Study of YARRRML Evolution* ([doi:10.5281/zenodo.20929555](https://doi.org/10.5281/zenodo.20929555)), each checked with the GitHub API;
  - 22 sources found through a GitHub code search for the specification URLs `rml.io/yarrrml/spec` and `w3id.org/yarrrml/spec`.
- **An item is included only if the fetched page or repository actually mentions YARRRML or contains YARRRML mappings.** Items were deduplicated by URL.
- Scientific papers are left out of this group; they are covered by the two groups above.
- The search is **not exhaustive**: most use inside organisations is not public.

## Columns

| Column | Meaning |
|---|---|
| `id` | Row identifier: `P001`… for papers (citing and found by keyword), `W001`… for web sources. Stable within a dataset version. |
| `evidence` | `citation`, `found-by-keyword` or `web` (see [Contents](#contents)) |
| `title` | Title of the paper or web source |
| `year` | Papers: publication year. Web: date of the source as found (free text, e.g. `2024`, `2026-03-12 (v2.0.4)`); empty if unknown |
| `authors_or_organisation` | Papers: authors, separated by `; `. Web: the organisation or person behind the source |
| `venue_or_source_type` | Papers: venue as given by the index (journal, proceedings series, repository). Web: source type, e.g. `github-repo`, `product-docs`, `tutorial/course` |
| `doi` | DOI as a `https://doi.org/` URL, if known |
| `url` | Link to the paper (the DOI if there is one) or to the web source |
| `entry_or_org_type` | Papers: entry type, e.g. `paper`, `paper (book chapter)`, `paper (workshop/other, type not in index)`, `preprint`, `thesis`, `proceedings volume (whole book)`, `project-deliverable`, `unclear-metadata`. Web: organisation type: `company`, `government/public`, `research/academic`, `community/open-source`, `individual` |
| `involves_yarrrml_authors` | Papers: `yes` if an author of the paper co-authored the demo paper (Heyvaert, De Meester, Dimou, Verborgh). Web: `yes` if IDLab (Ghent University – imec) or the YARRRML authors are involved |
| `in_clean_count` | `yes` if the row counts as a unique paper, preprint, thesis or web source; `no` otherwise |
| `exclusion_reason` | Why `in_clean_count` is `no`: `not a paper (<type>)` or `possible duplicate of: <title>` |
| `category` | Category shared by papers and web sources, as used in the paper: `Uses`, `Tooling`, `Evaluates`, `Mentions` or `Other` (see [Categories](#categories)) |
| `role` | Finer label for how the item engages with YARRRML; differs between papers and web sources (see [Roles](#roles)) |
| `role_annotation` | Who assigned the role. In this version all roles were assigned by an LLM and are marked `not human-verified` |
| `evidence_strength` | Web only. `direct`: mapping files, official documentation or the organisation's own statement. `indirect`: third-party report, job ad, or code that implies YARRRML without naming it |
| `sector` | Web only. Application domain, free text (e.g. `health/biomedical`, `mobility (rail)`, `research software`) |
| `description` | One sentence on how the item uses or mentions YARRRML, written by the LLM |
| `related_ids` | Ids of rows from the same project: for a web source, the papers it is the code, data or tool behind; for a paper, those web sources. Separated by `; `, filled in both directions, empty if none. Use it to count each project once in totals over papers and web sources. Links made by the LLM, not human-verified (see [Limitations](#limitations)) |

### Roles

Papers (`citation` and `found-by-keyword`):

| Role | Meaning |
|---|---|
| `USES` | The authors write their own mappings in YARRRML in their work, pipeline or system |
| `TOOLING` | Builds tools, generators or language extensions that produce or consume YARRRML |
| `EVALUATES` | Compares or assesses YARRRML, e.g. in usability studies or language comparisons |
| `BACKGROUND` | Mentions YARRRML in related work, a survey or background |
| `CITED-ONLY` | Cites the demo paper without naming YARRRML in the body text |
| `NOT-CHECKED` | Full text not available, so not analysed |
| `SEED` | The demo paper itself, found by the keyword search (excluded) |

Two excluded rows have an empty role: a whole journal issue, and a keyword hit whose full text does not contain "YARRRML".

Web sources (`web`):

| Role | Meaning |
|---|---|
| `PRODUCTION` | The organisation uses YARRRML in its own product, service or internal data pipeline |
| `DATA-PUBLICATION` | A public dataset or knowledge graph generated from YARRRML mappings |
| `TOOLING` | Software that reads, writes, translates, generates or edits YARRRML |
| `EDUCATION` | Tutorial, course, training, Q&A |
| `COMMUNITY` | Specification, standardisation |
| `MENTION` | Only mentions or recommends YARRRML |

### Categories

The column `category` groups the roles into one set of categories for papers and web sources, so that both can be compared in one table:

| `category` | Papers (`role`) | Web sources (`role`) |
|---|---|---|
| `Uses` | `USES` | `PRODUCTION`, `DATA-PUBLICATION` |
| `Tooling` | `TOOLING` | `TOOLING` |
| `Evaluates` | `EVALUATES` | – |
| `Mentions` | `BACKGROUND` | `MENTION` |
| `Other` | `CITED-ONLY`, `NOT-CHECKED` | `EDUCATION`, `COMMUNITY` |

Three excluded rows have an empty `category`: the initial YARRRML demo paper itself (role `SEED`) and the two rows with an empty role.

## Filtering

- **Clean set:** keep rows with `in_clean_count = yes`. This removes possible duplicates (preprint and published versions, translations, title variants, garbled index entries) and non-papers (whole proceedings volumes, front matter, workshop reports, project deliverables, unclear metadata).
- **Independent rows:** keep rows with `involves_yarrrml_authors = no`. For citing papers this removes author self-citations; for web sources, those involving IDLab or the YARRRML authors.

### Counts used in the paper

| Count | Selection | Value |
|---|---|---|
| Citing papers found | `evidence = citation` | 197 |
| … after filtering | and `in_clean_count = yes` | 163 |
| … not by the YARRRML authors | and `involves_yarrrml_authors = no` | 139 |
| … of which theses | and `entry_or_org_type = thesis` | 23 |
| Papers found by keyword | `evidence = found-by-keyword` and `in_clean_count = yes` | 81 |
| … not by the YARRRML authors | and `involves_yarrrml_authors = no` | 77 |
| Web sources | `evidence = web` | 158 |
| … not involving IDLab or the YARRRML authors | and `involves_yarrrml_authors = no` | 130 |

YARRRML evidence per type (Table 1 of the paper). The first number leaves out work by the authors of the initial YARRRML paper (*papers*) or by IDLab (*other web evidence*): rows with `involves_yarrrml_authors = no`. The number in brackets includes it. Papers are the clean rows (`in_clean_count = yes`); other web evidence is all rows with `evidence = web`.

| | Uses | Tooling | Evaluates | Mentions | Other | Total |
|---|---|---|---|---|---|---|
| Citing papers | 49 (58) | 21 (29) | 8 (9) | 50 (54) | 11 (13) | 139 (163) |
| Keyword papers | 35 (37) | 6 (6) | 1 (1) | 32 (34) | 3 (3) | 77 (81) |
| Other web evidence | 53 (62) | 45 (58) | – | 12 (12) | 20 (26) | 130 (158) |
| Total (per project) | 125 (139) | 62 (78) | 9 (10) | 94 (100) | 34 (41) | 324 (368) |

The *total per project* counts a *paper* and its related *other web evidence* once. A web source is left out of the total when `related_ids` links it to a paper in the same selection, and the project is counted in the paper's category. This removes 26 web sources from the total (34 when author work is included).

To reproduce them, for example with pandas:

```python
import pandas as pd

df = pd.read_csv("yarrrml_impact_overview.csv", dtype=str, keep_default_na=False)
rows = df[(df.evidence == "web") | (df.in_clean_count == "yes")]
groups = [("Citing papers", "citation"), ("Keyword papers", "found-by-keyword"), ("Other web evidence", "web")]

for label, sel in [("excluding author work", rows[rows.involves_yarrrml_authors == "no"]), ("including it", rows)]:
    print(label)
    for name, evidence in groups:
        part = sel[sel.evidence == evidence]
        print(" ", name, len(part), part.category.value_counts().to_dict())
    # Total (per project): drop web sources linked to a paper in the same selection
    papers = set(sel[sel.evidence != "web"].id)
    linked = sel.related_ids.str.split("; ").apply(lambda ids: bool(papers.intersection(ids)))
    total = sel[~((sel.evidence == "web") & linked)]
    print("  Total (per project)", len(total), total.category.value_counts().to_dict())
# excluding author work: 139, 77, 130, total 324; including it: 163, 81, 158, total 368
```

## Limitations

- **Roles, descriptions, entry types and duplicate flags were made by an LLM** (Claude Opus 5.5) and have **not been verified by a human**. The roles are based on the extracted sentences, not on the full papers, and can misread context, especially in garbled two-column PDF text. A paper can fit several roles; only the dominant one is recorded.
- **The links in `related_ids` were made by the LLM** from titles, organisations and descriptions, and have **not been verified by a human**. They are best effort: 34 web sources are linked to 30 papers, and some likely pairs are not linked yet (e.g. W055, W129, W038, W116, W120, W121, W066). A missing link does not mean the projects are unrelated.
- **Self-citations are matched by name only** (same surname and first initial, ignoring accents). This can give false positives for common names, and misses names spelled differently or truncated in Google Scholar's author lists. Citations by colleagues or collaborators who did not co-author the demo paper are not flagged as self-citations; `involves_yarrrml_authors` is only a partial proxy for that.
- **Coverage depends on the indexes.** The keyword searches only see full texts that Google Scholar or OpenAlex can read, and can match a reference list or metadata instead of the body text. The misspelling "YARRML" was not searched.
- **Papers without an open full text are under-represented** in the role analysis (`NOT-CHECKED`), which may bias the roles towards open-access venues.
- **Some full texts were author versions or preprints**, which can differ slightly from the published version.
- **The web evidence is a non-exhaustive sample** of public sources and says nothing about use that is not public.
- Counts reflect the state of the indexes and the web on the collection dates above. Citation counts will change over time.

## Use of AI

The data was collected and processed with **Claude Opus 5.5** (Anthropic, model ID `claude-opus-5-5`), used as a coding agent through Claude Code between 19 November and 16 December 2026, under the guidance and review of a human researcher.

- **Human:** set the goal and method, chose the seed paper, exported the Google Scholar results, obtained papers that block scripts or need library access, reviewed the classifications and final data, and revised this README.
- **LLM:** wrote and ran the collection, download, extraction and merge scripts; searched for free copies of papers; assigned the roles, descriptions, entry types, duplicate flags and `related_ids` links; searched and classified the web evidence; and drafted this README.
- The citation data itself comes from OpenAlex, Semantic Scholar, OpenCitations and Google Scholar. Self-citation flags are computed by a deterministic name-matching script.

## Licence

The dataset is published under the [Creative Commons Attribution 4.0 International licence (CC BY 4.0)](LICENSE).
The code in `reproducibility/` (`reproduce.sh`, `table_counts.py` and `scripts/`) is published under the [MIT licence](LICENSE-CODE).
Titles, author names and other bibliographic metadata are facts taken from the cited papers and the open indexes; the papers themselves remain under their own licences.

## Contact

Questions and corrections (for example a wrong role, a missing paper or a duplicate): please open an issue in this repository.
