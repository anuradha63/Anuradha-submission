#!/usr/bin/env python3
"""
check_alignment.py -- spot-check FLORES line alignment using digit strings.

For every English line that contains at least one digit, extract its digit strings and check
that each other language's line at the SAME index contains the same digit strings.

Run from the repo root:
    .venv/Scripts/python partA/check_alignment.py

Definitions (stated so the result can be re-derived):
  * digit string = maximal run of Unicode decimal digits (regex \\d), so native-script digits
    (Devanagari, Kannada, Tamil, Telugu) are found too.
  * each digit is mapped to ASCII with unicodedata.decimal(), digit by digit, so leading zeros are kept
    ("07" stays "07").
  * a line MATCHES if the multiset of digit strings is identical to English's (order ignored, because
    word order differs across languages).
  * numbers written as words, or reformatted (e.g. "10,000" vs "10 हज़ार"), will show up as mismatches;
    a mismatch is NOT proof of misalignment, only a line to inspect.
"""

import re
import sys
import unicodedata
from collections import Counter

LANGS = ["eng", "hin", "kan", "tam", "tel"]
CORPUS = "partA/corpus/{}.txt"
DIGITS = re.compile(r"\d+")


def lines(lang):
    with open(CORPUS.format(lang), encoding="utf-8", newline="") as f:
        out = f.read().split("\n")
    return out[:-1] if out[-1] == "" else out


def digit_strings(s):
    return Counter("".join(str(unicodedata.decimal(c)) for c in m) for m in DIGITS.findall(s))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    text = {l: lines(l) for l in LANGS}
    assert all(len(v) == 1012 for v in text.values())
    eng_idx = [i for i, s in enumerate(text["eng"]) if DIGITS.search(s)]
    print(f"English lines containing digits: {len(eng_idx)} of 1012\n")

    mismatches = {l: [] for l in LANGS[1:]}
    all_match = 0
    for i in eng_idx:
        e = digit_strings(text["eng"][i])
        ok_all = True
        for l in LANGS[1:]:
            o = digit_strings(text[l][i])
            if o != e:
                ok_all = False
                mismatches[l].append((i, e, o))
        all_match += ok_all

    print("| lang | lines matched | match rate |")
    print("|---|---|---|")
    for l in LANGS[1:]:
        m = len(eng_idx) - len(mismatches[l])
        print(f"| {l} | {m} / {len(eng_idx)} | {100 * m / len(eng_idx):.2f}% |")
    print(f"| all four at once | {all_match} / {len(eng_idx)} | {100 * all_match / len(eng_idx):.2f}% |")

    # Looser secondary check: compare the multiset of individual digits, ignoring how they are
    # grouped ("1,000" vs "1000", "1,400" vs "1400"). Still sensitive to changed or missing digits.
    print("\nSecondary (looser) check: same multiset of individual digits, grouping ignored\n")
    print("| lang | lines matched | match rate |")
    print("|---|---|---|")
    for l in LANGS[1:]:
        loose_bad = sum(1 for i, e, o in mismatches[l]
                        if Counter("".join(e.elements())) != Counter("".join(o.elements())))
        m = len(eng_idx) - loose_bad
        print(f"| {l} | {m} / {len(eng_idx)} | {100 * m / len(eng_idx):.2f}% |")

    print("\n## Mismatches (line number is 1-based; 'only in eng' / 'only in lang' are the differing digit strings)\n")
    for l in LANGS[1:]:
        print(f"\n### {l}: {len(mismatches[l])} mismatches\n")
        for i, e, o in mismatches[l]:
            only_e = sorted((e - o).elements())
            only_o = sorted((o - e).elements())
            print(f"- line {i + 1}: only in eng {only_e}; only in {l} {only_o}")
            print(f"  - eng: {text['eng'][i]}")
            print(f"  - {l}: {text[l][i]}")


if __name__ == "__main__":
    main()
