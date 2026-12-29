"""Static charts for the README. Called by run_analysis.py."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

IMAGES = Path(__file__).resolve().parent.parent / "images"
BLUE, GREY, RED = "#2563eb", "#9ca3af", "#dc2626"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titleweight": "bold", "axes.titlesize": 13, "axes.titlelocation": "left"})


def save(fig, name):
    IMAGES.mkdir(exist_ok=True)
    fig.tight_layout(); fig.savefig(IMAGES / f"{name}.png", dpi=150); plt.close(fig)


def monthly(df):
    df = df.copy(); df["purchase_month"] = pd.to_datetime(df["purchase_month"])
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(df["purchase_month"], df["revenue_brl"] / 1e6, color=BLUE, lw=2.5, marker="o", ms=4)
    peak = df.loc[df["revenue_brl"].idxmax()]
    ax.annotate(f"Black Friday month\n{peak['purchase_month']:%b %Y}", (peak["purchase_month"], peak["revenue_brl"] / 1e6),
                xytext=(30, -40), textcoords="offset points", arrowprops={"arrowstyle": "-", "color": GREY}, color="#374151")
    ax.set_ylabel("Revenue (million BRL)"); ax.set_ylim(bottom=0)
    ax.set_title("Monthly revenue grew through 2017, then levelled off in 2018")
    save(fig, "monthly_revenue")


def late_reviews(df):
    fig, ax = plt.subplots(figsize=(9, 4))
    labels = df["delivery"].str[3:]
    colors = [BLUE if "on time" in l else RED for l in labels]
    bars = ax.bar(labels, df["bad_review_pct"], color=colors, alpha=0.85)
    ax.bar_label(bars, labels=[f"{v:.0f}%" for v in df["bad_review_pct"]], padding=3)
    ax.set_ylabel("Orders with a 1 or 2 star review"); ax.set_ylim(0, df["bad_review_pct"].max() * 1.2)
    ax.set_title("Late orders get far more bad reviews")
    save(fig, "late_vs_reviews")


def categories(df):
    df = df.head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    bars = ax.barh(df["category"].str.replace("_", " "), df["revenue_brl"] / 1e6, color=GREY)
    bars[-1].set_color(BLUE)
    ax.bar_label(bars, labels=[f"{v:.1f}%" for v in df["revenue_share_pct"]], padding=3)
    ax.set_xlabel("Revenue (million BRL), label = share of all revenue")
    ax.set_title("Top 10 categories by revenue")
    save(fig, "categories")


def cohorts(df):
    pv = df.pivot(index="cohort", columns="months_later", values="retention_pct").fillna(0)
    # A cell is only measurable if that later month is inside the data (up to Aug 2018).
    # Unmeasurable cells are blanked, not shown as 0%.
    last = pd.Timestamp("2018-08-01")
    for c in pv.index:
        for m in pv.columns:
            if pd.Timestamp(c) + pd.DateOffset(months=int(m)) > last:
                pv.loc[c, m] = float("nan")
    pv.index = pd.to_datetime(pv.index).strftime("%b %Y")
    fig, ax = plt.subplots(figsize=(8, 7))
    cmap = matplotlib.colormaps["Blues"].copy(); cmap.set_bad("#f3f4f6")
    im = ax.imshow(pv.values, cmap=cmap, aspect="auto", vmin=0)
    ax.set_xticks(range(len(pv.columns)), [f"+{m}" for m in pv.columns]); ax.set_yticks(range(len(pv)), pv.index)
    for i in range(pv.shape[0]):
        for j in range(pv.shape[1]):
            v = pv.values[i, j]
            if v == v:   # skip blank (NaN) cells
                ax.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=8,
                        color="white" if v > 0.45 else "#111827")
    ax.set_xlabel("Months after first order (grey = not yet observable)"); ax.set_title("Fewer than 1% of customers come back in any later month")
    fig.colorbar(im, ax=ax, label="% of cohort ordering again")
    save(fig, "cohort_retention")


def make_all(r):
    monthly(r["monthly_trend"]); late_reviews(r["late_vs_reviews"])
    categories(r["categories"]); cohorts(r["cohort_retention"])
