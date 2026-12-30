"""Scratch implementations for Quest 06: A/B test sample size, two-proportion z-test, and SRM check."""
import math
from statistics import NormalDist

_STD_NORM = NormalDist(0.0, 1.0)


def required_sample_size_per_group(
    p0: float,
    mde: float,
    alpha: float = 0.05,
    power: float = 0.80,
) -> int:
    """Compute required sample size per group for a two-sided two-proportion z-test."""
    if not (0.0 < p0 < 1.0):
        raise ValueError("p0 must be in (0, 1)")
    if mde == 0.0 or not (0.0 < p0 + mde < 1.0):
        raise ValueError("p0 + mde must be in (0, 1) and mde != 0")
    p1 = p0 + mde
    p_bar = 0.5 * (p0 + p1)
    z_alpha = _STD_NORM.inv_cdf(1.0 - alpha / 2.0)
    z_beta = _STD_NORM.inv_cdf(power)
    num = (
        z_alpha * math.sqrt(2.0 * p_bar * (1.0 - p_bar))
        + z_beta * math.sqrt(p0 * (1.0 - p0) + p1 * (1.0 - p1))
    ) ** 2
    return math.ceil(num / (mde ** 2))


def two_proportion_z_test(conv_a: int, n_a: int, conv_b: int, n_b: int) -> dict:
    """Run a two-sided two-proportion z-test comparing variant B against control A."""
    if n_a <= 0 or n_b <= 0:
        raise ValueError("Group sizes must be positive")
    p_a = conv_a / n_a
    p_b = conv_b / n_b
    p_pool = (conv_a + conv_b) / (n_a + n_b)
    se = math.sqrt(max(1e-15, p_pool * (1.0 - p_pool) * (1.0 / n_a + 1.0 / n_b)))
    z_stat = (p_b - p_a) / se
    p_value = 2.0 * (1.0 - _STD_NORM.cdf(abs(z_stat)))
    return {
        "p_a": p_a,
        "p_b": p_b,
        "lift": p_b - p_a,
        "z_stat": z_stat,
        "p_value": p_value,
        "significant_05": p_value < 0.05,
    }


def check_srm(n_a: int, n_b: int, expected_ratio_a: float = 0.5) -> dict:
    """Check Sample Ratio Mismatch via 1-df chi-square test (erfc(sqrt(chi2/2)))."""
    total = n_a + n_b
    if total <= 0:
        raise ValueError("Total count must be positive")
    exp_a = total * expected_ratio_a
    exp_b = total * (1.0 - expected_ratio_a)
    chi2 = ((n_a - exp_a) ** 2) / exp_a + ((n_b - exp_b) ** 2) / exp_b
    # For df=1, P(Chi2 >= x) = erfc(sqrt(x / 2))
    p_value = math.erfc(math.sqrt(chi2 / 2.0))
    return {
        "chi2": chi2,
        "p_value": p_value,
        "srm_detected": p_value < 0.001,
    }
