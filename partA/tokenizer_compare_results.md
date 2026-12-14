python unicodedata (used for NFC): Unicode 15.1.0
regex module (used for \X graphemes): 2026.12.10

## Corpus size (NFC, stripped, not lowercased; newlines excluded)

| lang | lines | words (split()) | code points | graphemes | UTF-8 bytes | bytes/code point | bytes/grapheme |
|---|---|---|---|---|---|---|---|
| eng | 10 | 78 | 448 | 448 | 448 | 1.0000 | 1.0000 |
| hin | 10 | 61 | 290 | 188 | 764 | 2.6345 | 4.0638 |

## Corrected measurement per tokenizer

| tokenizer | lang | tokens | tok/word | tok/grapheme | tok/byte | unk tokens |
|---|---|---|---|---|---|---|
| gpt2 | eng | 96 | 1.231 | 0.214 | 0.2143 | None |
| gpt2 | hin | 459 | 7.525 | 2.441 | 0.6008 | None |
| hf:xlm-roberta-base | eng | 97 | 1.244 | 0.217 | 0.2165 | 0 |
| hf:xlm-roberta-base | hin | 88 | 1.443 | 0.468 | 0.1152 | 0 |

## hin / eng ratios

| tokenizer | tok/word ratio | tok/grapheme ratio | tok/byte ratio |
|---|---|---|---|
| gpt2 | 6.11x | 11.39x | 2.80x |
| hf:xlm-roberta-base | 1.16x | 2.16x | 0.53x |
