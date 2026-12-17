"""Tests for src/screening.py – run with:  pytest"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import screening  # noqa: E402


def test_normalise_handles_umlauts_order_and_legal_forms():
    assert screening.normalise("Testmüller AG, Jürg") == screening.normalise("Juerg Testmueller")
    assert screening.normalise("Example Trading Ltd.") == screening.normalise("EXAMPLE TRADING LIMITED")


def test_screen_flags_fictional_matches_only():
    lst = {"TEST": pd.DataFrame({"name": ["EXAMPLE TRADING LIMITED", "Juerg Testmueller", "Fictional Shipping Corporation"]})}
    res = screening.screen(["Example Trading Ltd.", "Jürg Testmüller", "Anna Beispiel"], lst, threshold=85)
    hits = dict(zip(res["Name screened"], res["Potential hit"]))
    assert hits == {"Example Trading Ltd.": True, "Jürg Testmüller": True, "Anna Beispiel": False}


def test_log_leaves_decision_open_for_hits():
    lst = {"TEST": pd.DataFrame({"name": ["Juerg Testmueller"]})}
    res = screening.screen(["Jürg Testmüller", "Anna Beispiel"], lst)
    log = screening.make_log(res, reviewer="XY").set_index("Name screened")
    assert log.loc["Jürg Testmüller", "Decision"] == ""        # a person must decide
    assert log.loc["Anna Beispiel", "Decision"] == "No match"
