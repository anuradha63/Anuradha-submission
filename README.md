# AI Intern Assignment: tokenizer audit, capacity reconciliation, decision memo

## Setup
Python 3.10+ (tested only on **3.13.15**, Windows).
```
python -m venv .venv
.venv\Scripts\activate            # Windows   (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
```
`requirements.txt` was frozen on Python 3.13. If a pinned version does not install on an older Python, install the top-level packages unpinned instead:
`pip install tiktoken transformers sentencepiece datasets regex`.
The first run needs internet access to download tokenizer files (tiktoken `gpt2`/`cl100k_base`, HuggingFace `xlm-roberta-base`).
`datasets` is installed but not used. Its pyarrow dependency was blocked on the original machine.

Run every command from the repo root.

## Part A: tokenizer audit
```
python partA/corrected_analysis.py   # A3: 3 tokenizers x 5 languages, 4 denominators, paired bootstrap CIs
python partA/audit_summary.py        # A2: before/after numbers for every finding in partA/AUDIT.md (--finding a..g|memo)
```
- Write-ups: `partA/CORPUS.md` (A1), `partA/AUDIT.md` (A2), `partA/memo.md` (A4).
- Every script writes to stdout. The saved outputs sit next to each script (`*_results.md`).

## Part B: capacity reconciliation
```
python partB/kv_math.py              # derives every number in partB/serving_analysis.md (stdlib only)
```

## Part C: decision memo
```
python partC/estimates.py            # back-of-envelope arithmetic behind partC/memo.md (stdlib only)
```

## Data and provenance
- `starter_kit/` is the original kit, **unmodified**.
- `partA/corpus/*.txt` are FLORES-200 **devtest** files (eng, hin, kan, tam, tel), byte-identical to the release tarball and extracted by
  `python partA/prep_corpus.py`, which also prints SHA-256 checksums. License: CC BY-SA 4.0; see `partA/corpus/LICENSE_NOTE.md`.
- `NOTEBOOK.md` is the chronological lab notebook. `AI_USAGE.md` records what Claude Code did and what the human decided.
