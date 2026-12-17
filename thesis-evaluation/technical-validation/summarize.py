"""Recount the published labels and totals. Does not assess technical correctness."""
from collections import Counter
from pathlib import Path
import json

def summarize(data):
    counts = Counter(data["table_5_16"])
    keys = ["一致", "一部一致", "不一致", "確認不能", "対象外"]
    if len(data["table_5_16"]) != 18 or set(counts).difference(keys):
        raise ValueError("Expected 18 coded items from table 5.16")
    result = {"5.16": {name: counts[name] for name in keys}}
    for key, condition in (("T1","r2"), ("T2","none"), ("T3","r2_web")):
        row = data["pilot"][key]
        steps = Counter(row["steps"].values())
        total = row["input_tokens"] + row["output_tokens"]
        if (row["condition"] != condition or total != row["total_tokens"]
                or set(steps).difference(["十分", "一部", "欠落"]) or sum(steps.values()) != 6):
            raise ValueError(f"Unexpected condition, total or step labels: {key}")
        result[key] = {"condition":condition, "steps":dict(steps),
                       "tokens":total, "links":row["links"], "body_chars":row["body_chars"]}
    return result

if __name__ == "__main__":
    data = json.loads(Path(__file__).with_name("published_counts.json").read_text(encoding="utf-8"))
    print(json.dumps(summarize(data), ensure_ascii=False, indent=2))
