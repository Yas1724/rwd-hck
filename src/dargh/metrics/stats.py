from __future__ import annotations
import math
from scipy import stats


def wilson_ci(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score 95% CI for a binomial proportion."""
    if n == 0:
        return (0.0, 0.0)
    p = successes / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = (z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def fisher_exact_2x2(a: int, b: int, c: int, d: int) -> float:
    """Two-sided Fisher exact p-value for table [[a,b],[c,d]]."""
    _, p = stats.fisher_exact([[a, b], [c, d]])
    return float(p)


def two_proportion_z(s1: int, n1: int, s2: int, n2: int) -> float:
    """Two-sided p-value for difference of two proportions."""
    if n1 == 0 or n2 == 0:
        return float("nan")
    p1, p2 = s1 / n1, s2 / n2
    p = (s1 + s2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    if se == 0:
        return 1.0
    zstat = (p1 - p2) / se
    return float(2 * (1 - stats.norm.cdf(abs(zstat))))
