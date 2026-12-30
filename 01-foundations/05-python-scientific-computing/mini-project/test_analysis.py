"""Run: pytest -q   (from the mini-project directory)"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

import analysis
from generate_data import generate


def raw_orders(**overrides) -> pd.DataFrame:
    base = {
        "order_id": ["O1", "O2", "O3", "O4"],
        "order_date": ["2024-01-05", "2024/01/06", "2024-01-07", "not a date"],
        "customer_id": ["C1", "C1", "C2", "C3"],
        "product_id": ["P1", "P1", "P1", "P1"],
        "quantity": [1.0, 2.0, 3.0, 1.0],
        "unit_price": [10.0, 10.0, 10.0, 10.0],
        "discount": [0.0, 0.1, 0.0, 0.0],
        "region": ["North", None, "South", "East"],
        "channel": [" Online ", "STORE", "online", "phone"],
        "status": ["completed", "completed", "returned", "completed"],
    }
    base.update(overrides)
    return pd.DataFrame(base)


def test_clean_normalises_channel_repairs_dates_and_drops_bad_dates():
    df, rep = analysis.clean_orders(raw_orders())
    assert list(df["channel"]) == ["online", "store", "online"]
    assert len(df) == 3                                   # unparseable date dropped
    assert df["order_date"].dt.strftime("%Y-%m-%d").tolist() == ["2024-01-05", "2024-01-06", "2024-01-07"]
    assert rep.steps["rows dropped: unparseable date"] == 1
    assert rep.rows_in == 4 and rep.rows_out == 3


def test_clean_fills_region_and_computes_revenue():
    df, _ = analysis.clean_orders(raw_orders())
    assert df.loc[df.order_id == "O2", "region"].iloc[0] == "Unknown"
    assert df.loc[df.order_id == "O2", "revenue"].iloc[0] == pytest.approx(2 * 10 * 0.9)


def test_clean_drops_duplicates_and_bad_quantity():
    raw = raw_orders(
        order_id=["O1", "O1", "O3", "O4"],
        order_date=["2024-01-05"] * 4,
        quantity=[1.0, 1.0, np.nan, 0.0],
    )
    df, rep = analysis.clean_orders(raw)
    assert list(df["order_id"]) == ["O1"]
    assert rep.steps["rows dropped: duplicate order_id"] == 1
    assert rep.steps["rows dropped: missing or non-positive quantity"] == 2


def test_price_outlier_replaced_by_product_median():
    n = 9
    raw = pd.DataFrame({
        "order_id": [f"O{i}" for i in range(n)], "order_date": ["2024-02-01"] * n,
        "customer_id": ["C1"] * n, "product_id": ["P1"] * n, "quantity": [1.0] * n,
        "unit_price": [10.0] * 8 + [500.0], "discount": [0.0] * n, "region": ["N"] * n,
        "channel": ["online"] * n, "status": ["completed"] * n,
    })
    df, rep = analysis.clean_orders(raw)
    assert df["unit_price"].max() == 10.0
    assert rep.steps["unit_price outliers replaced by product median"] == 1


@pytest.fixture(scope="module")
def pipeline():
    data = generate(n_orders=3000, n_customers=800, seed=3)
    orders, rep = analysis.clean_orders(data["orders"])
    df = analysis.enrich(orders, data["customers"], data["products"])
    return data, orders, rep, df


def test_cleaned_data_invariants(pipeline):
    _, orders, _, df = pipeline
    assert orders["order_id"].is_unique
    assert orders["quantity"].gt(0).all()
    assert orders["region"].notna().all()
    assert set(orders["channel"]) <= {"online", "store", "phone"}
    assert len(df) == len(orders)                         # joins did not multiply rows
    assert df["category"].notna().all()


def test_kpis_consistent_with_groupbys(pipeline):
    _, _, _, df = pipeline
    k = analysis.kpis(df)
    assert k["revenue"] == pytest.approx(analysis.revenue_by(df, "category")["revenue"].sum())
    assert k["revenue"] == pytest.approx(analysis.monthly_revenue(df)["revenue"].sum())
    assert 0 < k["margin_pct"] < 100


def test_rfm_scores_and_segments(pipeline):
    _, _, _, df = pipeline
    t = analysis.rfm(df)
    assert t[["R", "F", "M"]].isin([1, 2, 3, 4]).all().all()
    assert t["customer_id"].is_unique
    assert t["segment"].isin(["champions", "at risk (was loyal)", "recent", "lost", "regular"]).all()


def test_bootstrap_ci_contains_mean_and_is_reproducible():
    x = np.random.default_rng(0).normal(100, 15, 500)
    lo, hi = analysis.bootstrap_ci(x, seed=1)
    assert lo < x.mean() < hi
    assert (lo, hi) == analysis.bootstrap_ci(x, seed=1)


def test_end_to_end_writes_report_and_charts(tmp_path):
    from generate_data import main as _  # noqa: F401  (import check)
    data = generate(n_orders=1500, n_customers=500, seed=5)
    for name, frame in data.items():
        frame.to_csv(tmp_path / f"{name}.csv", index=False)
    kpi = analysis.run(tmp_path, tmp_path / "out")
    assert kpi["revenue"] > 0
    assert (tmp_path / "out" / "report.md").exists()
    assert len(list((tmp_path / "out").glob("*.png"))) == 6
