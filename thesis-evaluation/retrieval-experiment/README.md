# Section 5.5: Comparison by external-source conditions

This experiment uses the [backend](https://github.com/jacksen-ng/tech-content-web/tree/1c2f3f740fe5af193ff46cab0d14d8b8e77eca9d/backend) as it was at the time of the experiment. Compared with the scripts used in the experiment, the public version changes only the paths to the backend and the private inputs, where settings are loaded from, and the guidance shown when inputs are missing.

See brief.json for the shared topic, target readers and outline. T1 uses saved sources only, T2 uses no dynamic retrieval, and T3 combines saved sources with web search. T1–T3 is the order in which the outputs were saved; the order is not fixed on rerun. The tool descriptions shared by all conditions are also included in T2.

## Checking the saved records

Place the private research records as described in the parent directory's README. Run the following from this directory.

    python verify.py

Using only the standard library, it checks the hashes of the original target files, the common part of the request contents, excerpts of the technical statements, differences before and after generation, token counts, and the counts of judgments on the operating instructions. It does not re-check the official sources. The three article bodies contain 10, 11 and 9 technical statements, respectively, and one check of a linked page in T3 is handled separately. The checks apply only to the original records and cannot be used on newly generated output.

## Title search and generation procedure

By default the backend at the repository root is used. To use another checkout, set the environment variable THESIS_BACKEND to the absolute path of that backend. Saved indexes go in snapshot.

    python -m pip install -r requirements.txt
    python check_titles.py

This writes the results for each search term, including the title search in Table 5.18, to results. It distinguishes all 873 items from the 583 items left after keeping at most the first 200 per provider. A title search alone cannot tell whether the article body contains the target term.

- pilot.py --check reads the public sources over the network and checks them against the saved body hashes. It does not call the generation API or run a real web search.
- pilot.py --live is a paid experiment that uses external services. It needs the environment variables OPENAI_API_KEY and SERPER_API_KEY and the model setting used in the experiment. It asks for confirmation before running. It may send one Serper search and up to 11 model requests.
- To use a settings file, point PHASE20C_ENV to a file outside the repository. The output contains the request contents and the generated results, so do not publish output.

Because saved sources can change, model availability can change and generation varies, identical results are not guaranteed on rerun. The judgment criteria were set after reading the final drafts. With one topic and one article per condition, the results are not treated as showing that a source condition improves accuracy.
