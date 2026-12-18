# Reproducing the YARRRML impact dataset

This folder has the raw data and the scripts behind [yarrrml_impact_overview.csv](../yarrrml_impact_overview.csv) and the counts in the paper.
Use it to:

1. **Rebuild the published table and its counts from the frozen raw data.** Deterministic and offline, one command.
2. **Rerun the collection from scratch.** The commands are documented below. The result will differ, because the indexes and the web change over time.

## 1. Rebuild the published table (deterministic)

```bash
cd reproducibility
./reproduce.sh
```

You need only Python 3 (standard library, tested with Python 3.12). The script:

1. copies the frozen raw data from [data/](data/) into a scratch folder `build/`;
2. runs the processing scripts on it: [extract_mentions.py](scripts/extract_mentions.py) → [build_csv.py](scripts/build_csv.py) → [build_overview.py](scripts/build_overview.py);
3. checks that the rebuilt `yarrrml_impact_overview.csv` is **byte-identical** to the published file;
4. prints the counts used in the paper and in the dataset README with [table_counts.py](table_counts.py): citing papers found, duplicates and non-papers removed, independent papers, theses, Uses + Tooling among papers with full text, papers per year, web sources and Table 1.

To get only the counts from the published table, run `python3 table_counts.py`.

The processing after collection is deterministic:

- the **roles and descriptions** made by the LLM are stored as data in [scripts/llm_annotations.py](scripts/llm_annotations.py) (keyed by title prefix);
- the **entry types and duplicates** are lists in [scripts/entry_flags.py](scripts/entry_flags.py);
- **self-citations** (`involves_yarrrml_authors`) are computed by name matching in the same file;
- the **links between web sources and papers** (`related_ids`) are a list in [scripts/build_overview.py](scripts/build_overview.py);
- the **web evidence** is [data/web_evidence/web_evidence.json](data/web_evidence/web_evidence.json).

The full texts are not needed for this step. [extract_mentions.py](scripts/extract_mentions.py) runs without them; it then leaves the snippet columns of the intermediate table empty, and those columns are not part of the published table.

## Contents

| Path | What |
|---|---|
| [reproduce.sh](reproduce.sh) | Rebuild and check the published table, then print the counts |
| [table_counts.py](table_counts.py) | Counts used in the paper, from `yarrrml_impact_overview.csv` |
| [data/citations_raw.json](data/citations_raw.json) | All collected papers (304 records) as they stood at the end of collection (3 December 2026): bibliographic metadata, which seed paper each one cites (`cites`), which indexes reported it (`sources`), keyword hits (`keyword_hits`), candidate and used download URLs (`candidate_urls`, `download_url`, `download_source`), the PDF file name (`local_pdf`) and the title check (`pdf_title_check`). It includes the papers that cite only the two dropped seed papers; [build_csv.py](scripts/build_csv.py) leaves those out |
| [data/scholar_exports/](data/scholar_exports/) | Google Scholar results, exported with Publish or Perish on 19 November 2026: works citing the seed papers (`citing_*`, per year range) and the keyword search for "YARRRML" (`keyword_*`) |
| [data/keyword_exports/](data/keyword_exports/) | Raw API results of the keyword search for "YARRRML" in OpenAlex and Semantic Scholar, 27 November 2026 |
| [data/download_pass3_urls.json](data/download_pass3_urls.json) | Free full-text URLs found by a web search for papers the first two download passes missed |
| [data/web_evidence/web_evidence.json](data/web_evidence/web_evidence.json) | The 158 web sources with their classification, URL and the date the page was checked |
| [data/web_evidence/github_footprint.md](data/web_evidence/github_footprint.md) | The exact GitHub searches and package-registry queries behind the GitHub and download numbers in the paper, with their results on 24 November 2026 |
| [scripts/](scripts/) | The scripts used, unchanged (see the pipeline below) |
| [requirements.txt](requirements.txt) | Python packages needed to rerun the collection (`requests`); the rebuild needs none |

### What is left out, and why

- **Full texts (PDFs).** Most publisher licences do not allow redistribution, and some papers were obtained through interlibrary loan or UGent library access. Use `download_url` and `download_source` in `citations_raw.json` to get them again.
- **Mention snippets.** The sentences extracted from the full texts are quoted text, so they are not published. [extract_mentions.py](scripts/extract_mentions.py) recreates them from the PDFs.
- **Text from the indexes.** The `Abstract` column of the Google Scholar exports holds Scholar's snippets of the papers' text, and the OpenAlex results hold abstracts (`abstract_inverted_index`). Both were removed. The scripts do not use them.

## 2. Rerun the collection from scratch

Run these from a working folder with the layout the scripts expect: `citations_raw.json`, `papers/`, `scholar_exports/`, `keyword_exports/`, `web_evidence/` and `release/` side by side. Install the Python packages with `pip install -r requirements.txt` and get `pdftotext` from poppler-utils (24.02.0 was used).

| Step | Command | Notes |
|---|---|---|
| 1. Citing papers from the open indexes | `python3 scripts/collect_citations.py citations_raw.json` | OpenAlex, Semantic Scholar and OpenCitations (COCI); merged on DOI and normalised title. Also collects the two dropped seed papers |
| 2. Google Scholar citing papers | `python3 scripts/merge_scholar.py citations_raw.json heyvaert2018yarrrml scholar_exports/citing_heyvaert2018yarrrml_*.csv` | Scholar has no API: export the "Cited by" list by hand with Publish or Perish, per year range so that each export stays below 100 rows (see [Exporting from Google Scholar](#exporting-from-google-scholar)). New works are looked up in OpenAlex |
| 3. Google Scholar keyword search | `python3 scripts/merge_scholar.py citations_raw.json keyword:YARRRML scholar_exports/keyword_*.csv` | Keyword hits never count as citations |
| 4. Download full texts | `python3 scripts/download_papers.py citations_raw.json papers`<br>`python3 scripts/download_pass2.py citations_raw.json papers`<br>`python3 scripts/download_pass3.py citations_raw.json data/download_pass3_urls.json` | Pass 1: open-access links, Unpaywall, arXiv. Pass 2: landing pages and title lookups. Pass 3: URLs from the web search. Papers that block scripts or are paywalled were obtained by hand (`download_source` starts with `manual:`) |
| 5. Check the files | `python3 scripts/check_pdf_titles.py citations_raw.json` | Flags PDFs whose first pages do not contain the title |
| 6. Keyword search in the open indexes | `python3 scripts/keyword_search_open.py citations_raw.json` | Saves the raw results in `keyword_exports/` and merges them. Add `--no-fetch` to merge the saved results without querying again. Semantic Scholar's full-text snippet search needs an API key; without one it returned HTTP 429, so it was not used. Download the new hits with step 4 |
| 7. Extract mentions | `python3 scripts/extract_mentions.py citations_raw.json yarrrml_citing_papers.csv` | Every body-text sentence with "YARRRML", after the reference list is cut off. For papers that never name YARRRML, the sentence with the in-text citation |
| 8. Classify | edit [scripts/llm_annotations.py](scripts/llm_annotations.py) and [scripts/entry_flags.py](scripts/entry_flags.py) | See [The LLM steps](#the-llm-steps) |
| 9. Build the tables | `python3 scripts/build_csv.py yarrrml_citing_papers.json yarrrml_citing_papers.csv`<br>`python3 scripts/build_overview.py` | Writes `release/yarrrml_impact_overview.csv` |

Expect different numbers. The indexes add papers, change metadata and fix citation links, and download URLs stop working.
The frozen `citations_raw.json` also contains a few corrections made by hand during collection (wrong PDFs removed, records merged).
For example, merging the Google Scholar exports into it again adds `googlescholar` to the sources of one record, *Connecting the Dots: Transparent FAIRification of Restricted Data*. That record differs from its Scholar entry only by a ligature in the title.

### Exporting from Google Scholar

Done on 19 November 2026 with Harzing's Publish or Perish (Windows GUI edition v8.20):

1. *New Google Scholar Search* with **Title words** `Declarative Rules for Linked Data Generation at your Fingertips`, **Authors** `Heyvaert`, **Maximum results** 1000.
2. Right-click the paper in the results list and retrieve its citing works.
3. Scholar blocks a session after about 100 results, so run the citing-works search per year range (**Years** 2018–2019, 2020–2022, 2023–2024, 2025–2026) with pauses in between. An export of exactly 100 rows was cut off.
4. **Save Results → Results as CSV**, named `citing_<seed key>_<years>.csv`.

For the keyword search, leave **Title words** and **Authors** empty, put `YARRRML` in **Keywords**, and run it per year range (2018, 2019–2020, 2021–2022, 2023–2024, 2025–2026); name the files `keyword_YARRRML_<years>.csv`.

### The LLM steps

Three parts of the data were made by an LLM (Claude Opus 5.5, used as a coding agent through Claude Code) and are **not deterministic**. A rerun with the same or another model can give different results. They are frozen as data, so step 1 above reproduces them exactly, but they cannot be regenerated mechanically:

- **Roles and descriptions of the papers** ([llm_annotations.py](scripts/llm_annotations.py)). The LLM read the extracted sentences of each paper (not the full paper) and gave it one role, its dominant engagement with YARRRML, using the role definitions in the [dataset README](../README.md#roles), plus a one-sentence description. No prompt template was used; the annotation was done in interactive sessions.
- **Entry types, duplicates and links to web sources** ([entry_flags.py](scripts/entry_flags.py), [build_overview.py](scripts/build_overview.py)). These were written by the LLM from titles, venues, OpenAlex types and the first pages of the PDFs.
- **Web evidence** ([web_evidence.json](data/web_evidence/web_evidence.json)). LLM agents searched the web, GitHub and the npm, PyPI and Docker Hub APIs on 24 and 28 November 2026. An item was kept only if the fetched page or repository mentions YARRRML or contains YARRRML mappings. Each item keeps its URL and the date it was checked, so it can be verified. The GitHub and package searches can be rerun with the queries in [github_footprint.md](data/web_evidence/github_footprint.md).

None of these was verified by a human. To check or redo the classification, apply the role definitions to the snippets from step 7 and compare the result with the `role` column.

## Licence

As the rest of this repository: [CC BY 4.0](../LICENSE). The Google Scholar, OpenAlex and Semantic Scholar exports are bibliographic metadata from those services; the papers themselves remain under their own licences.
