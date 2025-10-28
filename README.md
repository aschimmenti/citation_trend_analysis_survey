This folder bundles the minimal scripts, configs, and data needed to reproduce the analyses and citation enrichment referenced in the thesis.

## Structure
- scripts_for_thesis/
  - configs/ … JSON keyword/co-occurrence configs
  - data/
    - root/ … merged datasets: merged_papers.csv, title_date_only.csv, detailed_categorization.csv
    - citations_inputs/
      - citations/ … source lists for selected foundational papers
      - batch_1/ … additional source lists
    - citations_enriched/ … enriched citing papers (title + pubdate)
  - data_pipeline/ … merge_csvs.py, extract_title_date.py
  - analysis/ … analyzer_tfidf.py, theory_analyzer.py, cluster_papers.py
  - citations/ … enrich_citations.py
  - utils/ … pruner.py, ss_api.py

## Python dependencies
pandas, numpy, scikit-learn, matplotlib, seaborn, sentence-transformers, SPARQLWrapper, requests

Install:
pip install pandas numpy scikit-learn matplotlib seaborn sentence-transformers SPARQLWrapper requests

## Data pipeline
1) Merge all top-level CSVs (as coded, writes to repo root)
python scripts_for_thesis/data_pipeline/merge_csvs.py

2) Extract title + normalized date (as coded, writes to repo root)
python scripts_for_thesis/data_pipeline/extract_title_date.py

## Title term and topic analysis
python scripts_for_thesis/analysis/analyzer_tfidf.py
- Prints top TF‑IDF n‑grams, LDA topic words, yearly counts, CH-related counts.

## Comprehensive categorization and trends
python scripts_for_thesis/analysis/theory_analyzer.py
Notes:
- Loads configs by filename from the current working directory (CWD).
- Run from the repo root, or copy configs into your CWD, or update the script to use scripts_for_thesis/configs/.
- Outputs a detailed printed report; summary_statistics.txt in root reflects aggregates.

## Clustering visualization
python scripts_for_thesis/analysis/cluster_papers.py
- Embeds titles (SentenceTransformer), clusters (cosine), plots over time.

## Citation enrichment (OpenCitations)
Inputs:
- scripts_for_thesis/data/citations_inputs/citations/*.csv
- scripts_for_thesis/data/citations_inputs/batch/*.csv

Run:
python scripts_for_thesis/citations/enrich_citations.py

- Queries https://sparql.opencitations.net/meta to resolve citing entities to title/pubdate.
- Writes by default to citations_csvs/citations_with_metadata/.
  Adjust output path in the script if you prefer scripts_for_thesis/data/citations_enriched/.

## Main results
The primary artifacts produced by this repository are:
- detailed_categorization.csv
- summary_statistics.txt
- trend_analysis_report.png

## Reproduction notes
- Paths: several scripts assume running from the repository root. Adjust CWD or paths as needed.
- API: enrichment script sleeps 0.5s per request (rate limiting).
- Figures: plotting scripts show figures; save to file if needed.

## What to cite in the thesis
- Title term analysis: analysis/analyzer_tfidf.py (TF‑IDF, topics, temporal mentions)
- Categorization/trends: analysis/theory_analyzer.py (+ configs in configs/)
- Citation analysis: citations/enrich_citations.py (OpenCitations); outputs in data/citations_enriched/ (if configured)
