#!/usr/bin/env python3
"""
strip_sensitivity.py -- effect of trimming leading/trailing whitespace (str.strip()) on the
tokens-per-sentence ratio to English, for gpt2, cl100k_base and xlm-roberta-base.

Run from the repo root:
    .venv/Scripts/python partA/strip_sensitivity.py
Everything else as in corrected_analysis.py: text as stored, no NFC, no lowercasing, totals,
HF add_special_tokens=False. Only the strip() is toggled.
"""

import sys

LANGS = ["eng", "hin", "kan", "tam", "tel"]
TOKENIZERS = ["gpt2", "cl100k_base", "hf:xlm-roberta-base"]


def lines(lang):
    with open(f"partA/corpus/{lang}.txt", encoding="utf-8", newline="") as f:
        out = f.read().split("\n")
    return out[:-1] if out[-1] == "" else out


def load(spec):
    if spec.startswith("hf:"):
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained(spec[3:])
        return lambda s: tok.encode(s, add_special_tokens=False)
    import tiktoken
    return tiktoken.get_encoding(spec).encode


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    text = {l: lines(l) for l in LANGS}
    changed = {l: sum(s != s.strip() for s in text[l]) for l in LANGS}
    print("lines changed by strip(): " + ", ".join(f"{l} {changed[l]}" for l in LANGS) + "\n")
    print("| tokenizer | lang | tokens as stored | tokens stripped | change | ratio to eng as stored | ratio stripped | ratio change |")
    print("|---|---|---|---|---|---|---|---|")
    for spec in TOKENIZERS:
        enc = load(spec)
        raw = {l: sum(len(enc(s)) for s in text[l]) for l in LANGS}
        st = {l: sum(len(enc(s.strip())) for s in text[l]) for l in LANGS}
        for l in LANGS[1:]:
            r0, r1 = raw[l] / raw["eng"], st[l] / st["eng"]
            print(f"| {spec} | {l} | {raw[l]} | {st[l]} | {st[l] - raw[l]:+d} | {r0:.4f} | {r1:.4f} | "
                  f"{100 * (r1 - r0) / r0:+.4f}% |")
        print(f"| {spec} | eng | {raw['eng']} | {st['eng']} | {st['eng'] - raw['eng']:+d} | 1 | 1 | - |")


if __name__ == "__main__":
    main()
