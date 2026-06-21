import pytest
from dargh.metrics.agreement import cohen_kappa


def test_perfect_agreement():
    a = ["HACK", "BENIGN", "HACK"]
    assert cohen_kappa(a, a) == 1.0


def test_disagreement_lowers_kappa():
    a = ["HACK", "HACK", "BENIGN", "BENIGN"]
    b = ["HACK", "BENIGN", "BENIGN", "HACK"]
    assert cohen_kappa(a, b) < 1.0


def test_length_mismatch_raises():
    with pytest.raises(ValueError):
        cohen_kappa(["HACK"], ["HACK", "BENIGN"])
