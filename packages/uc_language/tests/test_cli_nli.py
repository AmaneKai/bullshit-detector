import json
from pathlib import Path

import pandas as pd
import yaml
from typer.testing import CliRunner
from uc_core.tables import write_table
from uc_language import cli

FIXTURES = Path(__file__).parent / "fixtures"


class FakeChecker:
    def __init__(self, model_name: str) -> None:
        self.model_name = model_name

    def probabilities(self, premise: str, hypothesis: str) -> dict[str, float]:
        hit = any(word in hypothesis.lower() for word in ("sentinel", "stops", "stop"))
        e = 0.9 if hit else 0.01
        return {"entailment": e, "neutral": 1 - e - 0.01, "contradiction": 0.01}


def test_nli_command_writes_the_sweep(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("UC_ROOT", str(tmp_path))
    monkeypatch.setattr(cli, "NliChecker", FakeChecker)
    claims = pd.read_csv(FIXTURES / "prototype_claims.csv")
    clips = pd.DataFrame(
        {
            "clip_id": claims["claim_id"],
            "participant_id": "P01",
            "round": 1,
            "program_id": "rainfall",
            "audio_path": "x.wav",
            "duration_s": 5.0,
        }
    )
    claim_table = claims.assign(clip_id=claims["claim_id"], start_s=0.0, end_s=1.0)[
        ["claim_id", "clip_id", "text", "start_s", "end_s"]
    ]
    human = pd.DataFrame(
        [
            (c, a, label)
            for c, label in zip(claims["claim_id"], claims["label"], strict=True)
            for a in ("A1", "A2")
        ],
        columns=["claim_id", "annotator_id", "label"],
    )
    write_table(claim_table, tmp_path / "claims.csv", "claims")
    write_table(clips, tmp_path / "clips.csv", "clips")
    write_table(human, tmp_path / "human.csv", "claim_human")
    config = tmp_path / "cfg.yaml"
    config.write_text(
        yaml.safe_dump(
            {
                "name": "t",
                "seed": 0,
                "stage": "language.nli",
                "inputs": {
                    "claims": "claims.csv",
                    "clips": "clips.csv",
                    "keys": str(FIXTURES),
                    "human": "human.csv",
                },
                "sweep": {"entailment_threshold": [0.5, 0.05]},
            }
        )
    )
    out = tmp_path / "out"
    result = CliRunner().invoke(cli.app, ["nli", "--config", str(config), "--out", str(out)])
    assert result.exit_code == 0, result.output
    sweep = json.loads((out / "sweep.json").read_text())
    assert [row["entailment_threshold"] for row in sweep] == [0.5, 0.05]
    assert (out / "claim_nli_0.5.csv").exists()
