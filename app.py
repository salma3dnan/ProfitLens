"""
ProfitLens - Business Profitability and Product Performance Dashboard
CCS3133 Information Visualisation | Dashboard & evaluation workstream (Rim)

Run:  streamlit run app.py

The app reads the cleaned dataset produced in preprocessing.ipynb
(data/cleaned_data.csv). If Salma's column names differ from the defaults,
change only the COLUMNS dictionary below - the rest of the app uses these keys.
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# 1. Configuration
# ---------------------------------------------------------------------------
DATA_PATH = Path(__file__).parent / "data" / "cleaned_data.csv"

# Internal key -> column name in cleaned_data.csv.
# Required: date, product, category, sales, profit.
# Optional (set to None if the dataset does not have it): the rest.
COLUMNS = {
    "date": "Order Date",
    "order_id": "Order ID",
    "product": "Product Name",
    "category": "Category",
    "sub_category": "Sub-Category",
    "region": "Region",
    "segment": "Segment",
    "sales": "Sales",
    "profit": "Profit",
    "discount": "Discount",
    "quantity": "Quantity",
}
REQUIRED = ["date", "product", "category", "sales", "profit"]

# Colour rules: profit is diverging (loss = red, gain = blue), everything else neutral.
COLOR_PROFIT = "#2563eb"
COLOR_LOSS = "#dc2626"
COLOR_SALES = "#64748b"
PROFIT_SCALE = [[0, COLOR_LOSS], [0.5, "#f1f5f9"], [1, COLOR_PROFIT]]

st.set_page_config(page_title="ProfitLens", page_icon="📊", layout="wide")


# ---------------------------------------------------------------------------
# 2. Data loading
# ---------------------------------------------------------------------------
@st.cache_data
def load_data(source) -> pd.DataFrame:
    raw = pd.read_csv(source, encoding_errors="replace")

    # Keep only the configured columns that exist, renamed to internal keys.
    available = {k: v for k, v in COLUMNS.items() if v and v in raw.columns}
    missing = [k for k in REQUIRED if k not in available]
    if missing:
        raise ValueError(
            "cleaned_data.csv is missing required columns: "
            + ", ".join(f"'{COLUMNS[k]}' ({k})" for k in missing)
            + ". Update the COLUMNS dictionary at the top of app.py."
        )
    df = raw[list(available.values())].rename(columns={v: k for k, v in available.items()})

    df["date"] = pd.to_datetime(df["date"], errors="coerce", dayfirst=False)
    for col in ["sales", "profit", "discount", "quantity"]:
        if col in df:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["date", "sales", "profit"])

    # Discounts stored as 0-100 are converted to 0-1.
    if "discount" in df and df["discount"].max() > 1:
        df["discount"] = df["discount"] / 100

    df["month"] = df["date"].dt.to_period("M").dt.to_timestamp()
    return df


def has(df: pd.DataFrame, key: str) -> bool:
    return key in df.columns


def margin(profit: float, sales: float) -> float:
    return profit / sales if sales else 0.0


# ---------------------------------------------------------------------------
# 3. Sidebar: data source, navigation and filters
# ---------------------------------------------------------------------------
st.sidebar.title("📊 ProfitLens")
st.sidebar.caption("Business profitability & product performance")

if DATA_PATH.exists():
    source = DATA_PATH
else:
    st.sidebar.warning("data/cleaned_data.csv not found.")
    source = st.sidebar.file_uploader("Upload cleaned_data.csv", type="csv")
    if source is None:
        st.title("ProfitLens")
        st.info("Add the cleaned dataset to `data/cleaned_data.csv` or upload it in the sidebar.")
        st.stop()

try:
    data = load_data(source)
except ValueError as err:
    st.error(str(err))
    st.stop()

page = st.sidebar.radio(
    "Navigate",
    ["Overview", "Products", "Sales trends", "Discounts", "Regions & segments", "Data"],
)

st.sidebar.divider()
st.sidebar.subheader("Filters")

min_d, max_d = data["date"].min().date(), data["date"].max().date()
date_range = st.sidebar.date_input("Date range", (min_d, max_d), min_value=min_d, max_value=max_d, key="f_date")
if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start, end = date_range
else:  # user has picked only the first date so far
    start, end = min_d, max_d

def multiselect(label: str, key: str):
    if not has(data, key):
        return None
    options = sorted(data[key].dropna().unique())
    return st.sidebar.multiselect(label, options, default=options, key=f"f_{key}")

sel_category = multiselect("Category", "category")
sel_region = multiselect("Region", "region")
sel_segment = multiselect("Customer segment", "segment")

if has(data, "discount"):
    max_disc = float(data["discount"].max())
    sel_discount = st.sidebar.slider("Discount range", 0.0, max(max_disc, 0.01), (0.0, max(max_disc, 0.01)), 0.05, format="%.2f", key="f_discount")
else:
    sel_discount = None

def reset_filters():
    for k in [k for k in st.session_state if k.startswith("f_")]:
        del st.session_state[k]

st.sidebar.button("Reset filters", on_click=reset_filters)

# Apply filters
mask = data["date"].dt.date.between(start, end)
for key, selected in [("category", sel_category), ("region", sel_region), ("segment", sel_segment)]:
    if selected is not None:
        mask &= data[key].isin(selected)
if sel_discount is not None:
    mask &= data["discount"].between(*sel_discount)
df = data[mask]

st.sidebar.caption(f"Showing {len(df):,} of {len(data):,} records")

if df.empty:
    st.title(page)
    st.warning("No records match the current filters. Widen the date range or select more options.")
    st.stop()


# ---------------------------------------------------------------------------
# 4. Shared components
# ---------------------------------------------------------------------------
def kpi_row(frame: pd.DataFrame):
    sales, profit = frame["sales"].sum(), frame["profit"].sum()
    cols = st.columns(5)
    cols[0].metric("Total sales", f"${sales:,.0f}")
    cols[1].metric("Total profit", f"${profit:,.0f}")
    cols[2].metric("Profit margin", f"{margin(profit, sales):.1%}")
    if has(frame, "order_id"):
        cols[3].metric("Orders", f"{frame['order_id'].nunique():,}")
    else:
        cols[3].metric("Transactions", f"{len(frame):,}")
    if has(frame, "discount"):
        cols[4].metric("Avg discount", f"{frame['discount'].mean():.1%}")
    else:
        loss_share = (frame["profit"] < 0).mean()
        cols[4].metric("Loss-making records", f"{loss_share:.1%}")


def group_summary(frame: pd.DataFrame, key: str) -> pd.DataFrame:
    g = frame.groupby(key, as_index=False).agg(sales=("sales", "sum"), profit=("profit", "sum"))
    g["margin"] = g["profit"] / g["sales"]
    return g


def profit_bar(frame: pd.DataFrame, key: str, title: str, label: str):
    g = group_summary(frame, key).sort_values("profit")
    g["result"] = g["profit"].apply(lambda p: "Loss" if p < 0 else "Profit")
    fig = px.bar(
        g, x="profit", y=key, orientation="h", color="result",
        color_discrete_map={"Profit": COLOR_PROFIT, "Loss": COLOR_LOSS},
        hover_data={"sales": ":$,.0f", "margin": ":.1%", "profit": ":$,.0f", "result": False},
        labels={"profit": "Profit (USD)", key: label, "sales": "Sales", "margin": "Margin"},
        title=title,
    )
    fig.add_vline(x=0, line_width=1, line_color="#334155")
    fig.update_layout(legend_title_text="", yaxis_title=None)
    return fig


def finish(fig, height=420):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=50, b=10), hovermode="closest")
    return fig


# ---------------------------------------------------------------------------
# 5. Pages
# ---------------------------------------------------------------------------
if page == "Overview":
    st.title("Business performance overview")
    st.caption("Which areas drive profit, which lose money, and how is performance moving over time?")
    kpi_row(df)

    left, right = st.columns(2)
    with left:
        st.plotly_chart(finish(profit_bar(df, "category", "Profit by category", "Category")), width="stretch")
    with right:
        m = df.groupby("month", as_index=False)[["sales", "profit"]].sum()
        fig = go.Figure()
        fig.add_bar(x=m["month"], y=m["sales"], name="Sales", marker_color=COLOR_SALES, opacity=0.6)
        fig.add_scatter(x=m["month"], y=m["profit"], name="Profit", mode="lines+markers",
                        line=dict(color=COLOR_PROFIT, width=2), yaxis="y2")
        fig.update_layout(
            title="Monthly sales and profit",
            yaxis=dict(title="Sales (USD)"),
            yaxis2=dict(title="Profit (USD)", overlaying="y", side="right", showgrid=False),
            legend=dict(orientation="h", y=1.08, x=1, xanchor="right"),
        )
        st.plotly_chart(finish(fig), width="stretch")

    if has(df, "sub_category"):
        g = group_summary(df, ["category", "sub_category"])
        g = g[g["sales"] > 0]
        lim = max(abs(g["margin"].min()), abs(g["margin"].max()))
        fig = px.treemap(
            g, path=["category", "sub_category"], values="sales", color="margin",
            color_continuous_scale=PROFIT_SCALE, range_color=(-lim, lim),
            hover_data={"profit": ":$,.0f", "margin": ":.1%"},
            title="Sales size and profit margin by sub-category (size = sales, colour = margin)",
        )
        fig.update_coloraxes(colorbar_title="Margin", colorbar_tickformat=".0%")
        st.plotly_chart(finish(fig, 460), width="stretch")


elif page == "Products":
    st.title("Product performance")
    st.caption("Which products generate the most profit, and which generate losses?")
    kpi_row(df)

    n = st.slider("Number of products to show", 5, 20, 10)
    prod = group_summary(df, "product")
    prod["short"] = prod["product"].str.slice(0, 45)

    left, right = st.columns(2)
    with left:
        top = prod.nlargest(n, "profit").sort_values("profit")
        fig = px.bar(top, x="profit", y="short", orientation="h", color_discrete_sequence=[COLOR_PROFIT],
                     hover_data={"product": True, "sales": ":$,.0f", "margin": ":.1%", "short": False},
                     labels={"profit": "Profit (USD)", "short": ""}, title=f"Top {n} most profitable products")
        st.plotly_chart(finish(fig, 460), width="stretch")
    with right:
        bottom = prod.nsmallest(n, "profit").sort_values("profit", ascending=False)
        fig = px.bar(bottom, x="profit", y="short", orientation="h", color_discrete_sequence=[COLOR_LOSS],
                     hover_data={"product": True, "sales": ":$,.0f", "margin": ":.1%", "short": False},
                     labels={"profit": "Profit (USD)", "short": ""}, title=f"Bottom {n} products (largest losses)")
        st.plotly_chart(finish(fig, 460), width="stretch")

    if has(df, "sub_category"):
        st.plotly_chart(finish(profit_bar(df, "sub_category", "Profit by sub-category", "Sub-category"), 520),
                        width="stretch")

    loss = prod[prod["profit"] < 0]
    st.info(f"{len(loss):,} of {len(prod):,} products ({len(loss)/len(prod):.0%}) made a loss in the selected period, "
            f"totalling ${loss['profit'].sum():,.0f}.")


elif page == "Sales trends":
    st.title("Sales and profit over time")
    st.caption("How do sales and profit change over time, and does this differ by category?")
    kpi_row(df)

    measure = st.radio("Measure", ["sales", "profit"], horizontal=True, format_func=str.title)
    split = st.checkbox("Split by category", value=True)

    if split:
        m = df.groupby(["month", "category"], as_index=False)[measure].sum()
        fig = px.line(m, x="month", y=measure, color="category", markers=True,
                      labels={"month": "Month", measure: f"{measure.title()} (USD)", "category": "Category"},
                      title=f"Monthly {measure} by category")
    else:
        m = df.groupby("month", as_index=False)[measure].sum()
        fig = px.line(m, x="month", y=measure, markers=True, color_discrete_sequence=[COLOR_PROFIT],
                      labels={"month": "Month", measure: f"{measure.title()} (USD)"}, title=f"Monthly {measure}")
    if measure == "profit":
        fig.add_hline(y=0, line_width=1, line_color="#334155")
    st.plotly_chart(finish(fig, 440), width="stretch")

    # Seasonality: month-of-year x year heatmap of the chosen measure
    s = df.assign(year=df["date"].dt.year, mon=df["date"].dt.month)
    pivot = s.pivot_table(index="year", columns="mon", values=measure, aggfunc="sum").reindex(columns=range(1, 13))
    pivot.columns = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    fig = px.imshow(pivot, text_auto=".2s", aspect="auto",
                    color_continuous_scale="Blues" if measure == "sales" else PROFIT_SCALE,
                    color_continuous_midpoint=None if measure == "sales" else 0,
                    labels=dict(x="Month", y="Year", color=f"{measure.title()} (USD)"),
                    title=f"Seasonality: {measure} by month and year")
    fig.update_yaxes(type="category")
    st.plotly_chart(finish(fig, 360), width="stretch")


elif page == "Discounts":
    st.title("Discount impact on profitability")
    st.caption("How are discounts associated with profit and margin?")
    if not has(df, "discount"):
        st.warning("The dataset has no discount column, so this page is not available.")
        st.stop()
    kpi_row(df)

    bins = [-0.001, 0, 0.1, 0.2, 0.3, 0.5, 1.0]
    labels = ["0%", "1–10%", "11–20%", "21–30%", "31–50%", "51%+"]
    d = df.assign(band=pd.cut(df["discount"], bins=bins, labels=labels))
    band = d.groupby("band", observed=True).agg(sales=("sales", "sum"), profit=("profit", "sum"),
                                                records=("sales", "size")).reset_index()
    band["margin"] = band["profit"] / band["sales"]

    left, right = st.columns(2)
    with left:
        fig = px.bar(band, x="band", y="margin", color="margin", color_continuous_scale=PROFIT_SCALE,
                     color_continuous_midpoint=0, text=band["margin"].map("{:.1%}".format),
                     hover_data={"records": ":,", "profit": ":$,.0f", "margin": False},
                     labels={"band": "Discount band", "margin": "Profit margin"},
                     title="Profit margin by discount band")
        fig.update_yaxes(tickformat=".0%")
        fig.add_hline(y=0, line_width=1, line_color="#334155")
        fig.update_coloraxes(showscale=False)
        st.plotly_chart(finish(fig), width="stretch")
    with right:
        sample = df.sample(min(len(df), 3000), random_state=1)
        fig = px.scatter(sample, x="discount", y="profit", color="category", opacity=0.5,
                         hover_data={"product": True, "sales": ":$,.0f"},
                         labels={"discount": "Discount", "profit": "Profit per record (USD)", "category": "Category"},
                         title="Discount vs profit per record")
        fig.update_xaxes(tickformat=".0%")
        fig.add_hline(y=0, line_width=1, line_color="#334155")
        st.plotly_chart(finish(fig), width="stretch")
        if len(df) > 3000:
            st.caption("Random sample of 3,000 records shown for readability.")

    corr = df["discount"].corr(df["profit"])
    st.info(f"Correlation between discount and profit in the selected data: **r = {corr:.2f}**. "
            "Correlation shows association only, not cause.")


elif page == "Regions & segments":
    st.title("Regions and customer segments")
    st.caption("How does performance differ across regions and customer segments?")
    if not (has(df, "region") or has(df, "segment")):
        st.warning("The dataset has no region or segment column, so this page is not available.")
        st.stop()
    kpi_row(df)

    left, right = st.columns(2)
    if has(df, "region"):
        with left:
            st.plotly_chart(finish(profit_bar(df, "region", "Profit by region", "Region")), width="stretch")
    if has(df, "segment"):
        with right:
            g = group_summary(df, "segment").melt(id_vars="segment", value_vars=["sales", "profit"],
                                                  var_name="measure", value_name="value")
            fig = px.bar(g, x="segment", y="value", color="measure", barmode="group",
                         color_discrete_map={"sales": COLOR_SALES, "profit": COLOR_PROFIT},
                         labels={"segment": "Customer segment", "value": "USD", "measure": ""},
                         title="Sales and profit by customer segment")
            st.plotly_chart(finish(fig), width="stretch")

    if has(df, "region"):
        g = group_summary(df, ["region", "category"])
        pivot = g.pivot(index="region", columns="category", values="margin")
        fig = px.imshow(pivot, text_auto=".1%", aspect="auto", color_continuous_scale=PROFIT_SCALE,
                        color_continuous_midpoint=0,
                        labels=dict(x="Category", y="Region", color="Margin"),
                        title="Profit margin by region and category")
        fig.update_coloraxes(colorbar_tickformat=".0%")
        st.plotly_chart(finish(fig, 380), width="stretch")


elif page == "Data":
    st.title("Filtered data")
    st.caption("The records behind every chart, after the sidebar filters are applied.")
    show = df.drop(columns=["month"]).rename(columns={k: v for k, v in COLUMNS.items() if v})
    st.dataframe(show, width="stretch", height=520)
    st.download_button("Download filtered data (CSV)", show.to_csv(index=False).encode(),
                       "profitlens_filtered.csv", "text/csv")

st.sidebar.divider()
st.sidebar.caption("CCS3133 Information Visualisation · ProfitLens")
