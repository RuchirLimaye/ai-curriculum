"""Sales EDA pipeline: load -> clean -> enrich -> analyse -> charts -> markdown report.

python analysis.py --data data --out reports
Cells marked with '# %%' can also be run interactively in VS Code or Jupyter (jupytext percent format).
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass, field
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # render to files; no display needed
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


# %% ---------- load ----------
def load_data(data_dir: str | Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    d = Path(data_dir)
    orders = pd.read_csv(d / "orders.csv", dtype={"order_id": "string", "customer_id": "string", "product_id": "string"})
    customers = pd.read_csv(d / "customers.csv")
    products = pd.read_csv(d / "products.csv")
    return orders, customers, products


# %% ---------- clean ----------
@dataclass
class CleaningReport:
    rows_in: int = 0
    rows_out: int = 0
    steps: dict[str, int] = field(default_factory=dict)

    def log(self, step: str, n: int) -> None:
        self.steps[step] = n


def clean_orders(raw: pd.DataFrame) -> tuple[pd.DataFrame, CleaningReport]:
    """Return a cleaned copy of orders and a report of what changed."""
    rep = CleaningReport(rows_in=len(raw))
    df = raw.copy()

    df["channel"] = df["channel"].str.strip().str.lower()
    rep.log("channel labels normalised", int((raw["channel"] != df["channel"]).sum()))

    parsed = pd.to_datetime(df["order_date"].str.replace("/", "-", regex=False), format="%Y-%m-%d", errors="coerce")
    rep.log("dates with '/' separator repaired", int(df["order_date"].str.contains("/", regex=False).sum()))
    rep.log("rows dropped: unparseable date", int(parsed.isna().sum()))
    df = df.assign(order_date=parsed).dropna(subset=["order_date"])

    before = len(df)
    df = df.drop_duplicates(subset="order_id", keep="first")
    rep.log("rows dropped: duplicate order_id", before - len(df))

    rep.log("missing region filled with 'Unknown'", int(df["region"].isna().sum()))
    df = df.assign(region=df["region"].fillna("Unknown"))

    before = len(df)
    df = df[df["quantity"].notna() & (df["quantity"] > 0)]
    rep.log("rows dropped: missing or non-positive quantity", before - len(df))
    df = df.assign(quantity=df["quantity"].astype(int))

    # Price typos: replace values above 5x the product's median price by that median.
    med = df.groupby("product_id")["unit_price"].transform("median")
    outlier = df["unit_price"] > 5 * med
    rep.log("unit_price outliers replaced by product median", int(outlier.sum()))
    df = df.assign(unit_price=df["unit_price"].where(~outlier, med))

    df = df.assign(revenue=(df["quantity"] * df["unit_price"] * (1 - df["discount"])).round(2))
    rep.rows_out = len(df)
    return df.reset_index(drop=True), rep


# %% ---------- enrich ----------
def enrich(orders: pd.DataFrame, customers: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    df = (
        orders.merge(products[["product_id", "category", "cost"]], on="product_id", how="left", validate="many_to_one")
              .merge(customers[["customer_id", "segment", "signup_date"]], on="customer_id", how="left", validate="many_to_one")
    )
    if df["category"].isna().any():
        raise ValueError("orders reference unknown products")
    return df.assign(
        profit=(df["revenue"] - df["quantity"] * df["cost"]).round(2),
        month=df["order_date"].dt.to_period("M"),
        weekday=df["order_date"].dt.day_name(),
    )


# %% ---------- analysis ----------
def sold(df: pd.DataFrame) -> pd.DataFrame:
    """Orders that count as revenue (completed only)."""
    return df[df["status"] == "completed"]


def kpis(df: pd.DataFrame) -> dict[str, float]:
    s = sold(df)
    return {
        "orders": float(len(df)),
        "completed_orders": float(len(s)),
        "revenue": float(s["revenue"].sum()),
        "profit": float(s["profit"].sum()),
        "margin_pct": float(100 * s["profit"].sum() / s["revenue"].sum()),
        "avg_order_value": float(s["revenue"].mean()),
        "customers": float(s["customer_id"].nunique()),
        "return_rate_pct": float(100 * (df["status"] == "returned").mean()),
        "cancel_rate_pct": float(100 * (df["status"] == "cancelled").mean()),
    }


def monthly_revenue(df: pd.DataFrame) -> pd.DataFrame:
    return (sold(df).groupby("month").agg(revenue=("revenue", "sum"), orders=("order_id", "count")).reset_index()
            .assign(growth_pct=lambda d: (d["revenue"].pct_change() * 100).round(1)))


def revenue_by(df: pd.DataFrame, col: str) -> pd.DataFrame:
    return (sold(df).groupby(col).agg(revenue=("revenue", "sum"), profit=("profit", "sum"), orders=("order_id", "count"))
            .assign(margin_pct=lambda d: (100 * d["profit"] / d["revenue"]).round(1))
            .sort_values("revenue", ascending=False).reset_index())


def top_customers(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    return (sold(df).groupby("customer_id").agg(revenue=("revenue", "sum"), orders=("order_id", "count"))
            .nlargest(n, "revenue").reset_index())


def rfm(df: pd.DataFrame, today: pd.Timestamp | None = None) -> pd.DataFrame:
    """Recency / Frequency / Monetary scores (1-4) per customer using quartiles."""
    s = sold(df)
    today = today or (s["order_date"].max() + pd.Timedelta(days=1))
    t = s.groupby("customer_id").agg(
        recency=("order_date", lambda x: (today - x.max()).days),
        frequency=("order_id", "count"),
        monetary=("revenue", "sum"),
    )
    def score(series: pd.Series, ascending: bool) -> pd.Series:
        ranked = series.rank(method="first", ascending=ascending)
        return pd.qcut(ranked, 4, labels=[1, 2, 3, 4]).astype(int)
    t["R"] = score(t["recency"], ascending=False)    # recent = high score
    t["F"] = score(t["frequency"], ascending=True)
    t["M"] = score(t["monetary"], ascending=True)
    t["segment"] = np.select(
        [(t.R >= 3) & (t.F >= 3) & (t.M >= 3), (t.R <= 2) & (t.F >= 3), t.R == 4, t.R == 1],
        ["champions", "at risk (was loyal)", "recent", "lost"], default="regular")
    return t.reset_index()


def repeat_purchase_rate(df: pd.DataFrame) -> float:
    counts = sold(df).groupby("customer_id").size()
    return float((counts >= 2).mean() * 100)


def weekday_revenue(df: pd.DataFrame) -> pd.Series:
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    return sold(df).groupby("weekday")["revenue"].sum().reindex(order)


def bootstrap_ci(values: np.ndarray, stat=np.mean, n_boot: int = 2000, seed: int = 0) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    boots = [stat(rng.choice(values, size=len(values), replace=True)) for _ in range(n_boot)]
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return float(lo), float(hi)


# %% ---------- charts ----------
def save_charts(df: pd.DataFrame, raw: pd.DataFrame, out: Path) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []

    def finish(fig, name: str) -> None:
        fig.tight_layout()
        p = out / name
        fig.savefig(p, dpi=130)
        plt.close(fig)
        paths.append(p)

    m = monthly_revenue(df)
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(m["month"].astype(str), m["revenue"] / 1000, marker="o")
    ax.set(title="Monthly revenue (completed orders)", xlabel="Month", ylabel="Revenue (thousand USD)")
    ax.tick_params(axis="x", rotation=60); ax.grid(alpha=0.3)
    finish(fig, "01_monthly_revenue.png")

    cat = revenue_by(df, "category")
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh(cat["category"][::-1], cat["revenue"][::-1] / 1000)
    ax.set(title="Revenue by category", xlabel="Revenue (thousand USD)")
    finish(fig, "02_revenue_by_category.png")

    pivot = sold(df).pivot_table(index="category", columns="region", values="revenue", aggfunc="sum", fill_value=0) / 1000
    fig, ax = plt.subplots(figsize=(7, 4))
    im = ax.imshow(pivot.to_numpy(), cmap="viridis", aspect="auto")
    ax.set_xticks(range(len(pivot.columns)), pivot.columns); ax.set_yticks(range(len(pivot.index)), pivot.index)
    ax.set_title("Revenue (thousand USD): category x region")
    fig.colorbar(im, ax=ax)
    finish(fig, "03_category_region_heatmap.png")

    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    axes[0].hist(raw["unit_price"].clip(upper=raw["unit_price"].quantile(0.999)), bins=60, color="tab:red")
    axes[0].set(title="unit_price BEFORE cleaning", xlabel="USD", ylabel="rows")
    axes[1].hist(df["unit_price"], bins=60, color="tab:green")
    axes[1].set(title="unit_price AFTER cleaning", xlabel="USD")
    finish(fig, "04_price_before_after.png")

    wd = weekday_revenue(df)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar([d[:3] for d in wd.index], wd.to_numpy() / 1000)
    ax.set(title="Revenue by weekday", ylabel="Revenue (thousand USD)")
    finish(fig, "05_weekday_revenue.png")

    s = sold(df).groupby("customer_id")["revenue"].sum().sort_values(ascending=False)
    cum = s.cumsum() / s.sum() * 100
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(np.arange(1, len(cum) + 1) / len(cum) * 100, cum.to_numpy())
    ax.set(title="Revenue concentration (Lorenz-style)", xlabel="% of customers (largest first)", ylabel="% of revenue")
    ax.grid(alpha=0.3)
    finish(fig, "06_customer_concentration.png")
    return paths


# %% ---------- report ----------
def write_report(out: Path, df: pd.DataFrame, rep: CleaningReport, charts: list[Path]) -> Path:
    k = kpis(df)
    s = sold(df)
    lo, hi = bootstrap_ci(s["revenue"].to_numpy())
    rfm_t = rfm(df)
    lines = [
        "# Sales analysis report", "",
        f"Period: {df['order_date'].min().date()} to {df['order_date'].max().date()}", "",
        "## Data cleaning", "",
        f"Rows in: {rep.rows_in:,} -> rows out: {rep.rows_out:,}", "",
        "| step | rows affected |", "|---|---|",
        *[f"| {step} | {n:,} |" for step, n in rep.steps.items()], "",
        "## KPIs", "",
        "| metric | value |", "|---|---|",
        f"| completed orders | {k['completed_orders']:,.0f} |",
        f"| revenue | ${k['revenue']:,.0f} |",
        f"| profit | ${k['profit']:,.0f} ({k['margin_pct']:.1f}% margin) |",
        f"| average order value | ${k['avg_order_value']:.2f} (95% bootstrap CI ${lo:.2f}-${hi:.2f}) |",
        f"| active customers | {k['customers']:,.0f} |",
        f"| repeat purchase rate | {repeat_purchase_rate(df):.1f}% |",
        f"| return rate / cancel rate | {k['return_rate_pct']:.1f}% / {k['cancel_rate_pct']:.1f}% |", "",
        "## Revenue by category", "", revenue_by(df, "category").to_markdown(index=False, floatfmt=",.1f")
        if _has_tabulate() else revenue_by(df, "category").round(1).to_string(index=False), "",
        "## RFM segments (customers)", "",
        rfm_t["segment"].value_counts().to_string(), "",
        "## Charts", "",
        *[f"![{p.stem}]({p.name})" for p in charts],
    ]
    path = out / "report.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def _has_tabulate() -> bool:
    try:
        import tabulate  # noqa: F401
        return True
    except ImportError:
        return False


# %% ---------- main ----------
def run(data_dir: str | Path, out_dir: str | Path) -> dict[str, float]:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    orders_raw, customers, products = load_data(data_dir)
    orders, rep = clean_orders(orders_raw)
    df = enrich(orders, customers, products)
    charts = save_charts(df, orders_raw, out)
    report = write_report(out, df, rep, charts)
    print(f"cleaned {rep.rows_in:,} -> {rep.rows_out:,} rows; report: {report}")
    return kpis(df)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data")
    ap.add_argument("--out", default="reports")
    args = ap.parse_args()
    for name, value in run(args.data, args.out).items():
        print(f"{name:>18}: {value:,.2f}")
