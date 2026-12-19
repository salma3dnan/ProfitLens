"""
ProfitLens - Business Profitability and Product Performance Dashboard
CCS3133 Information Visualisation | Dashboard & evaluation workstream (Rim)

Data: Dominick's Finer Foods scanner data (oatmeal and paper towels), Kilts Center
for Marketing, University of Chicago Booth School of Business. One record is one
product (UPC) at one store in one reporting week.

Run:
    python preprocessing/prepare_dominicks.py   # writes data/cleaned_data.csv
    streamlit run app.py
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

# Columns written by preprocessing/prepare_dominicks.py that the dashboard uses.
USECOLS = ["upc", "store", "week", "move", "product", "size", "category",
           "promotion", "sales", "gross_profit"]
DTYPES = {"upc": "string", "store": "int32", "week": "int32", "move": "int32",
          "product": "string", "size": "string", "category": "category",
          "promotion": "category", "sales": "float64", "gross_profit": "float64"}

# ProfitLens visual language: restrained inks, warm paper, green profit and rust losses.
# Category hues remain distinct and consistent across views.
INK, MUTED, PAPER, RULE = "#142338", "#4f6074", "#f8f2e7", "#d3cbbd"
BLUE, RED, GREY = "#365f7b", "#a63623", "#a6b6c3"
CATEGORY_COLORS = {"Oatmeal": "#b64e23", "Paper towels": "#365f7b"}
DIVERGING = [[0, RED], [0.5, "#f8f2e7"], [1, BLUE]]
COMPARISON_SCALE = [[0, "#b64e23"], [0.5, "#f1e5d5"], [1, BLUE]]
PROMO_ORDER = ["No code", "Bonus buy", "Coupon", "Price reduction", "Unknown code"]

st.set_page_config(page_title="ProfitLens — Retail in Motion", layout="wide", initial_sidebar_state="collapsed")
ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
# Keep styling local; analytics and synthetic fixtures remain usable without media.
style = STATIC / "retail.css"
if style.is_file():
    font_style = STATIC / "fonts" / "fonts.css"
    fonts = font_style.read_text(encoding="utf-8") if font_style.is_file() else ""
    st.markdown("<style>" + fonts + "\n" + style.read_text(encoding="utf-8") + "</style>", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Editorial navigation, public project information, and private analytics route.
# All stateful analytics widgets keep the same keys and filter semantics.
# ---------------------------------------------------------------------------
sections = ["Home", "Analytics", "About"]
routes = {"home": "Home", "analytics": "Analytics", "about": "About"}
if "section" not in st.session_state:
    st.session_state.section = routes.get(st.query_params.get("view", "home"), "Home")

with st.container(key="topbar"):
    logo, menu = st.columns([1, 1.2], vertical_alignment="center")
    with logo:
        st.markdown(
            '<div class="pl-wordmark"><span class="pl-logomark" aria-hidden="true"></span>'
            '<span>Profit<span class="pl-orange">Lens</span></span><small>RETAIL IN MOTION</small></div>',
            unsafe_allow_html=True,
        )
    with menu:
        section = st.radio("Main navigation", sections, horizontal=True,
                           label_visibility="collapsed", key="section")
if st.query_params.get("view") != section.lower():
    st.query_params["view"] = section.lower()
# Keep filter selections when the user visits Home or About and returns.
if section != "Analytics":
    preserved = {k: st.session_state[k] for k in list(st.session_state)
                 if k.startswith("f_") or k == "analytics_nav"}
    if preserved:
        st.session_state["saved_analytics"] = preserved
else:
    for k, value in st.session_state.get("saved_analytics", {}).items():
        if k not in st.session_state:
            st.session_state[k] = value

def navigate(target):
    st.session_state.section = target

def footer():
    st.markdown(
        '<div class="pl-footer"><strong>ProfitLens</strong><span>CCS3133 Information Visualisation · AIU</span>'
        '<span>Academic research · local use only</span></div>',
        unsafe_allow_html=True,
    )

if section == "Home":
    # Native video control supplies pause/play, volume and fullscreen without JavaScript.
    # It is illustrative modern stock footage, not archival footage of Dominick’s.
    with st.container(key="hero"):
        if (STATIC / "retail-motion.mp4").is_file():
            st.video(str(STATIC / "retail-motion.mp4"), autoplay=True, muted=True, loop=True, alt="Two shoppers push a cart through a supermarket.")
        elif (STATIC / "retail.jpg").is_file():
            st.image(str(STATIC / "retail.jpg"), width="stretch")
        st.markdown(
            '<div class="pl-hero-copy"><div class="pl-kicker">RETAIL IN MOTION</div>'
            '<h1>PROFIT<span>LENS</span></h1>'
            '<p>Look beyond the shelf. Explore the patterns behind retail sales, gross profit and product performance.</p>'
            '</div>', unsafe_allow_html=True,
        )
    with st.container(key="entry"):
        left, right = st.columns([3, 1], vertical_alignment="center")
        left.markdown("**Dominick’s Finer Foods · Historical store–product–week data**")
        right.button("Explore analytics →", key="enter_analytics", type="primary",
                     on_click=navigate, args=("Analytics",), width="stretch")
    st.caption("Contemporary supermarket imagery is illustrative; it does not depict historical Dominick’s stores.")
    with st.container(key="landing_story"):
        photo, story = st.columns([1.05, 1.15], vertical_alignment="center")
        with photo:
            if (STATIC / "retail.jpg").is_file():
                st.image(str(STATIC / "retail.jpg"), width="stretch")
                st.caption("Retail shelves · 1 ha ha / Pexels")
        with story:
            st.markdown('<div class="pl-kicker">THE RESEARCH QUESTION</div><h2>What makes a shelf profitable?</h2>', unsafe_allow_html=True)
            st.write("Compare oatmeal and paper towels across stores, products, recorded promotions and reporting weeks. "
                     "See where estimated gross profit comes from and how margin changes with the sales mix.")
            st.button("About the project →", key="enter_about", on_click=navigate, args=("About",))
    footer()
    st.stop()

if section == "About":
    st.markdown('<div class="pl-kicker">CCS3133 · INFORMATION VISUALISATION</div><h1 class="pl-display">THE PROJECT.</h1>', unsafe_allow_html=True)
    st.markdown("ProfitLens is a university group project exploring business profitability and product performance using historical retail scanner records.")
    with st.container(key="about_identity"):
        uni, intro = st.columns([0.65, 1.35], vertical_alignment="center")
        with uni:
            if (STATIC / "aiu-emblem.png").is_file():
                st.image(str(STATIC / "aiu-emblem.png"), width=120)
            st.markdown("**Albukhary International University**")
            st.caption("Alor Setar, Kedah, Malaysia")
            st.link_button("View official AIU campus information ↗", "https://aiu.edu.my/about-aiu/")
        with intro:
            st.markdown("### From scanner records to decisions")
            st.write("The team cleans, profiles and analyses the Dominick’s oatmeal and paper-towel categories. "
                     "Each observation represents one product in one store in one reporting week. "
                     "Interactive views help compare estimated profitability, performance over time, promotions and stores.")
            st.write("The dashboard is a local academic research tool. It is not a live supermarket system or a source of net-profit figures.")
    st.markdown("## The team")
    for member, student_id, role in [
        ("Salma Adnan Alamodi", "AIU24102258", "Data preparation and financial metrics"),
        ("Shifa Adel Alnakhlani", "AIU23102178", "Exploratory analysis and visualisation"),
        ("Rim Hasan Qaid Almorhi", "AIU23102338", "Dashboard development and evaluation"),
    ]:
        st.markdown(f'<div class="pl-member"><strong>{member}</strong><span>{role}</span><small>{student_id}</small></div>', unsafe_allow_html=True)
    st.markdown("## Dataset & methodology")
    st.markdown(
        "The source data come from the [Dominick’s Finer Foods scanner dataset](https://www.chicagobooth.edu/research/kilts/research-data/dominicks). "
        "The preprocessing pipeline joins product identities, checks quality and retains valid observations. "
        "Sales are bundle price divided by bundle quantity, multiplied by units sold. Estimated gross profit is sales multiplied by the published margin percentage. "
        "Aggregate margin is total estimated gross profit divided by total sales. Category coverage differs; matched-week filtering supports like-for-like comparisons. "
        "A blank promotion code does not necessarily indicate no promotion."
    )
    st.caption("Data provided by the Kilts Center for Marketing at the University of Chicago Booth School of Business. Academic research use only.")
    st.markdown("## Credits")
    st.markdown(
        "- Video: [Jack Sparrow / Pexels](https://www.pexels.com/video/couple-pushing-the-shopping-cart-in-the-grocery-4121745/), "
        "[Pexels License](https://www.pexels.com/license/).\n"
        "- Photograph: [1 ha ha / Pexels](https://www.pexels.com/photo/shelves-in-grocery-store-16211537/).\n"
        "- AIU identity: [official university publication](https://aiu.edu.my/wp-content/uploads/2023/12/Policy-for-the-Management-of-Student-Record.pdf). "
        "Campus photographs can be added once the team supplies authorised images.\n"
        "- Typography: Barlow Condensed, Space Grotesk and Archivo (SIL Open Font License).\n"
        "- Visual inspiration: [The Pudding](https://pudding.cool/), [Studio Dumbar](https://studiodumbar.com/), "
        "[Awwwards](https://www.awwwards.com/) and [Bloomberg Graphics](https://www.bloomberg.com/graphics)."
    )
    st.button("Explore analytics →", key="about_to_analytics", type="primary", on_click=navigate, args=("Analytics",))
    footer()
    st.stop()

# ---------------------------------------------------------------------------
# 2. Data loading
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner="Loading cleaned Dominick's data…")
def load_data(source, version=None) -> pd.DataFrame:
    """`version` (file modification time) makes the cache reload when the CSV is regenerated."""
    header = pd.read_csv(source, nrows=0).columns
    missing = [c for c in USECOLS if c not in header]
    if missing:
        raise ValueError("cleaned_data.csv is missing columns: " + ", ".join(missing)
                         + ". Re-run preprocessing/prepare_dominicks.py.")
    if hasattr(source, "seek"):
        source.seek(0)
    df = pd.read_csv(source, usecols=USECOLS, dtype=DTYPES)
    if df.empty:
        raise ValueError("The cleaned CSV contains no records.")
    required = ["upc", "store", "week", "move", "category", "promotion", "sales", "gross_profit"]
    if df[required].isna().any().any():
        raise ValueError("Required identifiers or measures contain missing values.")
    if (df["sales"] < 0).any() or (df["move"] < 0).any():
        raise ValueError("The cleaned CSV contains negative sales or units.")
    size = df["size"].fillna("").str.strip()
    df["product_label"] = (df["product"].fillna("UPC " + df["upc"])
                           + size.where(size.eq(""), " (" + size + ")")
                           + " · " + df["upc"])
    return df


def margin(profit: float, sales: float) -> float:
    return profit / sales if sales else float("nan")


def summarise(frame: pd.DataFrame, keys) -> pd.DataFrame:
    g = frame.groupby(keys, observed=True).agg(
        sales=("sales", "sum"), gross_profit=("gross_profit", "sum"),
        units=("move", "sum"), records=("sales", "size"), observed_weeks=("week", "nunique")).reset_index()
    g["margin"] = g["gross_profit"] / g["sales"].where(g["sales"] > 0)
    return g


# ---------------------------------------------------------------------------
# 3. Horizontal analytics navigation and filter toolbar
# ---------------------------------------------------------------------------
with st.container(key="analysisnav"):
    page = st.radio("Analysis views", ["Overview", "Products", "Weekly trends",
                                      "Promotions", "Stores", "Data"],
                    horizontal=True, label_visibility="collapsed", key="analytics_nav")

if DATA_PATH.exists():
    source = DATA_PATH
else:
    st.warning("data/cleaned_data.csv not found.")
    source = st.file_uploader("Upload cleaned_data.csv", type="csv")
    if source is None:
        st.title("ProfitLens")
        st.info("Run `python preprocessing/prepare_dominicks.py` to create `data/cleaned_data.csv`, "
                "or upload the file above.")
        st.stop()

try:
    data = load_data(source, DATA_PATH.stat().st_mtime if source == DATA_PATH else None)
except ValueError as err:
    st.error(str(err))
    st.stop()

def reset_filters():
    st.session_state.pop("saved_analytics", None)
    for k in [k for k in st.session_state if k.startswith("f_")]:
        del st.session_state[k]

def pick(container, label, column, help_text=None):
    present = set(data[column].unique())
    options = [o for o in PROMO_ORDER if o in present] if column == "promotion" else sorted(present)
    return container.multiselect(label, options, default=options, key=f"f_{column}", help=help_text)

with st.container(key="filters"):
    with st.expander("Filter the analysis", expanded=False):
        a, b, c, d = st.columns([1.25, 1.0, 1.55, 1.0], gap="medium")
        wmin, wmax = int(data["week"].min()), int(data["week"].max())
        weeks = (a.slider("Reporting weeks", wmin, wmax, (wmin, wmax), key="f_week")
                 if wmin < wmax else (wmin, wmax))
        week_anchor = pd.Timestamp("1989-09-14")
        first_date = week_anchor + pd.Timedelta(weeks[0]-1, unit="W")
        last_date = week_anchor + pd.Timedelta(weeks[1]-1, unit="W") + pd.Timedelta(days=6)
        a.caption(f"{first_date:%d %b %Y} – {last_date:%d %b %Y}")
        sel_cat = pick(b, "Category", "category")
        sel_promo = pick(c, "Promotion code", "promotion",
                         "A blank source code can still include a promotion.")
        all_stores = sorted(data["store"].unique())
        sel_store = d.multiselect("Stores (empty = all)", all_stores, key="f_store")
        l, r = st.columns([4, 1], vertical_alignment="center")
        match_weeks = l.checkbox("Match weeks across selected categories", key="f_common_weeks",
            help="Keeps only weeks with records for every selected category, after the other filters.")
        r.button("Reset filters", on_click=reset_filters, width="stretch")

mask = (data["week"].between(*weeks) & data["category"].isin(sel_cat)
        & data["promotion"].isin(sel_promo))
if sel_store:
    mask &= data["store"].isin(sel_store)
df = data.loc[mask]
if match_weeks and len(sel_cat) > 1:
    week_coverage = df.groupby("week", observed=True)["category"].nunique()
    common_weeks = week_coverage[week_coverage.eq(len(sel_cat))].index
    df = df.loc[df["week"].isin(common_weeks)]

st.markdown(
    f'<div class="pl-context"><span>DOMINICK’S · HISTORICAL USD · {first_date:%d %b %Y} – {last_date:%d %b %Y}</span>'
    f'<span>Showing {len(df):,} of {len(data):,} records</span></div>',
    unsafe_allow_html=True,
)

if df.empty:
    st.title(page)
    st.warning("No records match the current filters. Widen the week range or select more options.")
    st.stop()


# ---------------------------------------------------------------------------
# 4. Shared components
# ---------------------------------------------------------------------------
def compact(value, prefix=""):
    """Keep large KPI values readable in narrow cards; tooltips retain exact values."""
    return f"{prefix}{value/1_000_000:,.2f}M" if abs(value)>=1_000_000 else f"{prefix}{value:,.0f}"


def kpi_row(frame: pd.DataFrame):
    sales, gp = frame["sales"].sum(), frame["gross_profit"].sum()
    units = frame["move"].sum()
    with st.container(key="kpis"):
        c = st.columns([1.2, 1.2, 1, 1, 1], gap="medium")
        c[0].metric("Estimated sales", compact(sales, "$"), help=f"Exact total: ${sales:,.2f} USD")
        c[1].metric("Estimated gross profit", compact(gp, "$"), help=f"Exact estimated total: ${gp:,.2f} USD")
        c[2].metric("Gross margin", f"{margin(gp, sales):.2%}" if sales else "N/A")
        c[3].metric("Units sold", compact(units), help=f"Exact units: {units:,.0f}")
        c[4].metric("Loss-making records", f"{(frame['gross_profit'] < 0).mean():.2%}",
                    help="Share of store–product–week records with negative gross profit.")


def show(fig, height=400):
    # The chart title, plot, axes and legend share the same restrained type and grid.
    # Explicit update avoids Streamlit's default rainbow palette.
    fig.update_layout(
        height=height, paper_bgcolor=PAPER, plot_bgcolor=PAPER,
        font=dict(family="Archivo, Arial, sans-serif", size=12, color=INK),
        title=dict(x=0.045, xanchor="left", y=0.96,
                   font=dict(family="Space Grotesk, Arial, sans-serif", size=17, color=INK)),
        margin=dict(l=47, r=28, t=76, b=48), hoverlabel=dict(bgcolor=INK, font_color="#ffffff"),
        legend=dict(font=dict(size=11), bgcolor="rgba(255,255,255,0)", title_font_size=11),
        colorway=[BLUE, "#b64e23", "#7895a8", RED, "#a6b6c3"], transition=dict(duration=240, easing="cubic-in-out"),
        bargap=.27,
    )
    fig.update_xaxes(showline=True, linecolor=RULE, linewidth=1, gridcolor="#e3ddd3",
                     zerolinecolor="#8d99a5", tickfont=dict(size=11,color=MUTED), automargin=True,
                     title_font=dict(size=11,color=MUTED))
    fig.update_yaxes(showline=False, gridcolor="#e3ddd3", zerolinecolor="#8d99a5",
                     tickfont=dict(size=11,color=MUTED), automargin=True,
                     title_font=dict(size=11,color=MUTED))
    st.plotly_chart(fig, width="stretch", theme=None, config={"displaylogo": False, "scrollZoom": False})


# ---------------------------------------------------------------------------
# 5. Pages
# ---------------------------------------------------------------------------
if page == "Overview":
    st.title("Business performance overview")
    st.caption("Historical sales and estimated gross profitability, in USD.")
    kpi_row(df)
    coverage = df.groupby("category", observed=True)["week"].nunique()
    st.caption("Observed weeks: " + " | ".join(f"{name}: {count}" for name, count in coverage.items()))
    if len(sel_cat) > 1 and not match_weeks:
        st.caption("Category coverage differs; use the matched-weeks filter for a like-for-like comparison.")
    st.caption("Oatmeal is the publisher's category label; it includes other hot cereals and a small number of unrelated items.")

    left, right = st.columns([1.6, 1], gap="large")
    with left:
        w = summarise(df, "week")
        fig = go.Figure()
        fig.add_bar(x=w["week"], y=w["sales"], name="Sales", marker_color="#a6b6c3", opacity=1)
        fig.add_scatter(x=w["week"], y=w["gross_profit"], name="Gross profit", mode="lines",
                        line=dict(color=BLUE, width=1.8), yaxis="y2")
        fig.update_layout(title="Weekly sales and gross profit",
                          xaxis_title="Reporting week",
                          yaxis=dict(title="Sales (USD)", tickprefix="$"),
                          yaxis2=dict(title="Gross profit (USD)", overlaying="y", side="right",
                                      showgrid=False, tickprefix="$", tickfont=dict(color=BLUE)),
                          legend=dict(orientation="h", y=1.04, x=0, xanchor="left"))
        show(fig, 375)
    with right:
        g = summarise(df, "category").sort_values("gross_profit")
        fig = px.bar(g, y="category", x="gross_profit", color="category", orientation="h",
                     color_discrete_map=CATEGORY_COLORS,
                     text=g["margin"].map("margin {:.1%}".format),
                     hover_data={"sales": ":$,.0f", "gross_profit": ":$,.0f", "margin": ":.2%", "category": False},
                     labels={"category": "", "gross_profit": "Estimated gross profit (USD)",
                             "sales": "Sales", "margin": "Margin"},
                     title="Gross profit by category")
        fig.update_traces(textposition="inside", insidetextanchor="middle", textfont_color="#ffffff")
        fig.update_xaxes(tickprefix="$")
        fig.update_layout(showlegend=False)
        show(fig, 375)

    g = summarise(df, ["category", "promotion"])
    if g["sales"].gt(0).any():
        fig = px.sunburst(g[g["sales"] > 0], path=["category", "promotion"], values="sales", color="margin",
                          color_continuous_scale=DIVERGING, color_continuous_midpoint=0,
                          hover_data={"gross_profit": ":$,.0f", "margin": ":.2%"},
                          title="Sales composition by category and promotion")
        fig.update_coloraxes(colorbar_title="Margin", colorbar_tickformat=".1%")
        show(fig, 440)
        st.caption("Segment area = sales; colour = gross margin.")
    else:
        st.info("No positive sales in the current selection; sales share is undefined.")


elif page == "Products":
    st.title("Product performance")
    st.caption("Which products generate the most gross profit, and which make losses?")
    kpi_row(df)

    a, b = st.columns(2)
    n = a.slider("Products to show", 5, 25, 10)
    min_obs = b.slider("Minimum records per product", 1, 200, 20,
                       help="Hides products with very few store-week records, whose ranking is unreliable.")
    prod = summarise(df, ["upc", "product_label", "category"])
    prod = prod[prod["records"] >= min_obs]
    if prod.empty:
        st.warning("No product has that many records under the current filters. Lower the minimum.")
        st.stop()
    prod["short"] = prod["product_label"].str.split(" " + chr(183) + " ",n=1).str[0].str.slice(0,36) + " [" + prod["upc"] + "]"
    hover = {"product_label": True, "sales": ":$,.0f", "margin": ":.2%", "records": ":,", "short": False}

    left, right = st.container(), st.container()
    with left:
        top = prod.nlargest(n, "gross_profit").sort_values("gross_profit")
        fig = px.bar(top, x="gross_profit", y="short", color="category", orientation="h",
                     color_discrete_map=CATEGORY_COLORS, hover_data=hover,
                     labels={"gross_profit": "Estimated gross profit (USD)", "short": "", "category": "Category"},
                     title=f"Top {n} products by gross profit")
        fig.update_yaxes(categoryorder="array",categoryarray=top["short"].tolist())
        fig.update_xaxes(tickangle=0,tickformat="$,.0f")
        show(fig, max(360, 29*n + 130))
    with right:
        bottom = prod.nsmallest(n, "gross_profit").sort_values("gross_profit", ascending=False)
        bottom["result"] = bottom["gross_profit"].apply(lambda v: "Loss" if v < 0 else "Lowest profit")
        fig = px.bar(bottom, x="gross_profit", y="short", orientation="h", color="result",
                     color_discrete_map={"Loss": RED, "Lowest profit": GREY}, hover_data=hover,
                     labels={"gross_profit": "Estimated gross profit (USD)", "short": "", "result": ""},
                     title=f"Bottom {n} products by gross profit")
        fig.update_yaxes(categoryorder="array",categoryarray=bottom["short"].tolist())
        fig.add_vline(x=0, line_width=1, line_color="#8896a5")
        fig.update_xaxes(tickangle=0,tickformat="$,.0f")
        show(fig, max(360, 29*n + 130))

    fig = px.scatter(prod[prod["sales"] > 0], x="sales", y="margin", size="records", color="category",
                     color_discrete_map=CATEGORY_COLORS, size_max=28, opacity=0.65,
                     hover_data={"product_label": True, "gross_profit": ":$,.0f", "sales": ":$,.0f",
                                 "margin": ":.2%", "records": ":,"},
                     labels={"sales": "Estimated sales (USD, log scale)", "margin": "Gross margin",
                             "category": "Category", "records": "Records"},
                     log_x=True, title="Product sales vs gross margin (bubble size = number of records)")
    fig.update_yaxes(tickformat=".1%")
    fig.add_hline(y=0, line_width=1, line_color="#8896a5")
    show(fig, 460)

    loss = prod[prod["gross_profit"] < 0]
    st.info(f"{len(loss):,} of {len(prod):,} products shown ({len(loss)/len(prod):.0%}) made a gross loss "
            f"under the current filters, totalling ${loss['gross_profit'].sum():,.0f}.")


elif page == "Weekly trends":
    st.title("Sales and gross profit over time")
    st.caption("How do sales and gross profit change across reporting weeks?")
    kpi_row(df)

    a, b = st.columns(2)
    measure = a.radio("Measure", ["sales", "gross_profit"], horizontal=True,
                      format_func=lambda m: "Sales" if m == "sales" else "Gross profit")
    smooth = b.slider("Rolling average (weeks)", 1, 13, 4,
                      help="Smooths week-to-week noise. 1 = raw weekly values.")
    label = "Sales" if measure == "sales" else "Gross profit"

    w = summarise(df, ["week", "category"]).sort_values("week")
    # Use actual calendar-week positions, not just the number of observed rows.
    weekly_frames = []
    for cat, group in w.groupby("category", observed=True):
        series = group.set_index("week")[measure].reindex(range(weeks[0], weeks[1] + 1))
        value = series.rolling(smooth, min_periods=1).mean().where(series.notna())
        weekly_frames.append(pd.DataFrame({"week": value.index, "category": cat, "value": value.values}))
    w = pd.concat(weekly_frames, ignore_index=True)
    st.caption("Missing reporting weeks appear as gaps; rolling averages use reporting-week positions.")
    fig = px.line(w, x="week", y="value", color="category", color_discrete_map=CATEGORY_COLORS,
                  labels={"week": "Reporting week", "value": f"{label} (USD)", "category": "Category"},
                  title=f"Weekly {label.lower()} by category"
                        + (f" ({smooth}-week rolling average)" if smooth > 1 else ""))
    if measure == "gross_profit":
        fig.add_hline(y=0, line_width=1, line_color="#8896a5")
    show(fig, 440)

    wk = summarise(df, ["week", "category"])
    flagged = wk[wk["gross_profit"] < 0].sort_values("sales", ascending=False)
    st.subheader("Weeks where a category made a gross loss")
    if flagged.empty:
        st.success("No category made an overall gross loss in any week of the current selection.")
    else:
        st.caption(f"{len(flagged)} category-week(s) made a gross loss. Highest-sales weeks first.")
        st.dataframe(flagged[["week", "category", "sales", "gross_profit", "margin", "units"]].head(15),
                     hide_index=True, width="stretch",
                     column_config={"week": "Week", "category": "Category",
                                    "sales": st.column_config.NumberColumn("Sales", format="$%.0f"),
                                    "gross_profit": st.column_config.NumberColumn("Gross profit", format="$%.0f"),
                                    "margin": st.column_config.NumberColumn("Margin", format="percent"),
                                    "units": st.column_config.NumberColumn("Units", format="%d")})


elif page == "Promotions":
    st.title("Promotions and profitability")
    st.caption("How are reported promotion codes associated with gross margin and sales?")
    kpi_row(df)

    g = summarise(df, ["category", "promotion"])
    left, right = st.columns(2)
    with left:
        fig = px.bar(g, x="promotion", y="margin", color="category", barmode="group",
                     color_discrete_map=CATEGORY_COLORS, category_orders={"promotion": PROMO_ORDER},
                     text=g["margin"].map("{:.1%}".format),
                     hover_data={"sales": ":$,.0f", "records": ":,", "margin": ":.2%"},
                     labels={"promotion": "Promotion code", "margin": "Sales-weighted gross margin",
                             "category": "Category"},
                     title="Gross margin by promotion code")
        fig.update_traces(textposition="outside", textfont_size=10, textangle=0, cliponaxis=False)
        fig.update_yaxes(tickformat=".1%")
        show(fig)
    with right:
        g["share"] = g["sales"] / g.groupby("category", observed=True)["sales"].transform("sum")
        fig = px.bar(g, x="category", y="share", color="promotion",
                     category_orders={"promotion": PROMO_ORDER},
                     color_discrete_map={"No code": "#a6b6c3", "Bonus buy": "#365f7b", "Coupon": "#b64e23",
                                         "Price reduction": "#a63623", "Unknown code": "#65717e"},
                     hover_data={"sales": ":$,.0f", "share": ":.1%"},
                     labels={"category": "Category", "share": "Share of category sales",
                             "promotion": "Promotion code"},
                     title="Share of sales by promotion code")
        fig.update_yaxes(tickformat=".1%")
        show(fig)

    st.info("The source files record whether a promotion code was present, not how deep the discount was. "
            "A blank code can still include a promotion. These comparisons show association only: margins "
            "also depend on which products, stores and weeks were promoted.")


elif page == "Stores":
    st.title("Store performance")
    st.caption("How does performance differ across stores? (The data identifies stores by ID only.)")
    kpi_row(df)

    s = summarise(df, "store")
    s = s[s["sales"] > 0]
    if s.empty:
        st.info("No store has positive sales in the current selection.")
        st.stop()
    max_coverage = int(s["observed_weeks"].max())
    minimum = (st.slider("Minimum observed weeks per store", 1, max_coverage, 1,
                         help="Exclude stores with insufficient reporting coverage from comparisons.")
               if max_coverage > 1 else 1)
    s = s[s["observed_weeks"] >= minimum]
    st.caption("Store rankings depend on reporting coverage, product mix and promotions; they are not causal measures of store efficiency.")
    left, right = st.columns([3, 2])
    with left:
        fig = px.scatter(s, x="sales", y="margin", size="units", size_max=22, color="margin",
                         color_continuous_scale=COMPARISON_SCALE, color_continuous_midpoint=float(s["margin"].median()),
                         hover_data={"store": True, "sales": ":$,.0f", "gross_profit": ":$,.0f", "margin": ":.2%", "observed_weeks": True},
                         labels={"sales": "Estimated sales (USD)", "margin": "Gross margin", "units": "Units"},
                         title="Store sales vs gross margin (colour relative to median margin)")
        fig.update_yaxes(tickformat=".1%")
        fig.update_coloraxes(showscale=False)
        show(fig, 460)
        if len(s) > 2:
            st.caption(f"{len(s)} stores · correlation between store sales and margin: "
                       f"r = {s['sales'].corr(s['margin']):.2f}")
    with right:
        k = min(10, len(s))
        top = s.nlargest(k if len(s) >= 20 else max(1, len(s)//2), "margin")
        remaining = s.loc[~s["store"].isin(top["store"])]
        bottom = remaining.nsmallest(min(10, len(remaining)), "margin")
        ends = pd.concat([top.assign(group="Highest margin"), bottom.assign(group="Lowest margin")])
        ends["store_label"] = "Store " + ends["store"].astype(str)
        ends = ends.sort_values("margin")
        fig = px.bar(ends, x="margin", y="store_label", color="group", orientation="h",
                     color_discrete_map={"Highest margin": BLUE, "Lowest margin": "#b64e23"},
                     hover_data={"sales": ":$,.0f", "gross_profit": ":$,.0f", "store_label": False},
                     labels={"margin": "Gross margin", "store_label": "", "group": ""},
                     title="Highest and lowest store margins")
        fig.update_xaxes(tickformat=".1%")
        show(fig, 460)

    sc = summarise(df, ["store", "category"])
    pivot = sc.pivot(index="store", columns="category", values="margin")
    pivot = pivot.reindex(s.sort_values("margin", ascending=False)["store"])
    pivot.index = "Store " + pivot.index.astype(str)
    fig = px.imshow(pivot.T, aspect="auto", color_continuous_scale=["#efe8db", "#a6b6c3", "#365f7b"],
                    labels=dict(x="Store (sorted by overall margin, hover for ID)", y="Category", color="Margin"),
                    title="Gross margin by store and category")
    fig.update_coloraxes(colorbar_tickformat=".1%")
    fig.update_xaxes(showticklabels=False)
    show(fig, 260)


elif page == "Data":
    st.title("Filtered data")
    st.caption("Aggregated weekly data behind the charts. Raw records are restricted to local academic use.")
    weekly = summarise(df, ["week", "category"])
    st.dataframe(weekly, width="stretch", height=440, hide_index=True,
                 column_config={"sales": st.column_config.NumberColumn("Sales (USD)", format="$%.2f"),
                                "gross_profit": st.column_config.NumberColumn("Gross profit (USD)", format="$%.2f"),
                                "margin": st.column_config.NumberColumn("Gross margin", format="percent")})
    if st.checkbox("Show restricted local record preview", help="Only for authorised academic use; do not share screenshots or the data."):
        cols = ["week", "store", "category", "upc", "product", "size", "promotion", "move", "sales", "gross_profit"]
        st.dataframe(df[cols].head(5000), width="stretch", height=480, hide_index=True)
        st.caption(f"First {min(5000,len(df)):,} of {len(df):,} records shown.")
    st.download_button("Download weekly summary of the filtered data (CSV)",
                       weekly.to_csv(index=False).encode(), "profitlens_weekly_summary.csv", "text/csv")

st.caption("Sales and estimated gross profit are derived from the published prices and margins. Source: Kilts Center for Marketing, Chicago Booth. Academic research use only.")
footer()
