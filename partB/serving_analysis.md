# Part B: Serving analysis (FLM-4B-Instruct on 1× L4)

Inputs: `starter_kit/bench/model_spec.md` and `starter_kit/bench/bench_log.csv` (13 runs). Every number below is printed, with a label, by:
```
python partB/kv_math.py          # output saved in partB/kv_math_output.txt
```
Labels such as **[B1.6]** refer to lines of that output. Units: GB = 10⁹ bytes, as model_spec.md writes "24 GB" (see the B1 unit check).

The log has two workloads:
- **short:** 512-token prompt + 256 generated = 768 tokens per request;
- **long:** 3584-token prompt + 512 generated = **4096 tokens per request**, which equals `max_model_len`.

---

## B1: KV-cache budget

**KV bytes per token** [B1.1]. Every token keeps a Key and a Value vector in each layer, for each KV head:
```
KV/token = 2 (K,V) × num_layers × num_kv_heads × head_dim × bytes
         = 2 × 28 × 8 × 128 × 2 (fp16) = 114,688 bytes  (112 KiB)
```
**Per 4096-token sequence** [B1.2]: 114,688 × 4096 = 469,762,048 bytes = **0.4698 GB** (448 MiB).

**Memory available for KV** [B1.3–B1.6]:

| step | value |
|---|---|
| GPU memory | 24 GB |
| × `gpu_memory_utilization` 0.92 | 22.08 GB |
| − model weights: 4.2 B params × 2 bytes | − 8.40 GB |
| − non-KV runtime overhead (model_spec.md says "assume ~1.6 GB") | − 1.60 GB |
| **= KV pool** | **12.08 GB** (105,329 tokens) |

**Max concurrent 4096-token sequences** [B1.7]: 12.08 / 0.4698 = 25.72, so **25 full sequences**.

**Check against the log** [B1.9]. Predicted utilisation = requests × tokens per request × 114,688 / pool:

| run | predicted | logged |
|---|---|---|
| long, batch 16 | 0.6222 | 0.62 |
| **long, batch 24** | **0.9333** | **0.93** |
| long, batch 32 | 1.2444 (demand > pool) | 0.97 (capped) |
| long, batch 48 | 1.8666 (demand > pool) | 0.97 (capped) |
| short, batch 64 | 0.4667 | 0.47 |

- Every row where demand fits in memory matches the log within ±0.005.
- At batch 32 and 48 the demand exceeds the pool. The logged 0.97 plateau is what exactly 25 resident sequences give: 25 × 0.4698 / 12.08 = 0.9722 [B1.10].

**Unit check** [B1.11]. If "24 GB" and "1.6 GB" are read as GiB instead:
- the pool is 13.59 GB, with room for 28.93 sequences;
- predicted utilisation at batch 24 is 0.83, not the logged 0.93;
- predicted preemptions are 4 / 20, not the logged 7 / 23.

The decimal-GB reading fits; the GiB reading does not.

---

## B2: Long-context throughput anomaly

For the 4096-token workload, throughput **falls** after batch 24 instead of rising [B2 table]:

| batch | reported tok/s | generated tok/s (goodput) | preempted seqs | TTFT p50 | e2e p95 | KV util |
|---|---|---|---|---|---|---|
| 16 | 1311.4 | 163.9 | 0 | 498 ms | 54.6 s | 0.62 |
| 24 | **1607.4** | **200.9** | 0 | 501 ms | 69.2 s | 0.93 |
| 32 | 1384.0 | 173.0 | **7** | 637 ms | 97.5 s | 0.97 |
| 48 | 1298.5 | 162.3 | **23** | 955 ms | 105.4 s | 0.97 |

**Mechanism.** The KV pool holds 25 full 4096-token sequences (B1). At batch 32 or 48, the scheduler admits more sequences than will fit once they grow to full length.
When the pool runs out, it **preempts** sequences: it evicts their KV cache and later recomputes it, which repeats the prefill of a 3584-token prompt.
That recomputation is wasted work, so time per run rises:
- 61.2 s at batch 24, 94.7 s at batch 32 and 151.4 s at batch 48;
- throughput falls (1607 → 1384 → 1298 reported);
- first-token latency grows (501 → 955 ms).

The logged preemption counts are **exactly the batch size minus 25**: 32 − 25 = 7 and 48 − 25 = 23. This is the number of sequences that did not fit.

**Proposed config change.** Cap concurrent sequences at 24 (e.g. vLLM `max_num_seqs=24`), so no more sequences run at once than fit in the KV pool.

**Predicted effect.** Identical requests finish together, so a capped run executes in back-to-back waves. Using the measured wall-clock of the matching rows [B2.1]:

| run | measured (with preemption) | predicted with cap 24 | change |
|---|---|---|---|
| batch 48 | 151.41 s, 1298.5 reported, 162.3 goodput, 23 preempted | 2 × 61.16 = 122.32 s, 1607.3 reported, 200.9 goodput, 0 preempted | **19.2% faster** |
| batch 32 | 94.71 s, 1384.0 reported, 173.0 goodput, 7 preempted | 61.16 + 36.30 (batch-8 row) = 97.46 s, 1344.9 reported, 168.1 goodput, 0 preempted | **2.9% slower** |

- **What the cap does:** it removes preemptions, and it brings batch 48 back to the batch-24 level.
- **What it does not do:** help batch 32. There, partial waste from 7 preempted sequences costs less than running a separate 8-sequence wave.
- These are predictions from the log's own rows, not measurements. They should be confirmed by re-running with the cap.

**Trade-offs and alternatives:**
- **A global cap also limits short requests.** Short batch 64 currently runs with no preemption at 0.47 utilisation and 2267.3 reported tok/s; a cap of 24 would force it into waves too.
  There is no short batch-24 row to predict how much it would lose [B2.5].
- **fp8 KV cache** halves KV per token to 57,344 bytes. That fits 51.43 full sequences, so batch 48 would sit at a predicted 0.9333 utilisation with no preemption [B2.2],
  and short-request concurrency is not limited. The accuracy impact of fp8 KV is **not measured** here.
- **`gpu_memory_utilization` 0.95** gives a 12.80 GB pool with room for 27.25 sequences [B2.3]. That is a small gain and does not cover batch 32.
- **Lowering `max_model_len` does not apply to this workload.** These requests are exactly 4096 tokens, so they would be rejected [B2.4].

---

## B3: Misreading of `reported_tok_s`

**What it counts** [B3.1]: `reported_tok_s` = requests × (prompt_len + gen_len) / wall_clock_s. This reproduces all 13 logged values within 0.193 tok/s.
It counts **prompt tokens as well as generated tokens**.

**Batch 24, long** [B3.2–B3.4]:
- reported: 24 × 4096 / 61.16 = **1607.3 tok/s**
- **goodput** (generated tokens only): 24 × 512 / 61.16 = **200.9 tok/s**
- second derivation: 1607.4 × (512 / 4096) = **200.9 tok/s**

Only 12.5% of the counted tokens are generated in the long workload (512 / 4096), and 33.3% in the short one (256 / 768) [B3.5].

**What REPORT_v0 section 2 gets wrong:**
1. **"Long prompts hit 1311 tok/s vs only 883 for short prompts … longer prompts clearly give better GPU utilization."** In generated tokens it is the other way round:
   at batch 16, long 163.9 tok/s vs short 294.5 tok/s [B3.6]. Long prompts look faster only because the counter includes 3584 prompt tokens per request.
2. **"Assume ~1600 tok/s per L4."** That is 1607.4 counted tokens, of which only 200.9 tok/s are generated. Treating it as generation throughput overstates output capacity by 8× (4096 / 512).
   It is not even the best counted value in the log: short batch 64 reaches 2267.3, with 755.7 goodput [B3.7].
3. **"Scale linearly with batch size, so batch 48 should give ~3200 tok/s."** Measured batch 48 (long) gives 1298.5 counted and 162.3 generated tok/s [B3.8].
   Throughput falls past batch 24 because of KV exhaustion (B2), so it does not scale linearly.

**The report should have said:** at batch 24 with 4096-token sequences, the system generates 200.9 tokens per second of new text, while processing a combined
prompt-plus-generation stream of 1607 tokens per second. The generation throughput, not the combined throughput, is the number that matters for user-facing latency and capacity planning.

---

## B4: One counter to confirm B2

**Counter:** the scheduler's **preemption count**. This log calls it `preempted_seqs`; in vLLM it is the `vllm:num_preemptions_total` metric (the name may vary by version).

**Expected values for 4096-token requests**, predicted as max(0, batch − 25) [B4.1]:

| batch | 16 | 24 | 25 | 26 | 28 | 32 | 48 |
|---|---|---|---|---|---|---|---|
| predicted | 0 | 0 | 0 | 1 | 3 | 7 | 23 |
| logged | 0 | 0 | not run | not run | not run | 7 | 23 |

**How it confirms the mechanism.** If the bottleneck were compute, preemptions would stay at 0 and throughput would flatten smoothly.
Instead, preemptions appear exactly when requests × 4096 × 114,688 bytes exceeds the 12.08 GB pool, and they equal the number of sequences beyond the 25 that fit.

The cheapest falsifiable test is to run batch 25, 26 and 28. The prediction is 0, 1 and 3 preemptions. Any other pattern would mean the capacity estimate, especially the 1.6 GB overhead assumption, is off.

---

**Link to Part A:** each token costs 114,688 bytes of KV cache (B1). So the higher token counts of Indic languages in `partA/memo.md` (e.g. Tamil 15.54× English on GPT-2)
translate directly into fewer requests per GPU before preemption starts.
