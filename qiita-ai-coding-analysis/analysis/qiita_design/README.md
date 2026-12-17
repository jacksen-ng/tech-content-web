# Qiita article features and author sensitivity (thesis §3.4.4)

These scripts reproduce the checks reported in Table 3.8 and the surrounding text.
They use the same 1,000 articles as Model 2. They do not change the main regression,
the application or the generation prompts. The 700-character draft instruction was
a design choice. The published article data cannot establish an optimal draft length.

## Local reproduction

Run from `qiita-ai-coding-analysis/` in an isolated Python 3.12 environment,
e.g. the local Docker container with the project mounted at /app. The dependency
pins are for this reproduction only. Keep the main project's environment unchanged.
Mount the original data locally. Do not add data files to Git.

```sh
python -m venv data/repro/venv-design
data/repro/venv-design/bin/python -m pip install -r analysis/qiita_design/requirements.txt
data/repro/venv-design/bin/python analysis/qiita_design/analyze.py data/raw/articles.jsonl data/features.csv data/repro/design
data/repro/venv-design/bin/python analysis/qiita_design/qiita_length.py data/raw/articles.jsonl data/features.csv data/repro/length
```

Use a fresh output directory for each rerun. The second command for analysis,
`qiita_length.py`, is an optional descriptive breakdown from the earlier length
study. It writes only aggregated counts and statistics to summary.csv, including
results with code, tables and headings stripped. No article-level extract is saved.

## Reading the outputs

Selected aggregates are in [reports/qiita_design](../../reports/qiita_design).
Compare the corresponding files in data/repro/design with those reports.

| Report | Interpretation |
| --- | --- |
| sample.csv | 679 accounts, 135 with multiple posts, maximum 23 posts. Accounts are identified by user.permanent_id. Distinct people cannot be established. |
| coefficients.csv | Filter model to base and scenario to main, equal_author or omit_longest_one for Table 3.8. Terms length, heads, images and blocks correspond to the four rows. |
| cutoffs.csv | Use metric = markdown. Counts at 600, 700 and 800 are cumulative. H2 counts do not measure the number of key points. |
| title_class.csv | Keyword rules in patterns and label classify titles. The three single-category groups include 298 articles. Mixed and unmatched titles are excluded from this comparison. |
| types_adjusted.csv | For the five layout outcomes, select field = title_class. The column holm_5 adjusts the joint tests across outcomes. |
| format_likes.csv | Use metric = markdown, variant = all, name = has_table for the table indicator in the model of likes. |

The outcome in Model 2 is ln(1 + likes). Numerical predictors are scaled by
their sample standard deviations within each scenario. Model 2 controls for log
body length, heading, image, code block, link and tag counts, log(1 + followers)
at collection, article age, weekday and time band. For base models, confidence
intervals use account-clustered standard errors. Equal-author weights are the
reciprocals of each account's article count in the sample. The longest article
is omitted only in a separate diagnostic.

The script also reproduces exploratory analyses for completeness. Scenarios that
remove high-like observations, alternative counts, post hoc knots and interactions
are sensitivity checks only. They do not define the primary sample or validate the
draft cap. The historical snapshot is required for exact reproduction. Never run
with Python assertions disabled.
