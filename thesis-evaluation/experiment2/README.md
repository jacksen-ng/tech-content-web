# Reproducing the ratings and votes of Experiment 2

This directory corresponds to Tables 5.11–5.19 and the Chapter 5 sensitivity analysis in thesis version v41. Place it at thesis-evaluation/experiment2. It does not replace the earlier aggregation files.

## Steps

Python 3.11–3.13 is recommended. Change the working directory to the location of this README.

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
    .venv/bin/python reproduce.py
    .venv/bin/python verify.py

The calculation runs offline. It writes six CSV files to results. verify.py compares the recomputed values directly with the fixed values in expected.

## Inputs and interpretation

grouped.json holds aggregate values per theme, per sample size and per rating item. scores stores the frequency of each score from 1 to 5 for versions A, B and C, in that order. Each row of rank_counts gives the within-response mean ranks of A, B and C and how often that pattern occurs. The marginal score distributions alone cannot recover the pairing, so the joint distribution of ranks is stored separately. It contains no response IDs, no links to respondent attributes, no links across themes, no timestamps and no free text. votes is the number of Q08 votes for A, B and C.

The theme and item names are stored in Japanese because the scripts match them as values: `地図アプリの試作` (map app prototype), `開発方法の比較` (comparison of development approaches), `読みやすさ` (readability) and `記事全体の評価` (overall rating of the article).

- Q05 and Q06 use 23 participants as the main sample and are also computed with 21 each. Ties are corrected, and the Friedman tests are Holm-adjusted over the four tests for each sample size. W is Q/(2n). p is the asymptotic value with 2 degrees of freedom. exact is the upper-tail probability, covering both directions, obtained by convolving the distribution of the six possible within-person rank assignments. Duplicate assignments due to ties are counted. No random numbers are used.
- Only for Q05 of the development approach comparison, three two-sided exact sign tests excluding ties are run on the 23 participants and Holm-adjusted. Each direction is the left version minus the right version.
- Q08 uses as its main sample the votes of the 21 participants per theme whose Q08 and Q09 answers differ, and is recomputed with 23. The two themes are Holm-adjusted. The exact value is the probability, under a multinomial distribution with the three versions equally likely, that the Pearson statistic is at least the observed value. The six tests (ratings with 23 participants and votes with 21) are also adjusted together. Adjustments use unrounded values.
- descriptive holds the saved values of the descriptive summaries: the length rating in Q07, the choices in Q08 and Q09, the number of free-text entries in Q10 and Q12, and the number of people and breakdowns for each option in Q11. Options A–J of Q11 correspond to ①–⑩ in the questionnaire and are separate from the version names. "About right" means responses where Q07 is 2 for the version chosen in Q08. A respondent who chose at least one option other than ⑨ is counted as wanting additional content. Q12 is not double-counted across themes.
- private_input.py is a conversion example and the processing in List 5.2, for researchers who hold the original responses. It uses the 13-column block of each theme, with ABC for the map theme and BCA for the comparison theme. This public package cannot match individuals or re-aggregate from individual attributes.

How respondents were handled was decided after the existing aggregate results had been checked. Because the presentation order was fixed, the results cannot identify a causal effect of the article structure alone.
