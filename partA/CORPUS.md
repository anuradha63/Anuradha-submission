# A1: Evaluation corpus

> All numbers come from `partA/prep_corpus.py` and `partA/corpus_stats.py` (NOTEBOOK Experiment 9), and from
> `partA/check_alignment.py` and `partA/xlmr_unk_check.py` (NOTEBOOK Experiment 11).

## Why FLORES

The 10-line samples in `starter_kit/` were not parallel (NOTEBOOK Experiment 2), so their ratio mixed the language with *which sentences* were chosen.
FLORES-200 fixes exactly that:
- the same 1012 sentences exist in every language, so a token ratio compares the same content;
- the sentences have documented sources (`metadata_devtest.tsv`), and the set was built as an evaluation benchmark: Flores-200 is a many-to-many multilingual benchmark of 3001 sentences sampled from
  English-language Wikimedia projects (NLLB Team, "No Language Left Behind", arXiv:2207.04672, §4.1.1);
- it covers all four target languages in one release;
- it ships as plain text under an open license (CC BY-SA 4.0), so it can be downloaded with the standard library
  (the `datasets`/pyarrow route is blocked on this machine) and committed here with its checksums.

It is a standard multilingual benchmark, which makes the numbers comparable with other work. That is not the same as representative of our traffic
(see the last section).

## Source

- **Dataset:** FLORES-200, **devtest** split, original release by the NLLB Team (Meta AI).
- **Download:** `https://dl.fbaipublicfiles.com/nllb/flores200_dataset.tar.gz` (plain text; no `datasets` library, pyarrow or parquet).
  - Tarball: 25,585,843 bytes, SHA-256 `b8b0b76783024b85797e5cc75064eb83fc5288b41e9654dabc7be6ae944011f6`.
- **Note:** the `facebookresearch/flores` GitHub repo says it "is no longer being updated" and points to
  `github.com/openlanguagedata/flores` for a newer version. We used the **original** release. Newer versions may contain corrected sentences,
  so results are tied to this tarball's checksum.
- **Files** (byte-identical copies of the tarball members; nothing was edited):

| file | tarball member | bytes | SHA-256 |
|---|---|---|---|
| `partA/corpus/eng.txt` | `./flores200_dataset/devtest/eng_Latn.devtest` | 133108 | `612e9fbe87997617c0fa8fa8929654a4f49b728d96738112c2b86ef6a1d78d88` |
| `partA/corpus/hin.txt` | `./flores200_dataset/devtest/hin_Deva.devtest` | 338106 | `5f5fd39acadca29fb044a0398e81869e48f37de979df086f2fad4a7d1fd2d015` |
| `partA/corpus/kan.txt` | `./flores200_dataset/devtest/kan_Knda.devtest` | 376492 | `58e8ed5ef79cfd9994e7d4010d22b5ce72c3559f0c8e988fbde11fa58a720cd8` |
| `partA/corpus/tam.txt` | `./flores200_dataset/devtest/tam_Taml.devtest` | 422653 | `a18b26bf278e458f085c70173d6789d6108cb2e3346c81a1bd0f8aceb4ea30e4` |
| `partA/corpus/tel.txt` | `./flores200_dataset/devtest/tel_Telu.devtest` | 354723 | `2dc641b4fb69347efe4b0c0f2063372c643f20c664b41a1f4421b69ba2a06420` |

Reproduce: `.venv/Scripts/python partA/prep_corpus.py`.
`.gitattributes` marks these files `-text`, so git never converts their line endings and the checksums survive a checkout on Windows.

## Size

All five files: **1012 lines each, 0 empty lines**, LF line endings, no BOM, valid UTF-8. The tarball README says the files
"contain the sentences in same order for each language", so line *i* is the same sentence in every file.

| lang | sentences | words (`split()`) | code points | graphemes (`\X`) | UTF-8 bytes |
|---|---|---|---|---|---|
| eng | 1012 | 21901 | 131966 | 131966 | 132096 |
| hin | 1012 | 25643 | 131079 | 85977 | 337094 |
| kan | 1012 | 16100 | 138140 | 90471 | 375480 |
| tam | 1012 | 16775 | 154133 | 99724 | 421641 |
| tel | 1012 | 16938 | 132505 | 76602 | 353711 |

(Counts are on lines exactly as stored, newlines excluded.)

Word counts differ a lot for the *same* content: Hindi has 25643 words against English's 21901, while Kannada, Tamil and Telugu have 16100–16938.
This matters for any tokens-per-word comparison (see the last section).

**Languages not covered:** Bengali, Marathi and Malayalam are not in this corpus, although FLORES-200 includes them. Nothing here should be read as
a result for them.

## Alignment check

The README's "same order" claim was spot-checked with digit strings. For every English line containing a digit (**196 of 1012**), the same line in
each other language must contain the same digit strings. Native-script digits are mapped to ASCII; order is ignored.

| lang | strict: same digit strings | looser: same digits, grouping ignored ("1,000" = "1000") |
|---|---|---|
| hin | 190 / 196 (96.94%) | 192 / 196 (97.96%) |
| kan | 183 / 196 (93.37%) | 188 / 196 (95.92%) |
| tam | 186 / 196 (94.90%) | 190 / 196 (96.94%) |
| tel | 187 / 196 (95.41%) | 187 / 196 (95.41%) |
| all four at once (strict) | 167 / 196 (85.20%) | |

The mismatches (38 language-lines, all listed in `partA/check_alignment_results.md`) are isolated lines, not runs of consecutive lines, which is
what a shifted alignment would produce. Inspected examples are number formatting or translation differences on correctly aligned lines:
- hin line 831 gives "56-60 किमी" where English has "56-64 km/h";
- tam line 813 gives 2012 where English has 2021;
- several Telugu "mismatches" are the look-alike digit zero described below.

Reproduce: `.venv/Scripts/python partA/check_alignment.py`. A digit check cannot verify lines without numbers (816 of 1012).

## Domain

From `metadata_devtest.tsv` in the tarball: all 1012 sentences come from **English** Wikimedia pages, 281 distinct articles:
en.wikibooks.org 351, en.wikinews.org 341, en.wikivoyage.org 320. Topics are mostly travel, politics, sports, health,
science and entertainment (182 distinct topic labels).

English is therefore the **source** language, and hin/kan/tam/tel are translations of it.
According to the NLLB paper (arXiv:2207.04672, §4.1.1), Flores-200 was created with professional human translators and a separate group of
independent translation reviewers, and translators are required to be native speakers of the target language. This comes from the paper, not from these files.

## License

**CC BY-SA 4.0.** This is stated in the "Licenses" section of the `facebookresearch/flores` README ("FLORES-200: CC-BY-SA 4.0"), and the repo
contains `LICENSE_CC-BY-SA`. The README inside the tarball does not mention a license. Attribution and the ShareAlike notice are in
`partA/corpus/LICENSE_NOTE.md`. Please cite the NLLB paper, "No Language Left Behind: Scaling Human-Centered Machine Translation" (2022), as
the repo requests. *(My reading of the redistribution terms, not legal advice.)*

## Preprocessing

**None to the files.** They are byte-identical to the tarball members (checked by SHA-256 when written).

Any normalization happens at **measurement time**, inside the fertility scripts (`strip()`, optional NFC, optional lowercasing), and each script states
its own choices. Known properties of the raw text, measured, left as they are:

| lang | double-space lines | NFC-changed lines | leading/trailing whitespace lines | lines with uppercase | lines containing `""` |
|---|---|---|---|---|---|
| eng | 0 | 0 | 0 | 1012 | 0 |
| hin | 6 | 93 | 18 | 38 | 0 |
| kan | 213 | 7 | 83 | 66 | 0 |
| tam | 75 | 2 | 0 | 66 | 60 |
| tel | 136 | 1 | 30 | 141 | 68 |

- **NFC changes text in 4 of 5 languages.**
  - Hindi (93 lines): the precomposed nukta letters ड़ ज़ फ़ ढ़ ख़ (U+095C, 095B, 095E, 095D, 0959) are split into base letter + nukta. These letters are excluded from Unicode composition, so NFC always decomposes them.
  - Kannada (7 lines): the length mark U+0CD5 is combined with the vowel sign before it into one character.
  - Tamil (2 lines) and Telugu (1 line) are also changed.
- **Doubled quote marks** (`""`) appear in 60 Tamil and 68 Telugu lines and in no English line. Example, row 1 Telugu: `"""""""ఇప్పుడు ...`.
  It was not cleaned. Measured sensitivity (NOTEBOOK Experiment 10, `partA/corrected_analysis.py`), collapsing each run of 2+ `"` into one, in memory:

  | tokenizer | tam tokens | tel tokens | tam ratio to eng | tel ratio to eng |
  |---|---|---|---|---|
  | gpt2 | −17 (−0.0040%) | −75 (−0.0214%) | 15.5368 → 15.5362 | 12.9713 → 12.9686 |
  | cl100k_base | −10 (−0.0048%) | −47 (−0.0209%) | 7.6437 → 7.6434 | 8.2881 → 8.2863 |
  | xlm-roberta-base | −157 (−0.3796%) | −335 (−0.8297%) | 1.3488 → 1.3437 | 1.3169 → 1.3060 |

  No conclusion changes.
- **Hindi sentence-final marks are mixed** (last character after `rstrip()`; sums to 1012):
  - `.` 663, `।` 302, `”` 18, `|` (ASCII pipe) 17, `,` 2
  - other 10: `!` 2, `?` 2, `ै` 2, `ं` 2, `ा` 1, `)` 1

  Command:
  `.venv/Scripts/python -B -c "import sys, collections; sys.stdout.reconfigure(encoding='utf-8'); L=open('partA/corpus/hin.txt',encoding='utf-8').read().split('\n')[:-1]; c=collections.Counter((l.rstrip()[-1:] or '<empty>') for l in L); top=c.most_common(5); print(len(L), top, 'other:', len(L)-sum(v for _,v in top), sorted(((repr(k),v) for k,v in c.items() if k not in dict(top)), key=lambda x:-x[1]))"`
- **Telugu uses a digit as a letter.** U+0C66 TELUGU DIGIT ZERO (౦) appears 161 times in 31 lines, apparently where the visually identical
  anusvara (ం, U+0C02; 5322 occurrences in 987 lines) is meant, e.g. line 184 `భూక౦ప౦`. Tokenizers see a different code point. Not cleaned.
- **One Telugu line contains a non-NFC sequence.** Line 855 contains U+0C56 TELUGU AI LENGTH MARK 5 times. xlm-roberta-base maps each one to `<unk>`;
  these are all 5 of its unknown tokens in the whole corpus. After NFC the line has 0 unknowns (63 → 58 tokens). Reproduce: `.venv/Scripts/python partA/xlmr_unk_check.py`.

## What this corpus cannot tell us

FLORES-200 devtest is 1012 carefully translated, well-formed sentences from English Wikipedia-family articles. It is not production traffic.
It cannot tell us the token cost of what users actually send: chat-style text, code-mixed Hinglish or Kanglish, romanized Indic text,
very short queries, prompts with system instructions, or domain jargon. Because the Indic sides are translations *of English*, they may be
more formal, and lexically closer to English, than text that people originally write in those languages. It also covers only one script per language.
It gives **relative** token counts for the same meaning, which is exactly what the 10-line sample lacked. It says nothing on its own about
serving cost, latency or throughput, which also depend on the model, the hardware and how output length varies by language.
It also cannot settle which denominator (words, graphemes, bytes) is "fair": word counts already differ by up to 1.59× for the same content (hin 25643 / kan 16100 = 1.5927).

**Sampling uncertainty.** With 1012 sentences, paired bootstrap 95% intervals for the tokens-per-sentence ratio to English stay within 0.91%–1.29%
of the point estimate (NOTEBOOK Experiment 10). That interval covers only which FLORES sentences were sampled, not differences between FLORES and real traffic,
which may be larger and are unmeasured.

For per-request cost, total tokens for the same content seems the most directly relevant of the measures we tried, because it holds the meaning constant.
It is still only an estimate for text that resembles this corpus, and it assumes the translations are faithful.
