# YARRRML impact dataset

Evidence of the scientific and practical uptake of [YARRRML](https://rml.io/yarrrml/), a human-friendly YAML-based syntax for declarative knowledge graph construction rules (RML).
The dataset lists the publications that cite or mention YARRRML and the public web sources that show its use, and classifies how each one engages with YARRRML.
It supports the impact section of the YARRRML resource paper and was collected up to **3 December 2026**.

- **Data:** [yarrrml_impact_overview.csv](yarrrml_impact_overview.csv) (456 rows, UTF-8, comma-separated, one header row)
- **Licence:** [CC BY 4.0](LICENSE)
- **Cite as:** see [CITATION.cff](CITATION.cff) (DOI: *added on the first Zenodo release*)
- **Maintained by:** the [KNoWS team](https://knows.idlab.ugent.be), IDLab, Ghent University – imec

## Contents

Each row is one item. The column `evidence` splits the rows into three groups:

| `evidence` | Rows | Clean rows¹ | What |
|---|---|---|---|
| `citation` | 197 | 163 | Works that cite the initial YARRRML demo paper² |
| `uncited-mention` | 101 | 81 | Works that mention YARRRML in their full text without citing it |
| `web` | 158 | 158 | Public web sources showing use: product documentation, repositories with YARRRML mappings, project deliverables, tutorials, package registries |

¹ `in_clean_count = yes`: duplicates and non-papers removed (see [Filtering](#filtering)).
² Heyvaert, De Meester, Dimou, Verborgh. *Declarative Rules for Linked Data Generation at your Fingertips!* The Semantic Web: ESWC 2018 Satellite Events, LNCS 11155. Springer, 2018. [doi:10.1007/978-3-319-98192-5_40](https://doi.org/10.1007/978-3-319-98192-5_40)

The dataset contains bibliographic metadata, links and short summaries written for this dataset. It contains **no full texts and no quoted text** from the papers, because publisher licences do not allow redistribution. Use the `doi` or `url` column to retrieve a work.

## How the data was collected

### Citing works (`citation`)

- **Sources:** OpenAlex, Semantic Scholar and OpenCitations (COCI), queried through their APIs on 19 November 2026, and the Google Scholar "Cited by" list, exported with Harzing's Publish or Perish on the same day.
  Scholar blocks after about 100 results, so its list was exported in year ranges (2018–2019, 2020–2022, 2023–2024, 2025–2026), each one below that limit.
- **Merging:** the results were merged and deduplicated on DOI and normalised title. Works found only in Google Scholar were looked up in OpenAlex for their DOI, full author names and type.
- **Coverage check:** Google Scholar reported 180 citing works; the Scholar exports match 171 rows of this dataset. The gap is usual, because Scholar's count includes items it does not return in its result lists.
- **Full-text scan of a whole conference:** all 96 papers of the ISWC 2026 proceedings were searched for YARRRML, its tools and its syntax. This found no use that the citation indexes had missed.

### Works that mention YARRRML without citing it (`uncited-mention`)

- **Keyword search for "YARRRML"** in Google Scholar (full text; exported with Publish or Perish, 19 November 2026), OpenAlex (title, abstract and, where available, full text; 27 November 2026) and Semantic Scholar (titles and abstracts only; 27 November 2026). OpenCitations cannot be searched by keyword.
- A keyword hit never counts as a citation: these rows have an empty `cited_seed_papers`.
- One keyword hit turned out to cite the demo paper according to OpenAlex; it is listed as a `citation`.

### Classification of the works

- The full texts were downloaded from open-access sources (publisher open access, institutional and preprint repositories, authors' websites), and twelve paywalled chapters were obtained through UGent library access. The full texts are not part of this dataset.
- From each full text, every sentence that mentions YARRRML was extracted (the reference list was cut off first). For works that never name YARRRML, the sentence that contains the in-text citation was extracted.
- An LLM (Claude Opus 5.5) read these sentences and assigned each work one role (its dominant engagement with YARRRML) and wrote the one-sentence `description`.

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
| `id` | Row identifier: `P001`… for works (citing and uncited), `W001`… for web sources. Stable within a dataset version. |
| `evidence` | `citation`, `uncited-mention` or `web` (see [Contents](#contents)) |
| `title` | Title of the work or web source |
| `year` | Works: publication year. Web: date of the source as found (free text, e.g. `2024`, `2026-03-12 (v2.0.4)`); empty if unknown |
| `authors_or_organisation` | Works: authors, separated by `; `. Web: the organisation or person behind the source |
| `venue_or_source_type` | Works: venue as given by the index (journal, proceedings series, repository). Web: source type, e.g. `github-repo`, `product-docs`, `tutorial/course` |
| `doi` | DOI as a `https://doi.org/` URL, if known |
| `url` | Link to the work (the DOI if there is one) or to the web source |
| `entry_or_org_type` | Works: entry type, e.g. `paper`, `paper (book chapter)`, `paper (workshop/other, type not in index)`, `preprint`, `thesis`, `proceedings volume (whole book)`, `project-deliverable`, `unclear-metadata`. Web: organisation type: `company`, `government/public`, `research/academic`, `community/open-source`, `individual` |
| `cited_seed_papers` | `heyvaert2018yarrrml` if the work cites the initial YARRRML demo paper; empty otherwise |
| `is_self_citation` | `yes` if an author of the work co-authored the demo paper (Heyvaert, De Meester, Dimou, Verborgh), `no` if not, `n/a (cites no seed paper)` for uncited mentions, empty for web sources |
| `involves_yarrrml_authors` | Works: `yes` if the work shares an author with any YARRRML paper. Web: `yes` if IDLab (Ghent University – imec) or the YARRRML authors are involved |
| `in_clean_count` | `yes` if the row counts as a unique paper, preprint, thesis or web source; `no` otherwise |
| `exclusion_reason` | Why `in_clean_count` is `no`: `not a paper (<type>)` or `possible duplicate of: <title>` |
| `role` | How the item engages with YARRRML (see [Roles](#roles)) |
| `role_annotation` | Who assigned the role. In this version all roles were assigned by an LLM and are marked `not human-verified` |
| `evidence_strength` | Web only. `direct`: mapping files, official documentation or the organisation's own statement. `indirect`: third-party report, job ad, or code that implies YARRRML without naming it |
| `sector` | Web only. Application domain, free text (e.g. `health/biomedical`, `mobility (rail)`, `research software`) |
| `description` | One sentence on how the item uses or mentions YARRRML, written by the LLM |

### Roles

Works (`citation` and `uncited-mention`):

| Role | Meaning |
|---|---|
| `USES` | The authors write their own mappings in YARRRML in their work, pipeline or system |
| `TOOLING` | Builds tools, generators or language extensions that produce or consume YARRRML |
| `EVALUATES` | Compares or assesses YARRRML, e.g. in usability studies or language comparisons |
| `BACKGROUND` | Mentions YARRRML in related work, a survey or background |
| `CITED-ONLY` | Cites the demo paper without naming YARRRML in the body text |
| `NOT-CHECKED` | Full text not available, so not analysed |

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

## Filtering

- **Clean set:** keep rows with `in_clean_count = yes`. This removes possible duplicates (preprint and published versions, translations, title variants, garbled index entries) and non-papers (whole proceedings volumes, front matter, workshop reports, project deliverables, unclear metadata).
- **Independent works:** of the clean citing works, keep rows where `is_self_citation` is not `yes`.
- **Independent web sources:** keep rows where `involves_yarrrml_authors = no`.

### Counts used in the paper

| Count | Selection | Value |
|---|---|---|
| Citing works found | `evidence = citation` | 197 |
| … after filtering | and `in_clean_count = yes` | 163 |
| … not self-citations | and `is_self_citation != yes` | 139 |
| … of which theses | and `entry_or_org_type = thesis` | 23 |
| Uncited mentions | `evidence = uncited-mention` and `in_clean_count = yes` | 81 |
| Web sources | `evidence = web` | 158 |
| … without the YARRRML authors | and `involves_yarrrml_authors = no` | 130 |

Roles of the 139 independent citing works and of the 81 clean uncited mentions:

| | USES | TOOLING | EVALUATES | BACKGROUND | CITED-ONLY | NOT-CHECKED |
|---|---|---|---|---|---|---|
| Citing (n=139) | 49 | 21 | 8 | 50 | 10 | 1 |
| Uncited (n=81) | 37 | 6 | 1 | 34 | – | 3 |

To reproduce them, for example with pandas:

```python
import pandas as pd

df = pd.read_csv("yarrrml_impact_overview.csv", dtype=str, keep_default_na=False)
clean = df[df.in_clean_count == "yes"]
citing = clean[clean.evidence == "citation"]
independent = citing[citing.is_self_citation != "yes"]
uncited = clean[clean.evidence == "uncited-mention"]
web = df[df.evidence == "web"]

print(len(citing), len(independent), len(uncited), len(web))  # 163 139 81 158
print(independent.role.value_counts())
print(uncited.role.value_counts())
print((web.involves_yarrrml_authors == "no").sum())            # 130
```

## Limitations

- **Roles, descriptions, entry types and duplicate flags were made by an LLM** (Claude Opus 5.5) and have **not been verified by a human**. The roles are based on the extracted sentences, not on the full papers, and can misread context, especially in garbled two-column PDF text. A work can fit several roles; only the dominant one is recorded.
- **Self-citations are matched by name only** (same surname and first initial, ignoring accents). This can give false positives for common names, and misses names spelled differently or truncated in Google Scholar's author lists. Citations by colleagues or collaborators who did not co-author the demo paper are not flagged as self-citations; `involves_yarrrml_authors` is only a partial proxy for that.
- **Coverage depends on the indexes.** The keyword searches only see full texts that Google Scholar or OpenAlex can read, and can match a reference list or metadata instead of the body text. The misspelling "YARRML" was not searched.
- **Works without an open full text are under-represented** in the role analysis (`NOT-CHECKED`), which may bias the roles towards open-access venues.
- **Some full texts were author versions or preprints**, which can differ slightly from the published version.
- **The web evidence is a non-exhaustive sample** of public sources and says nothing about use that is not public.
- Counts reflect the state of the indexes and the web on the collection dates above. Citation counts will change over time.

## Use of AI

The data was collected and processed with **Claude Opus 5.5** (Anthropic, model ID `claude-opus-5-5`), used as a coding agent through Claude Code, from 19 November to 3 December 2026, under the direction of a human researcher.

- **Human:** chose the goal and the seed paper, exported the Google Scholar results, obtained papers that block scripts or need library access, chose the proceedings to scan, and decided which seed papers to keep.
- **LLM:** wrote and ran the collection, download, extraction and merge scripts; searched for free copies of papers; assigned the roles, descriptions, entry types and duplicate flags; searched and classified the web evidence; and drafted this README.
- The citation data itself comes from OpenAlex, Semantic Scholar, OpenCitations and Google Scholar, not from the LLM. Self-citation flags are computed by a deterministic name-matching script.

## Licence

The dataset is published under the [Creative Commons Attribution 4.0 International licence (CC BY 4.0)](LICENSE).
Titles, author names and other bibliographic metadata are facts taken from the cited works and the open indexes; the works themselves remain under their own licences.

## Contact

Questions and corrections (for example a wrong role, a missing work or a duplicate): please open an issue in this repository.
