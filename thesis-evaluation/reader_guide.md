# Aggregating the reader evaluation experiments (Chapter 5)

Response data, the original forms, free-text answers and any output containing individual responses are not published. None of them is needed to run the application.

## Reproduction steps

Use a Python 3.12 virtual environment and run from this directory. From the archived evaluation data, place only the three CSV files used for aggregation in the data directory. prepare_local.py can also place them. Raw form exports are not supported.

    python -m pip install -r requirements.txt
    mkdir -p data results
    # data/experiment1.csv, data/experiment2-theme1.csv, data/experiment2-theme2.csv
    python analyze.py > results/analysis.json
    python reader_ratings.py > results/reader_ratings.json
    python reader_needs.py > results/reader_needs.json

data and results are local only. Do not match IDs across the themes of Experiment 2.

`experiment1.csv` holds the responses of the 30 participants in Experiment 1. `experiment2-theme1.csv` and `experiment2-theme2.csv` hold the responses of 21 participants for each theme of Experiment 2. Timestamps and the original free text are not included; a free-text field is coded 1 if something was written and 0 if not. IDs are renumbered for each table.

## Common columns

- `id` is the public response ID.
- `grade`: 1–4 are undergraduate years 1–4, 5 and 6 are master's years 1 and 2, and 7 is other.
- `programming`: 1 is less than one year, 2 is one to less than three years, 3 is three years or more, and 4 is almost no experience. Option 4 exists only in Experiment 1.
- `reading_frequency`: 1 is almost every day, 2 is several times a week, 3 is several times a month, 4 is less than once a month, and 5 is never. `ai_frequency` uses the same frequencies for 1–4, and 5 is never used.

## Experiment 1

- Group A read the articles in the order this system, direct GPT, this system; group B read direct GPT, this system, direct GPT. Article numbers 1–3 cover preparation before development, step-by-step development, and management and improvement after Vibe Coding, respectively.
- `a1_`, `a2_` and `a3_` hold the answers for each article. `read` is 1 for read to the end, 2 for partly read and 3 for barely read. `q1` and `q2` are the option numbers of the four-choice questions listed in the thesis. The correct answers for articles 1–3 are (2,3), (2,3) and (1,2).
- `readability`, `try` and `quality` are scored 1–5, and `comment` records whether a comment on the article was written. `article_2_trust` is a 1–5 score answered only by the 15 participants in group B.
- `best_article` is the article number 1–3, and `best_reason` records whether a reason for the choice was written.
- In the first half of Table 5.3, `experiment1.overall` gives the mean of the 45 article ratings per condition. At the participant level, each participant's one or two scores per condition are averaged, and the same 30 participants' scores are paired across conditions.
- For each item in `experiment1.paired_tests`, `means` is the mean of the 30 participants per condition, `sample_sd` is the sample standard deviation across participants (denominator 29), and `p` is the p-value of a two-sided paired t-test. Calculations use unrounded values.

### Table 5.4: Experiment 1 results limited to fully read responses

`experiment1.completed_reading` aggregates only the articles for which question Q04 was answered "yes" (`read` is 1). Articles are selected one by one, not by respondent.

- `article_level` is the mean of 73 ratings by 26 participants (35 for this system, 38 for direct GPT).
- `paired_tests` uses the 68 fully read ratings of the 23 participants who finished at least one article in each condition. If a participant finished one article in a condition, that score is used; if two, their mean is used. The mean and sample standard deviation are computed over the 23 participants, and the same two-sided paired t-test as in the main analysis is run (22 degrees of freedom).
- Tests use unrounded scores. Means and standard deviations in the table are shown to two decimal places and p-values to three.

## Experiment 2

- `experiment2-theme1.csv` covers prototyping a map app, and `experiment2-theme2.csv` covers comparing app development approaches. In ascending presentation order, theme 1 shows versions A, B, C and theme 2 shows B, C, A. The IDs in each file match the corresponding table in the thesis.
- For each version, `readability` and `quality` are scored 1–5, and `length` is 1 for too short, 2 for about right and 3 for too long.
- `best` and `worst` are the chosen versions, recorded as A, B or C.
- `additions` concatenates the codes of the selected options. The thesis displays A–J as ①–⑩. A is an overview, B is prerequisite knowledge, C is sources and publication dates, D is detailed steps, E is concrete examples, F is what to do on failure, G is the author's experience or impressions, H is a summary, I is nothing in particular, and J is other (free text written). `reason` and `overall_comment` record whether text was written.

## Per-reader aggregation for Experiment 2 (Tables 5.12–5.15)

Running `python3 reader_needs.py` with Python 3 produces the same aggregation as reader_needs.json. It uses only the standard library.

Arrays are ordered as map app prototyping, then development approach comparison. The denominator of each item is n. Percentages in the tables are head counts divided by n, shown to one decimal place.

- q11 is the number of people who chose each option. mixed_none is the number who chose both "nothing in particular" and another option.
- q03_q11 is ordered by reading frequency 1–4, then 5, and q02_q11 by experience category 1, 2, 3.
- q08_q07_q11 uses the responses where Q07 is 2 for the version chosen in Q08. want is the number who chose at least one option other than I, including J.
- q07_q06 is the number who chose 3 for the length of version C, and how many of them gave the same version an overall rating of 4 or higher.
- q10 and q12_within_theme are the numbers of people who wrote text in each theme. Q12 was answered only once for all articles. Among the 20 participants common to both themes in the thesis text, the 2 who wrote text were confirmed from the rows of the original form. The IDs in each CSV are independent, so do not add the two counts together or match responses by ID.

## Per-question aggregation for Experiment 1 (Tables 5.5–5.7)

Running reader_ratings.py with Python 3 reproduces the same aggregation as reader_ratings.json from experiment1.csv. It uses only the standard library.

- items gives the number of correct respondents and the number of respondents for Q05–Q10, split by whether the article the question refers to was read.
- background uses respondents as the unit and counts correct answers to the six questions by programming experience and by how often the respondent reads technical articles.
- clarity uses article ratings as the unit and links each Q11 score to the number of correct answers and the Q12 score. high is ratings where Q11 is 4 or higher, and both_correct_and_try_lte3 is the number of cases with both questions correct and Q12 at 3 or lower. It includes several article ratings from the same respondent.
- text gives the number of entries and respondents for Q15 and Q17. The anonymized CSV does not contain the original free text.
