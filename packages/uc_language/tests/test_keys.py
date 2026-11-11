from pathlib import Path

import pytest
from uc_core.errors import InvalidKeyError
from uc_language.keys import load_key, load_keys

FIXTURES = Path(__file__).parent / "fixtures"


def test_key_loads_from_the_fixture() -> None:
    key = load_key(FIXTURES / "rainfall.yaml")
    assert key.program_id == "rainfall"
    assert len(key.facts) == 2


def test_load_keys_indexes_by_program_id() -> None:
    assert set(load_keys(FIXTURES)) == {"rainfall"}


def test_file_name_must_match_program_id(tmp_path) -> None:
    (tmp_path / "other.yaml").write_text("program_id: rainfall\nfacts: [It loops once.]\n")
    with pytest.raises(InvalidKeyError):
        load_key(tmp_path / "other.yaml")


@pytest.mark.parametrize("body", ["program_id: p\nfacts: []\n", "program_id: p\nfacts: ['  ']\n"])
def test_empty_or_blank_facts_are_rejected(tmp_path, body) -> None:
    (tmp_path / "p.yaml").write_text(body)
    with pytest.raises(InvalidKeyError):
        load_key(tmp_path / "p.yaml")
