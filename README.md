This folder bundles the minimal scripts, configs, and data needed to reproduce the analyses and citation enrichment referenced in the thesis.
Multiple scraping scripts were used to collect the data from different journals. 
Alongside these, we analyzed the citations of the most cited ones (see folder data/citations_inputs/most_cited_articles/). 
The final result, after manual and automatic cleaning, is the detailed_categorization.csv file. 
This file is the main document used for the analysis and visualization. 

## Structure
  - configs/ … JSON keyword/co-occurrence configs
  - data/
    - root/ … merged datasets: merged_papers.csv, title_date_only.csv, detailed_categorization.csv
    - citations_inputs/
      - most_cited_articles/ … source lists for selected foundational papers
    - citations_enriched/ … enriched citing papers (title + pubdate)
  - data_pipeline/ … merge_csvs.py, extract_title_date.py
  - analysis/ … analyzer_tfidf.py, theory_analyzer.py, cluster_papers.py
  - citations/ … enrich_citations.py

## Python dependencies
pandas, numpy, scikit-learn, matplotlib, seaborn, sentence-transformers, SPARQLWrapper, requests

Install:
pip install pandas numpy scikit-learn matplotlib seaborn sentence-transformers SPARQLWrapper requests

## Data pipeline
1) Merge all top-level CSVs (as coded, writes to repo root)
python data_pipeline/merge_csvs.py

2) Extract title + normalized date (as coded, writes to repo root)
python data_pipeline/extract_title_date.py

## Title term and topic analysis
python analysis/analyzer_tfidf.py
- Prints top TF‑IDF n‑grams, LDA topic words, yearly counts, CH-related counts.

## Comprehensive categorization and trends
python analysis/theory_analyzer.py
Notes:
- Loads configs by filename from the current working directory (CWD).
- Run from the repo root, or copy configs into your CWD, or update the script to use configs/.
- Outputs a detailed printed report; summary_statistics.txt in root reflects aggregates.

## Clustering visualization
python analysis/cluster_papers.py
- Embeds titles (SentenceTransformer), clusters (cosine), plots over time.

## Citation enrichment (OpenCitations)
Inputs:
data/citations_inputs/most_cited_articles/*.csv

Run:
python citations/enrich_citations.py

- Queries https://sparql.opencitations.net/meta to resolve citing entities to title/pubdate.
- Writes by default to citations_csvs/citations_with_metadata/.
  Adjust output path in the script if you prefer data/citations_enriched/.

## Main results
The primary artifacts produced by this repository are:
- detailed_categorization.csv
- summary_statistics.txt
- trend_analysis_report.png

## Reproduction notes
- Paths: several scripts assume running from the repository root. Adjust CWD or paths as needed.
- API: enrichment script sleeps 0.5s per request (rate limiting).
- Figures: plotting scripts show figures; save to file if needed.

