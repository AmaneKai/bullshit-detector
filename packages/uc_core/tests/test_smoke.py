from typer.testing import CliRunner
from uc_core.cli import app


def test_package_imports() -> None:
    import uc_core

    assert uc_core.__version__


def test_cli_prints_help() -> None:
    result = CliRunner().invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Usage" in result.output
