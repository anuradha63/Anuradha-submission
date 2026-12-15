# Part C: Casual replies in hi/kn/ta/te/bn/mr (decision memo)

Numbers: `python partC/estimates.py` (output in `partC/estimates_output.txt`). Inputs are either measured in our logs or labelled estimates.

## Assumptions
- **Base model:** FLM-4B already writes these languages but defaults to a formal register. This is a style problem, not missing language ability. *(Untested; day 1 checks it.)*
- **"Casual":** native script with natural English loanwords ("meeting cancel ho gayi"); Romanized input is answered in Roman script. DECISION: no slang the reviewer flags as rude.
- **Traffic:** Hindi is the largest share (no data); replies are about 100 tokens.
- **Latency:** casual mode must not noticeably slow replies. Measured TTFT today is 71 ms.
- **Calendar:** day 1 = Tue 15 Dec. Launch review = Tue 5 Jan. Holidays on 25 Dec and 1 Jan may cut reviewer hours below 30.

## Arithmetic
- **(a) SFT.**
  - Generation: 1000 tok/s (assumed for a 7B model; FLM-4B measured 756 tok/s on an L4, which has 1/6.8 of the A100's bandwidth) ÷ 300 tok/pair = 12k pairs/h, so 6 × 2k pairs takes **1 GPU-h**.
  - LoRA training: 12k × 400 tok × 3 epochs = 14.4M tok, 6·N·D = 3.6e17 FLOPs, **about 1.1 h** at 30% of 312 TFLOPS.
  - A full fine-tune would need about 67 GB for Adam state alone.
  - **0.6% of 336 GPU-h:** compute is not the constraint; data quality and review are.
- **(b) ≤1B rewriter.**
  - It adds **about 152 ms** per 100-token reply on an A100, but **about 1.0 s on the serving L4** (bandwidth floor × 1.55 overhead measured on FLM-4B).
  - It must wait for the whole main reply, so **TTFT goes from 71 ms to ≥4.4 s.**
  - On the L4 its weights shrink the KV pool from 12.08 to 10.08 GB (25.7 → 21.5 full sequences).
- **(c) Prompt only.** +150 tokens = 17.2 MB KV per request (+19.5% on a 768-token request); no training.
- **Reviewer.** 45 s per rating (assumed) gives 80/h, so at most 2,400 ratings in 30 h. One 50-per-language evaluation takes 1.25 h.

## Recommendation
**DECISION: prompt-engineering (c) as the day-1 baseline.** It has zero training cost, deploys in hours, is reversible, and sets the bar SFT must beat.
Write the instructions in **English** (Indic text costs 4.8–15.5× more tokens on GPT-2/cl100k, Part A) with ≤2 short target-language examples.
- If (c) misses the threshold after week 1, **start SFT (a)**: LoRA, Hindi/Kannada first, with the reviewer spot-checking synthetic pairs.
- **DECISION: reject (b):** it pays a latency and serving cost on every request, and still needs the same reviewer.

## Success metric
**≥70% "natural" (35/50) in each of Hindi and Kannada**, rated blind against current output, with **0 meaning-changing errors.**
Why 70%: at n=50, the Wilson 95% interval for 35/50 is [0.56, 0.81], fully above 50%, so a pass means a clear majority sound natural. DECISION: 70%, n=50.

## Kill criterion
- **Tue 22 Dec:** if prompt-only is **<50%** (25/50; interval [0.37, 0.63], a coin flip) in either language, abandon it and start SFT data generation.
- **Tue 5 Jan:** if the best path is **<70%** in either language, or any meaning error appears, recommend delaying the casual-mode launch.

## Day-1 experiment
Take 20 held-out queries each in Hindi and Kannada. Run 4 system prompts: the current prompt as control plus 3 casual variants.
The reviewer rates 160 replies blind (**about 2.0 h**). Keep the best variant and record the control's rate as the baseline.

## Key risk
**The reviewer covers only Hindi and Kannada, so Tamil, Telugu, Bengali and Marathi (4 of 6) have no human evaluation path within 3 weeks**,
and their SFT data could not be checked either. Part A did not measure Bengali or Marathi.
**DECISION, phased rollout:**
- launch Hindi and Kannada only;
- run the other four in shadow mode with proxies only (language-ID confidence, script share, loanword ratio vs current output). These catch broken or wrong-language replies, **not** naturalness;
- launch those four only after a native reviewer per language passes the same 70% bar.
