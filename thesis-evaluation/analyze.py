"""Reproduce the evaluation summaries from the de-identified CSV files."""
import csv
import json
from collections import Counter
from pathlib import Path
from statistics import mean, stdev

from scipy.stats import chisquare, ttest_rel

ROOT = Path(__file__).resolve().parent / "data"
METRICS = ("readability", "try", "quality", "comprehension")
METHODS = ("system", "gpt")
ASSIGNMENT = {"A": ("system", "gpt", "system"), "B": ("gpt", "system", "gpt")}
CORRECT = ((2, 3), (2, 3), (1, 2))
VERSIONS = "ABC"


def read_csv(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def counts(values, categories):
    frequency = Counter(values)
    return {key: frequency[key] for key in categories}


def article_records(responses):
    records = []
    for row in responses:
        for number, method in enumerate(ASSIGNMENT[row["group"]], 1):
            prefix = f"a{number}_"
            first, second = CORRECT[number - 1]
            comprehension = int(row[prefix + "q1"] == str(first))
            comprehension += int(row[prefix + "q2"] == str(second))
            records.append({
                "id": row["id"],
                "article": number,
                "method": method,
                "reading_habit": "never" if row["reading_frequency"] == "5" else "reads",
                "read": row[prefix + "read"],
                "comment": int(row[prefix + "comment"]),
                "readability": int(row[prefix + "readability"]),
                "try": int(row[prefix + "try"]),
                "quality": int(row[prefix + "quality"]),
                "comprehension": comprehension,
                "best": int(row["best_article"]) == number,
            })
    return records


def describe_first(records):
    return {
        method: {
            "article_ratings": len(group),
            "participants": len({item["id"] for item in group}),
            "means": {key: mean(item[key] for item in group) for key in METRICS},
            "best_votes": sum(item["best"] for item in group),
            "reading_completion": counts((item["read"] for item in group), "123"),
            "article_comments": sum(item["comment"] for item in group),
        }
        for method in METHODS
        if (group := [item for item in records if item["method"] == method])
    }


def paired_tests(records, ids):
    results = {}
    for key in METRICS:
        averages = {method: [] for method in METHODS}
        for item_id in ids:
            for method in METHODS:
                scores = [r[key] for r in records
                          if r["id"] == item_id and r["method"] == method]
                averages[method].append(mean(scores))
        test = ttest_rel(averages["system"], averages["gpt"])
        results[key] = {
            "pairs": len(ids),
            "means": {m: mean(averages[m]) for m in METHODS},
            "sample_sd": {m: stdev(averages[m]) for m in METHODS},
            "mean_difference": mean(a - b for a, b in
                                    zip(*averages.values(), strict=True)),
            "t": float(test.statistic),
            "df": len(ids) - 1,
            "p": float(test.pvalue),
        }
    return results


def completed_reading_analysis(records):
    """Use Q04 = 1 for each article. Pair only readers with both conditions."""
    completed = [r for r in records if r["read"] == "1"]
    by_condition = {
        m: [r for r in completed if r["method"] == m] for m in METHODS
    }
    readers = {m: {r["id"] for r in group} for m, group in by_condition.items()}
    paired_ids = sorted(set.intersection(*readers.values()))
    return {
        "reading_status_all": counts((r["read"] for r in records), "123"),
        "ratings": len(completed),
        "participants": len(set.union(*readers.values())),
        "article_level": {
            m: {
                "ratings": len(group),
                "participants": len(readers[m]),
                "means": {key: mean(r[key] for r in group) for key in METRICS},
            } for m, group in by_condition.items()
        },
        "paired_participants": len(paired_ids),
        "paired_ratings": sum(r["id"] in paired_ids for r in completed),
        "paired_tests": paired_tests(completed, paired_ids),
    }


def experiment_one(responses):
    records = article_records(responses)
    return {
        "responses": len(responses),
        "group_sizes": counts((r["group"] for r in responses), "AB"),
        "group_with_reading_habit": counts(
            (r["group"] for r in responses if r["reading_frequency"] != "5"), "AB"
        ),
        "overall": describe_first(records),
        "completed_reading": completed_reading_analysis(records),
        "themes": {n: describe_first([r for r in records if r["article"] == n]) for n in (1, 2, 3)},
        "reading_habits": {
            habit: describe_first([r for r in records if r["reading_habit"] == habit])
            for habit in ("reads", "never")
        },
        "best_reasons": sum(int(row["best_reason"]) for row in responses),
        "group_b_article_2_trust": mean(
            int(row["article_2_trust"]) for row in responses if row["group"] == "B"
        ),
        "paired_tests": paired_tests(records, [row["id"] for row in responses]),
    }


def summarize_theme(responses):
    best = counts((r["best"] for r in responses), VERSIONS)
    worst = counts((r["worst"] for r in responses), VERSIONS)
    test = chisquare(list(best.values()), [len(responses) / 3] * 3)
    c_too_long = sum(r["C_length"] == "3" for r in responses)
    return {
        "responses": len(responses),
        "versions": {
            version: {
                key: mean(int(r[f"{version}_{key}"]) for r in responses)
                for key in ("readability", "quality")
            }
            for version in VERSIONS
        },
        "c_too_long": c_too_long,
        "best": best,
        "worst": worst,
        "test": {"chi_square": float(test.statistic), "df": 2, "p": float(test.pvalue)},
    }


def main():
    first = read_csv("experiment1.csv")
    result = {
        "experiment1": experiment_one(first),
        "experiment2": {
            "themes": {
                n: summarize_theme(read_csv(f"experiment2-theme{n}.csv"))
                for n in (1, 2)
            },
        },
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
