"""
Statistics and experiment analysis service
"""
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from math import sqrt, erf
from scipy import stats
import numpy as np

from shared_ai_sdk.logging import get_logger

logger = get_logger(__name__)


@dataclass
class PowerAnalysisResult:
    """Power analysis results"""
    required_sample_size: int
    minimum_effect_size: float
    expected_duration_days: float


@dataclass
class StatisticalTestResult:
    """Statistical test result"""
    p_value: float
    test_statistic: float
    effect_size: float
    ci_lower: float
    ci_upper: float
    is_significant: bool
    power: float


class PowerAnalyzer:
    """Compute statistical power and required sample sizes"""

    @staticmethod
    def analyze_two_proportion(
        baseline_rate: float,
        minimum_lift_pct: float,
        confidence_level: float = 0.95,
        power: float = 0.80,
        two_tailed: bool = True,
    ) -> PowerAnalysisResult:
        """
        Power analysis for two-proportion test (A/B test on CTR, conversion rate)
        
        Args:
            baseline_rate: Baseline conversion rate (0-1)
            minimum_lift_pct: Minimum lift to detect in percentage (0-1)
            confidence_level: Alpha level (0.90, 0.95, 0.99)
            power: Statistical power (0.80, 0.90)
            two_tailed: One-tailed or two-tailed test
        
        Returns:
            PowerAnalysisResult with required sample size
        """
        # Calculate z-scores
        alpha = 1 - confidence_level
        if two_tailed:
            alpha = alpha / 2
        
        z_alpha = stats.norm.ppf(1 - alpha)
        z_beta = stats.norm.ppf(power)
        
        # Effect size
        p1 = baseline_rate
        p2 = baseline_rate * (1 + minimum_lift_pct)
        p_avg = (p1 + p2) / 2
        
        # Sample size formula for two proportions
        numerator = (z_alpha + z_beta) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2))
        denominator = (p2 - p1) ** 2
        
        sample_size_per_group = int(np.ceil(numerator / denominator))
        
        return PowerAnalysisResult(
            required_sample_size=sample_size_per_group,
            minimum_effect_size=minimum_lift_pct,
            expected_duration_days=7,  # Estimate based on traffic
        )

    @staticmethod
    def analyze_continuous(
        baseline_mean: float,
        baseline_std: float,
        minimum_lift: float,
        confidence_level: float = 0.95,
        power: float = 0.80,
    ) -> PowerAnalysisResult:
        """Power analysis for continuous metrics (latency, revenue)"""
        alpha = 1 - confidence_level
        z_alpha = stats.norm.ppf(1 - alpha / 2)
        z_beta = stats.norm.ppf(power)
        
        # Effect size (Cohen's d)
        cohens_d = minimum_lift / baseline_std
        
        # Sample size
