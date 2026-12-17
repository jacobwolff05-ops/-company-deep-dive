"""
config.py – ALL SETTINGS FOR THE PROJECT IN ONE PLACE
=====================================================

This is the only file you need to edit before running the notebooks.
Every setting is explained in the comment above it.

Lines marked  # <-- FILL IN  need your input.
Lines marked  # ASSUMPTION    are reasonable defaults for the fictional pension
fund in chapter 4 of the report. You can keep them, but say so in the report.
"""
from pathlib import Path

# ---------------------------------------------------------------------------
# 1. FOLDERS AND FILES
# ---------------------------------------------------------------------------
# ROOT is the folder this file sits in. All other paths are built from it,
# so the project works on any computer.
ROOT = Path(__file__).resolve().parent

# Your Excel model (copy it into the "model" folder). Notebook 02 reads the
# "Outputs" sheet from it.
MODEL_FILE = ROOT / "model" / "Swiss Mid-Cap Deep Dive - Model Template.xlsx"

# Price file with one column per asset (see data/raw/prices_TEMPLATE.csv).
PRICE_FILE = ROOT / "data" / "raw" / "prices.csv"

# Where results are saved.
FIGURE_DIR = ROOT / "outputs" / "figures"
RESULTS_FILE = ROOT / "outputs" / "risk_results.xlsx"
SCREENING_LOG_FILE = ROOT / "outputs" / "screening_log.xlsx"

# ---------------------------------------------------------------------------
# 2. DATA SOURCE
# ---------------------------------------------------------------------------
# USE_DEMO_DATA = True  -> the notebooks run on made-up (synthetic) prices so
#                          you can test everything before you have real data.
# USE_DEMO_DATA = False -> the notebooks use your real data (PRICE_FILE or
#                          yfinance, see below).
USE_DEMO_DATA = True  # <-- FILL IN: set to False once you have real data

# USE_YFINANCE = True downloads prices from Yahoo Finance (needs internet).
# USE_YFINANCE = False reads PRICE_FILE (prices you downloaded yourself).
USE_YFINANCE = False  # <-- FILL IN

START_DATE = "2016-01-01"  # 10 years of history; use at least 5 years
END_DATE = None            # None = up to today

# ---------------------------------------------------------------------------
# 3. ASSETS: one key per asset class + the company
# ---------------------------------------------------------------------------
# "column": the column name in your price file (keep the keys as they are).
# "yahoo":  the Yahoo Finance ticker, only needed if USE_YFINANCE = True.
#           Use an index or an ETF that tracks the index. Leave None for cash.
# Check every ticker on finance.yahoo.com before you use it.
ASSETS = {
    "CASH":      {"name": "Liquidity (CHF)",                 "yahoo": None},
    "BOND_CH":   {"name": "Bonds CHF (SBI)",                 "yahoo": None},  # <-- FILL IN
    "BOND_GL_H": {"name": "Bonds global, CHF-hedged",        "yahoo": None},  # <-- FILL IN
    "EQ_CH":     {"name": "Equities Switzerland (SPI)",      "yahoo": None},  # <-- FILL IN
    "EQ_GL":     {"name": "Equities global ex CH",           "yahoo": None},  # <-- FILL IN
    "RE_CH":     {"name": "Real estate Switzerland",         "yahoo": None},  # <-- FILL IN
    "RE_GL":     {"name": "Real estate global",              "yahoo": None},  # <-- FILL IN
    "ALT":       {"name": "Alternatives",                    "yahoo": None},  # <-- FILL IN
    "INFRA":     {"name": "Infrastructure",                  "yahoo": None},  # <-- FILL IN
    "STOCK":     {"name": "[Company]",                       "yahoo": None},  # <-- FILL IN, e.g. "ABCD.SW"
}
COMPANY_NAME = "[Company]"  # <-- FILL IN (used in chart titles)

# ---------------------------------------------------------------------------
# 4. THE FICTIONAL PENSION FUND (chapter 4 of the report)
# ---------------------------------------------------------------------------
# Strategic weights (must add up to 1.0 = 100%).  # ASSUMPTION
STRATEGY = {
    "CASH": 0.02, "BOND_CH": 0.25, "BOND_GL_H": 0.10, "EQ_CH": 0.14, "EQ_GL": 0.18,
    "RE_CH": 0.20, "RE_GL": 0.03, "ALT": 0.06, "INFRA": 0.02,
}
# Allowed range (min, max) around each strategic weight.  # ASSUMPTION
BANDWIDTHS = {
    "CASH": (0.00, 0.06), "BOND_CH": (0.20, 0.30), "BOND_GL_H": (0.07, 0.13), "EQ_CH": (0.11, 0.17),
    "EQ_GL": (0.14, 0.22), "RE_CH": (0.16, 0.24), "RE_GL": (0.00, 0.05), "ALT": (0.03, 0.09), "INFRA": (0.00, 0.04),
}
# BVV2 Art. 55 category limits (verify against the current ordinance text).
# Each category lists the asset keys it contains and its maximum share.
BVV2_LIMITS = {
    "Equities (total)":          {"members": ["EQ_CH", "EQ_GL", "STOCK"], "max": 0.50},
    "Real estate (total)":       {"members": ["RE_CH", "RE_GL"],          "max": 0.30},
    "Alternative investments":   {"members": ["ALT"],                      "max": 0.15},
    "Infrastructure":            {"members": ["INFRA"],                    "max": 0.10},
}
# Share of each asset class that is NOT hedged into CHF (for the 30% foreign
# currency limit in BVV2).  # ASSUMPTION
UNHEDGED_SHARE = {"EQ_GL": 1.0, "RE_GL": 1.0, "ALT": 0.5, "INFRA": 0.5}
FX_LIMIT = 0.30
# Limit per single company (Art. 54a BVV2 – verify against the current ordinance).
SINGLE_POSITION_LIMITS = {"STOCK": 0.05}

# The new position: how much of total assets goes into the company, and which
# sleeve it is taken from.
POSITION_SIZE = 0.005      # 0.5% of total assets  # ASSUMPTION
FUNDED_FROM = "EQ_CH"

# Balance sheet of the fictional pension fund, in CHF m (funding ratio = 110%).  # ASSUMPTION
ASSETS_CHF_M = 1100.0
LIABILITIES_CHF_M = 1000.0

# ---------------------------------------------------------------------------
# 5. STRESS SCENARIOS: return shock per asset key (e.g. -0.30 = -30%)
# ---------------------------------------------------------------------------
# Assets not listed in a scenario get a shock of 0.  # ASSUMPTION – state them in the report
SCENARIOS = {
    "CHF appreciation 10%": {"EQ_GL": -0.10, "RE_GL": -0.10, "ALT": -0.05, "INFRA": -0.05, "STOCK": -0.08, "EQ_CH": -0.03},
    "Interest rates +100 bp": {"BOND_CH": -0.06, "BOND_GL_H": -0.06, "RE_CH": -0.05, "RE_GL": -0.05, "INFRA": -0.04},
    "Equity crash -30%": {"EQ_CH": -0.30, "EQ_GL": -0.30, "STOCK": -0.35, "RE_CH": -0.10, "RE_GL": -0.15, "ALT": -0.10, "INFRA": -0.10, "BOND_CH": 0.02, "BOND_GL_H": 0.02},
    "Company profit warning": {"STOCK": -0.40},
}

# ---------------------------------------------------------------------------
# 6. SANCTIONS SCREENING (notebook 03)
# ---------------------------------------------------------------------------
# Names to screen: shareholders, board members, management (public sources only).
NAMES_FILE = ROOT / "data" / "test" / "names_to_screen_TEST.csv"          # <-- FILL IN with your own file
# Sanctions lists as CSV/Excel files with one column of names.
SANCTION_LISTS = {
    "SECO": {"file": ROOT / "data" / "test" / "sanctions_list_TEST.csv", "name_column": "name"},  # <-- FILL IN
    # "EU":   {"file": ROOT / "data" / "raw" / "eu_list.csv", "name_column": "name"},
    # "UN":   {"file": ROOT / "data" / "raw" / "un_list.csv", "name_column": "name"},
}
MATCH_THRESHOLD = 85   # 0–100; names scoring at or above this are flagged for review
REVIEWER = "[Your initials]"  # <-- FILL IN
