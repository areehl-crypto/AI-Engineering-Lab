"""
Statistics and experiment analysis service
"""
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from math import sqrt, erf
from scipy import stats
import numpy as np

from shared.logging import get_logger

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
        sample_size = int(np.ceil(2 * ((z_alpha + z_beta) / cohens_d) ** 2))
        
        return PowerAnalysisResult(
            required_sample_size=sample_size,
            minimum_effect_size=minimum_lift,
            expected_duration_days=7,
        )


class StatisticalTester:
    """Perform statistical tests on experiment data"""

    @staticmethod
    def ttest(
        control_data: List[float],
        treatment_data: List[float],
        alpha: float = 0.05,
    ) -> StatisticalTestResult:
        """
        Two-sample t-test
        
        Args:
            control_data: Control group values
            treatment_data: Treatment group values
            alpha: Significance level
        
        Returns:
            StatisticalTestResult
        """
        t_stat, p_value = stats.ttest_ind(control_data, treatment_data)
        
        control_mean = np.mean(control_data)
        treatment_mean = np.mean(treatment_data)
        
        # Cohen's d effect size
        pooled_std = np.sqrt(
            (np.var(control_data) + np.var(treatment_data)) / 2
        )
        effect_size = (treatment_mean - control_mean) / (pooled_std + 1e-8)
        
        # Confidence interval
        se = pooled_std * np.sqrt(2 / len(control_data))
        ci_lower = (treatment_mean - control_mean) - 1.96 * se
        ci_upper = (treatment_mean - control_mean) + 1.96 * se
        
        is_significant = p_value < alpha
        
        return StatisticalTestResult(
            p_value=p_value,
            test_statistic=t_stat,
            effect_size=effect_size,
            ci_lower=ci_lower,
            ci_upper=ci_upper,
            is_significant=is_significant,
            power=0.80,
        )

    @staticmethod
    def chi_square(
        control_successes: int,
        control_total: int,
        treatment_successes: int,
        treatment_total: int,
        alpha: float = 0.05,
    ) -> StatisticalTestResult:
        """
        Chi-square test for proportions
        
        Args:
            control_successes: Number of successes in control
            control_total: Total in control
            treatment_successes: Number of successes in treatment
            treatment_total: Total in treatment
            alpha: Significance level
        
        Returns:
            StatisticalTestResult
        """
        # Contingency table
        contingency = np.array([
            [control_successes, control_total - control_successes],
            [treatment_successes, treatment_total - treatment_successes],
        ])
        
        chi2, p_value, dof, expected = stats.chi2_contingency(contingency)
        
        control_rate = control_successes / control_total
        treatment_rate = treatment_successes / treatment_total
        lift = (treatment_rate - control_rate) / control_rate
        
        is_significant = p_value < alpha
        
        return StatisticalTestResult(
            p_value=p_value,
            test_statistic=chi2,
            effect_size=lift,
            ci_lower=treatment_rate - 0.05,
            ci_upper=treatment_rate + 0.05,
            is_significant=is_significant,
            power=0.80,
        )

    @staticmethod
    def mann_whitney(
        control_data: List[float],
        treatment_data: List[float],
        alpha: float = 0.05,
    ) -> StatisticalTestResult:
        """
        Mann-Whitney U test (non-parametric)
        
        Args:
            control_data: Control group values
            treatment_data: Treatment group values
            alpha: Significance level
        
        Returns:
            StatisticalTestResult
        """
        u_stat, p_value = stats.mannwhitneyu(control_data, treatment_data)
        
        control_median = np.median(control_data)
        treatment_median = np.median(treatment_data)
        
        effect_size = (treatment_median - control_median) / np.median(control_data)
        
        is_significant = p_value < alpha
        
        return StatisticalTestResult(
            p_value=p_value,
            test_statistic=u_stat,
            effect_size=effect_size,
            ci_lower=0.0,
            ci_upper=0.0,
            is_significant=is_significant,
            power=0.80,
        )


class CUPEDAnalyzer:
    """CUPED (Controlled-Experiment Using Pre-Experiment Data) variance reduction"""

    @staticmethod
    def apply_cuped(
        metric_current: List[float],
        metric_pre: List[float],
    ) -> Tuple[List[float], float]:
        """
        Apply CUPED to reduce variance
        
        Args:
            metric_current: Current metric values
            metric_pre: Pre-experiment metric values
        
        Returns:
            (Adjusted metrics, variance reduction factor)
        """
        metric_current = np.array(metric_current)
        metric_pre = np.array(metric_pre)
        
        # Calculate theta (regression coefficient)
        covariance = np.cov(metric_current, metric_pre)[0, 1]
        variance_pre = np.var(metric_pre)
        
        if variance_pre == 0:
            return metric_current.tolist(), 1.0
        
        theta = covariance / variance_pre
        
        # Adjust
        metric_pre_mean = np.mean(metric_pre)
        adjusted = metric_current - theta * (metric_pre - metric_pre_mean)
        
        # Variance reduction
        variance_before = np.var(metric_current)
        variance_after = np.var(adjusted)
        
        reduction_factor = variance_before / (variance_after + 1e-8)
        
        logger.info(f"CUPED variance reduction: {reduction_factor:.2f}x")
        
        return adjusted.tolist(), reduction_factor
