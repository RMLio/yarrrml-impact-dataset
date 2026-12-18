#!/usr/bin/env bash
# Rebuild yarrrml_impact_overview.csv from the frozen data in data/, check that it is identical to the
# published file, and print the counts used in the paper. Offline; needs Python 3 only (standard library).
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
build="$here/build"
rm -rf "$build" && mkdir -p "$build/web_evidence" "$build/release"
cp "$here/data/citations_raw.json" "$build/"
cp "$here/data/web_evidence/web_evidence.json" "$build/web_evidence/"
cd "$build"

# 1. Mentions table. Without the full texts in papers/ the snippet columns stay empty; the release does not use them.
python3 "$here/scripts/extract_mentions.py" citations_raw.json yarrrml_citing_papers.csv
# 2. Add the frozen LLM roles (llm_annotations.py) and the filter flags (entry_flags.py).
python3 "$here/scripts/build_csv.py" yarrrml_citing_papers.json yarrrml_citing_papers.csv > /dev/null
# 3. Combine papers and web evidence into the published table.
python3 "$here/scripts/build_overview.py"

if cmp -s release/yarrrml_impact_overview.csv "$here/../yarrrml_impact_overview.csv"; then
  echo "OK: rebuilt yarrrml_impact_overview.csv is identical to the published file"
else
  echo "DIFFERENT: compare $build/release/yarrrml_impact_overview.csv with ../yarrrml_impact_overview.csv" >&2
  exit 1
fi
echo
python3 "$here/table_counts.py" release/yarrrml_impact_overview.csv
