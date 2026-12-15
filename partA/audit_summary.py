#!/usr/bin/env python3
"""
audit_summary.py -- every before/after number quoted in partA/AUDIT.md and partA/memo.md, in one place.

Run from the repo root:
    .venv/Scripts/python partA/audit_summary.py                # all findings + memo numbers
    .venv/Scripts/python partA/audit_summary.py --finding c    # one finding (a..g), or 'memo'

"before" = the original fertility.py method; "after" = that ONE thing changed (a-f), or the data changed (g).
Ratios are hin/eng (toy) and lang/eng (FLORES), for tok/word (the report's 5.89x) and tok/char (the report's 7.0x).
Toy = starter_kit/corpus_sample (10 lines each, eng+hin only). FLORES = partA/corpus (1012 parallel lines, 5 languages).
gpt2 tokenizer throughout, except the memo section.
"""

import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audit_flaws as toy  # noqa: E402
import audit_flores as flo  # noqa: E402
from fertility_fixed import load_tokenizer  # noqa: E402

CHANGES = {
    "a": {"split": "whitespace"},
    "b": {"aggregate": "total"},
    "c": {"lower": False},
    "d": {"nfc": False},
    "e": {"char_unit": "grapheme"},
    "f": {"seed": False},
}
INDIC = ["hin", "kan", "tam", "tel"]


def ratios(res, lang):
    return res[lang][0] / res["eng"][0], res[lang][1] / res["eng"][1]


def fmt(before, after):
    pct = 100 * (after - before) / before
    word = "NO CHANGE" if after == before else ("up" if after > before else "down")
    return f"{before:.4f} -> {after:.4f} ({pct:+.4f}%, {word})"


def finding(key, enc, cache):
    print(f"\n## ({key})\n")
    if key in CHANGES:
        tb, ta = cache["toy_base"], toy.run({**toy.BASE, **CHANGES[key]}, enc)
        fb, fa = cache["flo_base"], flo.run({**flo.BASE, **CHANGES[key]}, enc)
        b_w, b_c = ratios(tb, "hin")
        a_w, a_c = ratios(ta, "hin")
        print(f"- toy hin/eng tok/word: {fmt(b_w, a_w)}")
        print(f"- toy hin/eng tok/char: {fmt(b_c, a_c)}")
        for lang in INDIC:
            b_w, b_c = ratios(fb, lang)
            a_w, a_c = ratios(fa, lang)
            print(f"- FLORES {lang}/eng tok/word: {fmt(b_w, a_w)}")
            print(f"- FLORES {lang}/eng tok/char: {fmt(b_c, a_c)}")
    elif key == "g":
        tb = cache["toy_base"]
        tm = toy.run({**toy.BASE, "corpus": toy.MATCHED}, enc)
        fb = cache["flo_base"]
        b_w, b_c = ratios(tb, "hin")
        m_w, m_c = ratios(tm, "hin")
        f_w, f_c = ratios(fb, "hin")
        print("original method throughout; only the DATA changes")
        print(f"- hin/eng tok/word: toy 10 lines {b_w:.4f} -> toy 4 matched pairs {m_w:.4f} -> FLORES 1012 parallel {f_w:.4f}")
        print(f"- hin/eng tok/char: toy 10 lines {b_c:.4f} -> toy 4 matched pairs {m_c:.4f} -> FLORES 1012 parallel {f_c:.4f}")
        for lang in INDIC[1:]:
            w, c = ratios(fb, lang)
            print(f"- FLORES {lang}/eng (original method): tok/word {w:.4f}, tok/char {c:.4f}")


def memo(enc_gpt2):
    print("\n## memo numbers\n")
    import tiktoken
    cl = tiktoken.get_encoding("cl100k_base").encode
    text = {l: open(f"partA/corpus/{l}.txt", encoding="utf-8", newline="").read().split("\n")[:-1]
            for l in ["eng"] + INDIC}
    tot = {name: {l: sum(len(e(s)) for s in text[l]) for l in text} for name, e in (("gpt2", enc_gpt2), ("cl100k_base", cl))}
    for l in INDIC:
        g = tot["gpt2"][l] / tot["gpt2"]["eng"]
        c = tot["cl100k_base"][l] / tot["cl100k_base"]["eng"]
        print(f"- {l}: tokens/sentence ratio gpt2 {g:.4f}, cl100k {c:.4f}, cl100k as fraction of gpt2 {c / g:.4f}")
    spec = open("starter_kit/bench/model_spec.md", encoding="utf-8").read()

    def val(name):
        return int(re.search(rf"\|\s*{name}\s*\|\s*(\d+)", spec).group(1))
    layers, kv_heads, head_dim = val("layers"), val(r"KV heads \(GQA\)"), val("head_dim")
    kv_bytes = 2 * layers * kv_heads * head_dim * 2  # K and V, fp16 = 2 bytes
    print(f"- KV cache per token (model_spec.md): 2 (K,V) x {layers} layers x {kv_heads} KV heads x {head_dim} head_dim "
          f"x 2 bytes (fp16) = {kv_bytes} bytes")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--finding", choices=list("abcdefg") + ["memo"])
    args = ap.parse_args()
    enc = load_tokenizer("gpt2")
    cache = {"toy_base": toy.run(dict(toy.BASE), enc), "flo_base": flo.run(dict(flo.BASE), enc)}
    keys = [args.finding] if args.finding else list("abcdefg") + ["memo"]
    for k in keys:
        memo(enc) if k == "memo" else finding(k, enc, cache)


if __name__ == "__main__":
    main()
