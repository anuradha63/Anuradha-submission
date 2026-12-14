#!/usr/bin/env python3
"""
sum_check.py -- compare the SUM of the individual % changes in the hin/eng ratio
for fixes a, b, c, e against the % change when all four are applied together.

Run from the repo root:
    .venv/Scripts/python partA/sum_check.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audit_flaws import BASE, JUSTIFIED, load_tokenizer, run  # noqa: E402

PARTS = {
    "a": {"split": "whitespace"},
    "b": {"aggregate": "total"},
    "c": {"lower": False},
    "e": {"char_unit": "grapheme"},
}


def main():
    enc = load_tokenizer("gpt2")

    def ratio(change):
        res = run({**BASE, **change}, enc)
        return res["hin"][0] / res["eng"][0]

    base = ratio({})
    print(f"baseline ratio {base!r}")
    total = 0.0
    for name, change in PARTS.items():
        r = ratio(change)
        pct = 100 * (r - base) / base
        total += pct
        print(f"({name}) ratio {r!r}  change {pct:+.4f}%")
    print(f"SUM of individual % changes = {total:+.4f}%")
    comb = ratio(JUSTIFIED)
    print(f"combined a+b+c+e ratio {comb!r}  change {100 * (comb - base) / base:+.4f}%")


if __name__ == "__main__":
    main()
