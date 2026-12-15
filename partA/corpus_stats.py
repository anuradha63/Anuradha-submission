#!/usr/bin/env python3
"""
corpus_stats.py -- per-language statistics for the FLORES-200 devtest corpus in partA/corpus/,
plus a re-test of changes (c) remove .lower() and (d) remove NFC on this corpus with gpt2.

Run from the repo root (after partA/prep_corpus.py):
    .venv/Scripts/python partA/corpus_stats.py

Stats are computed on the lines EXACTLY as stored (no strip, no NFC, no lowercasing),
except where a column says otherwise.
"""

import os
import sys
import unicodedata

import regex

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fertility_fixed import analyze, load_tokenizer, read_lines  # noqa: E402

LANGS = ["eng", "hin", "kan", "tam", "tel"]
CORPUS = "partA/corpus/{}.txt"


def raw_lines(lang):
    with open(CORPUS.format(lang), "rb") as f:
        text = f.read().decode("utf-8")
    lines = text.split("\n")
    if lines[-1] == "":
        lines = lines[:-1]
    return lines


def stats():
    print("## Per-language stats (lines exactly as stored)\n")
    print("| lang | sentences | words (split()) | code points | graphemes (\\X) | UTF-8 bytes "
          "| double-space lines | NFC-changed lines | lines w/ leading/trailing whitespace "
          "| lines with uppercase | lines with '\"\"' |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for lang in LANGS:
        L = raw_lines(lang)
        words = sum(len(l.split()) for l in L)
        cps = sum(len(l) for l in L)
        gr = sum(len(regex.findall(r"\X", l)) for l in L)
        by = sum(len(l.encode("utf-8")) for l in L)
        dbl = sum("  " in l for l in L)
        nfc = sum(unicodedata.normalize("NFC", l) != l for l in L)
        ws = sum(l != l.strip() for l in L)
        upper = sum(l != l.lower() for l in L)
        dq = sum('""' in l for l in L)
        print(f"| {lang} | {len(L)} | {words} | {cps} | {gr} | {by} | {dbl} | {nfc} | {ws} | {upper} | {dq} |")


def nfc_detail():
    print("\n## What NFC changes (code points that differ, most common first)\n")
    for lang in LANGS:
        changes = {}
        for l in raw_lines(lang):
            n = unicodedata.normalize("NFC", l)
            if n != l:
                for c in set(l) - set(n):
                    changes[c] = changes.get(c, 0) + 1
        top = sorted(changes.items(), key=lambda kv: -kv[1])[:5]
        desc = ", ".join(f"U+{ord(c):04X} {unicodedata.name(c, '?')} (in {k} lines)" for c, k in top)
        print(f"- {lang}: {desc or 'none'}")


def retest():
    print("\n## Re-test of (c) and (d) on this corpus: gpt2, original measurement otherwise\n")
    print("(original = lowercase, split(\" \"), per-line average, code-point chars, NFC on)\n")
    enc = load_tokenizer("gpt2")
    configs = [
        ("baseline (original)", dict(nfc=True, lower=True)),
        ("(c) remove .lower()", dict(nfc=True, lower=False)),
        ("(d) remove NFC", dict(nfc=False, lower=True)),
    ]
    res = {}
    for name, cfg in configs:
        res[name] = {}
        for lang in LANGS:
            lines = read_lines(CORPUS.format(lang), nfc=cfg["nfc"])
            tok_total = sum(len(enc(l.lower() if cfg["lower"] else l)) for l in lines)
            fert, tpc = analyze(lines, enc, split="space", aggregate="per_line",
                                lower=cfg["lower"], char_unit="codepoint")
            res[name][lang] = (fert, tpc, tok_total)
    print("| config | lang | tok/word | tok/char | total tokens | ÷eng tok/word | vs baseline |")
    print("|---|---|---|---|---|---|---|")
    base = res["baseline (original)"]
    for name, _ in configs:
        for lang in LANGS:
            f, t, n = res[name][lang]
            ratio = f / res[name]["eng"][0]
            if name.startswith("baseline"):
                d = "-"
            elif (f, t, n) == base[lang]:
                d = "NO CHANGE (identical at full precision)"
            else:
                d = (f"tok/word {f - base[lang][0]:+.6f}, tok/char {t - base[lang][1]:+.6f}, "
                     f"tokens {n - base[lang][2]:+d}")
            print(f"| {name} | {lang} | {f!r} | {t!r} | {n} | {ratio:.4f} | {d} |")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    stats()
    nfc_detail()
    retest()


if __name__ == "__main__":
    main()
