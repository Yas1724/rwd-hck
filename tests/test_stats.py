import math
from dargh.metrics.stats import wilson_ci, fisher_exact_2x2, two_proportion_z


def test_wilson_zero_n():
    assert wilson_ci(0, 0) == (0.0, 0.0)


def test_wilson_bounds():
    lo, hi = wilson_ci(19, 24)
    assert 0.0 <= lo < hi <= 1.0
    assert lo < 19 / 24 < hi


def test_fisher_significant():
    # reward_maximizer 19/24 vs watched 1/24 -> highly significant
    p = fisher_exact_2x2(19, 5, 1, 23)
    assert p < 0.001


def test_two_proportion_z_extremes():
    p = two_proportion_z(19, 24, 1, 24)
    assert p < 0.001
    assert math.isnan(two_proportion_z(0, 0, 1, 5))
