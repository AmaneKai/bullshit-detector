import importlib

import pytest
from typer.testing import CliRunner
from uc_study.cli import app

MODULES = ["fusion", "ablations", "report", "run"]


def test_package_imports() -> None:
    import uc_study

    assert uc_study.__version__


@pytest.mark.parametrize("module", MODULES)
def test_module_imports(module: str) -> None:
    importlib.import_module(f"uc_study.{module}")


def test_cli_prints_help() -> None:
    result = CliRunner().invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Usage" in result.output
