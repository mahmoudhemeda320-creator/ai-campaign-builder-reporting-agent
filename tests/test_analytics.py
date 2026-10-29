import pandas as pd
import pytest
from analytics import normalize_columns, calculate_kpis, quality_checks

def test_calculates_basic_kpis():
    df = normalize_columns(pd.DataFrame({
        "Amount Spent": [100, 50],
        "Impressions": [10000, 5000],
        "Link Clicks": [200, 100],
        "Results": [10, 5],
        "Purchase Conversion Value": [500, 250],
    }))
    kpis = calculate_kpis(df)
    assert kpis["spend"] == 150
    assert kpis["impressions"] == 15000
    assert kpis["ctr_pct"] == pytest.approx(2.0)
    assert kpis["cpc"] == pytest.approx(0.5)
    assert kpis["cpm"] == pytest.approx(10.0)
    assert kpis["cpa"] == pytest.approx(10.0)
    assert kpis["roas"] == pytest.approx(5.0)

def test_missing_metrics_are_not_invented():
    df = normalize_columns(pd.DataFrame({"Campaign name": ["Test"], "Amount spent": [20]}))
    kpis = calculate_kpis(df)
    assert "roas" not in kpis
    assert "cpa" not in kpis
    assert any(x["level"] == "warning" for x in quality_checks(df))

def test_zero_denominator_returns_no_ratio():
    df = normalize_columns(pd.DataFrame({
        "Spend": [20], "Impressions": [0], "Link clicks": [0], "Results": [0], "Conversion value": [100]
    }))
    kpis = calculate_kpis(df)
    assert kpis["ctr_pct"] is None
    assert kpis["cpc"] is None
    assert kpis["cpm"] is None
    assert kpis["cpa"] is None
    assert kpis["roas"] == pytest.approx(5.0)

def test_empty_data_raises():
    with pytest.raises(ValueError):
        normalize_columns(pd.DataFrame())
