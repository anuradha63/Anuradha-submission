#!/usr/bin/env python3
"""
tokenizer_compare.py -- run the CORRECTED measurement (fixes a+b+c+e from
Experiment 4: split(), total/total, no lowercasing, grapheme characters; NFC kept)
on the sample corpora for several tokenizers, and add byte-level measurements.

Run from the repo root:
    .venv/Scripts/python partA/tokenizer_compare.py
    .venv/Scripts/python partA/tokenizer_compare.py --tokenizer gpt2 --tokenizer hf:xlm-roberta-base

Note: hf:* tokenizers are downloaded to the HuggingFace cache in the user's home
directory (outside the repo) on first use.
"""

import argparse
import os
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fertility_fixed import analyze, count_chars, count_words, load_tokenizer, read_lines  # noqa: E402

CORPORA = {
    "eng": "starter_kit/corpus_sample/eng_sample.txt",
    "hin": "starter_kit/corpus_sample/hin_sample.txt",
}
CORRECTED = dict(split="whitespace", aggregate="total", lower=False, char_unit="grapheme")


def unk_count(spec, lines):
    """Number of unknown-token ids (HF tokenizers only); None if not applicable."""
    if not spec.startswith("hf:"):
        return None
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(spec[3:])
    if tok.unk_token_id is None:
        return None
    return sum(tok.encode(l, add_special_tokens=False).count(tok.unk_token_id) for l in lines)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--tokenizer", action="append")
    args = ap.parse_args()
    specs = args.tokenizer or ["gpt2", "hf:xlm-roberta-base"]

    import regex
    print(f"python unicodedata (used for NFC): Unicode {unicodedata.unidata_version}")
    print(f"regex module (used for \\X graphemes): {regex.__version__}")

    # --- Corpus properties (tokenizer-independent) ---
    print("\n## Corpus size (NFC, stripped, not lowercased; newlines excluded)\n")
    print("| lang | lines | words (split()) | code points | graphemes | UTF-8 bytes | bytes/code point | bytes/grapheme |")
    print("|---|---|---|---|---|---|---|---|")
    data = {}
    for lang, path in CORPORA.items():
        lines = read_lines(path)
        w = sum(count_words(l, "whitespace") for l in lines)
        cp = sum(count_chars(l, "codepoint") for l in lines)
        gr = sum(count_chars(l, "grapheme") for l in lines)
        by = sum(len(l.encode("utf-8")) for l in lines)
        data[lang] = (lines, w, cp, gr, by)
        print(f"| {lang} | {len(lines)} | {w} | {cp} | {gr} | {by} | {by / cp:.4f} | {by / gr:.4f} |")

    # --- Per tokenizer ---
    print("\n## Corrected measurement per tokenizer\n")
    print("| tokenizer | lang | tokens | tok/word | tok/grapheme | tok/byte | unk tokens |")
    print("|---|---|---|---|---|---|---|")
    ratios = {}
    for spec in specs:
        encode = load_tokenizer(spec)
        res = {}
        for lang, (lines, w, cp, gr, by) in data.items():
            t = sum(len(encode(l)) for l in lines)
            fert, tpc = analyze(lines, encode, **CORRECTED)
            # cross-check: analyze() with total aggregation must equal our own totals
            assert abs(fert - t / w) < 1e-12 and abs(tpc - t / gr) < 1e-12
            res[lang] = (t / w, t / gr, t / by)
            print(f"| {spec} | {lang} | {t} | {t / w:.3f} | {t / gr:.3f} | {t / by:.4f} | {unk_count(spec, lines)} |")
        ratios[spec] = res

    print("\n## hin / eng ratios\n")
    print("| tokenizer | tok/word ratio | tok/grapheme ratio | tok/byte ratio |")
    print("|---|---|---|---|")
    for spec, res in ratios.items():
        e, h = res["eng"], res["hin"]
        print(f"| {spec} | {h[0] / e[0]:.2f}x | {h[1] / e[1]:.2f}x | {h[2] / e[2]:.2f}x |")


if __name__ == "__main__":
    main()
