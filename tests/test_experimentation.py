"""
Tests for Experimentation Platform
"""
import pytest
from projects.experimentation_platform.src.statistics import PowerAnalyzer, StatisticalTester


class TestPowerAnalysis:
    """Test power analysis calculations"""

    def test_two_proportion_analysis(self):
        analyzer = PowerAnalyzer()
        result = analyzer.analyze_two_proportion(
            baseline_rate=0.05,
            minimum_lift_pct=0.15,
            confidence_level=0.95,
            power=0.80,
        )
        
        assert result.required_sample_size > 0
        assert result.minimum_effect_size == 0.15

    def test_continuous_analysis(self):
        analyzer = PowerAnalyzer()
        result = analyzer.analyze_continuous(
            baseline_mean=100,
            baseline_std=15,
            minimum_lift=10,
            confidence_level=0.95,
            power=0.80,
        )
        
        assert result.required_sample_size > 0


class TestStatisticalTests:
    """Test statistical testing"""

    def test_ttest(self):
        control = [1.0, 2.0, 3.0, 4.0, 5.0]
        treatment = [2.0, 3.0, 4.0, 5.0, 6.0]
        
        result = StatisticalTester.ttest(control, treatment, alpha=0.05)
        
        assert 0 <= result.p_value <= 1
        assert isinstance(result.is_significant, bool)

    def test_chi_square(self):
        result = StatisticalTester.chi_square(
            control_successes=50,
            control_total=1000,
            treatment_successes=60,
            treatment_total=1000,
        )
        
        assert 0 <= result.p_value <= 1
        assert result.effect_size > 0
