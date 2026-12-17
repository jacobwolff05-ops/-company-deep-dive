"""
screening.py – sanctions screening with exact and fuzzy name matching

Use public information only, and test data or fictional names in anything you
publish. The output is a log that a human reviewer completes – automated
matching never makes the final decision.
"""
import re
from datetime import date
from pathlib import Path
import pandas as pd

try:
    from rapidfuzz import fuzz, process
    HAVE_RAPIDFUZZ = True
except ImportError:                                   # fallback if rapidfuzz is not installed
    import difflib
    HAVE_RAPIDFUZZ = False

try:
    from unidecode import unidecode
except ImportError:
    import unicodedata

    def unidecode(s):
        return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()

# legal forms and filler words that should not influence a match
LEGAL_FORMS = r"\b(ag|sa|ltd|limited|gmbh|llc|inc|plc|corp|corporation|anstalt|stiftung|foundation|est|reg|trust|holding|holdings|co)\b"


def normalise(name):
    """Make names comparable: no accents, lower case, no punctuation or legal
    forms, words sorted alphabetically ('Müller AG, Hans' -> 'hans muller').
    'ae/oe/ue' are collapsed to 'a/o/u' so German spellings with and without
    umlauts match (this slightly increases false positives – by design)."""
    s = str(name).lower()
    s = unidecode(s)
    # German transliteration: 'Müller', 'Mueller' and 'Muller' should all match
    s = s.replace("ae", "a").replace("oe", "o").replace("ue", "u")
    s = re.sub(r"[^a-z ]", " ", s)
    s = re.sub(LEGAL_FORMS, " ", s)
    return " ".join(sorted(s.split()))


def load_names(path, column="name"):
    """Read a list of names from CSV or Excel."""
    path = Path(path)
    df = pd.read_excel(path) if path.suffix.lower() in (".xlsx", ".xls") else pd.read_csv(path)
    if column not in df.columns:
        raise ValueError(f"Column '{column}' not found in {path.name}. Columns: {list(df.columns)}")
    return df


def _best_matches(query, choices, limit=3):
    if HAVE_RAPIDFUZZ:
        return process.extract(query, choices, scorer=fuzz.token_sort_ratio, limit=limit)
    scored = [(c, 100 * difflib.SequenceMatcher(None, query, c).ratio(), i) for i, c in enumerate(choices)]
    return sorted(scored, key=lambda x: -x[1])[:limit]


def screen(names, lists, threshold=85):
    """Screen every name against every list.

    names:  list of names (strings)
    lists:  dict  list_name -> DataFrame with a 'name' column
    Returns one row per name and list with the best match and its score.
    """
    rows = []
    for list_name, df in lists.items():
        originals = df["name"].astype(str).tolist()
        normalised = [normalise(n) for n in originals]
        for name in names:
            best = _best_matches(normalise(name), normalised, limit=1)
            match, score, idx = best[0] if best else ("", 0, None)
            rows.append({
                "Name screened": name,
                "List": list_name,
                "Best match on list": originals[idx] if idx is not None else "",
                "Score (0-100)": round(score, 1),
                "Potential hit": score >= threshold,
            })
    return pd.DataFrame(rows)


def make_log(results, reviewer, list_versions=None):
    """Turn screening results into the audit-trail log (one row per name).

    The columns 'Decision' and 'Reason' are left empty for potential hits:
    a person must review them with extra identifiers (date of birth,
    nationality, address) and fill them in.
    """
    log = []
    for name, grp in results.groupby("Name screened", sort=False):
        hits = grp[grp["Potential hit"]]
        log.append({
            "Date": date.today().strftime("%d.%m.%Y"),
            "Name screened": name,
            "Lists": ", ".join(grp["List"]),
            "List versions": list_versions or "[enter list dates]",
            "Hits": len(hits),
            "Best match": "; ".join(f"{r['Best match on list']} ({r['Score (0-100)']})" for _, r in hits.iterrows()),
            "Decision": "No match" if hits.empty else "",
            "Reason": "No score above threshold" if hits.empty else "",
            "Reviewer": reviewer,
        })
    return pd.DataFrame(log)
