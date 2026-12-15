#!/usr/bin/env python3
"""
kv_math.py -- derives every number in partB/serving_analysis.md from
starter_kit/bench/model_spec.md and starter_kit/bench/bench_log.csv.

Run from the repo root:
    python partB/kv_math.py

Standard library only. Units: GB = 1e9 bytes (decimal, as model_spec.md writes "24 GB");
GiB = 2**30 bytes. A GiB-based sensitivity check is printed too.
"""

import csv
import math
import re

SPEC = "starter_kit/bench/model_spec.md"
LOG = "starter_kit/bench/bench_log.csv"
GB = 1e9
GIB = 2 ** 30


def spec_value(text, label):
    m = re.search(rf"\|\s*{label}\s*\|\s*~?([\d.]+)", text)
    if not m:
        raise SystemExit(f"could not find '{label}' in {SPEC}")
    return float(m.group(1))


def load_log():
    with open(LOG, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in r:
            r[k] = float(r[k])
    return rows


def main():
    spec = open(SPEC, encoding="utf-8").read()
    layers = int(spec_value(spec, "layers"))
    kv_heads = int(spec_value(spec, r"KV heads \(GQA\)"))
    head_dim = int(spec_value(spec, "head_dim"))
    params_b = spec_value(spec, "parameters")              # 4.2 (billions)
    gpu_gb = spec_value(spec, "GPU")                      # "1× NVIDIA L4 (24 GB)" -> needs special parse
    gpu_gb = float(re.search(r"L4 \((\d+) GB\)", spec).group(1))
    max_len = int(spec_value(spec, "`max_model_len`"))
    util = spec_value(spec, "`gpu_memory_utilization`")
    overhead_gb = float(re.search(r"assume ~([\d.]+) GB", spec).group(1))
    bytes_per_elem = 2  # fp16 for both weights and KV cache (model_spec.md)
    rows = load_log()

    print("=" * 70)
    print("INPUTS (parsed from model_spec.md)")
    print("=" * 70)
    print(f"layers={layers}, kv_heads={kv_heads}, head_dim={head_dim}, params={params_b}B, fp16=2 bytes")
    print(f"GPU memory={gpu_gb} GB, gpu_memory_utilization={util}, non-KV overhead={overhead_gb} GB, max_model_len={max_len}")

    # ---------------- B1 ----------------
    print("\n" + "=" * 70)
    print("B1  KV-cache budget")
    print("=" * 70)
    kv_tok = 2 * layers * kv_heads * head_dim * bytes_per_elem
    print(f"B1.1 KV bytes per token = 2 (K,V) x {layers} x {kv_heads} x {head_dim} x {bytes_per_elem} = {kv_tok} bytes "
          f"= {kv_tok / 1024:.1f} KiB")
    kv_seq = kv_tok * max_len
    print(f"B1.2 KV bytes per {max_len}-token sequence = {kv_tok} x {max_len} = {kv_seq} bytes "
          f"= {kv_seq / GB:.6f} GB = {kv_seq / 2**20:.1f} MiB")
    budget = gpu_gb * GB * util
    weights = params_b * 1e9 * bytes_per_elem
    overhead = overhead_gb * GB
    pool = budget - weights - overhead
    print(f"B1.3 usable GPU memory = {gpu_gb} GB x {util} = {budget / GB:.4f} GB")
    print(f"B1.4 model weights = {params_b}e9 params x {bytes_per_elem} bytes = {weights / GB:.4f} GB")
    print(f"B1.5 non-KV overhead (model_spec.md assumption) = {overhead / GB:.4f} GB")
    print(f"B1.6 KV pool = {budget / GB:.4f} - {weights / GB:.4f} - {overhead / GB:.4f} = {pool / GB:.4f} GB")
    cap = pool / kv_seq
    cap_int = math.floor(cap)
    print(f"B1.7 max concurrent {max_len}-token sequences = {pool / GB:.4f} GB / {kv_seq / GB:.6f} GB = {cap:.4f} "
          f"-> {cap_int} full sequences")
    print(f"B1.8 KV pool in tokens = {pool / kv_tok:.1f} tokens")

    print("\nB1.9 predicted vs logged kv_cache_util (predicted = num_requests x (prompt+gen) x KV/token / pool, capped at 1):")
    print(f"     {'batch':>5} {'prompt':>6} {'gen':>4} {'seq':>5} {'predicted':>10} {'logged':>7} {'diff':>7}")
    for r in rows:
        seq = r["prompt_len"] + r["gen_len"]
        pred = r["num_requests"] * seq * kv_tok / pool
        shown = min(pred, 1.0)
        print(f"     {int(r['batch_size']):>5} {int(r['prompt_len']):>6} {int(r['gen_len']):>4} {int(seq):>5} "
              f"{pred:>10.4f}{'*' if pred > 1 else ' '} {r['kv_cache_util']:>7.2f} {shown - r['kv_cache_util']:>+7.4f}")
    print("     (* = demand exceeds the pool; util cannot exceed 1, so these rows are where preemption is expected)")
    print(f"B1.10 util with exactly {cap_int} resident 4096-token sequences = {cap_int * kv_seq / pool:.4f}")

    # sensitivity: read "24 GB" and "1.6 GB" as GiB
    pool_gib = gpu_gb * GIB * util - weights - overhead_gb * GIB
    print(f"\nB1.11 sensitivity (GB read as GiB): pool = {pool_gib / GB:.4f} GB -> capacity {pool_gib / kv_seq:.4f} sequences; "
          f"predicted util at batch 24 x 4096 = {24 * kv_seq / pool_gib:.4f} (logged 0.93)")
    print(f"      decimal-GB prediction at batch 24 x 4096 = {24 * kv_seq / pool:.4f} (logged 0.93)")
    cap_gib = math.floor(pool_gib / kv_seq)
    print(f"      GiB reading predicts preemptions at batch 32 / 48 = {max(0, 32 - cap_gib)} / {max(0, 48 - cap_gib)} "
          f"(logged 7 / 23); decimal-GB reading predicts {max(0, 32 - cap_int)} / {max(0, 48 - cap_int)}")

    # ---------------- B2 ----------------
    print("\n" + "=" * 70)
    print("B2  Long-context throughput anomaly (prompt 3584 + gen 512 = 4096)")
    print("=" * 70)
    longs = [r for r in rows if r["prompt_len"] == 3584]
    shorts = [r for r in rows if r["prompt_len"] == 512]
    print(f"     {'batch':>5} {'reported_tok_s':>14} {'goodput(gen tok/s)':>18} {'preempted':>9} {'predicted preempt (batch-cap)':>29} "
          f"{'ttft_p50 ms':>11} {'e2e_p95 ms':>10} {'util':>5}")
    for r in longs:
        good = r["num_requests"] * r["gen_len"] / r["wall_clock_s"]
        pred_pre = max(0, int(r["num_requests"]) - cap_int)
        print(f"     {int(r['batch_size']):>5} {r['reported_tok_s']:>14.1f} {good:>18.1f} {int(r['preempted_seqs']):>9} "
              f"{pred_pre:>29} {r['ttft_ms_p50']:>11.1f} {r['e2e_ms_p95']:>10.1f} {r['kv_cache_util']:>5.2f}")
    b24 = next(r for r in longs if r["batch_size"] == 24)
    b8 = next(r for r in longs if r["batch_size"] == 8)
    b32 = next(r for r in longs if r["batch_size"] == 32)
    b48 = next(r for r in longs if r["batch_size"] == 48)

    print("\nB2.1 'wave' prediction for a cap of max concurrent sequences = 24 (identical requests finish together,")
    print("     so capped runs execute as back-to-back waves; uses measured wall-clock of the matching batch rows):")
    t32 = b24["wall_clock_s"] + b8["wall_clock_s"]
    t48 = 2 * b24["wall_clock_s"]
    for name, n, t, meas in (("batch 32", 32, t32, b32), ("batch 48", 48, t48, b48)):
        rep = n * 4096 / t
        good = n * 512 / t
        meas_good = n * 512 / meas["wall_clock_s"]
        print(f"     {name}: predicted wall {t:.2f} s (measured {meas['wall_clock_s']:.2f} s, {100 * (t - meas['wall_clock_s']) / meas['wall_clock_s']:+.1f}%); "
              f"predicted reported_tok_s {rep:.1f} (measured {meas['reported_tok_s']:.1f}); "
              f"predicted goodput {good:.1f} (measured {meas_good:.1f}); predicted preemptions 0 (measured {int(meas['preempted_seqs'])})")
    print("     batch 32 wave = one 24-wave (61.16 s, batch-24 row) + one 8-wave (36.30 s, batch-8 row)")

    print("\nB2.2 alternative: fp8 KV cache (1 byte/element) -> KV per token "
          f"{kv_tok // 2} bytes, capacity {pool / (kv_seq / 2):.4f} sequences; predicted util at batch 48 x 4096 = "
          f"{48 * kv_seq / 2 / pool:.4f}")
    print(f"B2.3 alternative: gpu_memory_utilization 0.95 -> pool {(gpu_gb * GB * 0.95 - weights - overhead) / GB:.4f} GB, "
          f"capacity {(gpu_gb * GB * 0.95 - weights - overhead) / kv_seq:.4f} sequences")
    print("B2.4 max_model_len: these requests are exactly 3584+512 = 4096 tokens = max_model_len, so lowering it would reject them.")
    s64 = next(r for r in shorts if r["batch_size"] == 64)
    print(f"B2.5 short-prompt cost of a global cap of 24: short batch 64 currently runs at util {s64['kv_cache_util']:.2f} with no preemption "
          f"and {s64['reported_tok_s']:.1f} reported tok/s; a cap of 24 would force waves there too (no batch-24 short row exists to "
          f"predict the exact value).")

    # ---------------- B3 ----------------
    print("\n" + "=" * 70)
    print("B3  What reported_tok_s counts")
    print("=" * 70)
    worst = 0.0
    for r in rows:
        calc = r["num_requests"] * (r["prompt_len"] + r["gen_len"]) / r["wall_clock_s"]
        worst = max(worst, abs(calc - r["reported_tok_s"]))
    print(f"B3.1 hypothesis reported_tok_s = num_requests x (prompt_len + gen_len) / wall_clock_s: "
          f"max |calc - logged| over all {len(rows)} rows = {worst:.3f} tok/s")
    rep24 = 24 * 4096 / b24["wall_clock_s"]
    good24 = 24 * 512 / b24["wall_clock_s"]
    print(f"B3.2 batch 24 long: 24 x 4096 / {b24['wall_clock_s']} = {rep24:.2f} tok/s (logged {b24['reported_tok_s']})")
    print(f"B3.3 goodput (generated tokens only): 24 x 512 / {b24['wall_clock_s']} = {good24:.2f} tok/s")
    print(f"B3.4 second derivation: {b24['reported_tok_s']} x (512 / 4096) = {b24['reported_tok_s'] * 512 / 4096:.2f} tok/s")
    print("B3.5 goodput for every row (generated tokens / wall-clock):")
    for r in rows:
        g = r["num_requests"] * r["gen_len"] / r["wall_clock_s"]
        frac = r["gen_len"] / (r["prompt_len"] + r["gen_len"])
        print(f"     batch {int(r['batch_size']):>2} prompt {int(r['prompt_len']):>4}: reported {r['reported_tok_s']:>7.1f}  goodput {g:>6.1f}  "
              f"(generated share of counted tokens = {frac:.4f})")
    s16 = next(r for r in shorts if r["batch_size"] == 16)
    l16 = next(r for r in longs if r["batch_size"] == 16)
    print(f"B3.6 report's batch-16 comparison: reported long {l16['reported_tok_s']} vs short {s16['reported_tok_s']}; "
          f"goodput long {16 * 512 / l16['wall_clock_s']:.1f} vs short {16 * 256 / s16['wall_clock_s']:.1f}")
    print(f"B3.7 best observed reported_tok_s in the log = {max(r['reported_tok_s'] for r in rows)} "
          f"(row: batch 64, prompt 512); its goodput = {64 * 256 / s64['wall_clock_s']:.1f}")
    print(f"B3.8 report's linear-scaling claim: batch 48 'should give ~3200'; logged batch 48 long = {b48['reported_tok_s']} reported, "
          f"{48 * 512 / b48['wall_clock_s']:.1f} goodput")

    # ---------------- B4 ----------------
    print("\n" + "=" * 70)
    print("B4  Confirming counter: preemptions")
    print("=" * 70)
    print(f"B4.1 capacity from B1 = {cap:.4f} -> {cap_int} sequences of 4096 tokens")
    for b in (16, 24, 25, 26, 28, 32, 48):
        logged = next((int(r["preempted_seqs"]) for r in longs if r["batch_size"] == b), None)
        print(f"     batch {b:>2}: predicted preempted_seqs = max(0, {b} - {cap_int}) = {max(0, b - cap_int):>2}"
              f"   logged = {logged if logged is not None else 'not run'}")


if __name__ == "__main__":
    main()
