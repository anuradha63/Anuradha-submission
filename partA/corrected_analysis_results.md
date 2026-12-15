# Corrected analysis on FLORES-200 devtest

## Units (same for every tokenizer)

| lang | sentences | words | graphemes | UTF-8 bytes |
|---|---|---|---|---|
| eng | 1012 | 21901 | 131966 | 132096 |
| hin | 1012 | 25643 | 85977 | 337094 |
| kan | 1012 | 16100 | 90471 | 375480 |
| tam | 1012 | 16775 | 99724 | 421641 |
| tel | 1012 | 16938 | 76602 | 353711 |

## gpt2

| lang | total tokens | tok/sentence | tok/word | tok/grapheme | tok/byte | unk tokens |
|---|---|---|---|---|---|---|
| eng | 27044 | 26.723320 | 1.234829 | 0.204932 | 0.204730 | n/a |
| hin | 200483 | 198.105731 | 7.818235 | 2.331821 | 0.594739 | n/a |
| kan | 367504 | 363.146245 | 22.826335 | 4.062119 | 0.978758 | n/a |
| tam | 420177 | 415.194664 | 25.047809 | 4.213399 | 0.996528 | n/a |
| tel | 350797 | 346.637352 | 20.710651 | 4.579476 | 0.991762 | n/a |

### gpt2: ratio to English, per denominator (lang metric / eng metric)

| lang | per sentence (= total-token ratio) | per word | per grapheme | per byte |
|---|---|---|---|---|
| hin | 7.4132 | 6.3314 | 11.3785 | 2.9050 |
| kan | 13.5891 | 18.4854 | 19.8218 | 4.7807 |
| tam | 15.5368 | 20.2844 | 20.5600 | 4.8675 |
| tel | 12.9713 | 16.7721 | 22.3464 | 4.8442 |

### gpt2: uncertainty of the tokens-per-sentence ratio to English

Paired bootstrap, 1000 resamples, seed 1337; per-sentence ratio = tokens_lang[i]/tokens_eng[i].

| lang | point estimate | 95% bootstrap interval | per-sentence median | p10 | p90 |
|---|---|---|---|---|---|
| hin | 7.4132 | [7.3225, 7.5007] | 7.4000 | 5.7067 | 9.4329 |
| kan | 13.5891 | [13.4296, 13.7469] | 13.5137 | 10.5320 | 17.3885 |
| tam | 15.5368 | [15.3476, 15.7053] | 15.5969 | 12.1282 | 19.7950 |
| tel | 12.9713 | [12.8090, 13.1296] | 12.9535 | 9.9571 | 16.8428 |

### gpt2: sensitivity -- collapse runs of 2+ '"' to one, Tamil and Telugu only

| lang | lines affected | quote chars removed | tokens before | tokens after | change | % change | tok/sentence ratio to eng before -> after |
|---|---|---|---|---|---|---|---|
| tam | 60 | 157 | 420177 | 420160 | -17 | -0.0040% | 15.5368 -> 15.5362 |
| tel | 68 | 335 | 350797 | 350722 | -75 | -0.0214% | 12.9713 -> 12.9686 |

(English lines containing a run of 2+ '"': 0, so English is unchanged by this cleaning.)

## hf:xlm-roberta-base

| lang | total tokens | tok/sentence | tok/word | tok/grapheme | tok/byte | unk tokens |
|---|---|---|---|---|---|---|
| eng | 30661 | 30.297431 | 1.399982 | 0.232340 | 0.232111 | 0 |
| hin | 38222 | 37.768775 | 1.490543 | 0.444561 | 0.113387 | 0 |
| kan | 41482 | 40.990119 | 2.576522 | 0.458512 | 0.110477 | 0 |
| tam | 41357 | 40.866601 | 2.465395 | 0.414715 | 0.098086 | 0 |
| tel | 40377 | 39.898221 | 2.383812 | 0.527101 | 0.114153 | 5 |

### hf:xlm-roberta-base: ratio to English, per denominator (lang metric / eng metric)

| lang | per sentence (= total-token ratio) | per word | per grapheme | per byte |
|---|---|---|---|---|
| hin | 1.2466 | 1.0647 | 1.9134 | 0.4885 |
| kan | 1.3529 | 1.8404 | 1.9734 | 0.4760 |
| tam | 1.3488 | 1.7610 | 1.7849 | 0.4226 |
| tel | 1.3169 | 1.7027 | 2.2687 | 0.4918 |

### hf:xlm-roberta-base: uncertainty of the tokens-per-sentence ratio to English

Paired bootstrap, 1000 resamples, seed 1337; per-sentence ratio = tokens_lang[i]/tokens_eng[i].

| lang | point estimate | 95% bootstrap interval | per-sentence median | p10 | p90 |
|---|---|---|---|---|---|
| hin | 1.2466 | [1.2352, 1.2569] | 1.2500 | 1.0000 | 1.5000 |
| kan | 1.3529 | [1.3376, 1.3664] | 1.3333 | 1.0625 | 1.6667 |
| tam | 1.3488 | [1.3342, 1.3619] | 1.3470 | 1.0556 | 1.6667 |
| tel | 1.3169 | [1.3027, 1.3319] | 1.3103 | 1.0000 | 1.6517 |

### hf:xlm-roberta-base: sensitivity -- collapse runs of 2+ '"' to one, Tamil and Telugu only

| lang | lines affected | quote chars removed | tokens before | tokens after | change | % change | tok/sentence ratio to eng before -> after |
|---|---|---|---|---|---|---|---|
| tam | 60 | 157 | 41357 | 41200 | -157 | -0.3796% | 1.3488 -> 1.3437 |
| tel | 68 | 335 | 40377 | 40042 | -335 | -0.8297% | 1.3169 -> 1.3060 |

(English lines containing a run of 2+ '"': 0, so English is unchanged by this cleaning.)

## cl100k_base

| lang | total tokens | tok/sentence | tok/word | tok/grapheme | tok/byte | unk tokens |
|---|---|---|---|---|---|---|
| eng | 27182 | 26.859684 | 1.241131 | 0.205977 | 0.205775 | n/a |
| hin | 129364 | 127.830040 | 5.044808 | 1.504635 | 0.383762 | n/a |
| kan | 240818 | 237.962451 | 14.957640 | 2.661825 | 0.641360 | n/a |
| tam | 207772 | 205.308300 | 12.385812 | 2.083470 | 0.492770 | n/a |
| tel | 225286 | 222.614625 | 13.300626 | 2.940994 | 0.636921 | n/a |

### cl100k_base: ratio to English, per denominator (lang metric / eng metric)

| lang | per sentence (= total-token ratio) | per word | per grapheme | per byte |
|---|---|---|---|---|
| hin | 4.7592 | 4.0647 | 7.3049 | 1.8650 |
| kan | 8.8595 | 12.0516 | 12.9229 | 3.1168 |
| tam | 7.6437 | 9.9795 | 10.1150 | 2.3947 |
| tel | 8.2881 | 10.7165 | 14.2782 | 3.0952 |

### cl100k_base: uncertainty of the tokens-per-sentence ratio to English

Paired bootstrap, 1000 resamples, seed 1337; per-sentence ratio = tokens_lang[i]/tokens_eng[i].

| lang | point estimate | 95% bootstrap interval | per-sentence median | p10 | p90 |
|---|---|---|---|---|---|
| hin | 4.7592 | [4.7053, 4.8124] | 4.7603 | 3.7500 | 5.9444 |
| kan | 8.8595 | [8.7535, 8.9631] | 8.8305 | 6.8575 | 11.4474 |
| tam | 7.6437 | [7.5570, 7.7266] | 7.6850 | 5.9451 | 9.6547 |
| tel | 8.2881 | [8.1868, 8.3948] | 8.2847 | 6.2869 | 10.7607 |

### cl100k_base: sensitivity -- collapse runs of 2+ '"' to one, Tamil and Telugu only

| lang | lines affected | quote chars removed | tokens before | tokens after | change | % change | tok/sentence ratio to eng before -> after |
|---|---|---|---|---|---|---|---|
| tam | 60 | 157 | 207772 | 207762 | -10 | -0.0048% | 7.6437 -> 7.6434 |
| tel | 68 | 335 | 225286 | 225239 | -47 | -0.0209% | 8.2881 -> 8.2863 |

(English lines containing a run of 2+ '"': 0, so English is unchanged by this cleaning.)

## Which single number drives routing and cost

**The tokens-per-parallel-sentence ratio to English, computed with the tokenizer of the model actually served,** is the single number that should drive routing and cost decisions.
- It holds meaning constant: every language encodes the same 1012 FLORES sentences, so the ratio compares the same content, unlike per-word, per-grapheme or per-byte ratios, whose units differ across scripts and grammars.
- It is directly how many times more tokens, and so cost and context, a request in language X uses than the same request in English.
- It absorbs script effects (bytes, graphemes) and tokenizer effects (vocabulary coverage) into one comparable figure.

See the 'per sentence' column and the bootstrap table for each tokenizer above. For example, Hindi is 7.4132x English with gpt2 but 1.2466x with xlm-roberta-base for the same sentences. The served model's own tokenizer (FLM-4B) was not measured, so its value must be computed the same way before deciding.

We did not test FLM-4B's tokenizer (128k vocabulary) because we did not have access to its tokenizer files. corrected_analysis.py loads any HuggingFace tokenizer: add "hf:<repo or local folder>" to the TOKENIZERS list (line 33) and re-run; a full run on the existing corpus took 15 s here.
