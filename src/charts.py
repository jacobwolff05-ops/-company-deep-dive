"""
charts.py – charts in the report style: black text, grey and one green accent, no clutter
"""
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from matplotlib import font_manager

NAVY, GREY = "#6DA544", "#A6A6A6"   # NAVY = accent colour (green), kept name for simplicity
# use Arial if it is installed, otherwise a look-alike – avoids font warnings on Linux/Mac
_installed = {f.name for f in font_manager.fontManager.ttflist}
FONT = next((f for f in ["Arial", "Liberation Sans", "Helvetica", "DejaVu Sans"] if f in _installed), "DejaVu Sans")
plt.rcParams.update({"font.family": FONT, "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.titleweight": "bold", "axes.titlesize": 10})


def save(fig, folder, name):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{name}.png"
    fig.savefig(path, dpi=200, bbox_inches="tight")
    print(f"Saved chart: {path}")


def risk_vs_weight(rc, labels, title):
    """Bar chart: weight vs. share of total risk per asset class."""
    df = rc.drop(index="Total")[["Weight", "Share of total risk"]].rename(index=labels)
    fig, ax = plt.subplots(figsize=(7, 3.6))
    df.plot.barh(ax=ax, color=[GREY, NAVY], width=0.75)
    ax.xaxis.set_major_formatter(mtick.PercentFormatter(1.0))
    ax.invert_yaxis(); ax.set_xlabel(""); ax.set_ylabel(""); ax.set_title(title)
    ax.legend(["Weight", "Share of total risk"], frameon=False, loc="lower right")
    return fig


def cumulative(port, bench, title):
    """Line chart: growth of CHF 100 for portfolio vs. benchmark."""
    fig, ax = plt.subplots(figsize=(7, 3.2))
    (100 * (1 + port).cumprod()).plot(ax=ax, color=NAVY, label="Portfolio")
    (100 * (1 + bench).cumprod()).plot(ax=ax, color=GREY, label="Strategy benchmark")
    ax.set_title(title); ax.set_xlabel(""); ax.legend(frameon=False)
    return fig


def stress_chart(st, title):
    """Bar chart: funding ratio after each stress scenario."""
    fig, ax = plt.subplots(figsize=(7, 3))
    ax.barh(st.index, st["Funding ratio after"], color=NAVY)
    ax.axvline(1.0, color="#000000", lw=0.8, ls="--")
    ax.xaxis.set_major_formatter(mtick.PercentFormatter(1.0))
    ax.invert_yaxis(); ax.set_title(title)
    return fig
