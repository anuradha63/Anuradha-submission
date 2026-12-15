# Part C: Casual replies in hi/kn/ta/te/bn/mr (decision memo)

Numbers: `python partC/estimates.py` unless cited.

## Assumptions
- **Base model:** FLM-4B writes these languages, but formally: a style problem, not missing ability (day 1 checks this).
- **"Casual" means three registers:**
  1. native script with colloquial vocabulary;
  2. Romanized ("mujhe thoda paani chahiye");
  3. code-mixed ("let's meet kal park mein").

  Replies match the user's register; no rude slang. Day 1 tests all three. Romanized is expected to be hardest: the model must infer the language from Latin script.
- **Traffic and latency:** Hindi-heavy (no data); replies about 100 tokens; TTFT (71 ms measured) must not rise.
- **Calendar:** Tue 15 Dec to launch review Tue 5 Jan. Holidays (25 Dec, 1 Jan) may cut the 30 reviewer-hours.

## Arithmetic
- **(a) SFT.**
  - The served model generates 294.5 tok/s on an L4 (batch 16, short prompts: 16 × 256 / 13.91 s, `bench_log.csv`). An A100 being 3–5× faster (assumed) gives 884–1,473 tok/s.
    At 1,000 tok/s ÷ 300 tok/pair, 12k pairs take **1 GPU-h**.
  - LoRA on 14.4M tokens (12k × 400 × 3 epochs): 3.6e17 FLOPs, **about 1.1 h** at 30% of 312 TFLOPS.
  - **0.6% of 336 GPU-h:** the constraint is data quality and review.
- **(b) ≤1B rewriter.** About **152 ms** per 100-token reply on an A100, **about 1.0 s on the serving L4** (bandwidth floor × 1.55 overhead measured on FLM-4B).
  It waits for the whole main reply, so **TTFT goes from 71 ms to ≥4.4 s**, and it shrinks the L4 KV pool from 12.08 to 10.08 GB (25.7 → 21.5 sequences).
- **(c) Prompt only.** +150 tokens = 17.2 MB KV (+19.5% on a 768-token request); no training.
- **Reviewer.** 45 s per rating (assumed) gives 80/h, so ≤2,400 ratings in 30 h; one 100-rating evaluation takes 1.25 h.

## Recommendation
**Prompt-engineering (c) first:** free, deployable in hours, reversible, and it sets the bar for SFT. Write the instructions in English (Indic text costs 4.8–15.5× more tokens, Part A), with ≤2 short examples.
- If (c) misses the threshold after week 1, **start SFT (a)**: LoRA, Hindi/Kannada first, with reviewer spot-checks.
- **Reject (b):** per-request latency and serving cost, and it still needs the same reviewer.

## Success metric
**≥70% "natural" (35/50) in each of Hindi and Kannada**, rated blind against current output, with **0 meaning-changing errors.** Wilson 95% interval for 35/50: [0.56, 0.81], fully above 50%.

## Kill criterion
- **Tue 22 Dec:** prompt-only **<50%** (25/50; interval [0.37, 0.63], a coin flip) in either language: abandon it; start SFT data generation.
- **Tue 5 Jan:** best path **<70%**, or any meaning error: recommend delaying the launch.

## Day-1 experiment
20 held-out queries each in Hindi and Kannada; 4 system prompts (the current one as control + 3 casual variants).
Each prompt variant is tested in all three registers (native script, Romanized, code-mixed), so the 20 queries per language include a mix of all three.
The reviewer rates 160 replies blind (**about 2.0 h**). Keep the best variant; the control's rate is the baseline.

## Key risk
**Only Hindi and Kannada have a reviewer, so Tamil, Telugu, Bengali and Marathi (4 of 6) have no human evaluation path within 3 weeks.** Part A did not measure Bengali or Marathi.
**Mitigation:**
- launch Hindi and Kannada only;
- run the other four in shadow mode with proxies (language-ID confidence, script share, loanword ratio), which catch wrong-language output, **not** unnaturalness;
- launch each after a native reviewer passes the same 70% bar.
