"""Cross-package rule: packages import only `uc_core`, never each other."""

import re
from pathlib import Path

PACKAGES = ["uc_voice", "uc_language", "uc_study"]
ROOT = Path(__file__).resolve().parents[1] / "packages"


def test_packages_do_not_import_each_other() -> None:
    pattern = re.compile(r"^\s*(?:from|import)\s+(uc_\w+)", re.MULTILINE)
    for pkg in [*PACKAGES, "uc_core"]:
        for file in (ROOT / pkg / "src").rglob("*.py"):
            for imported in pattern.findall(file.read_text()):
                allowed = {pkg} if pkg == "uc_core" else {pkg, "uc_core"}
                assert imported in allowed, f"{file} imports {imported}"
