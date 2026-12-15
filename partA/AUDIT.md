# A2: Audit of `starter_kit/fertility.py` and `starter_kit/REPORT_v0.md`

**What is being audited.** The report's two headline numbers both come from running the unchanged script with gpt2 on the 10-line samples:
- **5.89×**: Hindi÷English tokens per word.
- **7.0×**: Hindi÷English tokens per character. The script prints 1.579 and 0.226 per language; 1.579 ÷ 0.226 = 6.998.

```
.venv/Scripts/python starter_kit/fertility.py --corpus eng=starter_kit/corpus_sample/eng_sample.txt --corpus hin=starter_kit/corpus_sample/hin_sample.txt --tokenizer gpt2
```

**How each finding was tested.** Each finding changes **one** thing in a copy of the script (`partA/fertility_fixed.py`, which reproduces the original exactly with no switches). Every finding is measured on two datasets:
- **Toy:** `starter_kit/corpus_sample`, 10 lines, eng + hin only.
- **FLORES:** `partA/corpus`, 1012 parallel sentences in eng/hin/kan/tam/tel (`partA/CORPUS.md`).

**Commands.** All before/after numbers below come from one command:
```
.venv/Scripts/python partA/audit_summary.py                 # everything (saved in partA/audit_summary_results.md)
.venv/Scripts/python partA/audit_summary.py --finding a     # one finding: a b c d e f g
```
Full per-language tables: `partA/audit_flaws.py` (toy) and `partA/audit_flores.py` (FLORES).
All ratios are language÷English, gpt2, original method except for the one change named.

**How to read the direction.** "Deflates" or "inflates" describes what the flaw, as it exists in the original script, does to the reported 5.89× and 7.0×.
So "deflates" means fixing the flaw makes the number go **up**.

---

## A2-1: Empty-word bug from `split(" ")` (finding a)

**Category:** code bug

**What's wrong.** Words are counted with `line.split(" ")`, which cuts at every single space. A double space produces an empty string that is
counted as a word: `"books  in".split(" ")` gives `['books', '', 'in']`. More "words" means lower tokens-per-word. The fix is `split()`.

**Reproduce:** `.venv/Scripts/python partA/audit_summary.py --finding a`

**Before → after (fixing it):**

| data | metric | before → after | change |
|---|---|---|---|
| toy | hin÷eng tok/word | 5.8871 → 5.9221 | +0.59%, up |
| toy | hin÷eng tok/char | 6.9985 → 6.9985 | no change |
| FLORES | hin÷eng tok/word | 6.1095 → 6.1108 | +0.02%, up |
| FLORES | kan÷eng tok/word | 17.5318 → 17.8809 | **+1.99%, up** |
| FLORES | tam÷eng tok/word | 19.5182 → 19.6155 | +0.50%, up |
| FLORES | tel÷eng tok/word | 15.9750 → 16.1802 | +1.28%, up |
| FLORES | all langs, tok/char | unchanged | no change |

**Why the delta matters.** On FLORES it creates 377 phantom Kannada words, 2.34% more than really exist (`partA/audit_flores.py`, "(a) detail"),
so it understates Kannada by 1.99%. For scale: the 95% sampling intervals on the corrected per-sentence ratios span ±0.91–1.29% around the estimate (Experiment 10).

**Effect on the reported numbers:** **deflates 5.89×** slightly (toy: −0.59%); **neutral on 7.0×**.

---

## A2-2: Per-line average instead of total ÷ total (finding b)

**Category:** conceptual problem (definition choice)

**What's wrong.** The script computes tokens÷words for each line and then **averages the line ratios** (a macro average), so every line gets one equal vote.
The usual definition of fertility is **total tokens ÷ total words** over the corpus, where every word gets one vote. Under the macro average, short lines
with extreme ratios count as much as long ones. The report uses the macro average without saying so.

**Reproduce:** `.venv/Scripts/python partA/audit_summary.py --finding b`

**Both numbers (macro average → total÷total):**

| data | metric | macro (report's method) → total÷total | change |
|---|---|---|---|
| toy | hin÷eng tok/word | 5.8871 → 5.9076 | +0.35%, up |
| toy | hin÷eng tok/char | 6.9985 → 7.1624 | +2.34%, up |
| FLORES | hin÷eng tok/word | 6.1095 → 6.1216 | +0.20%, up |
| FLORES | kan÷eng tok/word | 17.5318 → 17.4440 | −0.50%, down |
| FLORES | tam÷eng tok/word | 19.5182 → 19.4807 | −0.19%, down |
| FLORES | tel÷eng tok/word | 15.9750 → 15.9798 | +0.03%, up |
| FLORES | tok/char, all four langs | e.g. hin 7.1442 → 7.2123 | +0.95% to +1.04%, up |

**Why the delta matters.** It matters for definition and comparability rather than size. Totals are what a cost question needs ("how many tokens
for this much text"). The macro average answers a different question ("the typical line's ratio"), and its direction of error changes with the language (+ for hin/tel, − for kan/tam).

**Effect on the reported numbers:** **deflates 5.89×** slightly (toy −0.35%) and **deflates 7.0×** (toy −2.34%), relative to total÷total.

---

## A2-3: `.lower()` changes only the English side (finding c)

**Category:** code bug (one-sided)

**What's wrong.** Every line is lowercased "so casing doesn't add noise". Hindi, Kannada, Tamil and Telugu scripts have no case, so in practice only English
text changes. In these examples, capitalized forms are single tokens in gpt2's vocabulary while the lowercase forms split:
- `NASA` → `n` + `asa`
- ` Thursday` → ` th` + `ursday`
- ` GPU` → ` g` + `pu`

These come from toy English lines 2, 6 and 10 (NOTEBOOK Experiment 8b):
`.venv/Scripts/python -B -c "import tiktoken; e=tiktoken.get_encoding('gpt2'); L=open('starter_kit/corpus_sample/eng_sample.txt',encoding='utf-8').read().splitlines(); [print(n, [e.decode([t]) for t in e.encode(L[n-1])], [e.decode([t]) for t in e.encode(L[n-1].lower())]) for n in (2,6,10)]"`

Lowercasing therefore **adds tokens to the English denominator** (FLORES English: 27044 tokens as written, 27994 lowercased, +950;
source: `.venv/Scripts/python partA/corpus_stats.py`, re-test table, eng rows "(c) remove .lower()" and "baseline").
That makes every ratio to English **smaller**. Real traffic is not lowercased.

**Reproduce:** `.venv/Scripts/python partA/audit_summary.py --finding c`

**Before → after (removing `.lower()`):**

| data | metric | before → after | change |
|---|---|---|---|
| toy | hin÷eng tok/word | 5.8871 → 6.0590 | +2.92%, up |
| toy | hin÷eng tok/char | 6.9985 → 7.1921 | +2.77%, up |
| FLORES | hin÷eng tok/word | 6.1095 → 6.3200 | +3.45%, up |
| FLORES | kan÷eng tok/word | 17.5318 → 18.1357 | +3.44%, up |
| FLORES | tam÷eng tok/word | 19.5182 → 20.1904 | +3.44%, up |
| FLORES | tel÷eng tok/word | 15.9750 → 16.5215 | +3.42%, up |
| FLORES | tok/char, all four langs | e.g. hin 7.1442 → 7.3873 | +3.38% to +3.40%, up |

**Why the delta matters.** It is the largest code effect in the script, the same size (about 3.4%) for every language, and it is a systematic bias,
not noise. For scale, it is larger than the ±0.91–1.29% sampling intervals on the corrected per-sentence ratios.

**Effect on the reported numbers:** **deflates 5.89× and 7.0×.** Lowercasing makes English look more expensive, so Hindi looks relatively cheaper.

---

## A2-4: NFC normalization (finding d)

**Category:** harmless-but-suspicious

**What's wrong (and not wrong).** Every line is NFC-normalized "just in case". On the toy sample this does nothing: 0 lines change.
On FLORES it changes 93 Hindi lines (source: `.venv/Scripts/python partA/corpus_stats.py`, column "NFC-changed lines", plus its "What NFC changes" list):
- NFC **splits** precomposed nukta letters such as ड़ (U+095C) into base letter + nukta, which gives gpt2 more pieces;
- it changes a few Kannada, Tamil and Telugu lines in the other direction.

The nuance is that for a different tokenizer NFC can **help**. Telugu line 855 writes the vowel sign ై as two code points (including U+0C56 AI LENGTH MARK).
xlm-roberta-base maps each U+0C56 to `<unk>`, and these are all 5 of its unknown tokens in the corpus. After NFC: 0 unknowns, 63 → 58 tokens.
So whether to normalize is a choice that should depend on the tokenizer, and it should be stated, not hidden in the read function.

**Reproduce:** `.venv/Scripts/python partA/audit_summary.py --finding d`; for the XLM-R part, `.venv/Scripts/python partA/xlmr_unk_check.py`

**Before → after (removing NFC):**

| data | metric | before → after | change |
|---|---|---|---|
| toy | hin÷eng tok/word and tok/char | 5.8871, 6.9985 | no change |
| FLORES | hin÷eng tok/word | 6.1095 → 6.1027 | −0.11%, down |
| FLORES | kan / tam / tel ÷eng tok/word | 17.5318 → 17.5337 / 19.5182 → 19.5184 / 15.9750 → 15.9754 | +0.011% / +0.001% / +0.003% |
| FLORES, xlm-r | tel line 855 | 63 tokens, 5 unk → (with NFC) 58 tokens, 0 unk | |

**Why the delta matters (or doesn't).** For the gpt2 ratios it doesn't: at most 0.11%, smaller than the ±0.91–1.29% sampling intervals. It does matter for
tokenizer health checks, because NFC removes every unknown token XLM-R produces.

**Effect on the reported numbers:** **neutral** on the toy sample. On FLORES, NFC slightly inflates Hindi (+0.11%) and negligibly deflates the others.

---

## A2-5: `len(line)` counts code points, not visible characters (finding e)

**Category:** conceptual problem

**What's wrong.** "Characters" are counted with `len()`, which counts Unicode **code points**. In English one letter is one code point. In Indic scripts one
visible character (grapheme) is often several code points: consonant + vowel sign, or a conjunct joined by a virama. On the toy Hindi file, 290 code points
are only 188 graphemes: 290 − 95 combining marks − 7 conjuncts = 188 (NOTEBOOK Experiment 8a).
- The 290 and 188 totals are printed by `.venv/Scripts/python partA/tokenizer_compare.py` (corpus size table).
- The 95/7 breakdown is not printed by any partA script; it came from this one-line command, which counts Unicode categories Mn+Mc and
  extended grapheme clusters (UAX #29, regex `\X`):
  `.venv/Scripts/python -B -c "import sys,unicodedata,regex; sys.stdout.reconfigure(encoding='utf-8'); L=[unicodedata.normalize('NFC',l.strip()) for l in open('starter_kit/corpus_sample/hin_sample.txt',encoding='utf-8') if l.strip()]; s=''.join(L); m=sum(unicodedata.category(c) in ('Mn','Mc') for c in s); g=[x for l in L for x in regex.findall(r'\X',l)]; c=[x for x in g if sum(unicodedata.category(ch)=='Lo' for ch in x)>1]; print(len(s), m, len(s)-m, len(c), len(g), c)"`
  It prints `290 95 195 7 188 [...]`.

Using code points makes Indic text look "longer",
and so tokens per character look smaller.

**Reproduce:** `.venv/Scripts/python partA/audit_summary.py --finding e`

**Before → after (graphemes via regex `\X`):**

| data | metric | before → after | change |
|---|---|---|---|
| toy | hin÷eng tok/word | 5.8871 → 5.8871 | no change (never affected) |
| toy | hin÷eng tok/char | 6.9985 → **10.8570** | +55.13%, up |
| FLORES | hin÷eng tok/char | 7.1442 → 10.9346 | +53.05%, up |
| FLORES | kan÷eng tok/char | 12.4262 → 18.9933 | +52.85%, up |
| FLORES | tam÷eng tok/char | 12.7254 → 19.6901 | +54.73%, up |
| FLORES | tel÷eng tok/char | 12.3574 → 21.5140 | +74.10%, up |

**Why the delta matters.** It is the biggest single change in the audit, +53% to +74%. It means **any** per-character metric for Indic scripts depends on
an unstated definition. The report's "7.0× per character confirms 5.89× per word" (finding 2) only works with code points; with graphemes it is 10.86×.

**Effect on the reported numbers:** **neutral on 5.89×**; **deflates 7.0×** relative to a visible-character count.

---

## A2-6: `random.seed(1337)` (finding f)

**Category:** harmless-but-suspicious

**What's wrong.** `random` is imported and seeded "for reproducibility", but nothing in the script uses randomness. The only lines that mention it are
`import random` and `random.seed(1337)`. It is dead code that suggests a sampling step that does not exist.

**Reproduce:** `.venv/Scripts/python partA/audit_summary.py --finding f`

**Before → after (seed removed):** toy 5.8871 / 6.9985 and FLORES 6.1095 / 17.5318 / 19.5182 / 15.9750: **NO CHANGE** in any number, identical at full precision.

**Why the delta doesn't matter.** Zero change. It is not a bug, just noise, worth deleting so readers don't look for a random step.

**Effect on the reported numbers:** **neutral.**

---

## A2-7: The toy samples are not parallel (finding g)

**Category:** conceptual problem in the report's reasoning

**What's wrong.** A ratio between languages only measures "the cost of Hindi" if both files say the same things. They don't:
- only line 3 matches at the same line number, and only partly;
- 4 more sentences have a counterpart on a *different* line;
- the other lines have no counterpart at all.

We tried a simple alignment proxy, shared digits (the method in `check_alignment.py`), but neither toy file contains a digit (0 of 10 lines each), so the test is uninformative here.
Alignment was therefore judged by manual inspection: about 5 of 10 lines have a rough counterpart, and only line 3 matches at the same position, partly (NOTEBOOK Experiment 2).
On FLORES, the same digit check matches 190 of the 196 Hindi lines that contain digits (96.94%; NOTEBOOK Experiment 11).
(Manual digit check on the 10-line samples; check_alignment.py covers FLORES only.)
Digit count: `.venv/Scripts/python -B -c "import re; [print(f, sum(bool(re.search(r'\d', l)) for l in open(f'starter_kit/corpus_sample/{f}_sample.txt', encoding='utf-8'))) for f in ('eng','hin')]"` prints `eng 0` / `hin 0`.

The English side also has acronyms and technical words (NASA, ISRO, GPU) that the
Hindi side lacks. The ratio therefore mixes **which sentences were chosen** with **which language they are in**. The report never says the files are parallel;
it is implied by the comparison.

**Reproduce:** `.venv/Scripts/python partA/audit_summary.py --finding g`; to see the lines, `paste -d'|' starter_kit/corpus_sample/eng_sample.txt starter_kit/corpus_sample/hin_sample.txt`

**Before → after (original method throughout; only the data changes):**

| metric | toy, 10 non-parallel lines | toy, 4 matched pairs | FLORES, 1012 parallel lines |
|---|---|---|---|
| hin÷eng tok/word | 5.8871 | 6.1694 (+4.79%) | 6.1095 (+3.78%) |
| hin÷eng tok/char | 6.9985 | 7.0640 | 7.1442 |

**Why the delta matters.** Swapping the sentences, with no code change at all, moves the ratio by about 4–5%. That is as much as any code bug here.
The 4-pair subset is far too small to trust on its own. FLORES confirms the direction with 1012 aligned sentences.

**Effect on the reported numbers:** **deflates 5.89×** (and slightly deflates 7.0×) on this sample.

---

## A2-8: Report claim "a property of the script, not the tokenizer … any tokenizer will struggle" (finding h)

**Category:** conceptual problem (claim refuted)

**What's wrong.** REPORT_v0 finding 3 says Hindi's cost is "a property of the script, not the tokenizer", so any tokenizer will struggle. It was never tested:
the report used one tokenizer. Measuring the **same 1012 parallel sentences** with three tokenizers (corrected method: totals, no lowercasing, no NFC)
gives very different costs for the same Hindi text.

**Reproduce:** `.venv/Scripts/python partA/corrected_analysis.py` (saved in `partA/corrected_analysis_results.md`)

**Tokens per parallel sentence, ratio to English, with 95% paired-bootstrap intervals:**

| lang | gpt2 | cl100k_base | xlm-roberta-base |
|---|---|---|---|
| hin | 7.4132 [7.3225, 7.5007] | 4.7592 [4.7053, 4.8124] | 1.2466 [1.2352, 1.2569] |
| kan | 13.5891 [13.4296, 13.7469] | 8.8595 [8.7535, 8.9631] | 1.3529 [1.3376, 1.3664] |
| tam | 15.5368 [15.3476, 15.7053] | 7.6437 [7.5570, 7.7266] | 1.3488 [1.3342, 1.3619] |
| tel | 12.9713 [12.8090, 13.1296] | 8.2881 [8.1868, 8.3948] | 1.3169 [1.3027, 1.3319] |

**Why the delta matters.** The same Hindi sentences cost 7.41× English with gpt2 but 1.25× with XLM-R, and the intervals don't come close to overlapping.
If the script were the cause, the tokenizers would agree.

There is a partial truth in the claim: Indic text does take more bytes (Hindi 2.63 UTF-8 bytes per code point vs 1.00 for English, on the toy sample; source: `.venv/Scripts/python partA/tokenizer_compare.py`, corpus size table; NOTEBOOK Experiment 7),
which hurts byte-level tokenizers like gpt2. But even counted per byte, gpt2 spends 2.91× more tokens on Hindi than on English, while XLM-R spends 0.49× (Experiment 10).
The extra bytes are not destiny; vocabulary coverage decides the cost.

**Effect on the reported numbers:** not a script flaw, so no before/after on 5.89× or 7.0×. It **invalidates the conclusion drawn from them**:
the recommendation to "budget 6× for Hindi" only holds for a gpt2-like tokenizer, and on parallel text gpt2's real Hindi figure is 7.41×, not 5.89×.

---

## Summary

| finding | category | effect of the flaw on 5.89× / 7.0× | size on FLORES (largest language effect) |
|---|---|---|---|
| A2-1 (a) `split(" ")` empty words | code bug | deflates / neutral | tok/word +1.99% when fixed (kan); hin +0.02% |
| A2-2 (b) per-line macro average | conceptual (definition) | deflates / deflates (toy) | tok/word −0.50% (kan) to +0.20% (hin); tok/char up to +1.04% |
| A2-3 (c) `.lower()` one-sided | code bug | **deflates / deflates** | about +3.4% on every ratio when removed |
| A2-4 (d) NFC | harmless-but-suspicious | neutral (toy) | ≤0.11% (hin); fixes 5 XLM-R unk on tel |
| A2-5 (e) code points not graphemes | conceptual | neutral / **deflates** | tok/char +53% to +74% |
| A2-6 (f) unused seed | harmless-but-suspicious | neutral | 0 (no change) |
| A2-7 (g) non-parallel toy samples | conceptual (reasoning) | deflates (toy) | FLORES gives 6.1095 vs toy 5.8871 (+3.78%), same method |
| A2-8 (h) "script, not tokenizer" | conceptual (claim refuted) | conclusion invalid | hin per sentence: gpt2 7.41×, cl100k 4.76×, XLM-R 1.25× |

**Net:**
- Every flaw that moves the numbers pushes the report's figures **down**, except NFC's tiny +0.11% on Hindi.
- The corrected gpt2 Hindi cost on parallel text is 7.41× per sentence, higher than the reported 5.89× per word.
- The larger error is the claim that the tokenizer doesn't matter: tokenizer choice moves Hindi between 1.25× and 7.41×.
