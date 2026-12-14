| change | eng tok/word | hin tok/word | eng tok/char | hin tok/char | hin/eng ratio | change vs baseline |
|---|---|---|---|---|---|---|
| baseline (original behaviour) | 1.265 | 7.448 | 0.226 | 1.579 | 5.89x | - |
| (a) split(" ") -> split() | 1.283 | 7.598 | 0.226 | 1.579 | 5.92x | ratio 5.89->5.92 (+0.03, +0.6%); eng t/w +0.018, hin t/w +0.150 |
| (b) per-line avg -> total/total | 1.253 | 7.403 | 0.221 | 1.583 | 5.91x | ratio 5.89->5.91 (+0.02, +0.3%); eng t/w -0.012, hin t/w -0.045, eng t/c -0.005, hin t/c +0.004 |
| (c) remove .lower() | 1.229 | 7.448 | 0.220 | 1.579 | 6.06x | ratio 5.89->6.06 (+0.17, +2.9%); eng t/w -0.036, eng t/c -0.006 |
| (d) remove NFC normalization | 1.265 | 7.448 | 0.226 | 1.579 | 5.89x | NO CHANGE (identical at full precision) |
| (e) chars = grapheme clusters (\X) | 1.265 | 7.448 | 0.226 | 2.450 | 5.89x | ratio unchanged; hin t/c +0.871 |
| (f) remove random.seed(1337) | 1.265 | 7.448 | 0.226 | 1.579 | 5.89x | NO CHANGE (identical at full precision) |
| (g) matched sentence pairs only | 1.265 | 7.804 | 0.230 | 1.627 | 6.17x | ratio 5.89->6.17 (+0.28, +4.8%); eng t/w -0.000, hin t/w +0.355, eng t/c +0.005, hin t/c +0.048 |
| ALL justified fixes (a+b+c+e), full corpora | 1.231 | 7.525 | 0.214 | 2.441 | 6.11x | ratio 5.89->6.11 (+0.23, +3.8%); eng t/w -0.034, hin t/w +0.076, eng t/c -0.011, hin t/c +0.862 |
| ALL justified fixes (a+b+c+e) + (g) matched | 1.308 | 8.125 | 0.228 | 2.566 | 6.21x | ratio 5.89->6.21 (+0.33, +5.5%); eng t/w +0.042, hin t/w +0.677, eng t/c +0.003, hin t/c +0.987 |

## Diagnostics (why each change does or does not move the numbers)

- eng: 10 lines; lines changed by NFC: 0; lines containing uppercase: 10; empty 'words' from split(" "): 1; code points: 448, grapheme clusters: 448; tokens per line (lowercased): [12, 9, 13, 8, 7, 11, 10, 9, 7, 13]
- hin: 10 lines; lines changed by NFC: 0; lines containing uppercase: 0; empty 'words' from split(" "): 1; code points: 290, grapheme clusters: 188; tokens per line (lowercased): [47, 61, 47, 51, 34, 40, 59, 35, 40, 45]
- lines mentioning 'random' in starter_kit/fertility.py: ['import random', 'random.seed(1337)  # reproducibility']
