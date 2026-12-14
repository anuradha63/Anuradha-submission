#!/usr/bin/env python3
"""
per_line_breakdown.py -- per-line tokens, words and tok/word for the baseline
(full samples) and (g) matched pairs, using the ORIGINAL measurement choices
(lowercase, split(" "), per-line average) and gpt2.

Run from the repo root:
    .venv/Scripts/python partA/per_line_breakdown.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fertility_fixed import count_words, load_tokenizer, read_lines  # noqa: E402

SETS = {
    "baseline (full samples)": {
        "eng": "starter_kit/corpus_sample/eng_sample.txt",
        "hin": "starter_kit/corpus_sample/hin_sample.txt",
    },
    "(g) matched pairs": {
        "eng": "partA/corpus_matched/eng_matched.txt",
        "hin": "partA/corpus_matched/hin_matched.txt",
    },
}


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # Windows console defaults to cp1252
    encode = load_tokenizer("gpt2")
    for set_name, files in SETS.items():
        print(f"\n### {set_name}\n")
        for lang, path in files.items():
            print(f"{lang}:")
            print("| line | tokens | words (split(\" \")) | tok/word | text |")
            print("|---|---|---|---|---|")
            ratios = []
            for i, line in enumerate(read_lines(path), 1):
                low = line.lower()
                t, w = len(encode(low)), count_words(low, "space")
                ratios.append(t / w)
                print(f"| {i} | {t} | {w} | {t / w:.4f} | {line} |")
            print(f"\nmean of per-line tok/word = sum({len(ratios)} ratios) / {len(ratios)} "
                  f"= {sum(ratios):.4f} / {len(ratios)} = {sum(ratios) / len(ratios)!r}\n")


if __name__ == "__main__":
    main()
