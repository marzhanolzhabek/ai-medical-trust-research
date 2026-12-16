# Trust in AI-Generated Medical Recommendations Across Three Age Groups

**Sharipkhan Merey and Olzhabek Marzhan · Narxoz University**

A real-response survey analysis and a reproducible software aggregation benchmark using the selected 45 survey responses.

## Reproduce the paper

Python 3.13.5 was used for the reported experiments. From the repository root:

```bash
python -m pip install -r requirements.txt
python run_all.py
python -m unittest discover -s src -p 'test_*.py'
```

`run_all.py` reproduces survey statistics, bootstrap intervals, rank tests, age-adjusted associations, ordinal logistic regression, benchmark medians, p95/p99, paired speedup intervals and vector figures. It reproduces the paper from the recorded real-response primary and supplementary timings, then verifies their summaries. To measure new timings on your own computer, use the fresh benchmark command below. No model weights are needed because the benchmark measures aggregation rather than medical-model inference.

By default, the generated PDF figures open automatically in the system PDF viewer. For headless or batch execution, use `python run_all.py --no-show`.

## Final results

| Age group | Respondents | Mean trust | 95% CI |
|---|---:|---:|---|
| 18–30 | 15 | 3.73 | 3.20–4.20 |
| 31–50 | 15 | 3.33 | 2.73–3.93 |
| 51+ | 15 | 2.93 | 2.20–3.67 |

65 submissions were collected; 45 respondents were selected after deduplication and cleaning (seed 42). The Kruskal–Wallis test was inconclusive (p = 0.267). Prior AI use adjusted for age and education yielded OR = 1.68 (95% CI 0.51–5.51, p = 0.389). Physician-review agreement averaged 4.04/5. The primary benchmark contains 640 measured executions; three supplementary same-host process sessions contain 1,920 additional measured executions. All outputs matched. Primary median speedups range from 1.52 to 1.59×. At 360 records, median latency falls from 50.41 to 33.06 µs (34.4% reduction). Both implementations inline validation; Proposed uses six local scalar accumulators. These fresh timings replace the previous active measurement series; the original ZIP retains the previous results.

## Repository structure

- `src/prepare_data.py` — original Google Forms XLSX/CSV preparation.
- `src/process_data.py` — all survey analyses, including adjusted prior-use association.
- `src/benchmark.py` — Baseline and optimized Proposed implementations; correctness checks, timing and reporting.
- `src/test_*.py` — automated tests.
- `data/processed/` — analysis-ready survey records, selected sample and generated tables.
- `data/raw/` — experimental timing logs from the 45 real responses.
- `results/` — complete survey analysis, speedup intervals, session statistics and environment.
- `reports/` — final four-page paper, Response Letter, LaTeX, BibTeX and vector figures.
- `configs/` — experiment configuration.
- `docs/`, `notebooks/` — methodology and optional notebook.

## Original survey source

With authorized access, regenerate the analysis-ready dataset from the unchanged bilingual Google Forms workbook:

```bash
python -m src.prepare_data /path/to/survey.xlsx
python run_all.py
```

The preparation uses normalized Google account email to deduplicate responses and keeps complete records preferentially. The original workbook is not modified. Analysis CSV files omit email and timestamps; the authors report consent for public release of these de-identified responses. Formal ethics approval and consent documentation are not independently verified. The differently formatted perceived-accuracy items are not pooled. All six harmonized ratings are integers from 1 to 5.

## New performance measurements

```bash
python -m src.benchmark --fresh
```

This runs a fresh primary benchmark and three separate process sessions. New timings are stored in `fresh_results/`, leaving the main logs unchanged. Timings vary with hardware and scheduling.

The authors report reproducing the same survey statistics on two Windows systems: Intel Core i3-1215U (6 cores, 8 threads) and Intel Core i5-1155G7 (4 cores, 8 threads). These are additional statistical reproducibility checks, not the hardware used for the archived Linux timing measurements. No Windows timing logs are included. The new archived Linux benchmark ran on Intel Xeon Platinum 8573C (see results/environment.json).

## Scope and limitations

Convenience sample, self-reported trust, unvalidated trust item, bilingual response-format differences, sparse education categories and unverified proportional-odds assumption limit inference. Trust is not clinical accuracy. The benchmark uses age and trust from the 45 real respondents and tests aggregation only. Larger workloads repeat these records, not new respondents. The three supplementary sessions share one host. All 12 original reference sources are retained; references 5 and 11 now include the author and publication metadata from the authors' Zotero export.

### Figures

The `reports/figures/` folder contains two survey plots (`fig1_trust_by_age.pdf`, `fig2_trust_distribution.pdf`) and two benchmark plots (`fig1_latency_vs_load.pdf`, `fig2_distribution_boxplot.pdf`). File numbering is separate within each pair; paper captions retain their own sequential numbering. All four are generated and opened by `python run_all.py`.
