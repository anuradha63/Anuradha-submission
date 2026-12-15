## Per-language stats (lines exactly as stored)

| lang | sentences | words (split()) | code points | graphemes (\X) | UTF-8 bytes | double-space lines | NFC-changed lines | lines w/ leading/trailing whitespace | lines with uppercase | lines with '""' |
|---|---|---|---|---|---|---|---|---|---|---|
| eng | 1012 | 21901 | 131966 | 131966 | 132096 | 0 | 0 | 0 | 1012 | 0 |
| hin | 1012 | 25643 | 131079 | 85977 | 337094 | 6 | 93 | 18 | 38 | 0 |
| kan | 1012 | 16100 | 138140 | 90471 | 375480 | 213 | 7 | 83 | 66 | 0 |
| tam | 1012 | 16775 | 154133 | 99724 | 421641 | 75 | 2 | 0 | 66 | 60 |
| tel | 1012 | 16938 | 132505 | 76602 | 353711 | 136 | 1 | 30 | 141 | 68 |

## What NFC changes (code points that differ, most common first)

- eng: none
- hin: U+095C DEVANAGARI LETTER DDDHA (in 47 lines), U+095B DEVANAGARI LETTER ZA (in 37 lines), U+095E DEVANAGARI LETTER FA (in 12 lines), U+095D DEVANAGARI LETTER RHA (in 9 lines), U+0959 DEVANAGARI LETTER KHHA (in 2 lines)
- kan: U+0CD5 KANNADA LENGTH MARK (in 6 lines), U+0CC2 KANNADA VOWEL SIGN UU (in 1 lines)
- tam: none
- tel: U+0C56 TELUGU AI LENGTH MARK (in 1 lines)

## Re-test of (c) and (d) on this corpus: gpt2, original measurement otherwise

(original = lowercase, split(" "), per-line average, code-point chars, NFC on)

| config | lang | tok/word | tok/char | total tokens | ÷eng tok/word | vs baseline |
|---|---|---|---|---|---|---|
| baseline (original) | eng | 1.2873650861783383 | 0.21405492896120265 | 27994 | 1.0000 | - |
| baseline (original) | hin | 7.865102262246349 | 1.5292604763997875 | 200696 | 6.1095 | - |
| baseline (original) | kan | 22.569814271755327 | 2.6598958360992717 | 367388 | 17.5318 | - |
| baseline (original) | tam | 25.12700532444815 | 2.723940943061701 | 420194 | 19.5182 | - |
| baseline (original) | tel | 20.56561213365397 | 2.6451650645917573 | 350848 | 15.9750 | - |
| (c) remove .lower() | eng | 1.2444278318059754 | 0.20700197182994035 | 27044 | 1.0000 | tok/word -0.042937, tok/char -0.007053, tokens -950 |
| (c) remove .lower() | hin | 7.864744848400067 | 1.5291895055915492 | 200688 | 6.3200 | tok/word -0.000357, tok/char -0.000071, tokens -8 |
| (c) remove .lower() | kan | 22.568569626947852 | 2.659726467182558 | 367366 | 18.1357 | tok/word -0.001245, tok/char -0.000169, tokens -22 |
| (c) remove .lower() | tam | 25.125554610684553 | 2.7237683593917685 | 420171 | 20.1904 | tok/word -0.001451, tok/char -0.000173, tokens -23 |
| (c) remove .lower() | tel | 20.559786102325468 | 2.6444435438762257 | 350748 | 16.5215 | tok/word -0.005826, tok/char -0.000722, tokens -100 |
| (d) remove NFC | eng | 1.2873650861783383 | 0.21405492896120265 | 27994 | 1.0000 | NO CHANGE (identical at full precision) |
| (d) remove NFC | hin | 7.856388053004132 | 1.5289982057455178 | 200475 | 6.1027 | tok/word -0.008714, tok/char -0.000262, tokens -221 |
| (d) remove NFC | kan | 22.57227476892406 | 2.659929706693366 | 367427 | 17.5337 | tok/word +0.002460, tok/char +0.000034, tokens +39 |
| (d) remove NFC | tam | 25.127267562210385 | 2.723943628905818 | 420200 | 19.5184 | tok/word +0.000262, tok/char +0.000003, tokens +6 |
| (d) remove NFC | tel | 20.566205019029464 | 2.6451722963937065 | 350863 | 15.9754 | tok/word +0.000593, tok/char +0.000007, tokens +15 |
