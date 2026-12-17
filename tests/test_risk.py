"""Tests for src/risk.py and src/data.py – run with:  pytest"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config  # noqa: E402
from src import data, risk  # noqa: E402

KEYS = list(config.ASSETS)


@pytest.fixture(scope="module")
def returns():
    return data.to_monthly_returns(data.make_demo_prices(KEYS))


def test_strategy_weights_sum_to_one():
    assert sum(config.STRATEGY.values()) == pytest.approx(1.0)


def test_add_position_keeps_total(returns):
    w = risk.add_position(config.STRATEGY, "STOCK", 0.005, "EQ_CH")
    assert w.sum() == pytest.approx(1.0)
    assert w["STOCK"] == pytest.approx(0.005)
    assert w["EQ_CH"] == pytest.approx(config.STRATEGY["EQ_CH"] - 0.005)


def test_add_position_too_large():
    with pytest.raises(ValueError):
        risk.add_position(config.STRATEGY, "STOCK", 0.5, "EQ_CH")


def test_risk_contributions_add_up(returns):
    w = risk.add_position(config.STRATEGY, "STOCK", 0.005, "EQ_CH")
    rc = risk.risk_contributions(returns, w)
    port = risk.portfolio_returns(returns, w)
    assert rc.drop(index="Total")["Share of total risk"].sum() == pytest.approx(1.0)
    assert rc.loc["Total", "Volatility p.a."] == pytest.approx(port.std() * np.sqrt(12))


def test_risk_summary_known_values():
    r = pd.Series([0.10, -0.10, 0.05, -0.05] * 6, index=pd.date_range("2020-01-31", periods=24, freq="ME"))
    s = risk.risk_summary(r)
    assert s["Volatility p.a."] == pytest.approx(r.std() * np.sqrt(12))
    assert s["VaR 95% (1 month)"] == pytest.approx(0.10)
    assert s["Maximum drawdown"] < 0


def test_beta_of_series_against_itself(returns):
    assert risk.beta(returns["EQ_CH"], returns["EQ_CH"]) == pytest.approx(1.0)


def test_stress_test_math():
    w = {"EQ_CH": 0.5, "BOND_CH": 0.5}
    st = risk.stress_test(w, {"crash": {"EQ_CH": -0.2}}, 110.0, 100.0)
    assert st.loc["crash", "Asset change"] == pytest.approx(-0.10)
    assert st.loc["crash", "Funding ratio after"] == pytest.approx(0.99)
    assert st.loc["crash", "Status"] == "Below 100%"


def test_bvv2_check_flags_breaches():
    w = {"EQ_CH": 0.45, "EQ_GL": 0.10, "STOCK": 0.06}
    out = risk.bvv2_check(w, config.BVV2_LIMITS, config.UNHEDGED_SHARE, config.FX_LIMIT, {"STOCK": 0.05})
    assert out.loc["Equities (total)", "Status"] == "BREACH"
    assert out.loc["Single position: STOCK", "Status"] == "BREACH"


def test_config_portfolio_is_compliant():
    w = risk.add_position(config.STRATEGY, "STOCK", config.POSITION_SIZE, config.FUNDED_FROM)
    assert (risk.bvv2_check(w, config.BVV2_LIMITS, config.UNHEDGED_SHARE, config.FX_LIMIT, config.SINGLE_POSITION_LIMITS)["Status"] == "OK").all()
    assert (risk.allocation_check(w, config.STRATEGY, config.BANDWIDTHS)["Status"] == "OK").all()


def test_missing_data_is_never_treated_as_zero(returns):
    gappy = returns.copy()
    gappy.iloc[5, gappy.columns.get_loc("STOCK")] = np.nan
    with pytest.raises(ValueError):
        risk.portfolio_returns(gappy, {"STOCK": 1.0})
    clean = data.validate_returns(gappy, KEYS)
    assert len(clean) == len(returns) - 1 and not clean.isna().any().any()


def test_validate_returns_reports_missing_columns(returns):
    with pytest.raises(ValueError, match="No data for"):
        data.validate_returns(returns.drop(columns="STOCK"), KEYS)


def test_performance_table_difference(returns):
    a, b = returns["EQ_CH"], returns["BOND_CH"]
    t = risk.performance_table(a, b)
    assert np.allclose(t.loc["Difference"], t.loc["Portfolio"] - t.loc["Strategy benchmark"])
