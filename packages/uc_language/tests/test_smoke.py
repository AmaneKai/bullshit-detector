import importlib

import pytest
from typer.testing import CliRunner
from uc_language.cli import app

MODULES = ["transcribe", "claims", "keys", "nli", "baseline", "unsupported", "annotation"]


def test_package_imports() -> None:
    import uc_language

    assert uc_language.__version__


@pytest.mark.parametrize("module", MODULES)
def test_module_imports(module: str) -> None:
    importlib.import_module(f"uc_language.{module}")


def test_cli_prints_help() -> None:
    result = CliRunner().invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Usage" in result.output
