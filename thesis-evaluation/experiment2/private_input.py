"""Optional processing of private data on the researcher's own computer."""
import numpy as np
from stats24 import friedman, vote

def normalize(block, order):
    """13 columns from one theme, without attributes. Only Q05-Q09 are retained."""
    if order not in ("ABC", "BCA") or len(block) != 13:
        raise ValueError("Expected a theme in the original display order")
    def version(value):
        return order[int(value[-1]) - 1]
    return {"readability": [int(block[3*order.index(v)]) for v in "ABC"],
            "quality": [int(block[3*order.index(v)+1]) for v in "ABC"],
            "length": [block[3*order.index(v)+2] for v in "ABC"],
            "best": version(block[9]), "worst": version(block[10])}

def summarize_theme(rows):
    valid = [r for r in rows if r["best"] != r["worst"]]
    x = np.array([r["readability"] for r in rows])
    counts = [sum(r["best"] == v for r in valid) for v in "ABC"]
    return friedman(x), vote(counts)
