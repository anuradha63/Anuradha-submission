#!/usr/bin/env python3
"""
corrected_analysis.py -- corrected tokenizer cost measurement on the FLORES-200 devtest
parallel corpus (partA/corpus/, 1012 sentences x 5 languages).

Run from the repo root:
    .venv/Scripts/python partA/corrected_analysis.py

Method (fixed, stated once):
  * Text exactly as stored: no strip, no NFC, no lowercasing. Only the final newline of each line is removed.
  * Totals: metric = total tokens / total units over all 1012 sentences (not an average of per-line ratios).
  * Units: sentence; word = str.split() (any whitespace run); grapheme = regex \\X; UTF-8 byte.
  * HF tokenizers: encode(..., add_special_tokens=False).
Uncertainty:
  * Paired bootstrap over sentences: 1000 resamples of 1012 sentence indices with replacement, numpy
    default_rng(SEED). The SAME index sets are used for every language and tokenizer, so the
    sentence pairing is preserved. Statistic per resample: sum(tokens_lang[idx]) / sum(tokens_eng[idx]).
    95% interval = 2.5th and 97.5th percentiles (numpy.percentile, default linear interpolation).
  * Per-sentence ratio r_i = tokens_lang[i] / tokens_eng[i]: median, 10th and 90th percentile.
Sensitivity:
  * Tamil and Telugu: collapse every run of 2+ ASCII double quotes to one ("{2,} -> "), in memory only.
"""

import os
import re
import sys

import numpy as np
import regex

LANGS = ["eng", "hin", "kan", "tam", "tel"]
CORPUS = "partA/corpus/{}.txt"
TOKENIZERS = ["gpt2", "hf:xlm-roberta-base", "cl100k_base"]
SEED = 1337
N_BOOT = 1000
QUOTE_RUN = re.compile(r'"{2,}')


def read_stored(lang):
    with open(CORPUS.format(lang), "rb") as f:
        text = f.read().decode("utf-8")
    lines = text.split("\n")
    if lines[-1] == "":
        lines = lines[:-1]
    assert len(lines) == 1012, (lang, len(lines))
    return lines


def load(spec):
    """Return (encode_fn, unk_id or None)."""
    if spec.startswith("hf:"):
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained(spec[3:])
        return (lambda s: tok.encode(s, add_special_tokens=False)), tok.unk_token_id
    import tiktoken
    enc = tiktoken.get_encoding(spec)
    return enc.encode, None


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    text = {l: read_stored(l) for l in LANGS}
    units = {}
    for l in LANGS:
        units[l] = {
            "sentence": len(text[l]),
            "word": sum(len(s.split()) for s in text[l]),
            "grapheme": sum(len(regex.findall(r"\X", s)) for s in text[l]),
            "byte": sum(len(s.encode("utf-8")) for s in text[l]),
        }
    denoms = ["sentence", "word", "grapheme", "byte"]

    print("# Corrected analysis on FLORES-200 devtest\n")
    print("## Units (same for every tokenizer)\n")
    print("| lang | sentences | words | graphemes | UTF-8 bytes |")
    print("|---|---|---|---|---|")
    for l in LANGS:
        u = units[l]
        print(f"| {l} | {u['sentence']} | {u['word']} | {u['grapheme']} | {u['byte']} |")

    rng = np.random.default_rng(SEED)
    boot_idx = rng.integers(0, 1012, size=(N_BOOT, 1012))  # shared by all languages/tokenizers

    per_sent = {}
    for spec in TOKENIZERS:
        try:
            enc, unk = load(spec)
        except Exception as e:  # report and skip, never silently
            print(f"\n## {spec}: SKIPPED -- could not load: {type(e).__name__}: {e}\n")
            continue
        per_sent[spec] = {l: np.array([len(enc(s)) for s in text[l]]) for l in LANGS}
        T = per_sent[spec]

        print(f"\n## {spec}\n")
        print("| lang | total tokens | tok/sentence | tok/word | tok/grapheme | tok/byte | unk tokens |")
        print("|---|---|---|---|---|---|---|")
        for l in LANGS:
            tot = int(T[l].sum())
            unk_n = "n/a" if unk is None else sum(enc(s).count(unk) for s in text[l])
            vals = [tot / units[l][d] for d in denoms]
            print(f"| {l} | {tot} | " + " | ".join(f"{v:.6f}" for v in vals) + f" | {unk_n} |")

        print(f"\n### {spec}: ratio to English, per denominator (lang metric / eng metric)\n")
        print("| lang | per sentence (= total-token ratio) | per word | per grapheme | per byte |")
        print("|---|---|---|---|---|")
        for l in LANGS[1:]:
            r = [(T[l].sum() / units[l][d]) / (T["eng"].sum() / units["eng"][d]) for d in denoms]
            print(f"| {l} | " + " | ".join(f"{x:.4f}" for x in r) + " |")

        print(f"\n### {spec}: uncertainty of the tokens-per-sentence ratio to English\n")
        print(f"Paired bootstrap, {N_BOOT} resamples, seed {SEED}; per-sentence ratio = tokens_lang[i]/tokens_eng[i].\n")
        print("| lang | point estimate | 95% bootstrap interval | per-sentence median | p10 | p90 |")
        print("|---|---|---|---|---|---|")
        e_boot = T["eng"][boot_idx].sum(axis=1)
        for l in LANGS[1:]:
            point = T[l].sum() / T["eng"].sum()
            boot = T[l][boot_idx].sum(axis=1) / e_boot
            lo, hi = np.percentile(boot, [2.5, 97.5])
            ps = T[l] / T["eng"]
            p10, med, p90 = np.percentile(ps, [10, 50, 90])
            print(f"| {l} | {point:.4f} | [{lo:.4f}, {hi:.4f}] | {med:.4f} | {p10:.4f} | {p90:.4f} |")

        print(f"\n### {spec}: sensitivity -- collapse runs of 2+ '\"' to one, Tamil and Telugu only\n")
        print("| lang | lines affected | quote chars removed | tokens before | tokens after | change | % change "
              "| tok/sentence ratio to eng before -> after |")
        print("|---|---|---|---|---|---|---|---|")
        for l in ("tam", "tel"):
            cleaned = [QUOTE_RUN.sub('"', s) for s in text[l]]
            affected = sum(a != b for a, b in zip(text[l], cleaned))
            removed = sum(len(a) - len(b) for a, b in zip(text[l], cleaned))
            before = int(T[l].sum())
            after = sum(len(enc(s)) for s in cleaned)
            e = T["eng"].sum()
            print(f"| {l} | {affected} | {removed} | {before} | {after} | {after - before:+d} | "
                  f"{100 * (after - before) / before:+.4f}% | {before / e:.4f} -> {after / e:.4f} |")
        e_q = sum(bool(QUOTE_RUN.search(s)) for s in text["eng"])
        print(f"\n(English lines containing a run of 2+ '\"': {e_q}, so English is unchanged by this cleaning.)")

    # A3 answer: printed here so this results file stays an exact copy of the script's output.
    def sent_ratio(spec, lang):
        T = per_sent[spec]
        return T[lang].sum() / T["eng"].sum()

    print("\n## Which single number drives routing and cost\n")
    print("**The tokens-per-parallel-sentence ratio to English, computed with the tokenizer of the model actually served,** "
          "is the single number that should drive routing and cost decisions.")
    print("- It holds meaning constant: every language encodes the same 1012 FLORES sentences, so the ratio compares the same content, "
          "unlike per-word, per-grapheme or per-byte ratios, whose units differ across scripts and grammars.")
    print("- It is directly how many times more tokens, and so cost and context, a request in language X uses than the same request in English.")
    print("- It absorbs script effects (bytes, graphemes) and tokenizer effects (vocabulary coverage) into one comparable figure.")
    if "gpt2" in per_sent and "hf:xlm-roberta-base" in per_sent:
        print(f"\nSee the 'per sentence' column and the bootstrap table for each tokenizer above. For example, Hindi is "
              f"{sent_ratio('gpt2', 'hin'):.4f}x English with gpt2 but {sent_ratio('hf:xlm-roberta-base', 'hin'):.4f}x with "
              f"xlm-roberta-base for the same sentences. The served model's own tokenizer (FLM-4B) was not measured, "
              f"so its value must be computed the same way before deciding.")
    print("\nWe did not test FLM-4B's tokenizer (128k vocabulary) because we did not have access to its tokenizer files. "
          "corrected_analysis.py loads any HuggingFace tokenizer: add \"hf:<repo or local folder>\" to the TOKENIZERS list "
          "(line 33) and re-run; a full run on the existing corpus took 15 s here.")


if __name__ == "__main__":
    main()
