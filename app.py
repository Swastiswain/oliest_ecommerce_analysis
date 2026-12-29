"""Interactive dashboard of the analysis results.

Run locally:  python -m streamlit run app.py
It reads the small CSV files in results/, so it also runs on Streamlit Community Cloud
without the raw data. Rebuild those files with:  python scripts/run_analysis.py
"""
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

R = Path(__file__).parent / "results"
BLUE, GREY, RED = "#2563eb", "#9ca3af", "#dc2626"
st.set_page_config(page_title="Olist E-commerce Analysis", layout="wide")


@st.cache_data
def load(name):
    return pd.read_csv(R / f"{name}.csv")


k = load("kpis").iloc[0]
rep = load("repeat_customers").iloc[0]

st.title("Olist E-commerce Analysis")
st.caption("96,203 delivered orders from a Brazilian marketplace, January 2017 to August 2018. "
           "All amounts in Brazilian reais (BRL). Queries written in SQL with DuckDB.")

c = st.columns(5)
c[0].metric("Revenue", f"R$ {k.revenue_brl / 1e6:.1f}M")
c[1].metric("Orders", f"{int(k.orders):,}")
c[2].metric("Average order", f"R$ {k.avg_order_value_brl:.0f}")
c[3].metric("Delivered late", f"{k.late_pct:.1f}%")
c[4].metric("Customers who return", f"{rep.repeat_pct:.1f}%")

sales, delivery, customers, sellers = st.tabs(["Sales", "Delivery and reviews", "Customers", "Sellers"])

with sales:
    m = load("monthly_trend"); m["purchase_month"] = pd.to_datetime(m["purchase_month"])
    metric = st.radio("Show", ["revenue_brl", "orders"], horizontal=True,
                      format_func=lambda x: "Revenue (BRL)" if x == "revenue_brl" else "Orders")
    fig = px.line(m, x="purchase_month", y=metric, markers=True, color_discrete_sequence=[BLUE],
                  labels={"purchase_month": "", metric: ""})
    fig.update_yaxes(rangemode="tozero")
    st.subheader("Growth through 2017, flat in 2018; November 2017 (Black Friday) is the peak")
    st.plotly_chart(fig, use_container_width=True)

    left, right = st.columns(2)
    cat = load("categories").head(10).iloc[::-1]
    fig = px.bar(cat, x="revenue_brl", y="category", orientation="h", text="revenue_share_pct",
                 color_discrete_sequence=[GREY], labels={"revenue_brl": "Revenue (BRL)", "category": ""})
    fig.update_traces(texttemplate="%{text}%", textposition="outside", cliponaxis=False)
    left.subheader("Top 10 categories hold 62.5% of revenue")
    left.plotly_chart(fig, use_container_width=True)

    pay = load("payments")
    right.subheader("Credit cards carry 78.5% of payment value")
    right.dataframe(pay.rename(columns={"payment_type": "Method", "orders": "Orders", "value_share_pct": "Value share %",
                                        "avg_payment_brl": "Average payment (BRL)", "avg_installments": "Average instalments"}),
                    hide_index=True, use_container_width=True)
    inst = load("installments")
    right.caption("Card orders by number of instalments: bigger orders are spread over more months")
    right.dataframe(inst.rename(columns={"installments": "Instalments", "orders": "Orders", "share_pct": "Share %",
                                         "median_order_value_brl": "Median order (BRL)"}),
                    hide_index=True, use_container_width=True)

with delivery:
    lr = load("late_vs_reviews"); lr["delivery"] = lr["delivery"].str[3:]
    fig = px.bar(lr, x="delivery", y="bad_review_pct", text="bad_review_pct",
                 color=lr["delivery"].eq("on time").map({True: "on time", False: "late"}),
                 color_discrete_map={"on time": BLUE, "late": RED},
                 labels={"delivery": "", "bad_review_pct": "Orders with a 1-2 star review (%)", "color": ""})
    fig.update_traces(texttemplate="%{text:.0f}%", textposition="outside")
    st.subheader("A late order is 3.5 to 8.6 times as likely to get a bad review")
    st.plotly_chart(fig, use_container_width=True)

    stt = load("delivery_by_state")
    st.subheader("North-east states wait longest and are late most often")
    st.dataframe(stt.rename(columns={"customer_state": "State", "orders": "Orders", "median_delivery_days": "Median days",
                                     "late_pct": "Late %", "freight_pct_of_price": "Freight as % of price"}),
                 hide_index=True, use_container_width=True)

with customers:
    st.subheader(f"Only {rep.repeat_pct:.1f}% of customers ever order a second time")
    st.write(f"{int(rep.customers):,} customers, of whom {int(rep.repeat_customers):,} came back. "
             f"Returning customers bring {rep.repeat_revenue_pct:.1f}% of revenue.")
    co = load("cohort_retention"); co["cohort"] = pd.to_datetime(co["cohort"])
    seen = co.apply(lambda r: r["cohort"] + pd.DateOffset(months=int(r["months_later"])), axis=1)
    co = co[seen <= pd.Timestamp("2018-08-01")]          # later months are not in the data yet
    pv = co.pivot(index="cohort", columns="months_later", values="retention_pct")
    pv.index = pv.index.strftime("%b %Y")
    fig = px.imshow(pv, text_auto=".1f", color_continuous_scale="Blues", aspect="auto",
                    labels={"x": "Months after first order", "y": "First order month", "color": "% ordering again"})
    st.caption("Share of each month's new customers who ordered again 1 to 6 months later. Blank = not yet observable.")
    st.plotly_chart(fig, use_container_width=True)

with sellers:
    sp = load("seller_spread").iloc[0]
    st.subheader(f"5% of sellers account for {sp.top5pct_sellers_share_of_late_orders:.0f}% of late orders")
    st.write("Sellers with at least 50 delivered orders and the lowest average reviews:")
    st.dataframe(load("sellers").rename(columns={"seller_id": "Seller", "seller_state": "State", "orders": "Orders",
                                                  "late_pct": "Late %", "avg_review": "Average review",
                                                  "review_decile": "Review decile (1 = worst)"}),
                 hide_index=True, use_container_width=True)

st.divider()
st.caption("Data: Olist Brazilian E-commerce Public Dataset. Code and SQL on GitHub.")
