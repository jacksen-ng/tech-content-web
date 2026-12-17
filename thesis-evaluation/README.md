# Graduation thesis Chapter 5: evaluation and re-aggregation

This directory holds the scripts for the reader experiments and for checking the technical statements and search results. You do not need to start or deploy the application. Figure and table numbers follow thesis version v38.

| Thesis section | File | What it does |
| --- | --- | --- |
| Sections 5.1, 5.2 | [analyze.py](analyze.py) | Participant-level paired tests, aggregation of fully read responses, votes per version and goodness-of-fit tests |
| Tables 5.5–5.7 | [reader_ratings.py](reader_ratings.py) | Correct answers per question, reader attributes, clarity and self-assessment |
| Tables 5.12–5.15 | [reader_needs.py](reader_needs.py) | Multiple-choice answers to Q11 and their combinations with Q02, Q03, Q07 and Q08 |
| Sections 5.3, 5.4 | [Validation method](technical-validation/README.md) | Map app walkthrough and the criteria for judging technical statements |
| Section 5.5 | [Retrieval and generation](retrieval-experiment/README.md) | Title search, the generation procedure for the three conditions, consistency checks on the saved records |

## What you can check with the public files

Use Python 3.12 and run from this directory. The following command uses only the standard library and calls no API.

    python3 technical-validation/summarize.py

It aggregates the judgment counts in Table 5.16, the per-item judgment breakdown in Table 5.19, the token totals in Table 5.20 and related figures. It recomputes them from the published judgments, so it does not independently reproduce each individual judgment.

## Re-aggregation with private materials

Survey responses, saved article text, API run logs and credentials are not distributed. For the columns and coding rules of the response tables, see [Input format and units of aggregation](reader_guide.md). The reader-experiment inputs and the retrieval-experiment inputs can be prepared separately. Replace the paths below with your local storage location. Keep the ZIP files themselves outside the repository.

    python3 -m venv .venv
    . .venv/bin/activate
    python -m pip install -r requirements.txt
    python prepare_local.py --reader /path/to/NGJACKSEN_LaTeX_v37.zip
    mkdir -p results
    python analyze.py > results/analysis.json
    python reader_ratings.py > results/reader_ratings.json
    python reader_needs.py > results/reader_needs.json

These commands read the three archived CSV files. IDs are independent per theme, so do not join rows with the same number as the same person. The aggregation cannot confirm that the assignment was random or that writing time changed.

    python prepare_local.py --evidence /path/to/Phase20_Evidence.zip
    python retrieval-experiment/verify.py

prepare_local.py places only the specified items locally and stops if an existing file has different contents. The input and output directories are excluded from commits. The [Qiita analysis](../qiita-ai-coding-analysis/) for Chapter 3 is in a separate directory.
