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
    assert (out / "baseline_tfidf.csv").exists()
    assert (out / "sweep_without_not_in_code.csv").exists()
    levels = pd.read_csv(out / "unsupported.csv")
    assert set(levels["clip_id"]) == set(claims["claim_id"])
    assert levels["unsupported_level"].between(0, 1).all()
    assert "unsupported_level_human" in pd.read_csv(out / "unsupported_vs_human.csv")


def test_collect_tags_sends_only_real_disagreements_to_the_tiebreaker(tmp_path) -> None:
    def sheet(name: str, labels: dict[str, str]) -> None:
        rows = [{"claim_id": c, "text": f"claim {c}", "label": v} for c, v in labels.items()]
        pd.DataFrame(rows).assign(missing_from_key="", note="").to_csv(tmp_path / name, index=False)

    sheet("tags_A1.csv", {"c1": "s", "c2": "u"})
    sheet("tags_A2.csv", {"c1": "s", "c2": "c"})
    sheet("tags_A1_2.csv", {"c3": "s"})
    sheet("tags_A2_2.csv", {"c3": ""})
    args = ["collect-tags", "--first", "A1", "--second", "A2", "--tiebreaker", "A3"]
    args += ["--folder", str(tmp_path), "--out", str(tmp_path / "human.csv")]
    result = CliRunner().invoke(cli.app, args)
    assert result.exit_code == 0, result.output
    assert list(pd.read_csv(tmp_path / "tags_A3.csv")["claim_id"]) == ["c2"]
    result = CliRunner().invoke(cli.app, args)
    assert not (tmp_path / "tags_A3_2.csv").exists()


def test_nli_without_human_tags_writes_a_preview(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("UC_ROOT", str(tmp_path))
    monkeypatch.setattr(cli, "NliChecker", FakeChecker)
    claims = pd.read_csv(FIXTURES / "prototype_claims.csv")
    write_table(
        claims.assign(clip_id="P01_r1", start_s=0.0, end_s=1.0)[
            ["claim_id", "clip_id", "text", "start_s", "end_s"]
        ],
        tmp_path / "claims.csv",
        "claims",
    )
    clips = pd.DataFrame(
        {
            "clip_id": ["P01_r1"],
            "participant_id": "P01",
            "round": 1,
            "program_id": "rainfall",
            "audio_path": "x.wav",
            "duration_s": 5.0,
        }
    )
    write_table(clips, tmp_path / "clips.csv", "clips")
    config = tmp_path / "cfg.yaml"
    config.write_text(
        yaml.safe_dump(
            {
                "inputs": {
                    "claims": "claims.csv",
                    "clips": "clips.csv",
                    "keys": str(FIXTURES),
                    "human": "missing.csv",
                },
                "sweep": {"entailment_threshold": [0.5]},
            }
        )
    )
    out = tmp_path / "out"
    result = CliRunner().invoke(cli.app, ["nli", "--config", str(config), "--out", str(out)])
    assert result.exit_code == 0, result.output
    assert "PREVIEW" in result.output
    assert list(pd.read_csv(out / "unsupported.csv")["clip_id"]) == ["P01_r1"]
    assert not (out / "sweep.csv").exists()
    assert (tmp_path / "data" / "interim" / "nli_scores.json").exists()
