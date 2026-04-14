
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import os

st.set_page_config(
    page_title="SME Credit SaaS",
    page_icon="🏦",
    layout="wide"
)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
.metric-card {
    background: #0d1117;
    border: 1px solid #1e2d3d;
    border-radius: 12px;
    padding: 1rem 1.25rem;
}
</style>
""", unsafe_allow_html=True)

st.title("SME Credit Risk Platform")
st.caption("Transaction-Based Credit Scoring · Early Warning System · Loan Decisioning")

# ── Load data ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    scored = pd.read_csv("data/scored_portfolio.csv")
    warn   = pd.read_csv("data/early_warnings.csv")
    feat   = pd.read_csv("data/features.csv")
    return scored, warn, feat

try:
    scored_df, warn_df, feat_df = load_data()
except FileNotFoundError:
    st.error("Run the Jupyter notebook first to generate data files.")
    st.stop()

# ── Navigation ────────────────────────────────────────────────────────────────
page = st.sidebar.radio(
    "Navigation",
    ["Portfolio Overview", "SME Deep Dive",
     "Loan Decisioning", "Early Warning Monitor",
     "Score Analytics"]
)

# ── Sidebar filters ───────────────────────────────────────────────────────────
st.sidebar.header("Filters")
sector_f = st.sidebar.multiselect(
    "Sector", scored_df["sector"].unique(),
    default=scored_df["sector"].unique()
)
tier_f = st.sidebar.multiselect(
    "Risk Tier", ["GREEN", "AMBER", "RED"],
    default=["GREEN", "AMBER", "RED"]
)

filtered = scored_df[
    scored_df["sector"].isin(sector_f) &
    scored_df["risk_tier"].isin(tier_f)
]

# ════════════════════════════════════════════════════════════════════════════
# PAGE 1: PORTFOLIO OVERVIEW
# ════════════════════════════════════════════════════════════════════════════
if page == "Portfolio Overview":
    st.subheader("Portfolio Overview")

    m1, m2, m3, m4, m5, m6 = st.columns(6)
    m1.metric("Total SMEs",       len(filtered))
    m2.metric("Green Tier",
              len(filtered[filtered["risk_tier"]=="GREEN"]),
              f"{len(filtered[filtered['risk_tier']=='GREEN'])/len(filtered)*100:.0f}%")
    m3.metric("Amber Tier",
              len(filtered[filtered["risk_tier"]=="AMBER"]),
              f"{len(filtered[filtered['risk_tier']=='AMBER'])/len(filtered)*100:.0f}%")
    m4.metric("Red Tier",
              len(filtered[filtered["risk_tier"]=="RED"]),
              f"{len(filtered[filtered['risk_tier']=='RED'])/len(filtered)*100:.0f}%")
    m5.metric("Avg Credit Score", f"{filtered['credit_score'].mean():.1f}")
    m6.metric("Approve Rate",
              f"{len(filtered[filtered['decision']=='APPROVE'])/len(filtered)*100:.0f}%")

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        # Credit score distribution
        fig = px.histogram(
            filtered, x="credit_score", color="risk_tier",
            color_discrete_map={
                "GREEN": "#22c55e",
                "AMBER": "#f59e0b",
                "RED":   "#ef4444"
            },
            title="Credit Score Distribution",
            template="plotly_dark", height=350,
            labels={"credit_score": "Credit Score (0-100)"}
        )
        fig.add_vline(x=70, line_dash="dash",
                      line_color="white", opacity=0.5,
                      annotation_text="Green threshold")
        fig.add_vline(x=50, line_dash="dash",
                      line_color="white", opacity=0.5,
                      annotation_text="Amber threshold")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Risk tier by sector
        sector_risk = filtered.groupby(
            ["sector", "risk_tier"]
        ).size().reset_index(name="count")

        fig2 = px.bar(
            sector_risk, x="sector", y="count",
            color="risk_tier",
            color_discrete_map={
                "GREEN": "#22c55e",
                "AMBER": "#f59e0b",
                "RED":   "#ef4444"
            },
            title="Risk Tier by Sector",
            template="plotly_dark", height=350,
            barmode="stack"
        )
        fig2.update_layout(xaxis_tickangle=30)
        st.plotly_chart(fig2, use_container_width=True)

    # Score components comparison
    st.subheader("Score Components by Risk Tier")
    comp_data = filtered.groupby("risk_tier")[
        ["financial_score", "cashflow_score", "behaviour_score"]
    ].mean().reset_index()

    fig3 = go.Figure()
    for col, color, label in [
        ("financial_score",  "#3b82f6", "Financial"),
        ("cashflow_score",   "#22c55e", "Cash Flow"),
        ("behaviour_score",  "#f59e0b", "Behavioural")
    ]:
        fig3.add_bar(
            x=comp_data["risk_tier"],
            y=comp_data[col],
            name=label,
            marker_color=color
        )

    fig3.update_layout(
        template="plotly_dark", height=350,
        barmode="group",
        yaxis_title="Average Score",
        title="Average Component Scores by Tier"
    )
    st.plotly_chart(fig3, use_container_width=True)

    # Portfolio table
    st.subheader("Portfolio Table")
    display_cols = [
        "sme_id", "business_name", "sector", "loan_ask_L",
        "credit_score", "risk_tier", "decision",
        "sanctioned_L", "rate"
    ]
    st.dataframe(
        filtered[display_cols]
        .sort_values("credit_score", ascending=False)
        .style.applymap(
            lambda v: (
                "background-color:#14532d;color:white" if v=="GREEN" else
                "background-color:#854d0e;color:white" if v=="AMBER" else
                "background-color:#7f1d1d;color:white" if v=="RED" else ""
            ),
            subset=["risk_tier"]
        ),
        hide_index=True,
        use_container_width=True
    )

# ════════════════════════════════════════════════════════════════════════════
# PAGE 2: SME DEEP DIVE
# ════════════════════════════════════════════════════════════════════════════
elif page == "SME Deep Dive":
    st.subheader("SME Deep Dive")

    sme_options = filtered["sme_id"].tolist()
    selected_id = st.selectbox(
        "Select SME",
        sme_options,
        format_func=lambda x: f"SME {x:04d} — {filtered[filtered['sme_id']==x]['sector'].iloc[0]}"
    )

    row = filtered[filtered["sme_id"] == selected_id].iloc[0]

    # Header metrics
    tier_colors = {"GREEN": "#22c55e", "AMBER": "#f59e0b", "RED": "#ef4444"}
    tier_color  = tier_colors.get(row["risk_tier"], "white")

    st.markdown(f"""
    <div style='background:#0d1117;border:1px solid {tier_color};
                border-radius:12px;padding:1.5rem;margin-bottom:1rem'>
        <h3 style='color:{tier_color};margin:0'>
            {row['business_name']} — {row['risk_tier']} TIER
        </h3>
        <p style='color:#8ba3be;margin:0.5rem 0 0'>
            {row['sector']} · {row['state']} ·
            Credit Score: {row['credit_score']:.1f}/100
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Score gauges
    c1, c2, c3, c4 = st.columns(4)

    def score_gauge(score, title, col):
        color = (
            "#22c55e" if score >= 70 else
            "#f59e0b" if score >= 50 else
            "#ef4444"
        )
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=score,
            title=dict(text=title, font=dict(size=12)),
            gauge=dict(
                axis=dict(range=[0, 100]),
                bar=dict(color=color),
                steps=[
                    dict(range=[0, 50],  color="#450a0a"),
                    dict(range=[50, 70], color="#854d0e"),
                    dict(range=[70, 100],color="#14532d"),
                ],
                threshold=dict(
                    line=dict(color="white", width=2),
                    thickness=0.75, value=score
                )
            ),
            number=dict(font=dict(color=color))
        ))
        fig.update_layout(
            template="plotly_dark", height=220,
            margin=dict(t=30, b=0, l=20, r=20)
        )
        col.plotly_chart(fig, use_container_width=True)

    score_gauge(row["credit_score"],    "Composite Score", c1)
    score_gauge(row["financial_score"], "Financial",        c2)
    score_gauge(row["cashflow_score"],  "Cash Flow",        c3)
    score_gauge(row["behaviour_score"], "Behavioural",      c4)

    # Key features table
    st.subheader("Key Credit Factors")

    feat_row = feat_df[feat_df["sme_id"] == selected_id]
    if not feat_row.empty:
        fr = feat_row.iloc[0]
        factors = {
            "Monthly Inflow (₹L)":    f"{fr['avg_monthly_inflow']:.1f}",
            "Cash Flow Trend":         f"{fr['cash_flow_trend']:+.3f}",
            "Negative Day %":          f"{fr['negative_day_pct']*100:.1f}%",
            "Salary Pay Rate":         f"{fr['salary_pay_rate']*100:.0f}%",
            "GST Compliance":          f"{fr['gst_compliance']*100:.0f}%",
            "EMI Coverage":            f"{fr['emi_coverage']:.2f}x",
            "Revenue CoV":             f"{fr['revenue_cov']:.3f}",
            "Stress Days (12M)":       f"{fr['stress_days']}",
            "Revenue Trend":           f"{fr['revenue_trend']:+.3f}",
            "Payment Regularity":      f"{fr['payment_regularity']:.3f}",
        }
        factors_df = pd.DataFrame(
            factors.items(), columns=["Factor", "Value"]
        )
        st.dataframe(factors_df, hide_index=True,
                     use_container_width=True)

    # Loan recommendation
    st.subheader("Loan Recommendation")
    dec_colors = {
        "APPROVE": "#22c55e", "CONDITIONAL": "#f59e0b",
        "REFER": "#f59e0b", "DECLINE": "#ef4444"
    }
    d_color = dec_colors.get(row["decision"], "white")

    d1, d2, d3, d4 = st.columns(4)
    d1.metric("Decision",       row["decision"])
    d2.metric("Sanctioned (₹L)", f"{row['sanctioned_L']:.0f}")
    d3.metric("Interest Rate",  row["rate"])
    d4.metric("Tenure",         row["tenure"])

# ════════════════════════════════════════════════════════════════════════════
# PAGE 3: LOAN DECISIONING
# ════════════════════════════════════════════════════════════════════════════
elif page == "Loan Decisioning":
    st.subheader("Loan Decisioning Queue")

    dec_summary = filtered.groupby("decision").agg(
        count=("sme_id", "count"),
        avg_score=("credit_score", "mean"),
        total_ask=("loan_ask_L", "sum"),
        total_sanctioned=("sanctioned_L", "sum")
    ).reset_index()

    c1, c2, c3, c4 = st.columns(4)
    for col, dec in zip([c1, c2, c3, c4],
                        ["APPROVE", "CONDITIONAL", "REFER", "DECLINE"]):
        row = dec_summary[dec_summary["decision"] == dec]
        if not row.empty:
            col.metric(
                dec,
                f"{row['count'].iloc[0]} SMEs",
                f"₹{row['total_sanctioned'].iloc[0]:.0f}L sanctioned"
            )

    # Decision funnel
    fig = px.funnel(
        dec_summary,
        x="total_ask", y="decision",
        color="decision",
        color_discrete_map={
            "APPROVE":     "#22c55e",
            "CONDITIONAL": "#f59e0b",
            "REFER":       "#fb923c",
            "DECLINE":     "#ef4444"
        },
        title="Loan Decisioning Funnel (₹L)",
        template="plotly_dark"
    )
    st.plotly_chart(fig, use_container_width=True)

    # Detailed table
    st.dataframe(
        filtered[[
            "sme_id", "business_name", "sector",
            "credit_score", "risk_tier", "loan_ask_L",
            "decision", "sanctioned_L", "rate", "tenure"
        ]].sort_values("credit_score", ascending=False),
        hide_index=True, use_container_width=True
    )

# ════════════════════════════════════════════════════════════════════════════
# PAGE 4: EARLY WARNING MONITOR
# ════════════════════════════════════════════════════════════════════════════
elif page == "Early Warning Monitor":
    st.subheader("Early Warning Monitor")

    alert_counts = warn_df["alert_level"].value_counts()

    a1, a2, a3 = st.columns(3)
    a1.metric("HIGH alerts",
              alert_counts.get("HIGH", 0),
              delta="Immediate review required",
              delta_color="inverse")
    a2.metric("MEDIUM alerts",
              alert_counts.get("MEDIUM", 0),
              delta="Monitor closely",
              delta_color="off")
    a3.metric("CLEAR",
              alert_counts.get("CLEAR", 0),
              delta="No action needed",
              delta_color="normal")

    st.divider()

    for level, color in [("HIGH", "#ef4444"),
                          ("MEDIUM", "#f59e0b")]:
        alerts = warn_df[warn_df["alert_level"] == level]
        if alerts.empty:
            continue

        st.markdown(f"**{level} ALERTS ({len(alerts)})**")
        st.dataframe(
            alerts[[
                "sme_id", "base_score",
                "inflow_change", "salary_paid",
                "gst_paid", "stress_days_30d", "flags"
            ]].sort_values("inflow_change"),
            hide_index=True,
            use_container_width=True
        )

# ════════════════════════════════════════════════════════════════════════════
# PAGE 5: SCORE ANALYTICS
# ════════════════════════════════════════════════════════════════════════════
elif page == "Score Analytics":
    st.subheader("Score Analytics")

    # Score vs default rate
    scored_with_default = filtered.copy()
    if "defaulted" in scored_with_default.columns:
        bins = [0, 30, 40, 50, 60, 70, 80, 90, 100]
        scored_with_default["score_band"] = pd.cut(
            scored_with_default["credit_score"],
            bins=bins,
            labels=["0-30","30-40","40-50","50-60",
                    "60-70","70-80","80-90","90-100"]
        )
        band_stats = scored_with_default.groupby("score_band").agg(
            count=("sme_id", "count"),
            default_rate=("defaulted", "mean")
        ).reset_index()

        fig = go.Figure()
        fig.add_bar(
            x=band_stats["score_band"].astype(str),
            y=band_stats["default_rate"] * 100,
            marker_color="#ef4444",
            name="Default Rate %",
            text=[f"{v*100:.1f}%" for v in band_stats["default_rate"]],
            textposition="outside"
        )
        fig.update_layout(
            template="plotly_dark", height=380,
            title="Default Rate by Credit Score Band",
            xaxis_title="Credit Score Band",
            yaxis_title="Default Rate (%)"
        )
        st.plotly_chart(fig, use_container_width=True)

    # Feature correlation with score
    feat_cols = [
        "salary_pay_rate", "gst_compliance",
        "cash_flow_trend", "negative_day_pct",
        "revenue_trend", "emi_coverage"
    ]
    available = [c for c in feat_cols if c in filtered.columns]
    if available:
        corr = filtered[available + ["credit_score"]].corr()["credit_score"].drop("credit_score")
        corr_df = corr.sort_values().reset_index()
        corr_df.columns = ["Feature", "Correlation"]

        fig2 = go.Figure(go.Bar(
            x=corr_df["Correlation"],
            y=corr_df["Feature"],
            orientation="h",
            marker_color=[
                "#22c55e" if v > 0 else "#ef4444"
                for v in corr_df["Correlation"]
            ]
        ))
        fig2.add_vline(x=0, line_color="white", line_width=0.5)
        fig2.update_layout(
            template="plotly_dark", height=380,
            title="Feature Correlation with Credit Score",
            xaxis_title="Pearson Correlation"
        )
        st.plotly_chart(fig2, use_container_width=True)

# ── Export ────────────────────────────────────────────────────────────────────
st.sidebar.divider()
csv = filtered.to_csv(index=False)
st.sidebar.download_button(
    "Download Portfolio CSV",
    csv, "sme_portfolio.csv", "text/csv"
)
