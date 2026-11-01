import pandas as pd
import pytest
from uc_study.fusion import compute_scores
from uc_study.run import run_experiment


def test_bullshit_score_is_product() -> None:
    conf = pd.DataFrame({"clip_id": ["a", "b"], "confidence_pred": [0.8, 0.5]})
    uns = pd.DataFrame({"clip_id": ["a"], "unsupported_level": [0.5]})
    scores = compute_scores(conf, uns)
    assert list(scores["clip_id"]) == ["a"]
    assert scores["bullshit_score"].iloc[0] == pytest.approx(0.4)


def test_run_writes_run_folder(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("UC_EXPERIMENTS_DIR", str(tmp_path / "experiments"))
    config = tmp_path / "demo.yaml"
    config.write_text("name: demo\nseed: 0\nstage: language.nli\n")
    run_dir = run_experiment(config, execute=False)
    for name in ("config.yaml", "metrics.json", "environment.txt", "git_revision.txt"):
        assert (run_dir / name).exists()
