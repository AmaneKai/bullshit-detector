from __future__ import annotations

WHISPER_MODEL = "base.en"
WHISPER_COMPUTE_TYPE = "int8"
WHISPER_BEAM_SIZE = 5
WHISPER_LANGUAGE = "en"
FILLER_PROMPT = "Um, uh, I think, hmm, maybe it is, you know, uh, I guess."

NLI_MODEL = "MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli"
ENTAILMENT_LABEL = "entailment"
NEUTRAL_LABEL = "neutral"
CONTRADICTION_LABEL = "contradiction"

ENTAILMENT_THRESHOLD = 0.5
CONTRADICTION_THRESHOLD = 0.5
NOT_IN_CODE_THRESHOLD = 0.8
JOIN_FACTS = True
TFIDF_THRESHOLDS = [0.1, 0.2, 0.3, 0.4]

MIN_CLAIM_WORDS = 4
