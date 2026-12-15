#!/usr/bin/env python3
"""
estimates.py -- back-of-envelope arithmetic for partC/memo.md.

Run from the repo root:
    python partC/estimates.py

These are ESTIMATES, not measurements. Every input is listed in ASSUMPTIONS with its source:
  "measured"  = from our own logs (starter_kit/bench, Part A/B outputs)
  "spec"      = vendor spec quoted from memory (not verified in this repo)
  "assumed"   = a judgment call; change it and re-run to see the effect
"""

import math
import sys
from datetime import date, timedelta

sys.stdout.reconfigure(encoding="utf-8")  # so "×", "–" etc. are UTF-8 when output is redirected on Windows

A = {
    # serving model + hardware (measured / model_spec.md)
    "flm_params": (4.2e9, "model_spec.md"),
    "kv_bytes_per_token": (114688, "partB/kv_math.py"),
    "l4_bw": (300e9, "model_spec.md (peak memory bandwidth, bytes/s)"),
    "flm_itl_b1_l4_s": (0.04348, "measured: bench_log.csv batch 1 itl_ms_p50"),
    "flm_ttft_short_s": (0.0711, "measured: bench_log.csv batch 1 ttft_ms_p50"),
    "flm_goodput_l4_b16": (294.5, "measured: bench_log.csv batch 16 short, 16 x 256 / 13.91 s (partB/kv_math.py)"),
    "a100_speedup_lo": (3, "assumed: A100 vs L4 inference speed-up, low end"),
    "a100_speedup_hi": (5, "assumed: A100 vs L4 inference speed-up, high end"),
    "kv_pool_gb": (12.08, "partB/kv_math.py"),
    "seq4096_gb": (0.469762048, "partB/kv_math.py"),
    "short_req_tokens": (768, "bench_log.csv short workload: 512 prompt + 256 gen"),
    "flm_goodput_l4_b64": (755.7, "measured: partB goodput, short batch 64"),
    # A100 (spec, from memory)
    "a100_bw": (2039e9, "spec: A100-80GB SXM ~2.0 TB/s"),
    "a100_bf16_flops": (312e12, "spec: A100 dense bf16 peak"),
    # judgment calls
    "gen_tok_s": (1000, "based on bench_log.csv batch-16 short (294.5 tok/s on L4) × 3–5× A100 speed-up; rounded down to 1000"),
    "tokens_per_pair": (300, "assumed: ~150-token formal reply + ~150-token casual rewrite"),
    "pairs_per_lang": (2000, "assumed"),
    "n_langs": (6, "scenario"),
    "train_seq_tokens": (400, "assumed: prompt + casual reply per example"),
    "epochs": (3, "assumed"),
    "mfu": (0.30, "assumed model-FLOPs utilisation for LoRA fine-tuning"),
    "reply_tokens": (100, "assumed casual reply length"),
    "rewriter_params": (1.0e9, "scenario: <=1B"),
    "sys_prompt_tokens": (150, "assumed: within the 100-200 range"),
    "review_s_per_item": (45, "assumed: read query + reply, give one rating"),
    "reviewer_h_per_week": (10, "scenario"),
    "weeks": (3, "scenario: launch review in 3 weeks"),
    "eval_n": (50, "chosen sample size per language"),
    "threshold": (0.70, "chosen success threshold"),
    "day1_variants": (4, "assumed: 3 new prompts + current prompt as control"),
    "day1_queries": (20, "scenario"),
}


def v(k):
    return A[k][0]


def wilson(p, n, z=1.96):
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return centre - half, centre + half


def main():
    print("ASSUMPTIONS")
    for k, (val, src) in A.items():
        print(f"  {k:<22} = {val:<14g} [{src}]")

    print("\n(1) SFT on synthetic pairs")
    pairs_h = v("gen_tok_s") * 3600 / v("tokens_per_pair")
    total_pairs = v("pairs_per_lang") * v("n_langs")
    gen_h = total_pairs / pairs_h
    print(f"  generation: {v('gen_tok_s'):g} tok/s x 3600 / {v('tokens_per_pair'):g} tok/pair = {pairs_h:,.0f} pairs/hour")
    print(f"  dataset: {v('pairs_per_lang'):g} x {v('n_langs'):g} langs = {total_pairs:,.0f} pairs -> {gen_h:.2f} GPU-hours")
    lo = v("flm_goodput_l4_b16") * v("a100_speedup_lo")
    hi = v("flm_goodput_l4_b16") * v("a100_speedup_hi")
    inside = "inside" if lo <= v("gen_tok_s") <= hi else "OUTSIDE"
    print(f"  sanity: served model on L4, batch 16 short = {v('flm_goodput_l4_b16')} tok/s (bench_log.csv); "
          f"x {v('a100_speedup_lo'):g}-{v('a100_speedup_hi'):g} assumed A100 speed-up = {lo:.1f}-{hi:.1f} tok/s; "
          f"{v('gen_tok_s'):g} tok/s is {inside} this range")
    train_tok = total_pairs * v("train_seq_tokens") * v("epochs")
    flops = 6 * v("flm_params") * train_tok
    train_s = flops / (v("a100_bf16_flops") * v("mfu"))
    print(f"  training tokens: {total_pairs:,.0f} x {v('train_seq_tokens'):g} x {v('epochs'):g} epochs = {train_tok / 1e6:.1f}M")
    print(f"  training FLOPs (6 x params x tokens, full-FT upper bound) = {flops:.3e}; at {v('mfu'):.0%} of "
          f"{v('a100_bf16_flops') / 1e12:.0f} TFLOPS = {train_s / 3600:.2f} hours")
    full_ft_gb = v("flm_params") * 16 / 1e9
    print(f"  memory: full fine-tune with Adam ~16 bytes/param = {full_ft_gb:.1f} GB before activations (tight on 80 GB); "
          f"LoRA keeps frozen fp16 weights = {v('flm_params') * 2 / 1e9:.1f} GB + small adapters")
    gpu_h = 14 * 24
    print(f"  GPU window: 14 days x 24 h = {gpu_h} GPU-hours; generation + 1 training run use "
          f"{gen_h + train_s / 3600:.1f} h = {100 * (gen_h + train_s / 3600) / gpu_h:.1f}%")

    print("\n(2) <=1B rewriter after the main model")
    overhead = v("flm_itl_b1_l4_s") / (v("flm_params") * 2 / v("l4_bw"))
    print(f"  measured overhead factor: FLM-4B ITL {v('flm_itl_b1_l4_s') * 1000:.2f} ms vs bandwidth floor "
          f"{v('flm_params') * 2 / v('l4_bw') * 1000:.2f} ms = {overhead:.3f}x")
    for gpu, bw in (("A100", v("a100_bw")), ("L4 (serving GPU)", v("l4_bw"))):
        itl = v("rewriter_params") * 2 / bw * overhead
        print(f"  {gpu}: per-token {itl * 1000:.2f} ms -> {v('reply_tokens'):g}-token reply adds {itl * v('reply_tokens') * 1000:.0f} ms")
    main_gen = v("flm_itl_b1_l4_s") * v("reply_tokens")
    print(f"  streaming cost: the rewriter needs the main reply first, so time-to-first-token rises from "
          f"{v('flm_ttft_short_s') * 1000:.0f} ms (measured) to >= {(v('flm_ttft_short_s') + main_gen) * 1000:.0f} ms "
          f"(+ {v('reply_tokens'):g} main tokens x {v('flm_itl_b1_l4_s') * 1000:.2f} ms)")
    pool_after = v("kv_pool_gb") - v("rewriter_params") * 2 / 1e9
    print(f"  co-located on the L4: KV pool {v('kv_pool_gb')} -> {pool_after:.2f} GB; 4096-token capacity "
          f"{v('kv_pool_gb') / v('seq4096_gb'):.2f} -> {pool_after / v('seq4096_gb'):.2f} sequences")

    print("\n(3) prompt-engineering only")
    kv = v("sys_prompt_tokens") * v("kv_bytes_per_token")
    print(f"  extra KV per request: {v('sys_prompt_tokens'):g} x {v('kv_bytes_per_token'):g} = {kv / 1e6:.1f} MB; "
          f"vs a {v('short_req_tokens'):g}-token short request = +{100 * v('sys_prompt_tokens') / v('short_req_tokens'):.1f}% tokens")
    print("  training compute: 0")

    print("\nREVIEWER")
    per_h = 3600 / v("review_s_per_item")
    total = per_h * v("reviewer_h_per_week") * v("weeks")
    day1 = v("day1_variants") * v("day1_queries") * 2
    evaln = v("eval_n") * 2
    print(f"  throughput: 3600 / {v('review_s_per_item'):g} s = {per_h:.0f} ratings/hour; "
          f"{v('reviewer_h_per_week'):g} h/week x {v('weeks'):g} weeks = {total:,.0f} ratings max")
    print(f"  day-1: {v('day1_variants'):g} variants x {v('day1_queries'):g} queries x 2 langs = {day1:.0f} ratings = {day1 / per_h:.1f} h")
    print(f"  one success evaluation: {v('eval_n'):g} x 2 langs = {evaln:.0f} ratings = {evaln / per_h:.2f} h")
    print(f"  languages with a reviewer: 2 of {v('n_langs'):g} ({100 * 2 / v('n_langs'):.0f}%)")

    print("\nSUCCESS METRIC")
    k = round(v("threshold") * v("eval_n"))
    lo, hi = wilson(k / v("eval_n"), v("eval_n"))
    print(f"  {k}/{v('eval_n'):g} = {k / v('eval_n'):.0%} natural -> Wilson 95% interval [{lo:.3f}, {hi:.3f}]")
    k50 = round(0.5 * v("eval_n"))
    lo5, hi5 = wilson(0.5, v("eval_n"))
    print(f"  {k50}/{v('eval_n'):g} = 50% natural -> Wilson 95% interval [{lo5:.3f}, {hi5:.3f}]")

    print("\nDATES")
    d0 = date(2026, 12, 15)
    for label, days in (("day 1", 0), ("end of week 1", 7), ("end of GPU window (2 weeks)", 14), ("launch review (3 weeks)", 21)):
        d = d0 + timedelta(days=days)
        print(f"  {label:<28} {d.isoformat()} ({d.strftime('%A')})")
    for h in (date(2026, 12, 25), date(2027, 1, 1)):
        print(f"  holiday inside window: {h.isoformat()} ({h.strftime('%A')})")


if __name__ == "__main__":
    main()
