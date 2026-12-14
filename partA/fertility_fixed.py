#!/usr/bin/env python3
"""
fertility_fixed.py -- copy of starter_kit/fertility.py with switches for auditing.

With NO switches it reproduces starter_kit/fertility.py exactly.
Each switch changes exactly ONE measurement choice so its effect can be isolated:

  --split whitespace     (a) count words with line.split() instead of line.split(" ")
  --aggregate total      (b) total tokens / total words (and total tokens / total chars)
                             instead of averaging per-line ratios
  --no-lower             (c) do not lowercase lines before tokenizing / counting
  --no-nfc               (d) do not apply Unicode NFC normalization when reading
  --char-unit grapheme   (e) count characters as grapheme clusters (regex \\X)
                             instead of Unicode code points (len(line))
  --no-seed              (f) skip the random.seed(1337) call

Usage (from repo root):
    python partA/fertility_fixed.py --corpus eng=starter_kit/corpus_sample/eng_sample.txt \\
                                    --corpus hin=starter_kit/corpus_sample/hin_sample.txt \\
                                    --tokenizer gpt2 [switches]
"""

import argparse
import random
import unicodedata


def load_tokenizer(spec: str):
    if spec.startswith("hf:"):
        from transformers import AutoTokenizer

        tok = AutoTokenizer.from_pretrained(spec[3:])
        return lambda s: tok.encode(s, add_special_tokens=False)
    else:
        import tiktoken

        enc = tiktoken.get_encoding(spec)
        return enc.encode


def read_lines(path: str, nfc: bool = True):
    lines = []
    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line:
                continue
            if nfc:  # (d) switch
                line = unicodedata.normalize("NFC", line)
            lines.append(line)
    return lines


def count_chars(line: str, unit: str) -> int:
    if unit == "grapheme":  # (e) switch
        import regex

        return len(regex.findall(r"\X", line))
    return len(line)


def count_words(line: str, split: str) -> int:
    if split == "whitespace":  # (a) switch
        return len(line.split())
    return len(line.split(" "))


def analyze(lines, encode, split="space", aggregate="per_line", lower=True,
            char_unit="codepoint"):
    """Return (fertility, tokens_per_char)."""
    per_line_fertility, per_line_tpc = [], []
    tot_tok = tot_words = tot_chars = 0
    for line in lines:
        if lower:  # (c) switch
            line = line.lower()
        n_tok = len(encode(line))
        n_words = count_words(line, split)
        n_chars = count_chars(line, char_unit)
        per_line_fertility.append(n_tok / n_words)
        per_line_tpc.append(n_tok / n_chars)
        tot_tok += n_tok
        tot_words += n_words
        tot_chars += n_chars
    if aggregate == "total":  # (b) switch
        return tot_tok / tot_words, tot_tok / tot_chars
    n = len(per_line_fertility)
    return sum(per_line_fertility) / n, sum(per_line_tpc) / n


def add_switches(ap):
    ap.add_argument("--split", choices=["space", "whitespace"], default="space")
    ap.add_argument("--aggregate", choices=["per_line", "total"], default="per_line")
    ap.add_argument("--no-lower", dest="lower", action="store_false")
    ap.add_argument("--no-nfc", dest="nfc", action="store_false")
    ap.add_argument("--char-unit", choices=["codepoint", "grapheme"], default="codepoint")
    ap.add_argument("--no-seed", dest="seed", action="store_false")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", action="append", required=True, metavar="LANG=PATH")
    ap.add_argument("--tokenizer", default="gpt2")
    add_switches(ap)
    args = ap.parse_args()

    if args.seed:  # (f) switch -- the original seeds at import time; nothing uses random
        random.seed(1337)

    encode = load_tokenizer(args.tokenizer)

    print(f"tokenizer: {args.tokenizer}")
    print(f"{'lang':<8}{'fertility (tok/word)':>22}{'tok/char':>12}")
    print("-" * 42)
    results = {}
    for spec in args.corpus:
        lang, path = spec.split("=", 1)
        lines = read_lines(path, nfc=args.nfc)
        fert, tpc = analyze(lines, encode, split=args.split, aggregate=args.aggregate,
                            lower=args.lower, char_unit=args.char_unit)
        results[lang] = (fert, tpc)
        print(f"{lang:<8}{fert:>22.2f}{tpc:>12.3f}")

    if len(results) >= 2:
        langs = list(results)
        base = langs[0]
        print()
        for lang in langs[1:]:
            ratio = results[lang][0] / results[base][0]
            print(f"{lang} is {ratio:.2f}x the fertility of {base} "
                  f"({'worse' if ratio > 1 else 'better'} tokenization)")


if __name__ == "__main__":
    main()
