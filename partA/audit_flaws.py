#!/usr/bin/env python3
"""
audit_flaws.py -- run the baseline fertility measurement, then each single change
on its own, against the sample corpora with the gpt2 tokenizer.

Run from the repo root:
    .venv/Scripts/python partA/audit_flaws.py

Every row changes exactly ONE thing relative to the baseline (except the final
"all justified fixes" rows). Numbers are compared at full float precision; the
table shows them rounded.
"""

import os
import random
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fertility_fixed import analyze, load_tokenizer, read_lines  # noqa: E402

FULL = {
    "eng": "starter_kit/corpus_sample/eng_sample.txt",
    "hin": "starter_kit/corpus_sample/hin_sample.txt",
}
MATCHED = {
    "eng": "partA/corpus_matched/eng_matched.txt",
    "hin": "partA/corpus_matched/hin_matched.txt",
}

BASE = dict(split="space", aggregate="per_line", lower=True, nfc=True,
            char_unit="codepoint", seed=True, corpus=FULL)

SINGLE_CHANGES = [
    ("baseline (original behaviour)", {}),
    ("(a) split(\" \") -> split()", {"split": "whitespace"}),
    ("(b) per-line avg -> total/total", {"aggregate": "total"}),
    ("(c) remove .lower()", {"lower": False}),
    ("(d) remove NFC normalization", {"nfc": False}),
    ("(e) chars = grapheme clusters (\\X)", {"char_unit": "grapheme"}),
    ("(f) remove random.seed(1337)", {"seed": False}),
    ("(g) matched sentence pairs only", {"corpus": MATCHED}),
]

# Filled in from the single-change results above; see NOTEBOOK.md Experiment 4
# for why each is (or is not) included.
JUSTIFIED = {"split": "whitespace", "aggregate": "total", "lower": False,
             "char_unit": "grapheme"}

FINAL_ROWS = [
    ("ALL justified fixes (a+b+c+e), full corpora", JUSTIFIED),
    ("ALL justified fixes (a+b+c+e) + (g) matched", {**JUSTIFIED, "corpus": MATCHED}),
]


def run(cfg, encode):
    if cfg["seed"]:
        random.seed(1337)
    else:
        random.seed()  # seed from OS entropy -- i.e. "no fixed seed"
    out = {}
    for lang, path in cfg["corpus"].items():
        lines = read_lines(path, nfc=cfg["nfc"])
        out[lang] = analyze(lines, encode, split=cfg["split"], aggregate=cfg["aggregate"],
                            lower=cfg["lower"], char_unit=cfg["char_unit"])
    return out


def describe(res, base):
    vals = [res["eng"][0], res["hin"][0], res["eng"][1], res["hin"][1]]
    bvals = [base["eng"][0], base["hin"][0], base["eng"][1], base["hin"][1]]
    if vals == bvals:
        return "NO CHANGE (identical at full precision)"
    names = ["eng t/w", "hin t/w", "eng t/c", "hin t/c"]
    moved = [f"{n} {v - b:+.3f}" for n, v, b in zip(names, vals, bvals) if v != b]
    r, br = res["hin"][0] / res["eng"][0], base["hin"][0] / base["eng"][0]
    ratio = ("ratio unchanged" if r == br
             else f"ratio {br:.2f}->{r:.2f} ({r - br:+.2f}, {100 * (r - br) / br:+.1f}%)")
    return f"{ratio}; " + ", ".join(moved)


def diagnostics(encode):
    print("\n## Diagnostics (why each change does or does not move the numbers)\n")
    import regex
    for lang, path in FULL.items():
        raw = [l.strip() for l in open(path, encoding="utf-8") if l.strip()]
        nfc_changed = sum(unicodedata.normalize("NFC", l) != l for l in raw)
        upper = sum(l != l.lower() for l in raw)
        empty_words = sum(l.lower().split(" ").count("") for l in raw)
        cp = sum(len(l) for l in raw)
        gr = sum(len(regex.findall(r"\X", l)) for l in raw)
        lens = [len(encode(l.lower())) for l in raw]
        print(f"- {lang}: {len(raw)} lines; lines changed by NFC: {nfc_changed}; "
              f"lines containing uppercase: {upper}; empty 'words' from split(\" \"): {empty_words}; "
              f"code points: {cp}, grapheme clusters: {gr}; tokens per line (lowercased): {lens}")
    src = open("starter_kit/fertility.py", encoding="utf-8").read()
    uses = [l.strip() for l in src.splitlines() if "random" in l]
    print(f"- lines mentioning 'random' in starter_kit/fertility.py: {uses}")


def main():
    encode = load_tokenizer("gpt2")
    rows = []
    base_res = None
    for name, change in SINGLE_CHANGES + FINAL_ROWS:
        cfg = {**BASE, **change}
        res = run(cfg, encode)
        if base_res is None:
            base_res = res
        rows.append((name, res))

    print("| change | eng tok/word | hin tok/word | eng tok/char | hin tok/char | hin/eng ratio | change vs baseline |")
    print("|---|---|---|---|---|---|---|")
    for name, res in rows:
        e, h = res["eng"], res["hin"]
        d = "-" if name.startswith("baseline") else describe(res, base_res)
        print(f"| {name} | {e[0]:.3f} | {h[0]:.3f} | {e[1]:.3f} | {h[1]:.3f} | "
              f"{h[0] / e[0]:.2f}x | {d} |")
    diagnostics(encode)


if __name__ == "__main__":
    main()
