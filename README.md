# Trust in AI-Generated Medical Recommendations Across Three Age Groups

**Sharipkhan Merey and Olzhabek Marzhan · Narxoz University**

A real-response survey analysis and an independent, reproducible software aggregation benchmark.

## Reproduce the paper

Python 3.13.5 was used for the reported experiments. From the repository root:

```bash
python -m pip install -r requirements.txt
python run_all.py
python -m unittest discover -s src -p 'test_*.py'
```

`run_all.py` reproduces survey statistics, bootstrap intervals, rank tests, age-adjusted associations, ordinal logistic regression, benchmark medians, p95/p99, paired speedup intervals and vector figures. It verifies the supplementary session medians from the recorded timings. No model weights are needed because the benchmark measures aggregation rather than medical-model inference.

By default, the generated PDF figures open automatically in the system PDF viewer. For headless or batch execution, use `python run_all.py --no-show`.

## Final results

| Age group | Respondents | Mean trust | 95% CI |
|---|---:|---:|---|
| 18–30 | 15 | 3.73 | 3.20–4.20 |
| 31–50 | 15 | 3.33 | 2.73–3.93 |
| 51+ | 15 | 2.93 | 2.20–3.67 |

65 submissions were collected; 45 respondents were selected after deduplication and cleaning (seed 42). The Kruskal–Wallis test was inconclusive (p = 0.267). Prior AI use adjusted for age and education yielded OR = 1.68 (95% CI 0.51–5.51, p = 0.389). Physician-review agreement averaged 4.04/5. The primary benchmark contains 640 measured executions; three supplementary same-host process sessions contain 2,880 additional measured executions. All outputs matched. Primary median speedup was modest (1.01–1.03×).

## Repository structure

- `src/prepare_data.py` — original Google Forms XLSX/CSV preparation.
- `src/process_data.py` — all survey analyses, including adjusted prior-use association.
- `src/benchmark.py` — baseline, proposed and sorted-groupby implementations; correctness checks, timing and reporting.
- `src/test_*.py` — automated tests.
- `data/processed/` — analysis-ready survey records, selected sample and generated tables.
- `data/raw/` — original experimental timing logs.
- `data/sample/` — synthetic benchmark fixture, separate from respondents.
- `results/` — complete survey analysis, speedup intervals, session statistics and environment.
- `reports/` — final four-page paper, LaTeX, BibTeX and vector figures.
- `configs/` — experiment configuration.
- `docs/`, `notebooks/` — methodology and optional notebook.

## Original survey source

With authorized access, regenerate the analysis-ready dataset from the unchanged bilingual Google Forms workbook:

```bash
python -m src.prepare_data /path/to/survey.xlsx
python run_all.py
```

The preparation uses normalized Google account email to deduplicate responses and keeps complete records preferentially. The original workbook is not modified. Analysis CSV files omit email and timestamps; share individual responses only with appropriate permission. The differently formatted perceived-accuracy items are not pooled. All six harmonized ratings are integers from 1 to 5.

## New performance measurements

```bash
python -m src.benchmark --fresh
```

This runs a fresh primary benchmark and three separate process sessions. New timings are stored in `fresh_results/`, leaving the paper's original logs unchanged. Timings vary with hardware and scheduling.

## Scope and limitations

Convenience sample, self-reported trust, unvalidated trust item, bilingual response-format differences, sparse education categories and unverified proportional-odds assumption limit inference. Trust is not clinical accuracy. The synthetic benchmark tests aggregation only. The three supplementary sessions share one host. All 12 original reference sources are retained; reference 5 author metadata and reference 11 publication details remain incomplete.
