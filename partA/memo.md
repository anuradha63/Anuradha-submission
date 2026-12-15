# A4: Tokenizer cost for Indic languages (recommendation memo)

## 1. Corrected headline numbers

**What we measured.** How many more tokens it takes to say **the same sentence** in each language than in English. We used 1012 professionally translated
parallel sentences (FLORES-200 devtest), counted total tokens, and applied no lowercasing or normalization. The brackets are 95% intervals from resampling sentences.

| language | GPT-2 tokenizer | cl100k_base tokenizer |
|---|---|---|
| Hindi | **7.41×** [7.32, 7.50] | **4.76×** [4.71, 4.81] |
| Kannada | **13.59×** [13.43, 13.75] | **8.86×** [8.75, 8.96] |
| Tamil | **15.54×** [15.35, 15.71] | **7.64×** [7.56, 7.73] |
| Telugu | **12.97×** [12.81, 13.13] | **8.29×** [8.19, 8.39] |

**These replace the report's "Hindi 5.89×" per-word figure.** That figure came from 10 non-parallel lines and a script that lowercased English and split words
on single spaces (`partA/AUDIT.md`). On parallel text, GPT-2's Hindi cost is 7.41×, not 5.89×.

Reproduce: `.venv/Scripts/python partA/corrected_analysis.py`

## 2. Routing recommendation

**Recommendation:** Route Kannada, Tamil and Telugu to a model served with a multilingual tokenizer (target: token ratio ≤2× English). Hindi can remain on the
current model if cl100k_base is the served tokenizer (4.76×); if GPT-2-class tokenization is served, route Hindi as well.

**The trade-off:**
- **On GPT-2,** Kannada, Tamil and Telugu need **12.97–15.54× more tokens per sentence** than English, and Hindi needs 7.41×. Token count drives cost and latency,
  so routing these languages to a model with a better multilingual tokenizer, or to a dedicated endpoint, could cut both substantially.
- **cl100k_base** brings each ratio down to 49–65% of GPT-2's value (Tamil 15.54× → 7.64×; Hindi 7.41× → 4.76×). The gap narrows, but it is still large.
- **A multilingual tokenizer (xlm-roberta-base)** measured 1.25–1.35× on the same sentences. That is evidence that the cost comes from the tokenizer, not the script.
  But XLM-R is an encoder, used here only as a tokenizer reference.

## 3. Biggest caveat

**The biggest: the tokenizer we actually serve was not tested.** FLM-4B-Instruct uses a 128k vocabulary (`starter_kit/bench/model_spec.md`). Its ratios could sit anywhere in
the measured range; they must be measured before deciding.

Secondary caveats:
- **FLORES is Wikimedia text, not production traffic.** Chat, code-mixed (Hinglish) or romanized input may tokenize differently. The intervals above cover only
  sentence-sampling noise, not this difference.
- **Only input tokens were measured.** Output token counts by language, which also drive cost and latency, are unmeasured.

## 4. One production metric to monitor

**Realized tokens per request, by language,** compared against the ratio this analysis predicts for the served tokenizer.
Flag for review when the realized tokens-per-request ratio diverges from the FLORES-based prediction by more than 20% for any language. This is well outside the
±1–2% measurement uncertainty but allows for natural domain shift between Wikimedia text and production traffic.

**Memory link:** each token held in context costs **114,688 bytes of KV-cache** on FLM-4B. That is 2 (K, V) × 28 layers × 8 KV heads × 128 head_dim × 2 bytes (fp16),
from `model_spec.md`; Part B, not yet written, will cover serving in depth. So higher token counts per request also reduce how many requests fit in a batch,
and with it throughput.

Reproduce the cl100k fractions and the KV figure: `.venv/Scripts/python partA/audit_summary.py --finding memo`
