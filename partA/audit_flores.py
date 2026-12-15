#!/usr/bin/env python3
"""
audit_flores.py -- the A2 flaw table (changes a-f, one at a time against the ORIGINAL
fertility.py method) on the FLORES-200 devtest corpus in partA/corpus/, gpt2 tokenizer.

Run from the repo root:
    .venv/Scripts/python partA/audit_flores.py

Original method (baseline) = strip + NFC on read, lowercase, split(" "), per-line average,
code-point characters, random.seed(1337). Each row changes exactly one of these.
"""

import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fertility_fixed import analyze, load_tokenizer, read_lines  # noqa: E402

LANGS = ["eng", "hin", "kan", "tam", "tel"]
CORPUS = "partA/corpus/{}.txt"

BASE = dict(split="space", aggregate="per_line", lower=True, nfc=True,
            char_unit="codepoint", seed=True)
CHANGES = [
    ("baseline (original)", {}),
    ("(a) split(\" \") -> split()", {"split": "whitespace"}),
    ("(b) per-line avg -> total/total", {"aggregate": "total"}),
    ("(c) remove .lower()", {"lower": False}),
    ("(d) remove NFC", {"nfc": False}),
    ("(e) chars = graphemes (\\X)", {"char_unit": "grapheme"}),
    ("(f) remove random.seed(1337)", {"seed": False}),
]


def run(cfg, enc):
    random.seed(1337) if cfg["seed"] else random.seed()
    out = {}
    for lang in LANGS:
        lines = read_lines(CORPUS.format(lang), nfc=cfg["nfc"])
        out[lang] = analyze(lines, enc, split=cfg["split"], aggregate=cfg["aggregate"],
                            lower=cfg["lower"], char_unit=cfg["char_unit"])
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    enc = load_tokenizer("gpt2")
    results = {name: run({**BASE, **ch}, enc) for name, ch in CHANGES}
    base = results["baseline (original)"]

    print("## A2 flaw table on FLORES-200 devtest (gpt2)\n")
    print("Values are full precision. 'ratio' = lang tok/word / eng tok/word under the same config.\n")
    print("| change | lang | tok/word | tok/char | ratio to eng (tok/word) | ratio % vs baseline | tok/word % vs baseline |")
    print("|---|---|---|---|---|---|---|")
    for name, _ in CHANGES:
        r = results[name]
        for lang in LANGS:
            f, t = r[lang]
            ratio = f / r["eng"][0]
            bratio = base[lang][0] / base["eng"][0]
            if name.startswith("baseline"):
                d_ratio = d_f = "-"
            elif r[lang] == base[lang] and r["eng"] == base["eng"]:
                d_ratio = d_f = "NO CHANGE"
            else:
                d_ratio = f"{100 * (ratio - bratio) / bratio:+.4f}%"
                d_f = f"{100 * (f - base[lang][0]) / base[lang][0]:+.4f}%"
            print(f"| {name} | {lang} | {f!r} | {t!r} | {ratio:.6f} | {d_ratio} | {d_f} |")

    print("\n## (a) detail: word counts after the original preprocessing (strip, NFC, lowercase)\n")
    print("| lang | lines | lines with a double space | words split(\" \") | words split() | empty 'words' | % extra words |")
    print("|---|---|---|---|---|---|---|")
    for lang in LANGS:
        lines = [l.lower() for l in read_lines(CORPUS.format(lang), nfc=True)]
        ws = sum(len(l.split(" ")) for l in lines)
        ww = sum(len(l.split()) for l in lines)
        dbl = sum("  " in l for l in lines)
        print(f"| {lang} | {len(lines)} | {dbl} | {ws} | {ww} | {ws - ww} | {100 * (ws - ww) / ww:.4f}% |")


if __name__ == "__main__":
    main()
