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
