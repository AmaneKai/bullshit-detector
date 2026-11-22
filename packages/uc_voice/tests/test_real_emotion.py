import numpy as np
import pytest
from uc_voice.emotion import EmotionPredictor, emotion_over_time


@pytest.mark.slow
def test_real_model_gives_the_same_scores_for_any_batch_size() -> None:
    rng = np.random.default_rng(0)
    waveform = (0.1 * rng.standard_normal(16000 * 4)).astype(np.float32)
    single = emotion_over_time(EmotionPredictor(device="cpu", batch_size=1), waveform)
    batched = emotion_over_time(EmotionPredictor(device="cpu", batch_size=4), waveform)
    columns = ["arousal", "dominance", "valence"]
    assert batched[columns].to_numpy() == pytest.approx(single[columns].to_numpy(), abs=1e-4)
