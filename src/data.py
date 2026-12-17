"""
data.py – loading prices and turning them into monthly returns
"""
from pathlib import Path
import numpy as np
import pandas as pd


def load_prices(path):
    """Read a price file (CSV or Excel).

    The file needs a date column first and one column per asset key
    (CASH, BOND_CH, ..., STOCK), as in data/raw/prices_TEMPLATE.csv.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(
            f"Price file not found: {path}\n"
            "Either set USE_DEMO_DATA = True in config.py, or save your prices there.")
    if path.suffix.lower() in (".xlsx", ".xls"):
        prices = pd.read_excel(path, index_col=0, parse_dates=True)
    else:
        prices = pd.read_csv(path, index_col=0, parse_dates=True)
    prices = prices.sort_index()                      # oldest date first
    prices = prices.apply(pd.to_numeric, errors="coerce")  # text -> numbers
    return prices


def download_prices(assets, start, end=None):
    """Download prices from Yahoo Finance for every asset that has a ticker.

    assets: the ASSETS dictionary from config.py
    Returns a table with one column per asset key.
    """
    import yfinance as yf  # imported here so the rest works without yfinance
    tickers = {key: a["yahoo"] for key, a in assets.items() if a["yahoo"]}
    if not tickers:
        raise ValueError("No Yahoo tickers in config.ASSETS – fill them in or use a price file.")
    raw = yf.download(list(tickers.values()), start=start, end=end, auto_adjust=True, progress=False)["Close"]
    if isinstance(raw, pd.Series):                    # only one ticker
        raw = raw.to_frame(list(tickers.values())[0])
    rename = {ticker: key for key, ticker in tickers.items()}
    return raw.rename(columns=rename)


def make_demo_prices(keys, start="2016-01-31", months=120, seed=42):
    """Create made-up monthly prices so you can test the notebooks.

    NEVER use these numbers in your report – they are random.
    """
    rng = np.random.default_rng(seed)
    # rough annual return / volatility per asset class (illustrative only)
    params = {"CASH": (0.0, 0.002), "BOND_CH": (0.01, 0.04), "BOND_GL_H": (0.01, 0.05), "EQ_CH": (0.06, 0.14),
              "EQ_GL": (0.07, 0.16), "RE_CH": (0.04, 0.09), "RE_GL": (0.05, 0.18), "ALT": (0.04, 0.08),
              "INFRA": (0.05, 0.12), "STOCK": (0.08, 0.28)}
    dates = pd.date_range(start, periods=months, freq="ME")
    market = rng.normal(0, 1, months)                 # a common "market" factor
    data = {}
    for k in keys:
        mu, vol = params.get(k, (0.05, 0.15))
        beta = 0.0 if k == "CASH" else (0.2 if k.startswith("BOND") else 0.8)
        noise = rng.normal(0, 1, months)
        r = mu / 12 + vol / np.sqrt(12) * (beta * market + np.sqrt(1 - beta ** 2) * noise)
        data[k] = 100 * np.cumprod(1 + r)
    return pd.DataFrame(data, index=dates)


def to_monthly_returns(prices):
    """Month-end prices -> simple monthly returns (0.01 = +1%)."""
    monthly = prices.resample("ME").last()            # last price of every month
    # fill_method=None: a missing price stays missing (no silent 0% return)
    returns = monthly.pct_change(fill_method=None).iloc[1:]   # first row has no previous month
    if "CASH" not in returns.columns or returns["CASH"].isna().all():
        returns["CASH"] = 0.0                         # no cash data: assume 0% return
    return returns


def validate_returns(returns, required, min_months=36):
    """Make sure every asset in `required` has data, and keep only months where
    ALL of them have a return. Raises a clear error instead of letting gaps
    distort the risk numbers (a missing month would otherwise count as 0%)."""
    missing = [k for k in required if k not in returns.columns]
    if missing:
        raise ValueError(f"No data for: {missing}. Add these columns to your price file "
                         "or their Yahoo tickers in config.ASSETS.")
    clean = returns[list(required)].dropna()
    dropped = len(returns) - len(clean)
    if dropped:
        print(f"Dropped {dropped} month(s) with missing data; using {clean.index.min():%b %Y} to {clean.index.max():%b %Y}.")
    if len(clean) < min_months:
        raise ValueError(f"Only {len(clean)} complete months – at least {min_months} are needed for meaningful risk figures.")
    return clean


def check_data(returns):
    """Print a short quality report: missing values and date range."""
    print(f"Period: {returns.index.min():%b %Y} to {returns.index.max():%b %Y} ({len(returns)} months)")
    missing = returns.isna().sum()
    if missing.sum() == 0:
        print("No missing values.")
    else:
        print("Missing values per column (fix or shorten the period):")
        print(missing[missing > 0])
