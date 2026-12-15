# Part A explainer: what we did, and how to defend it

Every number here comes from a run in this repo. Long decimals are the unrounded values the scripts produced.
All commands are run from the repo root. Windows paths use `.venv/Scripts/python`.
"Baseline" always means the unchanged `starter_kit/fertility.py` with the gpt2 tokenizer on the two 10-line samples.

---

## 1. Recap: what `fertility.py` computes

For each line, the script lowercases the text, counts **tokens** (gpt2), **words** (`split(" ")`) and **characters**
(`len()` = Unicode code points). It works out tokens÷words and tokens÷chars for that line, then **averages the 10 line
ratios**. It prints hin fertility ÷ eng fertility.

| | eng | hin | hin÷eng |
|---|---|---|---|
| tok/word | 1.2652056277056276 | 7.44845238095238 | **5.887147684016937** (printed "5.89x") |
| tok/char (code points) | 0.2256359380861302 | 1.5791082199963777 | 6.998478315956908 (not printed; the report calls it "7.0×") |

Dividing the *rounded* printed values, 1.579 ÷ 0.226, gives 6.987; the unrounded values give 6.998. Both round to the report's 7.0×.

```
.venv/Scripts/python starter_kit/fertility.py --corpus eng=starter_kit/corpus_sample/eng_sample.txt --corpus hin=starter_kit/corpus_sample/hin_sample.txt --tokenizer gpt2
```

The report's claims: (1) Hindi costs about 6× more per request; (2) tok/char "agrees" (7.0×), which confirms (1);
(3) the cause is "a property of the script, not the tokenizer", so any tokenizer will struggle; (4) so no further measurement is needed.

---

## 2. Why the CRLF test changed nothing

**The idea.** Windows files can end each line with two invisible characters, `\r\n` (CRLF), instead of just `\n` (LF).
Git on this machine is set to convert line endings on checkout, so we checked whether a stray `\r` could reach the tokenizer
and add tokens or characters.

**What happened.** It can't. Python's default text mode turns `\r\n` into `\n` while reading, before the script sees the line.
`strip()` would also remove a `\r`, but we did not test that separately because it never gets the chance.

**Numbers.** The outputs were byte-for-byte identical (`diff` printed nothing): eng 1.27 / 0.226, hin 7.45 / 1.579, 5.89×.
Each CRLF copy had 10 `\r` bytes; the originals have 0.

**Commands** (`$SP` was a scratch folder outside the repo; see NOTEBOOK Experiment 3 for the exact path):
```
sed 's/$/\r/' starter_kit/corpus_sample/eng_sample.txt > "$SP/eng_crlf.txt"
sed 's/$/\r/' starter_kit/corpus_sample/hin_sample.txt > "$SP/hin_crlf.txt"
.venv/Scripts/python starter_kit/fertility.py --corpus eng="$SP/eng_crlf.txt" --corpus hin="$SP/hin_crlf.txt" --tokenizer gpt2 > "$SP/out_crlf.txt"
diff "$SP/out_lf.txt" "$SP/out_crlf.txt"
# why: text mode drops the \r, newline='' keeps it
python -I -c "f=open('eng_crlf.txt',encoding='utf-8'); print(repr(f.readline()))"              # ...in March.\n
python -I -c "f=open('eng_crlf.txt',encoding='utf-8',newline=''); print(repr(f.readline()))"  # ...in March.\r\n
```
**Verdict: a dead end.** It is not a bug, and it is logged as one.

---

## 3. Why the two samples aren't parallel, and why it matters

**The idea.** "Hindi costs 5.89× more" only means something if both files say *the same things*. Otherwise you are comparing
two languages *and* two different sets of sentences at once.

**What we found.** Both files have 10 lines, but:
- Only line 3 matches at the same line number, and only partly. eng: "I bought this book yesterday **from a small shop near MG Road**";
  hin: यह किताब मैंने कल ही खरीदी थी ("I bought this book just yesterday").
- 4 pairs match at **different** line numbers: eng 4↔hin 7 (cricket), eng 5↔hin 6 (train on time), eng 7↔hin 10 (books in cupboard),
  eng 8↔hin 4 (Mysuru next week).
- eng 1, 2, 6, 9, 10 and hin 1, 2, 5, 8, 9 have no counterpart.
- The report never actually says "parallel"; `grep` for parallel/same/translat finds nothing. It is only implied by the comparison.

**Why it matters, measured.** Keeping only the 4 matched pairs moves the gpt2 ratio from 5.887147684016937 to **6.169411764705883**.
- **English barely moves** (1.2652056277056276 → 1.2648809523809523). The 4 matched lines have per-line ratios 8/7, 7/6, 10/8, 9/6,
  which sum to 5.0595 and average 1.26488. The 6 removed lines sum to 12.6521 − 5.0595 = 7.5926 and average 1.2654, which is almost the same.
  That is a coincidence, not a bug.
- **Hindi rises** (7.44845238095238 → 7.803571428571429). The 6 removed Hindi lines average 43.2702 / 6 = 7.2117, which is lower than
  the matched lines' 31.2143 / 4 = 7.8036.

So the sentence mismatch alone moved the ratio by about 4.8% on this sample, **upward**. This is 4 pairs (26 English words by `split()`),
so it does not tell us which way it would go on real data.

```
wc -l starter_kit/corpus_sample/eng_sample.txt starter_kit/corpus_sample/hin_sample.txt
paste -d'|' starter_kit/corpus_sample/eng_sample.txt starter_kit/corpus_sample/hin_sample.txt
.venv/Scripts/python partA/per_line_breakdown.py
.venv/Scripts/python partA/audit_flaws.py
```
(The Hindi glosses in NOTEBOOK Experiment 2 are AI translations. Check them yourself.)

---

## 4. Changes (a) to (g), one at a time

Each row changes one thing against the baseline. gpt2, both full samples, except (g).

```
.venv/Scripts/python partA/audit_flaws.py       # the table
.venv/Scripts/python partA/sum_check.py         # exact % changes
```

| change | eng tok/word | hin tok/word | eng tok/char | hin tok/char | hin÷eng (tok/word) | % vs baseline |
|---|---|---|---|---|---|---|
| baseline | 1.2652056277056276 | 7.44845238095238 | 0.2256359380861302 | 1.5791082199963777 | 5.887147684016937 | – |
| (a) `split()` | 1.2830627705627706 | 7.598452380952381 | same | same | 5.92212053477289 | +0.5941% |
| (b) total÷total | 1.2531645569620253 | 7.403225806451613 | 0.22098214285714285 | 1.5827586206896551 | 5.907624633431085 | +0.3478% |
| (c) no `.lower()` | 1.2293290043290042 | same | 0.2195624371190122 | same | 6.058957654723128 | +2.9184% |
| (d) no NFC | same | same | same | same | 5.887147684016937 | **0 (no change)** |
| (e) graphemes | same | same | same | 2.4497322122322123 | 5.887147684016937 | 0 on tok/word |
| (f) no seed | same | same | same | same | 5.887147684016937 | **0 (no change)** |
| (g) matched pairs | 1.2648809523809523 | 7.803571428571429 | 0.23026659842665315 | 1.6266121031746033 | 6.169411764705883 | +4.8% |
| a+b+c+e | 1.2307692307692308 | 7.524590163934426 | 0.21428571428571427 | 2.4414893617021276 | 6.1137295081967205 | +3.8488% |
| a+b+c+e + (g) | 1.3076923076923077 | 8.125 | 0.22818791946308725 | 2.5657894736842106 | 6.213235294117647 | +5.5% |

The individual changes a+b+c+e sum to +3.8603%; together they give +3.8488%, so they roughly add up.
(An earlier "+4.4%" claim was never computed and is retracted in NOTEBOOK.)

**(a) `split(" ")` → `split()`. A real bug.**
`"books  in".split(" ")` gives `['books', '', 'in']`, so the double space counts as an extra, empty word. Each file has one such line.
Fixing it removes one word from that line, so tokens÷words goes **up**. The size follows directly:
- eng line 7: 10/8 → 10/7 is +0.1786 on that line, ÷10 lines = **+0.017857** on the average.
- hin line 10: 45/6 → 45/5 is +1.5 on that line, ÷10 = **+0.15**.

Hindi moves more because its line ratio is bigger.

**(b) Per-line average → total tokens ÷ total words. A definition choice.**
The per-line average gives every *line* one equal vote, while total÷total gives every *word* one vote. Totals with the original lowercasing
and `split(" ")`: eng 99 tokens / 79 words = 1.2531645569620253; hin 459 / 62 = 7.403225806451613. Both go **down** slightly, because short lines
with high ratios lose weight (eng line 8 is 9/6 = 1.5; hin line 8 is 35/4 = 8.75). Total÷total is the usual definition of fertility,
but the original is not "wrong" in the way (a) is.

**(c) Remove `.lower()`. A real flaw in method: it is one-sided.**
Hindi has no upper or lower case (0 of 10 lines change), so lowercasing only alters the English. In gpt2, lowercasing made three English lines
**one token longer** each (99 tokens lowercased vs 96 as written):
- line 2: `' Thursday'` → `' th' + 'ursday'`
- line 6: `'NASA'` → `'n' + 'asa'`
- line 10: `' GPU'` → `' g' + 'pu'`

The capitalized forms are single tokens in gpt2's vocabulary; the lowercase forms are not. Lowercasing therefore made English look
**more** expensive than the real text is, which shrank the ratio. Removing it raises the ratio by +2.9184%, the largest code effect.
Real traffic is not lowercased.

**(d) Remove NFC normalization. Did nothing.** Both files are already NFC (0 lines change). This is not a bug here; keeping NFC is harmless.

**(e) Characters as grapheme clusters instead of code points. A definition choice, with a big effect on tok/char only.**
See item 5. Only Hindi tok/char moves (1.5791082199963777 → 2.4497322122322123); tok/word cannot move because words don't depend on
how characters are counted. English is unchanged because every English letter is one code point.

**(f) Remove `random.seed(1337)`. Did nothing.** `random` is imported and seeded but never used. It is dead code, not a bug that affects results.

**(g) Matched pairs only. Not a code change; it fixes the data.** See item 3: the ratio becomes 6.169411764705883 (+4.8%).

**Summary of the categories:**
- **Real bug:** (a)
- **One-sided method flaw:** (c)
- **Definition choices:** (b), (e)
- **No effect:** (d), (f)
- **Data problem:** (g)

None of the code fixes overturns the "about 6×" gpt2 figure on these samples: the range is 5.887 to 6.213.

---

## 5. Code points vs graphemes: why 290 became 188

**The idea.** A **code point** is one entry in the Unicode table. A **grapheme** is what a reader sees as one character.
In English they are the same thing. In Devanagari, one visible character is often several code points:
- a consonant plus a **vowel sign**, e.g. मु = U+092E LETTER MA + U+0941 VOWEL SIGN U;
- a **conjunct**, two consonants joined by a virama ( ्), e.g. क्या, or फ़्ते, which is 5 code points: U+092B U+093C U+094D U+0924 U+0947.

**The arithmetic for our Hindi file (measured):**
- 290 code points in total.
- Of these, 95 are combining marks (Unicode categories Mn + Mc: vowel signs, virama, nukta, etc.). They attach to the character before them
  and do not start a new grapheme, so 290 − 95 = 195.
- 7 graphemes are conjuncts, where the virama joins two consonants into one grapheme: ल्की, फ़्ते, क्या, ट्रे, च्चे, क्रि, फ़्त.
  That merges 7 more, so 195 − 7 = **188**.

English: 448 code points = 448 graphemes.

**What it does to "tok/char agrees".** The report says tok/char (7.0×) confirms tok/word (5.89×). But the tok/char ratio depends on what you call
a character:

| unit | hin÷eng tok/char (gpt2, baseline) |
|---|---|
| code points | 6.998478315956908 |
| graphemes | **10.85701255310267** |
| graphemes + fixes a, b, c | 11.393617021276595 |

The "agreement" is an accident of choosing code points. Change to the unit a reader sees and it becomes about 10.9×, nowhere near 5.89×.
Two metrics that move independently when you change a definition do not confirm each other.

```
.venv/Scripts/python partA/audit_flaws.py           # rows (e), and diagnostics: 290 code points vs 188 graphemes
.venv/Scripts/python partA/tokenizer_compare.py     # code points / graphemes / bytes per language
```
Caveat: the conjunct rule depends on the regex module's Unicode rules (regex 2026.12.10, which documents Unicode 18.0.0).
We have not tested older versions.

---

## 6. "मुझे थोड़ा पानी चाहिए।": GPT-2 35 tokens, XLM-R 5

**The line (hin line 8, "I want a little water"):** 4 words, 22 code points, 13 graphemes, 60 UTF-8 bytes.

**XLM-R, 5 tokens:** `['▁मुझे', '▁थोड़ा', '▁पानी', '▁चाहिए', '।']`. That is one token per word plus the full stop. Its vocabulary
(250,002 entries, trained on many languages) contains these Hindi words whole.

**GPT-2, 35 tokens.** GPT-2 works on **bytes**: it starts from the 256 possible byte values and merges frequent byte sequences
into bigger tokens (vocabulary 50,257). Every Devanagari code point is 3 bytes in UTF-8. For this line:
- **32 of the 35 tokens are not valid text on their own.** They are pieces of a character's bytes, e.g. `b'\xe0\xa4'`, `b'\xae'`.
- 35 tokens ÷ 22 code points = **1.59 tokens per code point**, and 35 ÷ 60 bytes = **0.583 tokens per byte**.

So GPT-2 mostly spells Hindi out in byte fragments. It has very few merges for Devanagari.
(An earlier NOTEBOOK line said "about 2 fragments per code point"; the measured value is 1.59.)

**Bytes per character, whole files (measured):**

| lang | code points | graphemes | UTF-8 bytes | bytes/code point | bytes/grapheme |
|---|---|---|---|---|---|
| eng | 448 | 448 | 448 | 1.0000 | 1.0000 |
| hin | 290 | 188 | 764 | 2.6345 | 4.0638 |

Hindi's 764 bytes = 237 Devanagari code points × 3 bytes + 53 ASCII code points (52 spaces + 1 "?") × 1 byte.

**Tokens per byte (corrected measurement a+b+c+e):**

| tokenizer | eng | hin | hin÷eng |
|---|---|---|---|
| gpt2 | 96/448 = 0.21428571428571427 | 459/764 = 0.6007853403141361 | **2.803664921465969** |
| xlm-roberta-base | 97/448 = 0.21651785714285715 | 88/764 = 0.11518324607329843 | **0.5319803529983267** |

**What it shows.**
- Hindi text *is* bigger in bytes (2.63 bytes per code point vs 1.00), which partly explains GPT-2's cost, since GPT-2 works on bytes.
- But even **per byte**, GPT-2 spends 2.80× more tokens on Hindi. The byte size alone does not explain the gap; the missing merges do.
- XLM-R spends **fewer** tokens per byte on Hindi than on English.

So "Hindi has more bytes" is a real fact, but it is not the whole story, and it does not force a high token count.
XLM-R produced 0 unknown tokens, so its low count is not from dropping text.

```
.venv/Scripts/python partA/tokenizer_compare.py
```

---

## 7. XLM-R: 1.16× per word, 2.16× per grapheme, 0.53× per byte

**The idea.** Every one of these ratios has the form

> (hin tokens ÷ eng tokens) ÷ (hin denominator ÷ eng denominator)

The token part is fixed. Only the denominator changes.

**Measured, corrected script:**
- XLM-R tokens: hin 88, eng 97, so hin÷eng tokens = **0.9072164948453608**. Hindi actually used *fewer* tokens in total.
- Denominators (hin ÷ eng):
  - words 61 ÷ 78 = 0.782
  - graphemes 188 ÷ 448 = 0.420
  - bytes 764 ÷ 448 = 1.705

| denominator | XLM-R hin÷eng | gpt2 hin÷eng (same denominators; gpt2 tokens 459 vs 96, ratio 4.78125) |
|---|---|---|
| per word | 0.9072 ÷ 0.782 = **1.1600473212776745** | 6.1137295081967205 |
| per grapheme | 0.9072 ÷ 0.420 = **2.161877604737881** | 11.393617021276595 |
| per byte | 0.9072 ÷ 1.705 = **0.5319803529983267** | 2.803664921465969 |

**What it says about choosing a denominator.**
With the *same* token counts, the answer swings from "Hindi is 2.16× worse" to "Hindi is about half the cost". The only thing that changed is the unit.

Words, graphemes and bytes are each measured differently in the two scripts:
- a Hindi grapheme can pack several sounds;
- a Hindi letter is 3 bytes;
- the two languages split meaning into words differently.

None of them is a neutral "amount of content". And because our two files do not say the same things, even their totals
(78 vs 61 words) are not the same amount of meaning.

The quantity that matches the report's actual claim ("cost per request") is **tokens for the same content**, i.e. token counts
on parallel text. **We have not measured that on a real parallel corpus.** That is why we draw no real-world conclusion.

What we *can* say: on these samples, the gpt2 ratio stays high in every unit (2.80× to 11.39×), while the XLM-R ratio
lands near or below 1 in tok/word and tok/byte. The tokenizer matters a lot, which contradicts report claim 3.

```
.venv/Scripts/python partA/tokenizer_compare.py
```

---

## If they ask me in the defense

1. **"Did you reproduce the report?"** Yes, exactly: 1.27/0.226, 7.45/1.579, 5.89×.
   `.venv/Scripts/python starter_kit/fertility.py --corpus eng=starter_kit/corpus_sample/eng_sample.txt --corpus hin=starter_kit/corpus_sample/hin_sample.txt --tokenizer gpt2`
2. **"So is 5.89× wrong?"** Not by much for gpt2 on these files: the code fixes give 6.1137, and adding the matched pairs gives 6.2132.
   The bigger problems are the claims built on it.
   `.venv/Scripts/python partA/audit_flaws.py`
3. **"What is the actual bug?"** `split(" ")` counts a double space as a word. One line per file is affected, and the ratio moves +0.59%.
   `.venv/Scripts/python partA/sum_check.py`
4. **"Why does lowercasing matter if Hindi has no case?"** That is exactly the problem: it only changes English. In gpt2 it made 3 English lines
   one token longer (NASA → n+asa), which shrank the ratio by 2.9%.
   `.venv/Scripts/python partA/audit_flaws.py`
5. **"The report says tok/char confirms tok/word."** Only with code points (6.998×). With graphemes it is 10.857×; per byte it is 2.80×.
   The "agreement" depends on the unit.
   `.venv/Scripts/python partA/tokenizer_compare.py`
6. **"Isn't Hindi just hard for any tokenizer?"** Not on these samples: XLM-R gives 1.16× per word against gpt2's 6.11×, with 0 unknown tokens.
   `.venv/Scripts/python partA/tokenizer_compare.py`
7. **"Are the samples comparable?"** No. Only 1 of 10 lines matches at the same position, and only partly. 4 pairs match elsewhere.
   `paste -d'|' starter_kit/corpus_sample/eng_sample.txt starter_kit/corpus_sample/hin_sample.txt`
8. **"Then why not trust the matched-pairs 6.17×?"** It is 4 pairs (26 English words). It shows that the sentence choice moves the ratio by about 5%,
   and nothing about real data.
   `.venv/Scripts/python partA/per_line_breakdown.py`
9. **"Could line endings or Unicode normalization explain anything?"** No. CRLF gave identical output; NFC changed 0 lines.
   NOTEBOOK Experiment 3 commands; `.venv/Scripts/python partA/audit_flaws.py` (row d and diagnostics).
10. **"Why does GPT-2 need 35 tokens for a 4-word sentence?"** Byte-level BPE with few Devanagari merges. 32 of the 35 tokens are byte fragments,
    1.59 tokens per code point. XLM-R uses 5.
    Prints `35 32 22` (tokens, tokens that are not complete UTF-8 text, code points):
    `.venv/Scripts/python -B -c "import tiktoken; e=tiktoken.get_encoding('gpt2'); l=open('starter_kit/corpus_sample/hin_sample.txt',encoding='utf-8').read().splitlines()[7]; ids=e.encode(l); bad=[i for i in ids if '�' in e.decode_single_token_bytes(i).decode('utf-8','replace')]; print(len(ids), len(bad), len(l))"`
    Careful: counting tokens that decode to *nothing* gives 29, because 3 tokens mix a valid character with a fragment.
    "Not complete text" (32) is the right count.

---

## What we have NOT shown

*(Updated 2026-12-15 after Steps 5–9. Done since this list was first written: parallel-corpus results (FLORES-200, `partA/corrected_analysis_results.md`),
three tokenizers (gpt2, cl100k_base, xlm-roberta-base), and bootstrap confidence intervals.)*

- **The served model's tokenizer.** FLM-4B-Instruct (128k vocab, `starter_kit/bench/model_spec.md`) was never tested. Its ratios could sit anywhere in the measured range.
- **Output-token fertility.** Only input text was tokenized. How long replies are in each language, which also drives cost, is unmeasured.
- **Production traffic.** FLORES is Wikimedia text. Chat, code-mixed (Hinglish) and romanized input were not tested. The bootstrap intervals cover only sentence sampling within FLORES.
- **Bengali, Marathi (and Malayalam).** Not in our corpus, so no tokenizer numbers exist for them.
- **The serving cost of Hindi and the other languages.** Part B audited the throughput log, but no per-language serving benchmark was run, so token ratios are not cost ratios.
- **Any statement about XLM-R as a serving choice.** We only used its tokenizer. Which model to serve is a separate question.
- **Changes (a) to (g) under other tokenizers.** The one-at-a-time audit was gpt2 only (toy and FLORES).
- **Whether the Unicode version gap matters.** Python NFC uses Unicode 15.1.0; regex documents 18.0.0. Untested.
- **What XLM-R's own internal normalization does to the text.** Not examined.
- **The `datasets` package does not import** on this machine (Windows Application Control blocks a pyarrow DLL). Nothing so far needed it.
