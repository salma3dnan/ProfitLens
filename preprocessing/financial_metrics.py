"""Financial measures for the ProfitLens weekly store-product dataset."""
import numpy as np

def add_financial_columns(df):
    """Calculate revenue, estimated gross profit and implied COGS without changing df."""
    out = df.copy()
    required = ["bundle_price_usd", "units_sold", "bundle_qty", "gross_margin_pct"]
    if not np.isfinite(out[required].to_numpy(dtype=float)).all():
        raise ValueError("Financial inputs must be finite numbers.")
    if (out["bundle_qty"] <= 0).any() or (out["bundle_price_usd"] < 0).any() or (out["units_sold"] < 0).any():
        raise ValueError("Invalid quantity or price.")
    out["revenue_usd"] = out["bundle_price_usd"] * out["units_sold"] / out["bundle_qty"]
    out["gross_profit_usd"] = out["revenue_usd"] * out["gross_margin_pct"] / 100
    out["implied_cogs_usd"] = out["revenue_usd"] - out["gross_profit_usd"]
    return out

def calculate_kpis(df):
    """Calculate six KPIs for the rows remaining after any dashboard filter."""
    if {"sales", "gross_profit", "move", "upc", "store"}.issubset(df.columns):
        df = df.rename(columns={"sales":"revenue_usd", "gross_profit":"gross_profit_usd", "move":"units_sold", "upc":"product_id", "store":"store_id"})
    revenue = float(df["revenue_usd"].sum())
    profit = float(df["gross_profit_usd"].sum())
    return {
        "total_revenue": revenue,
        "total_profit": profit,
        "profit_margin": 100 * profit / revenue if revenue else None,
        "total_units": int(df["units_sold"].sum()),
        "total_products": int(df["product_id"].nunique()),
        "total_stores": int(df["store_id"].nunique()),
    }
