# Lab Notebook

## 2026-12-14 23:41 IST — Experiment 1: reproduce REPORT_v0 fertility numbers

**Hypothesis:** Running the unmodified `starter_kit/fertility.py` on the two
sample corpora with the `gpt2` tokenizer should give the numbers in
`starter_kit/REPORT_v0.md`: eng 1.27 / 0.226, hin 7.45 / 1.579, ratio 5.89×.
If it does not, the report cannot be trusted as written.

**Environment:** Python 3.13.15 in `.venv`, tiktoken 0.14.0, transformers 5.27.1,
sentencepiece 0.2.3, regex 2026.12.10. The full list is in `requirements.txt`.
(`datasets` installed but fails to import, see AI_USAGE.md. This script does not need it.)

**Command (run from the repo root):**
```
.venv/Scripts/python starter_kit/fertility.py --corpus eng=starter_kit/corpus_sample/eng_sample.txt --corpus hin=starter_kit/corpus_sample/hin_sample.txt --tokenizer gpt2
```

**Result (exact output):**
```
tokenizer: gpt2
lang      fertility (tok/word)    tok/char
------------------------------------------
eng                       1.27       0.226
hin                       7.45       1.579

hin is 5.89x the fertility of eng (worse tokenization)
```

| lang | report fertility | measured fertility | report tok/char | measured tok/char |
|---|---|---|---|---|
| eng | 1.27 | 1.27 | 0.226 | 0.226 |
| hin | 7.45 | 7.45 | 1.579 | 1.579 |
| ratio hin/eng | 5.89× | 5.89× | | |

**What it means:** The numbers reproduce exactly, to the printed precision.
The report's table is an honest copy of what the script prints. This only
shows the script is deterministic on these inputs. It does **not** show the
script measures fertility correctly, or that the report's conclusions follow
from these numbers. Neither of those has been tested yet.

**Surprise / note:** On `git add`, git warned that LF will be replaced by CRLF
on checkout (`core.autocrlf` is on for this machine). The working-copy files I
ran on are the originals and were not modified. A fresh checkout could still
put `\r` into the corpus files. `strip()` in `read_lines` probably removes it,
but I have not tested that.

**Next step (not started; waiting for review):** Read `fertility.py` line by line
and list each measurement choice that could affect the numbers (for example how
words are counted, lowercasing, and averaging per line versus over the whole
corpus). Then test each one in a copy under `partA/` with before/after numbers.

## 2026-12-14 23:50 IST — Experiment 2: are the eng and hin samples parallel?

**Hypothesis:** The report compares eng and hin fertility as if like-for-like,
which assumes the two files hold the same sentences in two languages
(a parallel corpus). If they do, line N of eng should mean the same as line N of hin.

**First check (what does the report actually say?):**
```
grep -n -i -E "parallel|same|translat" starter_kit/REPORT_v0.md
```
No matches. The report never says the corpora are parallel. It only says
"Ran `fertility.py` on our sample corpora". Its 5.89× comparison only makes sense
as a like-for-like comparison if they are, so the claim is implied, not stated.

**Commands:**
```
wc -l starter_kit/corpus_sample/eng_sample.txt starter_kit/corpus_sample/hin_sample.txt
paste -d'|' starter_kit/corpus_sample/eng_sample.txt starter_kit/corpus_sample/hin_sample.txt | awk -F'|' '{printf "%2d | %-60s | %s\n", NR, $1, $2}'
```

**Result:** 10 lines each. Side by side, with my English gloss of each Hindi line:

| # | eng | hin | gloss of hin |
|---|---|---|---|
| 1 | Bengaluru International Airport handled record traffic in March. | मुझे सुबह की चाय बहुत पसंद है। | I really like morning tea. |
| 2 | The Quarterly Review meeting moved to Thursday. | बेंगलुरु में आज हल्की बारिश हो रही है। | It is raining lightly in Bengaluru today. |
| 3 | I bought this book yesterday from a small shop near MG Road. | यह किताब मैंने कल ही खरीदी थी। | I bought this book just yesterday. |
| 4 | Children are playing cricket on the ground. | हम अगले हफ़्ते मैसूर जा रहे हैं। | We are going to Mysuru next week. |
| 5 | The train arrived exactly on time. | क्या तुमने खाना खा लिया? | Have you eaten? |
| 6 | NASA and ISRO announced a joint mission update. | ट्रेन ठीक समय पर पहुँची। | The train arrived right on time. |
| 7 | Please keep the books  in the cupboard. | बच्चे मैदान में क्रिकेट खेल रहे हैं। | Children are playing cricket in the field. |
| 8 | We are visiting Mysuru next week. | मुझे थोड़ा पानी चाहिए। | I want a little water. |
| 9 | Do you want tea or coffee? | आज दफ़्तर में बहुत काम था। | There was a lot of work at the office today. |
| 10 | The GPU cluster ran out of memory during the night job. | किताबें  अलमारी में रखी हैं। | The books are kept in the cupboard. |

- **Same line number, same meaning:** only line 3, and only partly. Both say "I bought this book yesterday",
  but eng adds "from a small shop near MG Road" (6 extra words) and hin has no equivalent.
- **Same meaning, different line numbers:** eng 4 ↔ hin 7 (children playing cricket), eng 5 ↔ hin 6 (train on time),
  eng 8 ↔ hin 4 (Mysuru next week), eng 7 ↔ hin 10 (books in cupboard; eng is a request "Please keep",
  hin is a statement "are kept").
- **No counterpart at all:** eng 1, 2, 6, 9, 10 and hin 1, 2, 5, 8, 9.
- **Different content:** eng has proper nouns, acronyms and technical words (NASA, ISRO, GPU, MG Road,
  "Quarterly Review") and longer sentences. hin is mostly short everyday sentences. The only acronyms in
  either file are on the English side.

(The glosses are my own translations. Please check them yourself; they are the evidence for this conclusion.)

**What it means:** The files are **not** parallel. At most 1 of 10 lines matches at the same position,
and that match is only partial. About 5 sentences have a rough counterpart somewhere in the other file.
The two files are different sets of sentences in different styles, so the 5.89× ratio mixes up two things:
the language and *which sentences were chosen*. I have **not** yet measured how much each one contributes.
This is a reason to doubt that the comparison is like-for-like; it does not show the ratio is wrong.

**Surprise:** Both files have a double space in the "books in the cupboard" sentence (eng line 7
`books  in`, hin line 10 `किताबें  अलमारी`). `fertility.py` counts words with `line.split(" ")`,
which turns a double space into an empty "word". I have not yet tested whether this changes the numbers.

**Next step:** Not started. Candidates: (a) build a truly parallel subset (e.g. the 5 matched pairs)
in `partA/` and re-run; (b) test the effect of the `split(" ")` double-space behaviour on the word counts.

## 2026-12-14 23:52 IST — Experiment 3: do CRLF line endings change the numbers?

**Hypothesis (from Experiment 1's note):** `core.autocrlf` is on, so a fresh checkout on Windows could
give the corpus files CRLF (`\r\n`) line endings. If a `\r` got through to the tokenizer, it would add tokens
and characters and could change the fertility numbers.

**Setup (outside the repo; `starter_kit/` untouched, `git status --short starter_kit` was empty):**
```
SP=C:/Users/ANURADHA/AppData/Local/Temp/claude/ba04feb62d2c21ef/f861fb07-1696-423f-b1bd-6f2f3e73413f/scratchpad/crlf_test
mkdir -p "$SP"
sed 's/$/\r/' starter_kit/corpus_sample/eng_sample.txt > "$SP/eng_crlf.txt"
sed 's/$/\r/' starter_kit/corpus_sample/hin_sample.txt > "$SP/hin_crlf.txt"
```
Checks: `file` reports both copies "with CRLF line terminators". Each copy has 10 `\r` bytes, one per line.
The originals have 0.

**Commands:**
```
.venv/Scripts/python starter_kit/fertility.py --corpus eng=starter_kit/corpus_sample/eng_sample.txt --corpus hin=starter_kit/corpus_sample/hin_sample.txt --tokenizer gpt2 > "$SP/out_lf.txt"
.venv/Scripts/python starter_kit/fertility.py --corpus eng="$SP/eng_crlf.txt" --corpus hin="$SP/hin_crlf.txt" --tokenizer gpt2 > "$SP/out_crlf.txt"
diff "$SP/out_lf.txt" "$SP/out_crlf.txt"
```

**Result:** `diff` prints nothing, so the outputs are byte-for-byte identical:
eng 1.27 / 0.226, hin 7.45 / 1.579, ratio 5.89× for both LF and CRLF.

**Why (checked):**
```
python -I -c "f=open('eng_crlf.txt',encoding='utf-8'); print(repr(f.readline()))"              -> '...in March.\n'
python -I -c "f=open('eng_crlf.txt',encoding='utf-8',newline=''); print(repr(f.readline()))"  -> '...in March.\r\n'
```
`fertility.py` opens files in Python's default text mode, which turns `\r\n` into `\n` before the script
sees the line. The `\r` never reaches the tokenizer. `line.strip()` would be a second safeguard
(it removes `\r`), but I did not test it separately because the first one already removes the `\r`.

**What it means:** The CRLF concern is a **dead end**. Line endings make no difference to this script's output.

**Next step:** Not started. Waiting for review.

## 2026-12-14 23:56 IST — Experiment 4: isolate each measurement choice in fertility.py

**Hypothesis:** Several choices in `fertility.py` might change the numbers: how words are counted, how lines
are averaged, lowercasing, NFC, what counts as a "character", and the seed. Changing them one at a time
against the baseline shows which ones matter and by how much. Separately, limiting the data to the matched
sentence pairs from Experiment 2 shows how much the sentence mismatch alone affects the 5.89× ratio.

**Setup:**
- `partA/fertility_fixed.py` is a copy of `starter_kit/fertility.py` with one switch per change. With no switches
  it gives the same output as the original. Checked:
  ```
  A="--corpus eng=starter_kit/corpus_sample/eng_sample.txt --corpus hin=starter_kit/corpus_sample/hin_sample.txt --tokenizer gpt2"
  diff <(.venv/Scripts/python starter_kit/fertility.py $A) <(.venv/Scripts/python partA/fertility_fixed.py $A)   -> no output (identical)
  ```
- `partA/corpus_matched/{eng,hin}_matched.txt` contain the 4 matched pairs. I extracted them with `sed -n` from the
  originals, not retyped: eng lines 4,5,7,8 and hin lines 7,6,10,4, in that order. eng 3 / hin 3 is left out,
  as instructed, because the English adds a clause.
- One difference from the original: the original calls `random.seed(1337)` at import time. The copy calls it
  inside `main()` so it can be switched off. Nothing in the script uses `random`, so this cannot change the output
  (see (f)).

**Command:**
```
.venv/Scripts/python partA/audit_flaws.py > partA/audit_results.md
```

**Result** (values rounded for display; "NO CHANGE" means all 4 numbers are identical at full float precision):

| change | eng tok/word | hin tok/word | eng tok/char | hin tok/char | hin/eng ratio | change vs baseline |
|---|---|---|---|---|---|---|
| baseline (original behaviour) | 1.265 | 7.448 | 0.226 | 1.579 | 5.89x | - |
| (a) split(" ") -> split() | 1.283 | 7.598 | 0.226 | 1.579 | 5.92x | ratio +0.03 (+0.6%); eng t/w +0.018, hin t/w +0.150 |
| (b) per-line avg -> total/total | 1.253 | 7.403 | 0.221 | 1.583 | 5.91x | ratio +0.02 (+0.3%); eng t/w -0.012, hin t/w -0.045, eng t/c -0.005, hin t/c +0.004 |
| (c) remove .lower() | 1.229 | 7.448 | 0.220 | 1.579 | 6.06x | ratio +0.17 (+2.9%); eng t/w -0.036, eng t/c -0.006 |
| (d) remove NFC normalization | 1.265 | 7.448 | 0.226 | 1.579 | 5.89x | NO CHANGE |
| (e) chars = grapheme clusters (\X) | 1.265 | 7.448 | 0.226 | 2.450 | 5.89x | ratio unchanged; hin t/c +0.871 |
| (f) remove random.seed(1337) | 1.265 | 7.448 | 0.226 | 1.579 | 5.89x | NO CHANGE |
| (g) matched sentence pairs only | 1.265 | 7.804 | 0.230 | 1.627 | 6.17x | ratio +0.28 (+4.8%); eng t/w -0.0003, hin t/w +0.355, eng t/c +0.005, hin t/c +0.048 |
| ALL justified fixes (a+b+c+e), full corpora | 1.231 | 7.525 | 0.214 | 2.441 | 6.11x | ratio +0.23 (+3.8%) |
| ALL justified fixes (a+b+c+e) + (g) matched | 1.308 | 8.125 | 0.228 | 2.566 | 6.21x | ratio +0.33 (+5.5%) |

Diagnostics printed by the same run:
- eng: 10 lines, 0 changed by NFC, 10 contain uppercase, 1 empty "word" from `split(" ")`, 448 code points = 448 grapheme clusters.
- hin: 10 lines, 0 changed by NFC, 0 contain uppercase, 1 empty "word" from `split(" ")`, 290 code points vs 188 grapheme clusters.
- The only lines mentioning `random` in the original are `import random` and `random.seed(1337)`.

hin÷eng **tok/char** ratio (computed separately, same functions): baseline 7.00×, (e) graphemes 10.86×, (g) matched 7.06×,
all fixes 11.39×, all fixes + matched 11.24×.

**What each result means, in plain language:**
- **(a) moves the numbers. Counting error.** `"a  b".split(" ")` gives `['a', '', 'b']`, so a double space counts
  as an extra, empty word. Each file has one such line. With fewer (correct) words, tokens per word goes up.
  The effect is small (ratio +0.6%) because only 1 of 10 lines per file is affected.
- **(b) moves the numbers slightly.** The original averages each line's ratio, so a 6-word line counts as much as a
  12-word line. Total tokens ÷ total words treats every word equally, which is the usual definition of fertility.
  This is a choice of definition, not a crash-type bug. Its effect here is +0.3% on the ratio.
- **(c) moves the numbers, and only for English.** Hindi has no upper/lower case (0 of 10 lines change). Lowercasing
  therefore changes only the English text, making it *more* expensive under gpt2 (1.229 → 1.265 tok/word). Real
  traffic is not lowercased, so the original inflates English and shrinks the ratio. Ratio +2.9%, the largest of
  the code changes.
- **(d) does nothing on these files.** Both files are already NFC (0 lines changed). Removing it is not a fix; keeping
  NFC is harmless and could matter for other data. **Not a bug here.**
- **(e) changes only Hindi tok/char, and by a lot (1.579 → 2.450).** Devanagari writes one visible letter with several code points
  (consonant + vowel sign / virama). 290 code points form only 188 visible characters. English is unchanged (448 = 448).
  The tok/word ratio does not change. The report's "7.0× worse per character" therefore depends on what you call a
  character: 7.00× by code points, 10.86× by grapheme clusters. Report finding 2 says tok/char "confirms" tok/word, but that
  agreement disappears when the unit changes.
- **(f) does nothing.** `random` is imported and seeded but never used. It is dead code, **not a bug that affects results.**
- **(g) Surprise: the matched pairs make the ratio go UP (5.89 → 6.17×), not down.** I expected the mismatch to have inflated Hindi.
  On these 4 pairs it is the other way round: the unmatched English lines (acronyms, proper nouns) were costing gpt2
  roughly as much per word as the matched ones, while the unmatched Hindi lines were cheaper than the matched ones.
  **Caveat: this is 4 sentence pairs (about 26 eng words).** It shows that the mismatch moves the ratio by about 5% on this
  sample. It does not tell us which direction it would go on a real corpus.

**Why a+b+c+e count as "justified" and d, f do not:** a, b, c and e each move at least one number, and each one
makes the measurement closer to what the report claims to measure (real words, corpus-level fertility, unaltered text,
visible characters). d and f change nothing, so under the evidence rule they are not fixes. Of the four, b and e
are choices of definition rather than outright errors, and I have labelled them that way.
~~The effects do not simply add up: a+b+c+e together give +3.8%, while the sum of the individual changes is about +4.4%.~~
**[RETRACTED 2026-12-15, see Experiment 5: "+4.4%" was never computed. The measured sum is +3.86%; combined is +3.85%, so the effects DO roughly add up.]**

**Overall:** none of the code changes overturns the "about 6×" headline on these files: the range is 5.89×–6.21×. The bigger
problems so far are (1) the tok/char "confirmation" depends on the character unit (7.0× vs 10.9×), and (2) the sample is
10 non-parallel lines, so its sentence choice moves the ratio by about 5%. I have not tested whether any of this holds for another tokenizer.

**Next step:** Not started. Waiting for review.

## 2026-12-15 00:00 IST — Experiment 5: why is eng tok/word 1.265 in both baseline and (g)? + retraction

**Question:** In Experiment 4, eng tok/word was 1.265 for both the full sample and the 4 matched pairs. Is that a bug
(e.g. (g) not actually switching files) or a coincidence?

**Command:**
```
.venv/Scripts/python partA/per_line_breakdown.py > partA/per_line_results.md
```
(Original measurement choices: lowercase, `split(" ")`, per-line average, gpt2. The full tables are in `partA/per_line_results.md`.)

**Result: per-line tok/word (tokens / words):**

| eng line | tokens/words | tok/word | in matched set? |
|---|---|---|---|
| 1 Bengaluru International Airport… | 12/8 | 1.5000 | no |
| 2 The Quarterly Review meeting… | 9/7 | 1.2857 | no |
| 3 I bought this book yesterday… | 13/12 | 1.0833 | no |
| 4 Children are playing cricket… | 8/7 | 1.1429 | yes |
| 5 The train arrived exactly on time. | 7/6 | 1.1667 | yes |
| 6 NASA and ISRO announced… | 11/8 | 1.3750 | no |
| 7 Please keep the books  in the cupboard. | 10/8 | 1.2500 | yes |
| 8 We are visiting Mysuru next week. | 9/6 | 1.5000 | yes |
| 9 Do you want tea or coffee? | 7/6 | 1.1667 | no |
| 10 The GPU cluster ran out of memory… | 13/11 | 1.1818 | no |

| hin line | tokens/words | tok/word | in matched set? |
|---|---|---|---|
| 1 | 47/7 | 6.7143 | no |
| 2 | 61/8 | 7.6250 | no |
| 3 | 47/7 | 6.7143 | no |
| 4 (Mysuru) | 51/7 | 7.2857 | yes |
| 5 | 34/5 | 6.8000 | no |
| 6 (train) | 40/5 | 8.0000 | yes |
| 7 (cricket) | 59/7 | 8.4286 | yes |
| 8 | 35/4 | 8.7500 | no |
| 9 | 40/6 | 6.6667 | no |
| 10 (books) | 45/6 | 7.5000 | yes |

Means (printed by the script):
- eng full: 12.6521 / 10 = 1.2652056…  eng matched: (1.1429+1.1667+1.2500+1.5000) = 5.0595 / 4 = 1.2648809…
- hin full: 74.4845 / 10 = 7.4484524…  hin matched: 31.2143 / 4 = 7.8035714…

**What it means:** The same 1.265 is a **coincidence**, not a bug. The files did switch: the matched set has different lines
and a different raw value (1.26488 vs 1.26521). The 6 unmatched English lines sum to 12.6521 − 5.0595 = 7.5926, an average of
7.5926 / 6 = 1.2654, which is almost exactly the matched average. So taking them out barely moves the English mean.
On the Hindi side the unmatched lines average (74.4845 − 31.2143) / 6 = 43.2702 / 6 = 7.2117, lower than the matched 7.8036.
Removing them therefore raises Hindi and the ratio. This confirms the explanation I gave in Experiment 4.

**Retraction of "+4.4%":** In Experiment 4 I wrote that "the sum of the individual changes is about +4.4%". I never computed that number,
which breaks the "never estimate" rule. Measured now:
```
.venv/Scripts/python partA/sum_check.py
```
| change | hin/eng ratio (full precision) | % change vs 5.887147684016937 |
|---|---|---|
| (a) | 5.92212053477289 | +0.5941% |
| (b) | 5.907624633431085 | +0.3478% |
| (c) | 6.058957654723128 | +2.9184% |
| (e) | 5.887147684016937 | +0.0000% |
| **sum of a+b+c+e** | | **+3.8603%** |
| **combined a+b+c+e** | 6.1137295081967205 | **+3.8488%** |

So the individual effects do roughly add up (3.86% vs 3.85%). The "+4.4%" statement is retracted and struck through in Experiment 4.

**Next step:** see Experiments 6–7.

## 2026-12-15 00:01 IST — Experiment 6: Unicode versions of the libraries used

**Commands:**
```
.venv/Scripts/python -c "import regex, unicodedata; print(regex.__version__, unicodedata.unidata_version)"
grep -i "unicode" .venv/Lib/site-packages/regex-*.dist-info/METADATA | head -1
```
**Result:**
- `regex.__version__` = **2026.12.10**. The module has **no runtime attribute** for its Unicode version (`dir(regex)` shows only
  `DEFAULT_VERSION`, `VERSION0`, `VERSION1`, `UNICODE`, `__version__`, and `VERSION0/1` are regex syntax modes, not Unicode versions).
  Its package METADATA says: "This module supports **Unicode 18.0.0**." That is the package's documented claim; I could not check it at runtime.
- Python 3.13.15 `unicodedata.unidata_version` = **15.1.0**. This is what `fertility.py` uses for NFC.

**What it means:** Grapheme clustering (regex, Unicode 18.0.0) and NFC (Python, Unicode 15.1.0) use different Unicode versions.
I have not tested whether this affects these samples. Since NFC changed 0 lines (Experiment 4), it is unlikely to matter here, but that is unverified.

## 2026-12-15 00:03 IST — Experiment 7: report claim 3 ("any tokenizer will struggle") + bytes

**Hypothesis:** Report finding 3 says Hindi's cost is "a property of the script, not the tokenizer". If that is true, a multilingual
tokenizer trained with Hindi data (XLM-R) should show a hin/eng ratio similar to gpt2's. If the ratio drops substantially,
the tokenizer is a major factor, at least on these samples.

**Command (corrected measurement a+b+c+e: split(), total/total, no lowercase, grapheme chars; NFC kept):**
```
.venv/Scripts/python partA/tokenizer_compare.py > partA/tokenizer_compare_results.md
```
Versions: tiktoken 0.14.0, transformers 5.27.1, tokenizers 0.23.3, regex 2026.12.10. XLM-R loaded as `XLMRobertaTokenizer`,
HF snapshot `e73636d4f797dec63c3081bb6ed5c7b0bb3f2089` (downloaded to `~/.cache/huggingface`, outside the repo).
Sanity check: the gpt2 rows equal the Experiment 4 "ALL justified fixes" row (1.231 / 7.525 / 0.214 / 2.441, 6.11×).
The script also asserts that `analyze()` agrees with its own totals.

**Result: corpus size (tokenizer-independent; NFC, stripped, not lowercased, newlines excluded):**

| lang | words (split()) | code points | graphemes | UTF-8 bytes | bytes/code point | bytes/grapheme |
|---|---|---|---|---|---|---|
| eng | 78 | 448 | 448 | 448 | 1.0000 | 1.0000 |
| hin | 61 | 290 | 188 | 764 | 2.6345 | 4.0638 |

**Per tokenizer:**

| tokenizer | lang | tokens | tok/word | tok/grapheme | tok/byte | unk tokens |
|---|---|---|---|---|---|---|
| gpt2 | eng | 96 | 1.231 | 0.214 | 0.2143 | n/a |
| gpt2 | hin | 459 | 7.525 | 2.441 | 0.6008 | n/a |
| xlm-roberta-base | eng | 97 | 1.244 | 0.217 | 0.2165 | 0 |
| xlm-roberta-base | hin | 88 | 1.443 | 0.468 | 0.1152 | 0 |

**hin ÷ eng ratios:**

| tokenizer | tok/word | tok/grapheme | tok/byte |
|---|---|---|---|
| gpt2 | 6.11× | 11.39× | 2.80× |
| xlm-roberta-base | **1.16×** | 2.16× | 0.53× |

**Worked example (hin line 8, "मुझे थोड़ा पानी चाहिए।", 4 words):**
- XLM-R: 5 tokens: `['▁मुझे', '▁थोड़ा', '▁पानी', '▁चाहिए', '।']`, i.e. one token per word plus the full stop.
- gpt2: 35 tokens. The first 8 are `b'\xe0\xa4', b'\xae', b'\xe0\xa5', b'\x81', ...`, ~~so each Devanagari code point (3 UTF-8 bytes)
  is split into about 2 byte-fragment tokens.~~ gpt2 has almost no merges for Devanagari.
  **[CORRECTION 2026-12-15, see Experiment 8: "about 2" was never computed. Measured: 35 tokens ÷ 22 code points =
  1.59 tokens per code point on this line (1.5909090909090908). 32 of the 35 tokens are not complete UTF-8 text on their own.]**

**What it means (sample-level only):**
- The hin/eng tok/word ratio changes **substantially and downward**: 6.11× (gpt2) → 1.16× (XLM-R), on the same text
  with the same corrected script. English barely changes between tokenizers (1.231 vs 1.244). The whole difference is on the Hindi side
  (7.525 → 1.443). XLM-R produced 0 unknown tokens, so its low count is not caused by dropping Hindi text as `<unk>`.
- On these samples this contradicts report claim 3 ("any tokenizer will struggle … property of the script, not the tokenizer").
  The same Hindi text costs very different amounts depending on the tokenizer.
- Bytes: Hindi uses 2.63 UTF-8 bytes per code point (4.06 per grapheme); English uses 1.00. gpt2 is a byte-level BPE, so this partly explains
  gpt2's cost. But even per byte, gpt2 spends 2.80× more tokens on Hindi than English (0.6008 vs 0.2143). The extra bytes alone do not explain the gap;
  gpt2 also has far fewer merges for Hindi bytes.
- Per the instructions, I draw **no conclusions about real-world ratios**: 10 non-parallel lines per language is far too small and not like-for-like.
  The only claim is that on these samples the ratio changes substantially, and downward, when the tokenizer changes.

**Next step:** Not started. Waiting for review.

## 2026-12-15 00:25 IST — Experiment 8: writing partA/EXPLAINER.md, and the new measurements it needed

**Goal:** Write a plain-language walkthrough of items 1–7 with exact commands and unrounded numbers (`partA/EXPLAINER.md`, commit `79f21cf`).
Writing it needed three explanations that I had not measured before. I measured them instead of guessing. I collected all other numbers
in the explainer again at full precision from `partA/audit_flaws.py`, `partA/sum_check.py` and `partA/tokenizer_compare.py` logic. No repo files
changed during measurement; I used `python -B` so no `__pycache__` was written.

### 8a. Why Hindi has 290 code points but 188 graphemes

**Hypothesis:** Combining marks (vowel signs, virama, nukta) attach to the character before them, and conjuncts join two consonants
into one grapheme. Together they should explain the drop from 290 to 188.

**Command:**
```
.venv/Scripts/python -B -c "import sys,unicodedata,regex; sys.stdout.reconfigure(encoding='utf-8'); L=[unicodedata.normalize('NFC',l.strip()) for l in open('starter_kit/corpus_sample/hin_sample.txt',encoding='utf-8') if l.strip()]; s=''.join(L); m=sum(unicodedata.category(c) in ('Mn','Mc') for c in s); g=[x for l in L for x in regex.findall(r'\X',l)]; c=[x for x in g if sum(unicodedata.category(ch)=='Lo' for ch in x)>1]; print(len(s), m, len(s)-m, len(c), len(g), c)"
```
**Result:** `290 95 195 7 188 ['ल्की', 'फ़्ते', 'क्या', 'ट्रे', 'च्चे', 'क्रि', 'फ़्त']`

**What it means:**
- 290 code points − 95 combining marks (Unicode categories Mn + Mc) = 195 grapheme starts.
- 7 graphemes are conjuncts containing two base letters (category Lo) joined by a virama. That merges 7 more: 195 − 7 = **188**. The numbers add up exactly.
- Example: फ़्ते is one grapheme made of 5 code points, U+092B U+093C U+094D U+0924 U+0947.
- The conjunct rule depends on the regex module's Unicode rules (regex 2026.12.10, which documents Unicode 18.0.0). I have not tested older versions.

### 8b. Which English lines lowercasing makes longer (explains change (c))

**Hypothesis:** Change (c) lowered English tok/word, so lowercasing must have *added* tokens to some English lines.

**Command:**
```
.venv/Scripts/python -B -c "import tiktoken; e=tiktoken.get_encoding('gpt2'); L=open('starter_kit/corpus_sample/eng_sample.txt',encoding='utf-8').read().splitlines(); [print(n, [e.decode([t]) for t in e.encode(L[n-1])], [e.decode([t]) for t in e.encode(L[n-1].lower())]) for n in (2,6,10)]; print(sum(len(e.encode(l)) for l in L), sum(len(e.encode(l.lower())) for l in L))"
```
(Lines 2, 6 and 10 were chosen because a full per-line comparison of cased and lowercased token counts showed that only these differ:
cased 8/10/12 vs lowercased 9/11/13. All other lines are equal.)

**Result:**
- line 2: `' Thursday'` (1 token) → `' th', 'ursday'` (2)
- line 6: `'NASA'` (1) → `'n', 'asa'` (2). `' IS','RO'` → `' is','ro'` is 2 tokens either way.
- line 10: `' GPU'` (1) → `' g', 'pu'` (2)
- Totals: **96 tokens as written, 99 lowercased.**

**What it means:** In gpt2's vocabulary these capitalized forms are single tokens and the lowercase forms are not. Lowercasing made English
3 tokens more expensive than the real text. Hindi is unaffected (459 either way, no case). This is why removing `.lower()` raises the hin/eng ratio.

### 8c. GPT-2 fragment count on "मुझे थोड़ा पानी चाहिए।" (hin line 8)

**Command:**
```
.venv/Scripts/python -B -c "import tiktoken; e=tiktoken.get_encoding('gpt2'); l=open('starter_kit/corpus_sample/hin_sample.txt',encoding='utf-8').read().splitlines()[7]; ids=e.encode(l); bad=[i for i in ids if '\ufffd' in e.decode_single_token_bytes(i).decode('utf-8','replace')]; empty=[i for i in ids if not e.decode_single_token_bytes(i).decode('utf-8','ignore')]; print(len(ids), len(bad), len(l), len(empty), len(ids)/len(l))"
```
**Result:** `35 32 22 29 1.5909090909090908`, which is:
- 35 tokens;
- 32 tokens that are not complete UTF-8 text on their own;
- 22 code points;
- 29 tokens that contain *no* valid text at all;
- 1.59 tokens per code point.

**What it means:** Nearly all of GPT-2's tokens for this line are pieces of a character's bytes. The 32-vs-29 difference is 3 tokens that mix one valid
character (e.g. a space) with a byte fragment. "Not complete text" (32) is the correct count for "fragment tokens". 29 undercounts them.

**Surprise / correction:** Experiment 7 said gpt2 splits each code point into "about 2" fragment tokens. I never computed that. The measured value is
1.59 tokens per code point. The Experiment 7 line is now struck through with a correction note under it, and the original text is still visible.

### 8d. Rounding check on the report's "7.0×"

**Command:** `.venv/Scripts/python partA/audit_flaws.py` (baseline row) plus arithmetic on its printed values.

**Result:**
- The report's 7.0× is the tok/char ratio. Unrounded (1.5791082199963777 / 0.2256359380861302) it is 6.998478315956908.
- Dividing the rounded printed values (1.579 / 0.226) gives 6.987.
- Both round to 7.0×, so the report's figure is consistent with either. The explainer uses the unrounded value.

**Next step:** Not started (Step 5 not begun). Waiting for review.

**[CORRECTION to Experiment 8 timestamp] Measurements taken ~00:25 IST; entry written and committed at 00:37 IST.**

## 2026-12-15 13:00 IST — Experiment 9: build the FLORES-200 devtest eval corpus (Step 5) (measured at 12:57–12:59 IST)

**Goal / hypothesis:** Replace the 10-line non-parallel samples with a real parallel corpus: FLORES-200 devtest, 1012 sentences each for
eng_Latn, hin_Deva, kan_Knda, tam_Taml and tel_Telu. Use the plain-text tarball and the standard library only (the `datasets`, pyarrow and parquet route
is blocked on this machine). Expectation: 5 files × 1012 aligned, non-empty lines.

### 9a. Download and extract
**Command:** `.venv/Scripts/python -B partA/prep_corpus.py`

**First run — dead end (my mistake):** the download worked (`HTTP 200, Content-Length: 25585843`, 25,585,843 bytes, tarball SHA-256
`b8b0b76783024b85797e5cc75064eb83fc5288b41e9654dabc7be6ae944011f6`), but extraction failed:
```
ERROR: not found in tarball: ['flores200_dataset/devtest/eng_Latn.devtest', ...]
```
I had guessed the member paths. Listing the tarball showed 414 members, all starting with `./`
(e.g. `./flores200_dataset/devtest/eng_Latn.devtest`). I fixed the path prefix in `prep_corpus.py` and re-ran. The source did not change.
Listing command:
```
.venv/Scripts/python -B -c "import tarfile; t=tarfile.open('downloads/flores200_dataset.tar.gz','r:gz'); n=t.getnames(); print(len(n), n[:8], [x for x in n if 'eng_Latn' in x])"
```

**Second run result:** the 5 files were written byte-for-byte (SHA-256 of each written file equals its tarball member):

| file | bytes | SHA-256 |
|---|---|---|
| partA/corpus/eng.txt | 133108 | 612e9fbe87997617c0fa8fa8929654a4f49b728d96738112c2b86ef6a1d78d88 |
| partA/corpus/hin.txt | 338106 | 5f5fd39acadca29fb044a0398e81869e48f37de979df086f2fad4a7d1fd2d015 |
| partA/corpus/kan.txt | 376492 | 58e8ed5ef79cfd9994e7d4010d22b5ce72c3559f0c8e988fbde11fa58a720cd8 |
| partA/corpus/tam.txt | 422653 | a18b26bf278e458f085c70173d6789d6108cb2e3346c81a1bd0f8aceb4ea30e4 |
| partA/corpus/tel.txt | 354723 | 2dc641b4fb69347efe4b0c0f2063372c643f20c664b41a1f4421b69ba2a06420 |

### 9b. Parallelism check (same command)
- Every file: **1012 lines, 0 empty/blank lines**, trailing newline, 0 `\r` bytes, no BOM. Status OK for all 5.
- The tarball README says: "dev/ and devtest/ contains the sentences in same order for each language."
- 3 example rows (1, 506, 1012) are printed in full by the script. Row 506: eng "Feral children may have experienced severe child abuse or trauma
  before being abandoned or running away." and the hin/kan/tam/tel lines in the same position all contain the corresponding content
  (e.g. hin "… गंभीर बाल दुर्व्यवहार या आघात …"). **The alignment is real, unlike the 10-line samples.**
- **Surprises in the example rows:**
  - Row 1 Tamil/Telugu start with runs of quotes (`"""`, `"""""""`).
  - Row 506 Hindi ends with an ASCII `|`, not `।`.
  - Row 1012 Telugu appears to translate only the first clause (my reading; to verify).

### 9c. Per-language stats + quirks
**Command:** `.venv/Scripts/python -B partA/corpus_stats.py > partA/corpus_stats_results.md`
(Full output is in that file. Stats are on lines exactly as stored.)

| lang | sentences | words (split()) | graphemes | UTF-8 bytes | double-space lines | NFC-changed lines |
|---|---|---|---|---|---|---|
| eng | 1012 | 21901 | 131966 | 132096 | 0 | 0 |
| hin | 1012 | 25643 | 85977 | 337094 | 6 | 93 |
| kan | 1012 | 16100 | 90471 | 375480 | 213 | 7 |
| tam | 1012 | 16775 | 99724 | 421641 | 75 | 2 |
| tel | 1012 | 16938 | 76602 | 353711 | 136 | 1 |

Extra columns from the same run:
- leading/trailing whitespace lines: eng 0, hin 18, kan 83, tam 0, tel 30
- lines with uppercase: eng 1012, hin 38, kan 66, tam 66, tel 141
- lines containing `""`: eng 0, hin 0, kan 0, tam 60, tel 68

**What NFC changes** (same run):
- **hin:** U+095C DDDHA (47 lines), U+095B ZA (37), U+095E FA (12), U+095D RHA (9), U+0959 KHHA (2).
  These are precomposed nukta letters that NFC splits into base letter + nukta.
- **kan:** U+0CD5 LENGTH MARK (6 lines) and U+0CC2 (1).
- **tel:** U+0C56 AI LENGTH MARK (1 line).
- **eng, tam:** none listed. Note that tam shows 2 NFC-changed lines but no code point that disappears completely, so its change is a reordering
  or composition that keeps the same set of code points. Not investigated further.

**Hindi sentence-final characters** (after rstrip): `.` 663, `।` 302, `”` 18, `|` 17, `,` 2. Command:
```
.venv/Scripts/python -B -c "import sys, collections; sys.stdout.reconfigure(encoding='utf-8'); L=open('partA/corpus/hin.txt',encoding='utf-8').read().split('\n')[:-1]; print(collections.Counter((l.rstrip()[-1:] or '<empty>') for l in L).most_common(5))"
```
(I ran the same count for all 5 languages in one loop. The last character is `"` for eng 23, kan 6, tam 60, tel 68 lines.)

**Domain** (from `metadata_devtest.tsv` in the tarball): all 1012 rows come from en.wikibooks.org 351, en.wikinews.org 341 and en.wikivoyage.org 320,
281 distinct articles. English is the source language.
```
.venv/Scripts/python -B -c "import tarfile, collections, urllib.parse; t=tarfile.open('downloads/flores200_dataset.tar.gz','r:gz'); m=t.extractfile('./flores200_dataset/metadata_devtest.tsv').read().decode('utf-8').splitlines()[1:]; print(len(m), collections.Counter(urllib.parse.urlparse(l.split('\t')[0]).netloc for l in m).most_common())"
```

**License:** the tarball README does not mention one. Checked online on 2026-12-15:
- The `facebookresearch/flores` root README "Licenses" section says "FLORES-200: CC-BY-SA 4.0".
- The repo root contains `LICENSE_CC-BY-SA`. The GitHub API reports the license as "Other"/NOASSERTION, because the repo has several license files.
- The flores200 sub-README states no license but notes the repo "is no longer being updated" (newer: openlanguagedata/flores).

The license is recorded in `partA/corpus/LICENSE_NOTE.md` and `partA/CORPUS.md`.

### 9d. Re-test of the "does nothing" claims, (d) NFC and (c) lowercasing, on this corpus
**Command:** same `corpus_stats.py` run, using the gpt2 tokenizer and the original measurement otherwise
(lowercase, split(" "), per-line average, code-point chars, NFC on).

| config | eng tok/word | hin tok/word | kan tok/word | tam tok/word | tel tok/word |
|---|---|---|---|---|---|
| baseline | 1.2873650861783383 | 7.865102262246349 | 22.569814271755327 | 25.12700532444815 | 20.56561213365397 |
| (c) no .lower() | 1.2444278318059754 | 7.864744848400067 | 22.568569626947852 | 25.125554610684553 | 20.559786102325468 |
| (d) no NFC | 1.2873650861783383 (same) | 7.856388053004132 | 22.57227476892406 | 25.127267562210385 | 20.566205019029464 |

| config | total tokens eng / hin / kan / tam / tel |
|---|---|
| baseline | 27994 / 200696 / 367388 / 420194 / 350848 |
| (c) no .lower() | 27044 (−950) / 200688 (−8) / 367366 (−22) / 420171 (−23) / 350748 (−100) |
| (d) no NFC | 27994 (0) / 200475 (−221) / 367427 (+39) / 420200 (+6) / 350863 (+15) |

÷eng tok/word ratios:
- **baseline:** hin 6.1095, kan 17.5318, tam 19.5182, tel 15.9750
- **(c):** hin 6.3200, kan 18.1357, tam 20.1904, tel 16.5215
- **(d):** hin 6.1027, kan 17.5337, tam 19.5184, tel 15.9754

**What it means:**
- **(d) NFC: the earlier "does nothing" was specific to the 10-line sample. On FLORES it changes the numbers.**
  - It is identical only for English.
  - For Hindi, NFC *adds* 221 gpt2 tokens: decomposing ड़ etc. into base + nukta gives more byte-level pieces. Removing NFC lowers Hindi tok/word by 0.008714.
  - For kan/tam/tel, NFC *removes* a few tokens (+39/+6/+15 tokens when it is removed).
  - Every effect is ≤0.11% of each language's total tokens (221 / 200696 = 0.11%), and the hin÷eng ratio moves 6.1095 → 6.1027.
  - It is real but tiny. Keeping or dropping NFC is a definition choice (which form does real traffic arrive in?), not a bug. I have not measured which form production text uses.
- **(c) lowercasing:**
  - Still mainly an English effect: −950 tokens when lowercasing is removed (−3.4% of 27994).
  - The Indic files contain some Latin-script text (38–141 lines with uppercase), so lowercasing now also changes them slightly (−8 to −100 tokens).
  - The one-sided effect on the ratios remains: hin÷eng 6.1095 → 6.3200, and similar for the others.
- **Not a conclusion yet:** the per-word ratios for kan/tam/tel (16–20×) are partly a denominator effect. These languages have far fewer words for the same content
  (16100–16938 vs eng 21901). I am not interpreting these ratios until the corrected comparison (total tokens on the same sentences) is run, which is a later step.

**Next step:** Not started (Step 6 not begun). Waiting for review of `partA/CORPUS.md` (DRAFT).

## 2026-12-15 13:15 IST — Experiment 10: A2 flaw table on FLORES + corrected multi-tokenizer analysis (Step 6) (measured at 13:13–13:14 IST)

### 10a. Flaw table (a)–(f) on FLORES-200 devtest, gpt2

**Hypothesis:** The toy sample (10 lines, 1 double-space line per file) understated (a), because Kannada has 213 double-space lines.
The other effects may also differ in size now that the text is bigger and genuinely parallel.

**Command:** `.venv/Scripts/python -B partA/audit_flores.py > partA/audit_flores_results.md`
Each change is made alone against the original method (strip+NFC, lowercase, split(" "), per-line average, code points, seed).
Full-precision values are in the results file.

**Result: % change in the ratio to English (tok/word), FLORES vs toy sample (toy had hin only):**

| change | hin FLORES | kan | tam | tel | hin TOY (Exp. 4/5) | bigger or smaller than toy (hin) |
|---|---|---|---|---|---|---|
| (a) split() | +0.0226% | **+1.9914%** | +0.4985% | +1.2848% | +0.5941% | smaller for hin; kan/tel are far larger than anything on the toy sample |
| (b) total/total | +0.1993% | −0.5008% | −0.1918% | +0.0301% | +0.3478% | smaller; the sign now differs by language |
| (c) no .lower() | **+3.4457%** | +3.4447% | +3.4444% | +3.4211% | +2.9184% | **bigger** |
| (d) no NFC | −0.1108% | +0.0109% | +0.0010% | +0.0029% | 0 (no change) | appeared (was exactly 0) |
| (e) graphemes | 0 on tok/word | 0 | 0 | 0 | 0 | same: only tok/char moves |
| (f) no seed | NO CHANGE | NO CHANGE | NO CHANGE | NO CHANGE | NO CHANGE | same: nothing |

**(a) detail** (after the original strip+NFC+lowercase; "empty words" = extra words created by split(" ")):

| lang | lines with a double space | words split(" ") | words split() | empty "words" | extra |
|---|---|---|---|---|---|
| eng | 0 | 21901 | 21901 | 0 | 0% (NO CHANGE) |
| hin | 6 | 25649 | 25643 | 6 | 0.0234% |
| kan | 208 | 16477 | 16100 | 377 | 2.3416% |
| tam | 75 | 16875 | 16775 | 100 | 0.5961% |
| tel | 136 | 17177 | 16938 | 239 | 1.4110% |

(Kannada shows 208 here, not the 213 from Experiment 9, because `strip()` runs first. 5 lines had their double space only at the start or end.)

**What it means:**
- **(a) is a real bug, and on FLORES its size depends on the language.** For Kannada it inflates the word count by 2.34% and understates
  kan tok/word by 1.99%. For Hindi it is now negligible (+0.02%).
- **(c) is the largest effect and grew:** +3.4% on every Indic ratio. Lowercasing makes English 950 gpt2 tokens *more* expensive (27994 vs 27044),
  so every ratio to English shrinks by about the same amount. It is a one-sided distortion.
- **(d) NFC** is no longer zero, but it stays tiny (≤0.11%). It is a definition choice.
- **(b)** is under 0.6% on the ratio, with mixed sign. It is a definition choice.
- **(e)** never changes tok/word.
- **(f)** does nothing.
- **Surprise in (e):** English tok/char changed slightly (0.21405492896120265 → 0.21405652260381) even though the raw English text has code points = graphemes.
  Cause, found by checking every line: eng line 943 starts with "İzmir". `.lower()` turns U+0130 (İ) into "i" + U+0307 COMBINING DOT ABOVE, which is 2 code points
  but 1 grapheme. So lowercasing even changes the character count. Command:
  ```
  .venv/Scripts/python -B -c "import sys, unicodedata, regex; sys.stdout.reconfigure(encoding='utf-8'); L=open('partA/corpus/eng.txt',encoding='utf-8').read().split('\n')[:-1]; [print(i, len(l), len(p), len(regex.findall(r'\X',p)), l[:40]) for i,l in enumerate(L,1) for p in [unicodedata.normalize('NFC',l.strip()).lower()] if len(p)!=len(regex.findall(r'\X',p)) or len(l)!=len(l.lower())]"
  ```
  Output: `943 153 154 153 İzmir is the third largest ...`

### 10b. Corrected analysis: 3 tokenizers × 5 languages

**Hypothesis:** On a genuinely parallel corpus, total tokens for the same sentences (tokens per sentence) is the like-for-like cost comparison.
Per-word, per-grapheme and per-byte ratios will disagree with it, in a predictable direction, because the denominators differ by script and morphology.
Report claim 3 ("any tokenizer will struggle") will fail if a multilingual tokenizer has small ratios.

**Command:** `.venv/Scripts/python -B partA/corrected_analysis.py > partA/corrected_analysis_results.md`
- Method: text exactly as stored (no strip, no NFC, no lowercase); total tokens ÷ total units; HF add_special_tokens=False.
- Units: words 21901/25643/16100/16775/16938, graphemes 131966/85977/90471/99724/76602, bytes 132096/337094/375480/421641/353711 (eng/hin/kan/tam/tel).
- **cl100k_base downloaded and loaded fine** via tiktoken; no error, so it was not skipped. It is cached in tiktoken's cache directory, outside the repo.

**Result: total tokens (eng / hin / kan / tam / tel):**
- gpt2: 27044 / 200483 / 367504 / 420177 / 350797
- xlm-roberta-base: 30661 / 38222 / 41482 / 41357 / 40377 (unk tokens: 0/0/0/0/**5** for tel)
- cl100k_base: 27182 / 129364 / 240818 / 207772 / 225286

**Ratio to English per denominator:**

| tokenizer | lang | per sentence | per word | per grapheme | per byte |
|---|---|---|---|---|---|
| gpt2 | hin | 7.4132 | 6.3314 | 11.3785 | 2.9050 |
| gpt2 | kan | 13.5891 | 18.4854 | 19.8218 | 4.7807 |
| gpt2 | tam | 15.5368 | 20.2844 | 20.5600 | 4.8675 |
| gpt2 | tel | 12.9713 | 16.7721 | 22.3464 | 4.8442 |
| xlm-r | hin | 1.2466 | 1.0647 | 1.9134 | 0.4885 |
| xlm-r | kan | 1.3529 | 1.8404 | 1.9734 | 0.4760 |
| xlm-r | tam | 1.3488 | 1.7610 | 1.7849 | 0.4226 |
| xlm-r | tel | 1.3169 | 1.7027 | 2.2687 | 0.4918 |
| cl100k | hin | 4.7592 | 4.0647 | 7.3049 | 1.8650 |
| cl100k | kan | 8.8595 | 12.0516 | 12.9229 | 3.1168 |
| cl100k | tam | 7.6437 | 9.9795 | 10.1150 | 2.3947 |
| cl100k | tel | 8.2881 | 10.7165 | 14.2782 | 3.0952 |

**Uncertainty of the tokens-per-sentence ratio to English:**
- Paired bootstrap: 1000 resamples, numpy default_rng(1337), the same 1000 index sets for every language and tokenizer. 95% = 2.5/97.5 percentiles.
- Per-sentence ratio r_i = tokens_lang[i] / tokens_eng[i].

| tokenizer | lang | point | 95% interval | per-sentence median | p10 | p90 |
|---|---|---|---|---|---|---|
| gpt2 | hin | 7.4132 | [7.3225, 7.5007] | 7.4000 | 5.7067 | 9.4329 |
| gpt2 | kan | 13.5891 | [13.4296, 13.7469] | 13.5137 | 10.5320 | 17.3885 |
| gpt2 | tam | 15.5368 | [15.3476, 15.7053] | 15.5969 | 12.1282 | 19.7950 |
| gpt2 | tel | 12.9713 | [12.8090, 13.1296] | 12.9535 | 9.9571 | 16.8428 |
| xlm-r | hin | 1.2466 | [1.2352, 1.2569] | 1.2500 | 1.0000 | 1.5000 |
| xlm-r | kan | 1.3529 | [1.3376, 1.3664] | 1.3333 | 1.0625 | 1.6667 |
| xlm-r | tam | 1.3488 | [1.3342, 1.3619] | 1.3470 | 1.0556 | 1.6667 |
| xlm-r | tel | 1.3169 | [1.3027, 1.3319] | 1.3103 | 1.0000 | 1.6517 |
| cl100k | hin | 4.7592 | [4.7053, 4.8124] | 4.7603 | 3.7500 | 5.9444 |
| cl100k | kan | 8.8595 | [8.7535, 8.9631] | 8.8305 | 6.8575 | 11.4474 |
| cl100k | tam | 7.6437 | [7.5570, 7.7266] | 7.6850 | 5.9451 | 9.6547 |
| cl100k | tel | 8.2881 | [8.1868, 8.3948] | 8.2847 | 6.2869 | 10.7607 |

**Sensitivity: collapse runs of 2+ `"` to one, tam/tel only, in memory** (60 tam lines with 157 quote chars removed; 68 tel lines with 335 removed; 0 eng lines affected):

| tokenizer | tam tokens | tel tokens | tok/sentence ratio tam | tel |
|---|---|---|---|---|
| gpt2 | −17 (−0.0040%) | −75 (−0.0214%) | 15.5368 → 15.5362 | 12.9713 → 12.9686 |
| xlm-r | −157 (−0.3796%) | −335 (−0.8297%) | 1.3488 → 1.3437 | 1.3169 → 1.3060 |
| cl100k | −10 (−0.0048%) | −47 (−0.0209%) | 7.6437 → 7.6434 | 8.2881 → 8.2863 |

**What it means, in plain language:**
- **The tokenizer dominates everything else.** For the same 1012 sentences, Hindi costs 7.41× English with gpt2, 4.76× with cl100k_base
  and 1.25× with XLM-R. Tamil costs 15.54×, 7.64× and 1.35×. Report claim 3 ("any tokenizer will struggle … a property of the script") is contradicted
  on a real parallel corpus. All three intervals are far apart.
- **The report's 5.89× understated gpt2's real Hindi cost on parallel text: it is 7.41× [7.32, 7.50] per sentence.** Its two biggest causes:
  - (c) lowercasing made English look more expensive;
  - per-word counting: Hindi uses more words than English for the same content (25643 vs 21901), so dividing by words shrinks Hindi's ratio (6.33 per word vs 7.41 per sentence).
  For the Dravidian languages it is the other way round: they use fewer words (agglutination), so per-word ratios *overstate* them (kan 18.49 per word vs 13.59 per sentence).
  Per-byte ratios understate every Indic language, because those scripts use 3 bytes per code point.
- **The intervals are narrow (about ±1.2%), but individual sentences vary a lot.** gpt2 Hindi runs from 5.71× (p10) to 9.43× (p90).
  The *average* cost ratio is well determined on FLORES; the cost of any single request is not.
- **The doubled-quote artifact does not matter for gpt2/cl100k (≤0.02%).** It matters slightly for XLM-R (tel −0.83%), and there the tokens removed
  exactly equal the quote characters removed (157 and 335), consistent with XLM-R giving each `"` its own token. It shifts no conclusion.
- **Surprise:** XLM-R uses *more* tokens than gpt2 for English (30661 vs 27044), so its small ratios come partly from a larger English denominator.
  XLM-R also produced 5 unk tokens in Telugu (not investigated).

**Which single number should drive routing and cost decisions, and why:**
- The number is **the tokens-per-sentence ratio to English on parallel text (equivalently, total tokens for the same content), for the
  tokenizer of the model you would actually serve, reported with its interval.**
- **What the denominator holds constant:** the *meaning*. Every language encodes the same 1012 sentences, so the ratio answers "how many more tokens do I pay
  to say the same thing?", which is what per-request cost and context usage depend on.
- **Why not the others:**
  - Words, graphemes and bytes are not the same amount of meaning across languages (25643 Hindi words vs 16100 Kannada words for identical content).
    So per-unit ratios mix the tokenizer with the language's spelling and grammar, and they disagree with each other by up to 5× (gpt2 kan: 4.78 per byte vs 19.82 per grapheme).
  - Per-unit fertility is still useful for *diagnosing* a tokenizer (e.g. per byte shows gpt2 barely merges Indic bytes: about 1 token per byte for kan/tam/tel),
    but not for pricing.
- **What this choice assumes:**
  1. The translations are faithful and complete, so line i holds the same content. FLORES English is the *source* and the others are translations,
     which can be more formal or longer or shorter than text people write natively. Example: tel row 1012 appears to drop a clause (Exp. 9, to verify).
  2. FLORES-style Wikipedia-family text resembles production traffic. The bootstrap interval only covers sentence-sampling noise *within FLORES*;
     it does not cover domain shift, code-mixing or romanized input.
  3. Cost and latency scale with token count, with the same price per token regardless of language. Output length in each language also matters and was not measured.
  4. The tokenizer measured is the one actually served. Only gpt2, xlm-roberta-base and cl100k_base were measured; XLM-R is an encoder, used here only as a tokenizer.

**Next step:** Not started (Step 7 not begun). Waiting for review.

**[2026-12-15 13:16 IST CORRECTION to Experiment 10, two approximations replaced by computed values]**
- "The intervals are narrow (about ±1.2%)": computed from `partA/corrected_analysis_results.md`, the largest relative distance from the point estimate to an interval end is
  **0.91% (xlm-r hin) to 1.29% (tel, largest)** across all 12 tokenizer×language rows.
- "they disagree with each other by up to 5× (gpt2 kan: 4.78 per byte vs 19.82 per grapheme)": computed max/min across the four denominators is
  **at most 4.61× (tel; xlm-r)**. The gpt2 kan example is **19.8218 / 4.7807 = 4.15×**, not "up to 5×".
- Command: `.venv/Scripts/python -B -c "<regex parse of partA/corrected_analysis_results.md; see AI_USAGE>"`, which printed
  `max half-width %: (1.2873879417478074, 'tel') min: (0.9144874057436111, 'hin')` and `max spread: (4.613054087027247, 'hf', 'tel') gpt2 kan: 4.146212897692806`.
  (The label 'hf' is xlm-roberta-base. My parse split the name at the colon.)

**[CORRECTION to the note above: the exact command, which I had only referenced]**
```
.venv/Scripts/python -B -c "
import re
t=open('partA/corrected_analysis_results.md',encoding='utf-8').read()
w=[]
for m in re.finditer(r'\| (\w+) \| ([\d.]+) \| \[([\d.]+), ([\d.]+)\]',t):
    p,lo,hi=map(float,m.groups()[1:]); w.append((max((p-lo)/p,(hi-p)/p)*100,m.group(1)))
print('max half-width %:', max(w), 'min:', min(w))
sp=[]
for sec in re.split(r'### ',t):
    if 'per denominator' in sec:
        tok=sec.split(':')[0]
        for m in re.finditer(r'\| (hin|kan|tam|tel) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \|',sec):
            v=list(map(float,m.groups()[1:])); sp.append((max(v)/min(v),tok,m.group(1)))
print('max spread:', max(sp), 'gpt2 kan:', [s for s in sp if s[1]=='gpt2' and s[2]=='kan'])
"
```
(stamped 2026-12-15 13:16 IST)

## 2026-12-15 13:23 IST — Experiment 11: CORPUS.md fixes, alignment check, XLM-R unknowns, whitespace sensitivity (measured at 13:20–13:21 IST)

### 11a. Hindi sentence-final marks: complete count
**Command:**
```
.venv/Scripts/python -B -c "import sys, collections; sys.stdout.reconfigure(encoding='utf-8'); L=open('partA/corpus/hin.txt',encoding='utf-8').read().split('\n')[:-1]; c=collections.Counter((l.rstrip()[-1:] or '<empty>') for l in L); top=c.most_common(5); print(len(L), top, 'other:', len(L)-sum(v for _,v in top), sorted(((repr(k),v) for k,v in c.items() if k not in dict(top)), key=lambda x:-x[1]))"
```
**Result:** 1012 lines:
- top 5: `.` 663, `।` 302, `”` 18, `|` 17, `,` 2
- **other 10:** `!` 2, `?` 2, `ै` 2, `ं` 2, `ा` 1, `)` 1
- 663+302+18+17+2+10 = 1012.

Experiment 9 and the CORPUS.md draft listed only the top 5 (summing to 1002); the CORPUS.md list is now complete.

### 11b. Alignment check with digit strings
**Hypothesis:** If the files are truly line-aligned, an English line containing numbers should contain the same numbers on the same line in every other language.
A shifted alignment would show runs of consecutive mismatches.

**Command:** `.venv/Scripts/python -B partA/check_alignment.py > partA/check_alignment_results.md`
(\d runs; native digits mapped to ASCII digit by digit; multiset comparison, order ignored. A second, looser check compares individual digits, ignoring grouping.)

**Result:** 196 of 1012 English lines contain digits.

| lang | strict | looser (grouping ignored) |
|---|---|---|
| hin | 190/196 = 96.94% | 192/196 = 97.96% |
| kan | 183/196 = 93.37% | 188/196 = 95.92% |
| tam | 186/196 = 94.90% | 190/196 = 96.94% |
| tel | 187/196 = 95.41% | 187/196 = 95.41% |
| all four, strict | 167/196 = 85.20% | |

38 strict mismatches in total (hin 6, kan 13, tam 10, tel 9), all listed with both lines in the results file. Mismatch line numbers:
- hin: 103, 121, 545, 565, 813, 831
- kan: 24, 102, 103, 118, 248, 266, 303, 323, 545, 565, 579, 736, 817
- tam: 103, 119, 121, 405, 422, 521, 572, 579, 813, 925
- tel: 178, 184, 256, 303, 327, 472, 545, 547, 786

They are isolated, not consecutive runs. Inspected examples:
- **hin 831:** "56-60 किमी" vs eng "56-64 km/h" (translation changed a number).
- **tam 813:** "2012" vs eng "2021" (translation error).
- **kan 102/103, tam 119/121/422, hin 103/121:** "1,000" written as "1000" (grouping), which the looser check accepts.
- **tel 184 and 547:** extra "0"s in Telugu. See 11c.

**What it means:** No evidence of misalignment. Every inspected mismatch is a correctly aligned line with a formatting, translation or character difference.
The check says nothing about the 816 lines without digits.

**Dead end in my first version:** strict-only matching flagged grouping differences as mismatches. I added the looser check so the two kinds can be told apart.
Strict remains the headline number.

### 11c. Surprise: Telugu uses DIGIT ZERO as a letter
In tel line 184, words like `భూక౦ప౦` contain U+0C66 TELUGU DIGIT ZERO where the look-alike anusvara (U+0C02) is presumably meant.
Counted by `partA/xlmr_unk_check.py`: **U+0C66 occurs 161 times in 31 lines; U+0C02 occurs 5322 times in 987 lines.** This is why several tel lines
show extra "0" digits in 11b. It is left uncleaned (corpus kept as stored). The effect on token counts is not measured.

### 11d. Which characters cause XLM-R's 5 unknown tokens in Telugu
**Command:** `.venv/Scripts/python -B partA/xlmr_unk_check.py > partA/xlmr_unk_results.md` (fast tokenizer, character offsets)

**Result:**
- eng/hin/kan/tam: 0 unk.
- **tel: 5 unk, all on line 855, all the same character: U+0C56 TELUGU AI LENGTH MARK**, in the words ఆల్పైన్, శైలి, స్కై, భూభాగంపై, బిరుసైన.

Follow-up:
```
.venv/Scripts/python -B -c "import unicodedata; from transformers import AutoTokenizer; t=AutoTokenizer.from_pretrained('xlm-roberta-base'); s=open('partA/corpus/tel.txt',encoding='utf-8').read().split('\n')[854]; [print(n, len(ids:=t.encode(x,add_special_tokens=False)), ids.count(t.unk_token_id), x.count('\u0c56')) for n,x in (('as stored',s),('NFC',unicodedata.normalize('NFC',s)))]"
```
(I ran an equivalent multi-line version.) Output:
- as stored: 63 tokens, 5 unk, 5 × U+0C56
- after NFC: 58 tokens, 0 unk, 0 × U+0C56

**What it means:** Line 855 writes the vowel sign ై as two code points (E + AI length mark) instead of the single composed U+0C48. NFC composes them, and XLM-R knows the
composed form. This is the same single Telugu line Experiment 9 flagged as NFC-changed. Effect on the corpus total is 5 tokens out of 40377 (0.012%).

### 11e. Whitespace trimming sensitivity
**Command:** `.venv/Scripts/python -B partA/strip_sensitivity.py > partA/strip_sensitivity_results.md`
(same method as corrected_analysis.py; only `strip()` toggled; lines changed by strip: eng 0, hin 18, kan 83, tam 0, tel 30)

| tokenizer | hin | kan | tam | tel |
|---|---|---|---|---|
| gpt2 ratio as stored → stripped | 7.4132 → 7.4126 (−0.0080%) | 13.5891 → 13.5855 (−0.0269%) | 15.5368 → 15.5368 (0) | 12.9713 → 12.9701 (−0.0097%) |
| cl100k_base | 4.7592 → 4.7586 (−0.0124%) | 8.8595 → 8.8567 (−0.0316%) | 7.6437 → 7.6437 (0) | 8.2881 → 8.2872 (−0.0102%) |
| xlm-roberta-base | 1.2466 → 1.2466 (0) | 1.3529 → 1.3529 (0) | 1.3488 → 1.3488 (0) | 1.3169 → 1.3169 (0) |

Token changes: gpt2 −16/−99/0/−34, cl100k −16/−76/0/−23, xlm-r 0 everywhere. English is unchanged (0 lines affected).

**What it means:**
- Trimming whitespace does not matter: at most −0.0316% on any ratio.
- XLM-R gives identical token counts with or without trimming, presumably because its own normalizer already drops edge whitespace (not verified).
- The "text exactly as stored" choice from Experiment 10 is therefore not driving any result.

### 11f. CORPUS.md edits (draft still marked DRAFT)
- **Removed:** the "Translation completeness varies" bullet and the Telugu row 1012 example.
- **Added:**
  - "Why FLORES" section;
  - alignment-check section with the table above;
  - complete Hindi ending counts with command;
  - Telugu digit-zero and line-855 notes;
  - "Languages not covered: Bengali, Marathi, Malayalam";
  - sampling-uncertainty paragraph (0.91%–1.29%, sentence sampling only).
- **Softened:** the last sentence about denominators (now "seems the most directly relevant of the measures we tried … still only an estimate … assumes faithful translations").
- **While editing:** I marked "built as an evaluation benchmark" *(to verify)*, and changed my own new wording "likely larger" to "may be larger" because it was not measured.

**Withdrawn claim:** "row 1012 Telugu appears to translate only the first clause" (Experiment 9, and assumption 1 in Experiment 10) was my unverified reading.
It is withdrawn and removed from CORPUS.md at the user's request. The original notebook text is left as it was.

**Next step:** Not started (Step 7 not begun). Waiting for review.

**[2026-12-15 13:23 IST] Update to 11d:** the logged one-liner was re-run and prints `as stored 63 5 5` / `NFC 58 0 0`, matching the result above.

## 2026-12-15 13:26 IST — Housekeeping: draft banners removed after user review (no experiment)

After the user's review, I removed the draft banner from the top of `partA/CORPUS.md`:
- the title "**DRAFT for review, not final**" became "# A1: Evaluation corpus";
- the line "> Draft written by Claude Code on 2026-12-15. Please check every statement marked *(to verify)* before using it." was deleted.

**Search command** (all .md files outside .venv/ and starter_kit/):
```
grep -n -E "Draft written by Claude Code|Please check every statement|DRAFT|\(to verify|to verify\)" $(find . -name "*.md" -not -path "./.venv/*" -not -path "./starter_kit/*" -not -path "./.git/*" | sort)
```
- No other file had a banner or DRAFT line at the top.
- Matches inside earlier NOTEBOOK.md and AI_USAGE.md entries were left unchanged (logs are append-only).
- The three *(to verify)* markers inside CORPUS.md (lines 11, 89 and 118 after the edit) were **kept** for the user to decide on.
- No numbers or results changed.

## 2026-12-15 13:28 IST — Housekeeping: three *(to verify)* markers in CORPUS.md resolved (no experiment)

At the user's request, all three remaining *(to verify)* markers in `partA/CORPUS.md` were resolved:
1. **"built as an evaluation benchmark"** → now cites NLLB Team, "No Language Left Behind", arXiv:2207.04672, §4.1.1: Flores-200 is a many-to-many
   multilingual benchmark of 3001 sentences sampled from English-language Wikimedia projects.
2. **"professional human translators"** → now cites the same section: created with professional human translators and a separate group of independent
   translation reviewers; translators are required to be native speakers of the target language.
3. **Doubled quotes:** deleted my guess "This looks like a quoting artifact from how the files were produced". Kept the counts (60 tam, 68 tel lines)
   and "not cleaned", and added the measured sensitivity table from Experiment 10 (largest effect: xlm-r tel −335 tokens, −0.8297%).

**How 1 and 2 were checked against the paper.** The user supplied the citation, and I confirmed the wording in the paper text myself:
- `https://arxiv.org/pdf/2207.04672` (latest arXiv version, fetched 2026-12-15) could not be read as text by the fetch tool. pdftoppm is not installed, and ar5iv only redirects to the abstract page.
- I installed `pypdf` into the scratchpad (`pip install --target <scratchpad>/pylib pypdf`, **not** into the project venv; requirements.txt unchanged).
- I extracted the text of PDF pages 11–40 and searched for "4.1.1", "3001" and "native speakers".

Found on PDF pages 19–20, "4.1.1 Benchmark Creation for Low-Resource Languages":
- "Flores-200 consists of 3001 sentences sampled from English-language Wikimedia projects for 204 total languages"
- "Flores-200 is a many-to-many multilingual benchmark"
- "Flores-200 is created with professional human translators … and a separate group of independent translation reviewers"
- "Translators are required to be native speakers and educated in the target language"

**Small note, not acted on:** the paper names the sources as Wikinews, **Wikijunior** and Wikivoyage. Our `metadata_devtest.tsv` hosts are en.wikinews.org,
en.**wikibooks**.org and en.wikivoyage.org. These are consistent if the Wikibooks URLs are Wikijunior pages, since Wikijunior is hosted on Wikibooks;
I did not check the 351 URLs individually.

No numbers or results changed.

## 2026-12-15 13:34 IST — Step 7: A2 audit write-up (partA/AUDIT.md) and A4 memo (partA/memo.md) (measured at 13:31 IST)

**Goal:** Write up findings (a)–(h) with category, explanation, reproduce command, toy and FLORES before/after numbers, and their effect on 5.89× / 7.0×.
Then write a one-page recommendation memo. No new experiments, but I wrote one helper so that every number quoted in AUDIT.md and memo.md comes from a single command.

**Command:** `.venv/Scripts/python -B partA/audit_summary.py > partA/audit_summary_results.md`
(Reuses audit_flaws.run on the toy sample and audit_flores.run on FLORES; gpt2; plus a memo section.)
All values match the earlier experiments (4, 5, 10, 11). Newly printed here: the **tok/char** ratios on FLORES under each change.

**Result highlights** (ratio before → after the single change; "up" means fixing the flaw raises the ratio):
- (a) toy hin tok/word 5.8871 → 5.9221 (+0.59%); FLORES kan 17.5318 → 17.8809 (+1.99%); tok/char never changes.
- (b) toy tok/word +0.35%, tok/char +2.34%; FLORES tok/word −0.50% (kan) to +0.20% (hin); tok/char +0.95% to +1.04%.
- (c) toy tok/word +2.92%, tok/char +2.77%; FLORES +3.42% to +3.45% tok/word, +3.38% to +3.40% tok/char.
- (d) toy no change; FLORES hin −0.11%, others ≤+0.011%; XLM-R tel line 855: 5 unk → 0 with NFC.
- (e) tok/word never changes; tok/char toy 6.9985 → 10.8570 (+55.13%); FLORES hin 7.1442 → 10.9346, kan → 18.9933, tam → 19.6901, tel 12.3574 → 21.5140 (+74.10%).
- (f) no change anywhere.
- (g) hin÷eng tok/word: toy 10 lines 5.8871, 4 matched pairs 6.1694, FLORES 6.1095 (original method throughout).
- **Memo numbers:**
  - cl100k ratio as a fraction of gpt2: hin 0.6420, kan 0.6520, tam 0.4920, tel 0.6390.
  - KV cache per token from model_spec.md: 2 × 28 × 8 × 128 × 2 = 114688 bytes.

**Where the brief and the numbers disagreed, I followed the numbers:**
1. **(c) direction.** The brief said lowercasing "inflates all ratios by ~3.4% because it adds tokens to the English denominator only". The mechanism is right
   (English 27044 → 27994 tokens when lowercased), but adding tokens to the denominator makes the ratios **smaller**. Removing `.lower()` raises them by about 3.4%.
   AUDIT.md says the flaw **deflates** 5.89× and 7.0×. I also wrote "changes only the English side" instead of "applied only to English": `.lower()` runs on every line,
   but only English has case.
2. **(h) "the gap is 90% tokenizer".** No such number was ever computed. I left it out and gave the measured per-tokenizer ratios instead.
3. **Memo "Dravidian languages cost 8–16× on GPT-2".** Measured GPT-2: kan 13.59, tam 15.54, tel 12.97, so I wrote 12.97–15.54×. The 7.64–8.86× range is cl100k_base.
4. **Memo "cl100k_base roughly halves the gap".** Measured: cl100k's ratio is 49–65% of GPT-2's (tam 0.492 to kan 0.652). I wrote that.
5. **"See Part B" for 114,688 bytes.** Part B does not exist yet. The figure does follow from `model_spec.md`, so I cited that and noted that Part B is not yet written.
6. **The 20% monitoring threshold** comes from the brief, not from data, so I marked it as a DECISION.

**Self-correction while writing:** I first compared effects to the sampling interval with loose wording ("about 3× wider", "well inside").
The intervals are on the corrected per-sentence ratios, a different metric, so I changed these to plain reference statements ("for scale, the intervals span ±0.91–1.29%").

**Next step:** Not started. The routing decision in memo.md is left for the user (DECISION placeholder).

## 2026-12-15 13:37 IST — Housekeeping: memo.md decisions filled in by the user (no experiment)

At the user's request, the two DECISION placeholders in `partA/memo.md` were replaced with the user's own wording, and every "DECISION:" marker was removed:
1. **Routing:** route Kannada, Tamil and Telugu to a model served with a multilingual tokenizer (target ≤2× English). Hindi can stay on the current model if
   cl100k_base is served (4.76×); if GPT-2-class tokenization is served, route Hindi as well.
2. **Monitoring:** flag for review when the realized tokens-per-request ratio diverges from the FLORES-based prediction by more than 20% for any language. The memo
   says this is "well outside the ±1–2% measurement uncertainty".

**Note for the record** (no change made; the text is the user's):
- The measured 95% bootstrap half-widths are ±0.91% to ±1.29% (Experiment 10 correction), so "±1–2%" is a looser envelope than measured.
- The ≤2× target is met on FLORES only by xlm-roberta-base (1.2466–1.3529×). GPT-2 and cl100k_base exceed it for all four languages.
- The served FLM-4B tokenizer is still unmeasured (memo caveat 1).

The memo is 494 words. No numbers or results changed.

**[2026-12-15 13:37 IST CORRECTION to the entry above]** "The memo is 494 words" was written before measuring. `wc -w partA/memo.md` prints **526**. That is still about one page.

## 2026-12-15 13:41 IST — Experiment 12: Part B serving analysis (KV budget, preemption anomaly, reported_tok_s) (measured at 13:40 IST)

**Hypothesis:**
- The long-context throughput drop at batch 32/48 is caused by KV-cache exhaustion (memory), not compute.
- `reported_tok_s` counts prompt tokens, so it overstates generation throughput.

**Command:** `python partB/kv_math.py > partB/kv_math_output.txt` (stdlib only; parses model_spec.md and bench_log.csv; every number is labelled B1.x–B4.x).

**Result:**
- **KV budget:**
  - KV/token = 2 × 28 × 8 × 128 × 2 = **114,688 bytes**.
  - Per 4096-token sequence: 469,762,048 bytes = 0.4698 GB.
  - Pool = 24 × 0.92 − 8.40 (weights) − 1.60 (overhead) = **12.08 GB**, room for **25.7151 → 25** full sequences.
- **Predicted vs logged kv_cache_util:** every non-saturated row matches within ±0.0046; batch 24 long: predicted **0.9333** vs logged **0.93**.
  The saturated rows (batch 32 and 48) log 0.97 = 25 resident sequences (0.9722).
- **Unit check:** reading GB as GiB predicts util 0.8296 at batch 24 and preemptions 4/20. The decimal-GB reading predicts 7/23, so decimal GB is the right reading.
- **Preemptions:** logged 7 and 23 = exactly batch − 25 at 32 and 48. This was a surprise: I expected only an approximate match.
- **Throughput, long workload** (reported → goodput):
  - b24: 1607.4 → 200.9
  - b32: 1384.0 → 173.0
  - b48: 1298.5 → 162.3
- **reported_tok_s:** = requests × (prompt + gen) / wall_clock for all 13 rows (max error 0.193 tok/s).
  Batch-24 goodput = 24 × 512 / 61.16 = 200.92, and 1607.4 × 512/4096 = 200.93.
- **REPORT_v0 section 2 is reversed in generated tokens:** batch 16 long 163.9 vs short 294.5 tok/s.
  Its "1600 tok/s" is 1607.4 counted / 200.9 generated, and the best counted value in the log is 2267.3 (short batch 64).
- **Cap-24 prediction** (back-to-back waves, from measured rows):
  - batch 48: 122.32 s vs 151.41 measured (**19.2% faster**, 0 preemptions);
  - batch 32: 97.46 s vs 94.71 measured (**2.9% slower**).
  - fp8 KV: capacity 51.43 sequences.
  - gmu 0.95: 27.25.
  - Lowering max_model_len would reject these exactly-4096-token requests.

**What it means:** The memory model fully explains the anomaly: preemptions start exactly where KV demand exceeds the pool, and their count equals the overflow.
It is a memory bottleneck, not compute.

**Where I departed from the brief, and why:**
- The brief predicted that a cap of about 24 "stabilizes throughput near the batch-24 level". On this log's own numbers that holds for batch 48 but **not for batch 32**, which is predicted 2.9% slower.
  I reported both.
- "Reduce max_model_len" does not apply here, because the requests are exactly 4096 tokens.
- The cap results are **predictions** (a wave model built from measured rows), not measurements. The batch 25/26/28 preemption predictions (0/1/3) are untested.
- vLLM's metric name `vllm:num_preemptions_total` is from memory and may vary by version; the write-up says so.

**Next step:** Not started (Step 9 not begun). Suggested test: rerun long prompts at batch 25/26/28 and with the cap of 24, to check the predictions.

## 2026-12-15 13:49 IST — Step 9: Part C decision memo (partC/memo.md) (estimates computed at 13:48 IST)

**Source of requirements:** `../AI_Intern_Assignment_2026.pdf` (outside the repo; text extracted with pypdf from the scratchpad). Part C requires labelled assumptions,
back-of-envelope arithmetic (data volume, training or serving cost, reviewer throughput), a success metric with a numeric threshold, a kill criterion with a date,
and a day-1 experiment, in ≤1 page. The PDF also states that fabricated evidence is an automatic fail, so every estimate is computed by a script and labelled with its source.

**Command:** `python partC/estimates.py > partC/estimates_output.txt`
(Inputs are tagged measured / spec-from-memory / assumed.)

**Result (estimates, not measurements):**
- **SFT:** 12,000 pairs/h at an assumed 1000 tok/s; 12k pairs = 1.00 GPU-h. LoRA training on 14.4M tokens = 3.629e17 FLOPs = 1.08 h at 30% MFU.
  Generation plus training = 2.1 h = **0.6% of 336 GPU-h**. A full fine-tune would need 67.2 GB for Adam state.
- **Rewriter:** the measured FLM-4B overhead factor is 1.553× its bandwidth floor (43.48 vs 28.00 ms). Applied to a 1B model:
  - A100: 1.52 ms/token, so **152 ms per 100-token reply**;
  - L4: 10.35 ms/token, so **1035 ms**;
  - TTFT rises from 71 ms to **≥4419 ms** (it must wait for the main reply);
  - co-located on the L4, the KV pool drops 12.08 → 10.08 GB, and 4096-token capacity 25.72 → 21.46 sequences.
- **Prompt-only:** 150 tokens × 114,688 B = 17.2 MB per request (+19.5% on a 768-token request).
- **Reviewer:** 80 ratings/h, ≤2,400 in 30 h. Day-1 test = 160 ratings = 2.0 h. One evaluation = 100 ratings = 1.25 h.
- **Thresholds:** Wilson 95% interval for 35/50 = [0.562, 0.809]; for 25/50 = [0.366, 0.634].
- **Dates:** week 1 ends Tue 2026-12-22; GPU window ends Tue 2026-12-29; launch review Tue 2027-01-05; holidays Fri 2026-12-25 and Fri 2027-01-01.

**What it means:**
- Compute does not limit SFT. The binding constraints are reviewer coverage (2 of 6 languages) and the quality of locally generated casual text.
- The rewriter's real cost is lost streaming plus serving capacity on the L4, not the ~50–100 ms the brief suggested. That figure is the rewriter's own time on an A100 only.
- Prompt-only is cheapest to try first. The memo recommends it as the baseline, with SFT as escalation, and marks every judgment call DECISION.

**Where I departed from the brief:**
1. The rewriter latency is my computed **152 ms (A100) / 1035 ms (L4)** plus the TTFT effect, instead of "~50–100 ms".
2. I added Part A's link: write the system prompt in English, because Indic text costs 4.76–15.54× more tokens on GPT-2/cl100k.
3. The day-1 experiment uses 4 variants (3 + the current prompt as control) so the baseline is measured.
4. The first draft of memo.md was 787 words, too long for one page. I trimmed it to 669.

**Unverified inputs:**
- The A100 specs (2,039 GB/s, 312 TFLOPS) are from memory.
- 1000 tok/s generation, 300 tok/pair, 30% MFU and 45 s per rating are assumptions.
- The base model's ability in these languages is untested; day 1 is designed to check it.

**Next step:** Not started. The DECISION items in partC/memo.md await the user's review.

## 2026-12-15 13:51 IST — Housekeeping: DECISION markers removed from partC/memo.md after user review (no experiment)

The user approved the memo's choices. All 5 "DECISION" markers were removed and the recommendations kept word for word:
1. the "no rude slang" register rule;
2. prompt-engineering as the day-1 baseline;
3. reject the rewriter;
4. 70% at n=50;
5. phased rollout (its label is now "Mitigation, phased rollout").

**Conservative-choice rule:** none of the 5 markers offered two alternatives; each stated a single choice. Marker 2 describes a sequence (prompt-only first, then SFT if it fails),
not a choice between two options, so nothing had to be picked. No numbers changed.

## 2026-12-15 13:55 IST — Step 10: final review: notebook integrity, script runs, README (checks run at 13:52–13:53 IST)

### 10a. Do all scripts run, and are their outputs stable?
**Commands** (venv Python; the stdlib-only scripts were also run with the system Python):
```
.venv/Scripts/python partA/corrected_analysis.py   # exit 0, output byte-identical to partA/corrected_analysis_results.md
.venv/Scripts/python partA/audit_summary.py        # exit 0, identical to partA/audit_summary_results.md
.venv/Scripts/python partB/kv_math.py              # exit 0, identical to partB/kv_math_output.txt (system python: exit 0)
.venv/Scripts/python partC/estimates.py            # exit 0, identical to partC/estimates_output.txt (system python: exit 0)
.venv/Scripts/python partA/prep_corpus.py          # exit 0, all 5 files OK; corpus files unchanged (git shows no diff)
```
**Result:** all exit 0; all outputs reproduce exactly, including the seeded bootstrap.

**Fix made (no failure on 3.13, but a compatibility problem for the README's "Python 3.10+"):** `partA/prep_corpus.py` line 114 had a backslash inside
an f-string expression (`{raw.startswith(b'\xef\xbb\xbf')}`). Python before 3.12 rejects that with a SyntaxError. I moved it into a variable `has_bom`.
Re-ran: exit 0, output unchanged. **Not verified on 3.10/3.11:** only Python 3.13.15 is installed (`py -0p`). The README says "tested only on 3.13.15".

### 10b. Is NOTEBOOK.md chronological?
The `## ` headings in file order run 2026-12-14 23:41 → 2026-12-15 13:51, all increasing. Experiment 8's heading (00:25) was written at 00:37, as the appended correction already notes.
Command: `grep -n "^## " NOTEBOOK.md`.

### 10c. Was anything deleted or rewritten? (append-only check over git history)
Command: for each commit touching NOTEBOOK.md, count removed lines: `git show <commit> -- NOTEBOOK.md | grep -E "^-[^-]"`.
Result: 18 of 21 commits only added lines. **3 commits changed one earlier line each:**
1. `f574c7a`: Experiment 4's "+4.4%" sentence was **struck through** (text kept) with a retraction note. Visible.
2. `c5f1817`: Experiment 7's "about 2 byte-fragment tokens" was **struck through** (text kept, at the user's request) with a correction note. Visible.
3. `d20049c`: **Experiment 5's placeholder command was replaced in place, and the original line was removed.** This broke append-only. The original line was:
   ```
   .venv/Scripts/python -c "import sys; sys.path.insert(0,'partA'); from audit_flaws import *; ..."   (full command in AI_USAGE / session; computes each ratio with run())
   ```
   It was replaced with `.venv/Scripts/python partA/sum_check.py`, which produces the same numbers (verified at the time). The original is quoted here so the record is complete.

### 10d. Are all later-corrected numbers corrected in visible later entries?

| original claim | where | corrected in |
|---|---|---|
| "strip() probably removes \r" | Exp 1 | Exp 3 (text mode removes it first) |
| "+4.4% if you sum" | Exp 4 | Exp 5 (+3.86%), struck through |
| "about 2 fragment tokens per code point" | Exp 7 | Exp 8 (1.59), struck through |
| Exp 8 timestamp 00:25 | Exp 8 | appended correction (written 00:37) |
| Hindi endings listed top 5 only (sum 1002) | Exp 9 | Exp 11a (sum 1012) |
| "row 1012 Telugu drops a clause" | Exp 9, Exp 10 assumption 1 | Exp 11f (withdrawn) |
| "about ±1.2%", "up to 5×" | Exp 10 | appended correction (0.91–1.29%, 4.61×) |
| memo "494 words" | memo housekeeping | appended correction (526) |

I found no other later-corrected number without a visible correction.

### 10e. README.md
Added at the repo root: setup, one command per part, provenance of `starter_kit/` and `partA/corpus/`.

## 2026-12-15 13:56 IST — Housekeeping: EXPLAINER.md "What we have NOT shown" list brought up to date (no experiment)

At the user's request, only that list in `partA/EXPLAINER.md` was edited (one diff hunk; nothing else in the file changed).
- **Removed, now done:** parallel-corpus results (FLORES, Exp 9–10); multiple tokenizers (gpt2, cl100k_base, xlm-roberta-base, Exp 10); "no confidence intervals" (bootstrap, Exp 10).
- **Kept, still not done, with updated wording:**
  - real-world ratio → "production traffic";
  - serving cost: dropped "Section 2 not audited" (Part B audited it), but per-language serving cost is still unmeasured;
  - XLM-R as a serving choice;
  - changes (a)–(g) under other tokenizers;
  - Unicode version gap;
  - XLM-R internal normalization;
  - `datasets` import.
- **Added genuine gaps:** FLM-4B tokenizer untested; output-token fertility unmeasured; Bengali/Marathi/Malayalam not in the corpus.

The list is not empty, so the heading was kept.

## 2026-12-15 14:46 IST — Housekeeping: three review gaps fixed (A3 answer, B3 "should have said", AUDIT sources) + two wording tightenings (checks run at 14:45 IST)

Gaps found in the final requirement review, fixed at the user's request:
1. **A3: the single decision number now appears in partA/.**
   - `partA/corrected_analysis.py` now prints a final section "## Which single number drives routing and cost", and `partA/corrected_analysis_results.md` was regenerated with
     `.venv/Scripts/python -B partA/corrected_analysis.py > partA/corrected_analysis_results.md` (exit 0).
   - `git diff` shows **9 lines added and 0 changed**, so every earlier number is identical.
   - The example values in that section are computed, not typed: Hindi 7.4132× (gpt2) vs 1.2466× (xlm-r).
   - I put the text in the script rather than hand-editing the generated file, so re-running the script still reproduces the file exactly.
2. **B3:** added the user's "The report should have said …" sentence (200.9 generated tok/s vs 1607 combined at batch 24) to `partB/serving_analysis.md`, after the list of what the report gets wrong.
3. **AUDIT.md sources for five supporting claims:**
   - **27044/27994:** cited `partA/corpus_stats.py`. The NASA/Thursday/GPU split examples come from the **toy** sample, not FLORES or corpus_stats, so I inlined the Experiment 8b one-liner. Re-run: same splits.
   - **93 Hindi lines:** cited `partA/corpus_stats.py`.
   - **290 → 188:** the totals are printed by `partA/tokenizer_compare.py`. The 95/7 breakdown is printed by no partA script, so I inlined the Experiment 8a one-liner and cited UAX #29 extended grapheme clusters.
     Re-run: `290 95 195 7 188`. The user's draft wording said "computed manually"; it was actually a command, so I cited the command instead.
   - **"About 5 of 10 lines":** marked as manual inspection of the two sample files.
   - **2.63 bytes per code point:** cited `partA/tokenizer_compare.py` and noted that it is the toy sample.
4. **Tightening:**
   - AUDIT.md: "capitalized forms are often single tokens" became "in these examples, capitalized forms are single tokens".
   - A4 memo: the first caveat is labelled "The biggest:" and the other two are "Secondary caveats". The memo is now 530 words.
No measured number changed.

**[2026-12-15 14:46 IST CORRECTION to the entry above]** "The memo is now 530 words": `wc -w partA/memo.md` printed **529** in the same command. I typed the number instead of copying the output.

## 2026-12-15 15:16 IST — Housekeeping: Part C memo revised (registers, sourced generation rate, day-1 registers, trimmed) (no experiment)

At the user's request, only `partC/memo.md` was edited:
1. **Assumptions:** "casual" now covers three registers:
   - native script with colloquial vocabulary;
   - Romanized ("mujhe thoda paani chahiye");
   - code-mixed ("let's meet kal park mein").

   Day 1 tests all three. Romanized is stated as *expected* hardest (an assumption, not measured).
2. **Arithmetic:** the generation rate is now sourced. The served model generates **294.5 tok/s** at batch 16 (short prompts) on the L4, i.e. 16 × 256 / 13.91 s from `bench_log.csv`
   (`partB/kv_math_output.txt` line 75). With an *assumed* 3–5× A100 speed-up that is **884–1,473 tok/s**; computed with `python -c "print(294.5*3, 294.5*5)"`,
   which printed 883.5 and 1472.5 (the user's draft said ~1000–1500). The memo keeps 1,000 tok/s, so every downstream number is unchanged.
3. **Day-1:** added the user's sentence that each prompt variant is tested in all three registers.
4. **Trimmed:** 663 words before, **578** after (target <580).
   - Cut: repeated justifications, the "Romanized answered in Roman script" line (now covered by "replies match the user's register"), the full fine-tune memory aside, and the duplicate SFT-data sentence in Key risk.
   - All 7 labelled sections kept.
   - My first rewrite was 732 words, more than before, because the additions outweighed the cuts. It took three trimming passes to get under the limit.

**Known inconsistency, left as is because the user asked to edit only the memo:** `partC/estimates.py` still describes its 1,000 tok/s input as "assumed: batched 7B generation on A100".
The memo now bases it on the served model's L4 rate × an assumed 3–5×. The number itself (1,000) is the same in both.

## 2026-12-15 15:17 IST — Housekeeping: estimates.py source string for gen_tok_s updated (no experiment)

At the user's request, only `partC/estimates.py` line 32 was changed. The description of the 1,000 tok/s input went from
"assumed: batched 7B generation on A100, conservative" to "based on bench_log.csv batch-16 short (294.5 tok/s on L4) × 3–5× A100 speed-up; rounded down to 1000".
This matches the basis now stated in partC/memo.md. The value (1000) is unchanged.

**Check:** `python -B partC/estimates.py` exits 0, and `diff` against `partC/estimates_output.txt` differs **only** in that ASSUMPTIONS line (line 13). Every computed number is identical.

**Left as is (outside the requested edit), flagged to the user:**
1. `partC/estimates_output.txt` was not regenerated, so its line 13 still shows the old description.
2. Line 75 still prints "… tok/s for a 7B model is conservative".
3. The new string's "×" and "–" are written in the Windows locale encoding (cp1252), not UTF-8, when stdout is redirected or piped, because the script does not reconfigure stdout. They appear as "�" in a UTF-8 view. No crash.

## 2026-12-15 15:19 IST — Housekeeping: estimates.py UTF-8 output + sanity check rebased; saved output regenerated (no experiment)

At the user's request (edits to `partC/estimates.py` only, then regenerate its output):
1. Added `import sys` (it was not imported) and `sys.stdout.reconfigure(encoding="utf-8")` after the imports, so "×" and "–" are UTF-8 when output is redirected.
   Checked: the new output decodes as strict UTF-8.
2. Replaced the "… for a 7B model is conservative" sanity line with one based on the L4 bench log. Three new labelled inputs:
   - `flm_goodput_l4_b16` = 294.5 (measured: 16 × 256 / 13.91 s);
   - `a100_speedup_lo` = 3 (assumed);
   - `a100_speedup_hi` = 5 (assumed).

   It now prints: "x 3-5 assumed A100 speed-up = 883.5-1472.5 tok/s; 1000 tok/s is inside this range".
3. Committed the script (`ebdd32f`), then regenerated: `python partC/estimates.py > partC/estimates_output.txt` (exit 0).

**Result:** diff vs the previous output shows only the 3 new ASSUMPTIONS lines, the new gen_tok_s description and the new sanity line. All computed numbers are unchanged
(pairs/hour, GPU-hours, training hours, rewriter latencies, Wilson intervals, dates).

The memo's "884–1,473" is the same range rounded half-up from the printed 883.5–1472.5.

## 2026-12-15 15:22 IST — Housekeeping: FLM-4B tokenizer note added to the A3 decision section (no experiment; timing measured at 15:19 IST)

**Request:** add a sentence saying FLM-4B's tokenizer was not tested. Before writing it, I checked the drafted claims:
- **"re-running takes under five minutes":** timed a full run, `.venv/Scripts/python -B partA/corrected_analysis.py` (3 tokenizers, cached downloads).
  Result: **exit 0, 15 s**, output identical to the saved file. Backed.
- **"the script accepts any HuggingFace tokenizer":** only partly true. `TOKENIZERS` is hard-coded at `partA/corrected_analysis.py:33` and there is no CLI option,
  so adding FLM-4B needs a one-line edit (`load()` passes `hf:` specs to `AutoTokenizer.from_pretrained`).
- **"not publicly available":** never checked, so it would have been an unverified claim.

**User's choice:** corrected wording, printed by the script.
- **Added:** "We did not test FLM-4B's tokenizer (128k vocabulary) because we did not have access to its tokenizer files. corrected_analysis.py loads any HuggingFace
  tokenizer: add "hf:<repo or local folder>" to the TOKENIZERS list (line 33) and re-run; a full run on the existing corpus took 15 s here."
- **Regenerated:** `.venv/Scripts/python -B partA/corrected_analysis.py > partA/corrected_analysis_results.md`, exit 0.
- **Diff:** 2 lines added, 0 changed, so every number is identical.

**Not tested:** loading a tokenizer from a local folder. That `from_pretrained` accepts a local path is standard HuggingFace behaviour, not something run here.

## 2026-12-15 15:25 IST — Dead end: digit-overlap alignment test on the toy samples (measured at 15:23 IST)

**Hypothesis (from the user's proposed AUDIT wording):** the digit-string proxy from `check_alignment.py` could test toy-sample alignment. The draft assumed "3 of 10 English lines contain digits".

**Command:**
```
.venv/Scripts/python -B -c "import re; [print(f, sum(bool(re.search(r'\d', l)) for l in open(f'starter_kit/corpus_sample/{f}_sample.txt', encoding='utf-8'))) for f in ('eng','hin')]"
```
**Result:** `eng 0`, `hin 0`. **Neither toy file contains a single digit** (any Unicode digit, `\d`). I re-ran the command after the edit; same output.

**What it means:** **dead end.** The digit proxy is uninformative on the toy samples: it can neither support nor refute alignment.
- `check_alignment.py` only reads `partA/corpus/` (FLORES).
- The 96.94% figure is the strict Hindi match rate on FLORES: 190 of the 196 lines that contain digits, from Experiment 11, not Step 6.

The proposed sentence ("Only 3 of 10 English lines contain digits … don't match") would have been false. I did not write it; I told the user, who chose replacement wording.

**Change made:** in `partA/AUDIT.md` finding A2-7, "about 5 of 10 lines have a rough counterpart" is replaced by:
- the attempted digit test and why it is uninformative (0 of 10 lines each);
- the manual-inspection result (about 5 of 10 rough counterparts; only line 3 at the same position, partly);
- the FLORES comparison (190/196 = 96.94%, Exp 11);
- the note that the toy digit check was manual and check_alignment.py covers FLORES only;
- the digit-count command and its output.

**Next step:** Not started.

## 2026-12-15 15:26 IST — Housekeeping: A4 memo caveats merged into one paragraph (no experiment)

At the user's request, only `partA/memo.md` §3 was edited. The "biggest" caveat and the two "Secondary caveats" bullets are now one paragraph, in the user's wording,
leading with the untested FLM-4B tokenizer. The "Secondary caveats" subheading was removed.

**Dropped from the memo in the merge** (still recorded elsewhere):
- the `model_spec.md` citation for the 128k vocabulary;
- "must be measured before deciding";
- the note that the intervals cover only sentence-sampling noise (still in partA/CORPUS.md and Experiment 10).

The memo is now 501 words (wc). No numbers changed.

## Final review (2026-12-16)

Ran comprehensive check of all deliverables against PDF requirements. 33/33 numbers verified against fresh script output. Found and fixed: memo.md still referenced "Part B, not yet written" — corrected. All four required scripts exit 0. Submission zipped (306 files, 2.30 MB).
