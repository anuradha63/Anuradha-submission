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
