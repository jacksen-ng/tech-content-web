# Checking technical statements and operations

## Section 5.3: Map app prototype

Use the input example from the map app article in Google AI Studio's Build. Versions A and B share the same body text and input example, so they form one condition, and version C is a separate condition. Record the settings requested on first run and whether additional instructions were given. For the former, check that the map displays and that a search for Kyoto Station works; for the latter, check a search for cafes near Tokyo Station, selecting a candidate, and showing the shop details. Keep the author's own run separate from the other browser trial used for the thesis figures. The accuracy of shop information and whether a reader could complete the task alone were not tested. This procedure is done by hand on screen, not as an automated test.

## Section 5.4: Checking technical statements against sources

The targets are the 18 main technical statements from the 12 articles in the reader experiments, with duplicates within the same theme merged. Sources cited in the articles were kept separate from the providers' official documentation, and the results of a first-pass check using ChatGPT were organized as follows. The labels are kept in Japanese because they are the values stored in published_counts.json.

- `一致` (match): the documentation describes a feature or operation that covers what is stated.
- `一部一致` (partial match): the feature exists, but the conditions of use or settings are not qualified enough.
- `不一致` (mismatch): the statement clearly contradicts the official documentation.
- `確認不能` (cannot be confirmed): the documentation alone is not enough to judge the specific behavior.
- `対象外` (out of scope): advice, hypothetical examples and similar content that is not fact-checked.

## Section 5.5: Source reference conditions

Six steps were distinguished: `利用前提` (prerequisites), `導入` (installation), `起動` (launch), `認証` (authentication), `初回質問` (first question) and `応答確認` (checking the response). A step was judged `十分` (sufficient) if all the cues in Table 5.19 were present, `一部` (partial) if only some were, and `欠落` (missing) if there was no explanation. This is a separate evaluation from whether each technical statement matches the sources. It is a preliminary comparison with one topic and one article per condition.

published_counts.json is an excerpt of the judgment labels and aggregate values. summarize.py is a re-aggregation script added for publication; it does not automatically verify the content of the original sources, whether the judgments were appropriate, or how the map app behaves.
