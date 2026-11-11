from pathlib import Path

import pandas as pd
import pytest
from uc_language.keys import load_key
from uc_language.nli import NliChecker, decide, pair_scores

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.mark.slow
def test_real_nli_runs_on_the_prototype_claims() -> None:
    claims = pd.read_csv(FIXTURES / "prototype_claims.csv")
    facts = load_key(FIXTURES / "rainfall.yaml").facts
    checker = NliChecker()
    labels = [
        decide(row.claim_id, pair_scores(checker, row.text, facts)).label
        for row in claims.itertuples()
    ]
    assert set(labels) <= {"supported", "unsupported", "contradicted"}
    assert len(labels) == 12
