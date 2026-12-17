"""
risk.py – portfolio risk, performance, compliance checks and stress tests

All returns are MONTHLY simple returns (0.01 = +1%). Annualised figures use
12 months per year.
"""
import numpy as np
import pandas as pd


# --------------------------------------------------------------------------- weights
def add_position(weights, key, size, from_key):
    """Take `size` out of the sleeve `from_key` and give it to `key`.

    Example: add_position(strategy, "STOCK", 0.005, "EQ_CH") moves 0.5% of
    total assets from Swiss equities into the company. Total stays 100%.
    """
    w = pd.Series(weights, dtype=float).copy()
    if w.get(from_key, 0) < size:
        raise ValueError(f"{from_key} is smaller than the position size.")
    w[from_key] -= size
    w[key] = w.get(key, 0) + size
    return w


def portfolio_returns(returns, weights):
    """Monthly portfolio return = sum of (weight x asset return), rebalanced monthly."""
    w = pd.Series(weights, dtype=float)
    R = returns[w.index]
    if R.isna().any().any():
        raise ValueError("Returns contain missing values – run data.validate_returns() first.")
    return R.mul(w, axis=1).sum(axis=1)


# --------------------------------------------------------------------------- risk
def risk_contributions(returns, weights):
    """How much each asset adds to total portfolio volatility.

    Returns a table with: weight, volatility, % of total risk, and the ratio
    'risk share / weight' (above 1 = the asset adds more risk than its weight).
    """
    w = pd.Series(weights, dtype=float)
    R = returns[w.index]
    if R.isna().any().any():
        raise ValueError("Returns contain missing values – run data.validate_returns() first.")
    cov = R.cov() * 12                                # annualised covariance matrix
    port_vol = float(np.sqrt(w @ cov @ w))
    marginal = cov @ w / port_vol                     # marginal contribution to risk
    pct = w * marginal / port_vol                     # sums to 100%
    out = pd.DataFrame({
        "Weight": w,
        "Volatility p.a.": R.std() * np.sqrt(12),
        "Share of total risk": pct,
    })
    out["Risk share / weight"] = np.where(out["Weight"] > 0, out["Share of total risk"] / out["Weight"], np.nan)
    out.loc["Total"] = [w.sum(), port_vol, pct.sum(), np.nan]
    return out


def max_drawdown(r):
    """Largest fall from a previous peak (e.g. -0.18 = -18%)."""
    wealth = (1 + r).cumprod()
    return float((wealth / wealth.cummax() - 1).min())


def risk_summary(port, bench=None, level=0.95):
    """Key risk figures for a monthly return series."""
    cutoff = np.percentile(port, (1 - level) * 100)   # e.g. 5th percentile
    out = {
        "Return p.a.": (1 + port).prod() ** (12 / len(port)) - 1,
        "Volatility p.a.": port.std() * np.sqrt(12),
        f"VaR {int(level*100)}% (1 month)": -cutoff,
        f"Expected shortfall {int(level*100)}% (1 month)": -port[port <= cutoff].mean(),
        "Maximum drawdown": max_drawdown(port),
    }
    if bench is not None:
        out["Tracking error p.a."] = (port - bench).std() * np.sqrt(12)
    return pd.Series(out)


def beta(stock, market):
    """Regression beta of the stock against the market (slope of the line)."""
    df = pd.concat([stock, market], axis=1).dropna()
    return float(np.polyfit(df.iloc[:, 1], df.iloc[:, 0], 1)[0])


def adjusted_beta(raw_beta):
    """Blume adjustment used in the Excel model: 0.67 x raw + 0.33."""
    return 0.67 * raw_beta + 0.33


# --------------------------------------------------------------------------- performance
def performance_table(port, bench):
    """Returns over standard periods: last quarter, year to date, 3 years p.a., since start p.a."""
    def total(r):
        return (1 + r).prod() - 1

    def ann(r):
        return (1 + r).prod() ** (12 / len(r)) - 1 if len(r) else np.nan

    end = port.index.max()
    periods = {
        "Last 3 months": port.index > end - pd.DateOffset(months=3),
        "Year to date": port.index.year == end.year,
        "3 years p.a.": port.index > end - pd.DateOffset(years=3),
        f"Since {port.index.min():%Y} p.a.": port.index >= port.index.min(),
    }
    rows = {}
    for name, mask in periods.items():
        f = ann if "p.a." in name else total
        rows[name] = [f(port[mask]), f(bench[mask])]
    tbl = pd.DataFrame(rows, index=["Portfolio", "Strategy benchmark"])
    tbl.loc["Difference"] = tbl.loc["Portfolio"] - tbl.loc["Strategy benchmark"]
    return tbl


# --------------------------------------------------------------------------- compliance
def allocation_check(weights, strategy, bandwidths):
    """Actual weight vs. strategy and bandwidth, with an OK / BREACH status."""
    rows = []
    for k, (lo, hi) in bandwidths.items():
        actual = weights.get(k, 0) + (weights.get("STOCK", 0) if k == "EQ_CH" else 0)  # company counts as Swiss equity
        rows.append([k, actual, strategy.get(k, 0), f"{lo:.0%}–{hi:.0%}", "OK" if lo - 1e-9 <= actual <= hi + 1e-9 else "BREACH"])
    return pd.DataFrame(rows, columns=["Asset class", "Actual", "Strategy", "Bandwidth", "Status"]).set_index("Asset class")


def bvv2_check(weights, limits, unhedged_share, fx_limit, single_limits=None):
    """Compare category totals with the BVV2 limits from config.py.

    single_limits: optional {asset key: max weight} for single holdings,
    e.g. {"STOCK": 0.05} for the 5% limit per company (Art. 54a BVV2)."""
    rows = []
    for cat, spec in limits.items():
        total = sum(weights.get(k, 0) for k in spec["members"])
        rows.append([cat, total, spec["max"], "OK" if total <= spec["max"] + 1e-9 else "BREACH"])
    fx = sum(weights.get(k, 0) * s for k, s in unhedged_share.items())
    rows.append(["Foreign currency unhedged", fx, fx_limit, "OK" if fx <= fx_limit + 1e-9 else "BREACH"])
    for k, lim in (single_limits or {}).items():
        wk = weights.get(k, 0)
        rows.append([f"Single position: {k}", wk, lim, "OK" if wk <= lim + 1e-9 else "BREACH"])
    return pd.DataFrame(rows, columns=["Category", "Actual", "Limit", "Status"]).set_index("Category")


# --------------------------------------------------------------------------- stress tests
def stress_test(weights, scenarios, assets_chf_m, liabilities_chf_m):
    """Apply each scenario's shocks and show the effect on assets and funding ratio."""
    w = pd.Series(weights, dtype=float)
    rows = []
    for name, shocks in scenarios.items():
        change = sum(w.get(k, 0) * s for k, s in shocks.items())       # % change in total assets
        new_assets = assets_chf_m * (1 + change)
        rows.append([name, change, new_assets / liabilities_chf_m])
    out = pd.DataFrame(rows, columns=["Scenario", "Asset change", "Funding ratio after"]).set_index("Scenario")
    out["Status"] = np.where(out["Funding ratio after"] >= 1.0, "OK", "Below 100%")
    return out


# --------------------------------------------------------------------------- export
def export_results(tables, path):
    """Save several tables into one Excel file, one sheet each."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(path) as xl:
        for name, df in tables.items():
            df.to_excel(xl, sheet_name=name[:31])     # Excel sheet names: max 31 characters
    print(f"Saved: {path}")
