#!/usr/bin/env python3
"""
xlmr_unk_check.py -- which characters make xlm-roberta-base emit <unk> in the corpus, with line numbers.
Also counts look-alike code points in Telugu (TELUGU DIGIT ZERO U+0C66 vs SIGN ANUSVARA U+0C02).

Run from the repo root:
    .venv/Scripts/python partA/xlmr_unk_check.py
Text is used exactly as stored. Requires a fast tokenizer (for character offsets).
"""

import sys
import unicodedata

from transformers import AutoTokenizer

LANGS = ["eng", "hin", "kan", "tam", "tel"]


def lines(lang):
    with open(f"partA/corpus/{lang}.txt", encoding="utf-8", newline="") as f:
        out = f.read().split("\n")
    return out[:-1] if out[-1] == "" else out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    tok = AutoTokenizer.from_pretrained("xlm-roberta-base")
    print(f"tokenizer class: {type(tok).__name__}, is_fast: {tok.is_fast}, unk: {tok.unk_token!r} id {tok.unk_token_id}\n")
    for lang in LANGS:
        found = []
        for n, s in enumerate(lines(lang), 1):
            enc = tok(s, add_special_tokens=False, return_offsets_mapping=True)
            for tid, (a, b) in zip(enc["input_ids"], enc["offset_mapping"]):
                if tid == tok.unk_token_id:
                    span = s[a:b]
                    cps = " ".join(f"U+{ord(c):04X} {unicodedata.name(c, '?')}" for c in span)
                    found.append((n, span, cps, s[max(0, a - 15):b + 15]))
        print(f"## {lang}: {len(found)} unk tokens")
        for n, span, cps, ctx in found:
            print(f"- line {n}: span {span!r} = {cps}; context: …{ctx}…")
        print()

    tel = lines("tel")
    zero = "౦"
    anus = "ం"
    z_lines = sum(zero in s for s in tel)
    print("## Telugu look-alikes")
    print(f"- U+0C66 TELUGU DIGIT ZERO: {sum(s.count(zero) for s in tel)} occurrences in {z_lines} lines")
    print(f"- U+0C02 TELUGU SIGN ANUSVARA: {sum(s.count(anus) for s in tel)} occurrences in {sum(anus in s for s in tel)} lines")


if __name__ == "__main__":
    main()
