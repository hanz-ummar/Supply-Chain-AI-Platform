"""
Supply Chain AI Platform - Analytics Module
============================================
Statistical analysis utilities for hybrid AI approach.

Exports:
- StatisticalAnalyzer: Main analysis class
- analyze_anomalies: Quick anomaly detection
- find_correlations: Quick correlation finder
- get_risk_analysis: Comprehensive risk analysis
"""

from src.analytics.stats_utils import (
    StatisticalAnalyzer,
    analyze_anomalies,
    find_correlations,
    get_risk_analysis,
)

__all__ = [
    "StatisticalAnalyzer",
    "analyze_anomalies",
    "find_correlations",
    "get_risk_analysis",
]
