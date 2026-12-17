# One article per author account (exploratory sensitivity check)

This optional experiment checks whether Model 2 depends on which article is
retained for accounts with several articles. It is separate from Table 3.8.
No code in this directory runs in the web application.

Run from `qiita-ai-coding-analysis/` with Python 3.12 and the original local snapshot.
Keep input and intermediate files under the ignored data directory. Use an isolated
environment for the reproduction pins. Do not disable Python assertions.

```sh
python -m venv data/repro/venv-resampling
data/repro/venv-resampling/bin/python -m pip install -r analysis/author_resampling/requirements.txt
data/repro/venv-resampling/bin/python analysis/author_resampling/resample.py data/raw/articles.jsonl data/features.csv data/repro/resample
data/repro/venv-resampling/bin/python analysis/author_resampling/check.py data/raw/articles.jsonl data/features.csv data/repro/resample
```

The input files are joined by article ID. Within the 679 accounts sorted by
permanent ID, articles are ordered by article ID. For each of 1,000 draws,
use NumPy PCG64 with one shared seed of 20250101 to select one article uniformly
per account. Of the accounts, 544 have just one article and 135 have several.
Each sample uses the same log outcome and predictors as the original Model 2.

The main script uses QR least squares. The check script independently fits
statsmodels OLS and WLS with different dummy coding, comparing coefficients,
R², single-draw HC3 intervals and the paired scenarios. It needs the two draw
files generated locally by resample.py.

Selected outputs appear in [reports/author_resampling](../../reports/author_resampling).

- summary.csv compares full, inverse-frequency weighted and within-draw estimates.
  p025 and p975 describe selection variability. They are not population confidence limits.
  same_sign_pct gives the percentage of draws matching the full coefficient sign.
  The final column counts single-draw HC3 95% t intervals excluding zero on that
  side. Samples overlap heavily, so counts cannot be combined as independent tests.
- fixed_scale.csv expresses each slope per full-corpus standard deviation.
- pair_sample.csv and pair_fixed.csv change only the article from the account
  that wrote the longest article, holding the other 678 choices fixed. The
  two files use draw-specific and full-corpus scaling, respectively.
- audit.json records seed, input checksums, article and account counts and R².

These checks describe associations in the observed accounts. They cannot identify
causal effects, establish the best article length or evaluate author workload.
