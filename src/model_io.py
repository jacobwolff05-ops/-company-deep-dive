"""
model_io.py – read the key results from the Excel model's 'Outputs' sheet
"""
from pathlib import Path


def read_model_outputs(path):
    """Return the key/value table on the Outputs sheet as a dictionary,
    e.g. {'target_price': 148.0, 'rating': 'BUY', ...}.

    Excel stores the last calculated value of every formula. Save the model in
    Excel before running this, otherwise values may be empty (None).
    """
    from openpyxl import load_workbook
    path = Path(path)
    if not path.exists():
        print(f"Model not found at {path} – copy it into the 'model' folder. Continuing without it.")
        return {}
    wb = load_workbook(path, data_only=True, read_only=True)
    ws = wb["Outputs"]
    out = {}
    for key, value in ws.iter_rows(min_row=6, max_row=60, min_col=2, max_col=3, values_only=True):
        if key is None:
            break
        out[str(key)] = value
    wb.close()
    empty = [k for k, v in out.items() if v in (None, "", 0)]
    if empty:
        print(f"Note: {len(empty)} outputs are still empty in the model (e.g. {empty[:3]}).")
    return out
