"""Run with streamlit run app.py. All views use committed SQL exports."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Olist | Marketplace analytics", page_icon=":material/storefront:", layout="wide")
BLUE, TEAL = "#235EE8", "#07988D"
st.html("""
<style>
.stMainBlockContainer {padding-top:4rem;max-width:1500px}
[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"],
[class*="st-key-panel_"] {
 background:white;box-shadow:0 4px 14px #142e5607}
[data-testid="stMetric"] {background:white;box-shadow:0 4px 14px #142e5607}
[data-testid="stMetricLabel"] {color:#526582}
[data-testid="stMetricValue"] {font-size:clamp(1.35rem,2vw,2rem);font-weight:700}
[data-testid="stMetricLabel"] [data-testid="stIconMaterial"] {color:#07988D}
h1,h3 {letter-spacing:-.035em}
.brand {font-size:2rem;font-weight:800;letter-spacing:-.06em;margin-bottom:1.6rem}
.brand span {color:#56DDCE}
.eyebrow {color:#087D78;font-size:.74rem;font-weight:700;letter-spacing:.13em}
</style>
""")


@st.cache_data
def load(name):
    return pd.read_csv(Path(__file__).parent / "results" / f"{name}.csv")


def cards(*items):
    for col, (icon, label, value) in zip(st.columns(len(items)), items):
        col.metric(f":material/{icon}: {label}", value, border=True)


def chart(fig, height=310):
    fig.update_layout(height=height, margin=dict(l=6, r=12, t=14, b=6),
                      font=dict(color="#526582"), paper_bgcolor="white",
                      plot_bgcolor="white", hoverlabel_bgcolor="white")
    fig.update_xaxes(title=None, showgrid=False)
    fig.update_yaxes(title=None, gridcolor="#ECF1F8", zeroline=False)
    st.plotly_chart(fig, theme=None, config={"displayModeBar": False, "scrollZoom": False})


def table(df, labels, progress=None):
    config = {}
    if progress:
        config[progress] = st.column_config.ProgressColumn(
            progress, format="%.1f%%", min_value=0, max_value=100)
    st.dataframe(df.rename(columns=labels), hide_index=True, column_config=config,
                 width="stretch")


def trend(filter_dates=False):
    months = load("monthly_trend")
    months.purchase_month = pd.to_datetime(months.purchase_month)
    with st.container(border=True, key="panel_trend"):
        title, toggle = st.columns([3, 2])
        title.subheader("Monthly performance")
        metric = toggle.segmented_control("Monthly metric", ["Revenue", "Orders"],
                                          default="Revenue", label_visibility="collapsed") or "Revenue"
        if filter_dates:
            dates = months.purchase_month.dt.strftime("%b %Y").tolist()
            first, last = st.select_slider("Trend period", dates, value=(dates[0], dates[-1]))
            months = months.iloc[dates.index(first):dates.index(last) + 1]
        revenue = metric == "Revenue"
        field = "revenue_brl" if revenue else "orders"
        prefix = "R$ " if revenue else ""
        peak = months.loc[months[field].idxmax()]
        st.caption(f"Peak in {peak.purchase_month:%B %Y}  ·  {prefix}{peak[field]:,.0f}")
        fig = px.area(months, x="purchase_month", y=field, markers=True,
                      color_discrete_sequence=[BLUE if revenue else TEAL])
        fig.update_traces(line_width=3, marker_size=7, opacity=1,
                          fillcolor="rgba(35,94,232,.09)" if revenue else "rgba(7,152,141,.10)",
                          hovertemplate="%{x|%B %Y}<br>" + prefix + "%{y:,.0f}<extra></extra>")
        fig.update_xaxes(tickformat="%b %y", nticks=8)
        fig.update_yaxes(tickprefix=prefix, rangemode="tozero")
        chart(fig, 270)


def categories(count):
    cat = load("categories").head(count).iloc[::-1].copy()
    cat.category = cat.category.str.replace("_", " ").str.title()
    with st.container(border=True, key="panel_categories"):
        st.subheader("Leading categories")
        st.caption("Item revenue in Brazilian reais, excluding freight")
        fig = px.bar(cat, x="revenue_brl", y="category", orientation="h",
                     color_discrete_sequence=[TEAL], custom_data=["revenue_share_pct", "orders"])
        fig.update_traces(hovertemplate="%{y}<br>R$ %{x:,.0f} · %{customdata[0]}%<br>%{customdata[1]:,} orders<extra></extra>")
        fig.update_layout(bargap=.42, barcornerradius=5)
        chart(fig, 46 * len(cat))


def payments():
    pay = load("payments")
    pay.payment_type = pay.payment_type.str.replace("_", " ").str.title()
    with st.container(border=True, key="panel_payments"):
        st.subheader("Payment mix")
        st.caption("Share of total payment value")
        fig = px.pie(pay, names="payment_type", values="value_share_pct", hole=.72,
                     color_discrete_sequence=[BLUE, TEAL, "#92B8FF", "#F4AA55"])
        fig.update_traces(textinfo="none", hovertemplate="%{label} · %{value}%<extra></extra>")
        fig.add_annotation(x=.5, y=.5, xref="paper", yref="paper", showarrow=False,
                           text=f"<b>{pay.iloc[0].value_share_pct}%</b><br>{pay.iloc[0].payment_type}")
        fig.update_layout(legend=dict(y=.5))
        chart(fig, 230)
    return pay


k = load("kpis").iloc[0]
rep = load("repeat_customers").iloc[0]
spread = load("seller_spread").iloc[0]


def overview():
    cards(("payments", "Revenue", f"R$ {k.revenue_brl/1e6:.2f}M"),
          ("shopping_bag", "Delivered orders", f"{k.orders:,.0f}"),
          ("receipt_long", "Average order", f"R$ {k.avg_order_value_brl:.2f}"),
          ("group", "Customers", f"{k.customers:,.0f}"))
    trend()
    left, right = st.columns([3, 2])
    with left:
        categories(5)
    with right:
        payments()


def sales():
    trend(True)
    categories(10)
    left, right = st.columns([2, 3])
    with left:
        pay = payments()
    with right:
        st.subheader("Payment details")
        table(pay, dict(payment_type="Method", orders="Orders", value_share_pct="Value share",
                        avg_payment_brl="Avg. R$", avg_installments="Avg. installments"), "Value share")
    st.subheader("Credit card installments")
    table(load("installments"), dict(installments="Installments", orders="Orders",
          share_pct="Order share", median_order_value_brl="Median order (R$)"), "Order share")


def customers():
    cards(("group", "Customers", f"{rep.customers:,.0f}"),
          ("repeat", "Repeat buyers", f"{rep.repeat_customers:,.0f}"),
          ("percent", "Repeat rate", f"{rep.repeat_pct:.1f}%"),
          ("payments", "Repeat buyer revenue share", f"{rep.repeat_revenue_pct}%"))
    co = load("cohort_retention")
    co.cohort = pd.to_datetime(co.cohort)
    end = pd.Timestamp(load("monthly_trend").purchase_month.max()).to_period("M")
    co = co[co.cohort.dt.to_period("M") + co.months_later <= end]
    matrix = co.pivot(index="cohort", columns="months_later", values="retention_pct")
    matrix.index = matrix.index.strftime("%b %Y")
    matrix.columns = [f"Month {n}" for n in matrix.columns]
    with st.container(border=True, key="panel_retention"):
        st.subheader("Return rate by first purchase month")
        st.caption("Each row shows the percentage of new buyers who ordered again in each later month. Blank cells fall outside the study period.")
        fig = px.imshow(matrix, text_auto=".2f", aspect="auto", color_continuous_scale="Blues")
        fig.update_layout(coloraxis_colorbar_ticksuffix="%")
        chart(fig, 610)


def by_state(df, field):
    states = st.multiselect("Filter by state", sorted(df[field].unique()), placeholder="All states")
    return df[df[field].isin(states)] if states else df


def delivery():
    reviews = load("late_vs_reviews")
    reviews.delivery = reviews.delivery.str[3:].str.capitalize()
    cards(("local_shipping", "Late orders", f"{k.late_pct}%"),
          ("star", "Average review", f"{k.avg_review} / 5"),
          ("schedule", "On time", f"{100-k.late_pct:.1f}%"))
    with st.container(border=True, key="panel_delivery"):
        st.subheader("One- and two-star reviews by delivery timing")
        fig = px.bar(reviews, x="delivery", y="bad_review_pct", text="bad_review_pct",
                     custom_data=["orders", "avg_review"])
        fig.update_traces(marker_color=[TEAL, "#92B8FF", BLUE, "#173F98"],
                          texttemplate="%{text}%", hovertemplate="%{x}<br>%{y}% low ratings<br>%{customdata[0]:,} reviews · %{customdata[1]} stars<extra></extra>")
        chart(fig)
    st.subheader("Delivery by customer state")
    table(by_state(load("delivery_by_state"), "customer_state"),
          dict(customer_state="State", orders="Orders", median_delivery_days="Median days",
               late_pct="Late share", freight_pct_of_price="Freight / price (%)"), "Late share")


def sellers():
    cards(("storefront", "Sellers", f"{spread.sellers:,.0f}"),
          ("local_shipping", "Late orders from the top 5% by late count",
           f"{spread.top5pct_sellers_share_of_late_orders}%"))
    st.subheader("20 lowest-rated sellers")
    st.caption("Includes sellers with at least 50 delivered orders. Review decile 1 is the lowest.")
    df = by_state(load("sellers"), "seller_state")
    fig = px.scatter(df, x="late_pct", y="avg_review", size="orders", hover_name="seller_id",
                     hover_data=["seller_state"], color_discrete_sequence=[BLUE],
                     labels=dict(avg_review="Average stars", late_pct="Late (%)", orders="Orders", seller_state="State"))
    with st.container(border=True, key="panel_sellers"):
        st.caption("Late delivery rate vs. average review score · Larger circles indicate more orders")
        fig.update_xaxes(ticksuffix="%")
        fig.update_yaxes(ticksuffix=" ★")
        chart(fig)
    table(df, dict(seller_id="Seller", seller_state="State", orders="Orders", late_pct="Late share",
                   avg_review="Average stars", review_decile="Review decile"), "Late share")


def insights():
    reviews = load("late_vs_reviews")
    for index, (title, finding, action) in enumerate([
        ("Delivery reliability", f"Low ratings rise from {reviews.iloc[0].bad_review_pct}% for on-time orders to {reviews.iloc[-1].bad_review_pct}% for orders more than a week late.",
         "Test earlier delivery warnings and track low ratings for delayed orders."),
        ("Seller support", f"The 5% of sellers with the most late deliveries account for {spread.top5pct_sellers_share_of_late_orders}% of late orders.",
         "Review dispatch times with these sellers and compare late rates at similar order volumes."),
        ("Repeat purchases", f"Repeat buyers represent {rep.repeat_pct}% of customers and generate {rep.repeat_revenue_pct}% of revenue.",
         "Test a follow-up offer and compare second purchases within 60 days against a control group.")]):
        with st.container(border=True, key="panel_insights_" + str(index)):
            st.subheader(title)
            st.write(finding)
            st.markdown(f"**Suggested next step**  ·  {action}")


views = {
    "Overview": ("dashboard", overview),
    "Sales analytics": ("monitoring", sales),
    "Customer insights": ("group", customers),
    "Delivery analytics": ("local_shipping", delivery),
    "Seller performance": ("storefront", sellers),
    "Business insights": ("lightbulb", insights),
}
with st.sidebar:
    st.html('<div class="brand"><span>◈</span> olist</div>')
    st.caption("MARKETPLACE ANALYTICS")
    selected = st.radio("Navigation", list(views), label_visibility="collapsed",
                        format_func=lambda name: f":material/{views[name][0]}:  {name}")
    st.divider()
    st.caption("BRAZIL  /  BRL")
    st.write("Jan 2017 – Aug 2018")
    st.markdown("[View SQL on GitHub](https://github.com/Swastiswain/oliest_ecommerce_analysis/tree/main/sql)")
st.html('<div class="eyebrow">OLIST &nbsp; / &nbsp; BRAZIL &nbsp; · &nbsp; JAN 2017 – AUG 2018</div>')
st.title(selected)
views[selected][1]()
st.caption("Source · Olist Brazilian E-commerce Public Dataset · Delivered orders")
