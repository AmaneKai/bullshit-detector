import importlib

import pytest
from typer.testing import CliRunner
from uc_voice.cli import app

MODULES = ["preprocess", "acoustic", "emotion", "speaker_norm", "aggregate", "labels", "model"]


def test_package_imports() -> None:
    import uc_voice

    assert uc_voice.__version__


@pytest.mark.parametrize("module", MODULES)
def test_module_imports(module: str) -> None:
    importlib.import_module(f"uc_voice.{module}")


def test_cli_prints_help() -> None:
    result = CliRunner().invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Usage" in result.output
