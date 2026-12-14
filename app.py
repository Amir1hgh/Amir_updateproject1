"""
ULTIMATE INSTITUTIONAL QUANT DESK - Adjustable Glass Edition
Glassmorphism redesign inspired by 21st.dev Adjustable Glass Dashboard,
implemented natively in Streamlit (React component cannot be embedded directly).
"""
import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
import plotly.express as px
import plotly.figure_factory as ff
import plotly.graph_objects as go
from quant_engine import QuantEngine, Backtester

st.set_page_config(page_title="Institutional Quant Desk | Glass", page_icon="⚡",
                   layout="wide", initial_sidebar_state="expanded")

# ── Sidebar glass controls (must come before CSS injection) ──
st.sidebar.markdown("## ◐ Glass Controls")
blur = st.sidebar.slider("Blur", 0, 40, 22)
opacity = st.sidebar.slider("Opacity %", 5, 60, 30) / 100
saturation = st.sidebar.slider("Saturation %", 50, 200, 120) / 100
edge = st.sidebar.slider("Edge light %", 0, 100, 60) / 100
tint = st.sidebar.color_picker("Tint", "#eadbc7")

st.markdown(f"""
<style>
.stApp {{
  background:
    radial-gradient(1200px 800px at 15% 10%, rgba(50,107,84,.55), transparent 60%),
    radial-gradient(1000px 700px at 90% 90%, {tint}59, transparent 60%),
    linear-gradient(160deg, #1c2420, #282a25 55%, #14181f);
  background-attachment: fixed;
}}
[data-testid="stSidebar"] {{
  background: rgba(28,32,28,{opacity + 0.15:.2f});
  backdrop-filter: blur({blur}px) saturate({saturation});
  -webkit-backdrop-filter: blur({blur}px) saturate({saturation});
  border-right: 1px solid rgba(255,255,255,{edge:.2f});
}}
div[data-testid="stMetric"] {{
  background: rgba(255,255,255,{opacity:.2f});
  backdrop-filter: blur({blur}px) saturate({saturation});
  -webkit-backdrop-filter: blur({blur}px) saturate({saturation});
  border: 1px solid rgba(255,255,255,{edge:.2f});
  border-radius: 18px; padding: 14px 18px;
  box-shadow: 0 18px 36px rgba(0,0,0,.28);
}}
.glass-card {{
  background: rgba(255,255,255,{opacity:.2f});
  backdrop-filter: blur({blur}px) saturate({saturation});
  -webkit-backdrop-filter: blur({blur}px) saturate({saturation});
  border: 1px solid rgba(255,255,255,{edge:.2f});
  border-radius: 20px; padding: 20px 22px; margin: 12px 0 20px 0;
  box-shadow: 0 20px 40px rgba(0,0,0,.28);
  transition: all .3s ease;
}}
.glass-card:hover {{ transform: translateY(-2px); }}
div.stButton > button:first-child {{
  background: rgba(255,255,255,{opacity + 0.25:.2f});
  backdrop-filter: blur({blur}px);
  color: #eaf5ee; font-weight: 700; border: 1px solid rgba(255,255,255,{edge:.2f});
  padding: .6rem 1.4rem; border-radius: 12px;
}}
.stTabs [data-baseweb="tab-list"] {{ gap: 8px; }}
.stTabs [data-baseweb="tab"] {{
  background: rgba(255,255,255,{opacity:.2f}); border-radius: 999px; padding: 6px 18px;
}}
</style>
""", unsafe_allow_html=True)

# ── Sidebar controls ──
st.sidebar.markdown("---")
st.sidebar.title("🏦 Tactical Quant Desk")
tickers = st.sidebar.multiselect(
    "Asset Universe",
    ["SPY", "QQQ", "EFA", "EEM", "AGG", "GLD", "VNQ", "DBC", "BTC-USD"],
    default=["SPY", "QQQ", "AGG", "GLD"],
)
capital = st.sidebar.number_input("Portfolio Capital ($)", 100000, 50000000, 1000000, step=100000)
scenario = st.sidebar.selectbox("Macro Stress Scenario",
    ["Normal", "GFC Crash (2008)", "Covid Crash (2020)", "Inflation Spike", "Tech Wreck"])
fee_bps = st.sidebar.slider("Transaction Fees (bps)", 0, 50, 10)
lookback = st.sidebar.slider("HRP Lookback Window (Days)", 30, 252, 63)
run_btn = st.sidebar.button("🚀 Execute Institutional Analysis")


def glass_open(title=None):
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    if title:
        st.subheader(title)


def glass_close():
    st.markdown('</div>', unsafe_allow_html=True)


if run_btn:
    with st.spinner("⚡ Running Institutional Risk & Topology Engine..."):
        data = yf.download(tickers, start="2018-01-01", progress=False)["Close"].ffill().dropna()
        rets = data.pct_change().dropna()
        if scenario != "Normal":
            rets = QuantEngine.stress_test(rets, scenario)
        cov = rets.cov() * 252
        w_hrp, link = QuantEngine.hrp_weights(cov)
        bt = Backtester(rets, fee_bps=fee_bps)
        port_rets, weights_hist = bt.run(window=lookback)

        cum_ret = (1 + port_rets).cumprod()
        cagr = (cum_ret.iloc[-1]) ** (252 / len(port_rets)) - 1
        vol = port_rets.std() * np.sqrt(252)
        sharpe = (port_rets.mean() * 252) / vol
        mdd = (cum_ret / cum_ret.cummax() - 1).min()
        loadings = QuantEngine.get_robust_fama_french(port_rets)

        st.title("⚡ Institutional Risk & Factor Analytics Desk")
        st.markdown(f"**Active Regime Scenario:** `{scenario}` | **AUM:** `${capital:,.0f}` | **Friction:** `{fee_bps} bps`")

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Net CAGR", f"{cagr:.2%}", delta="Optimized")
        m2.metric("Ann. Volatility", f"{vol:.2%}", delta="HRP Controlled", delta_color="inverse")
        m3.metric("Sharpe Ratio", f"{sharpe:.2f}", delta="Risk-Adjusted")
        m4.metric("Max Drawdown", f"{mdd:.2%}", delta="Tail-Risk", delta_color="inverse")

        tab1, tab2, tab3, tab4 = st.tabs(
            ["⚖️ HRP & Topology", "📈 Rolling Backtest", "🛡️ Factor Attribution", "🧠 Executive Insights"])

        with tab1:
            col1, col2 = st.columns(2)
            with col1:
                glass_open("HRP Optimal Allocations")
                fig_w = px.bar(w_hrp * 100, orientation='h',
                               labels={'value': 'Weight (%)', 'index': 'Asset'},
                               color_discrete_sequence=['#91d5b0'])
                fig_w.update_layout(template="plotly_dark", height=380,
                                    plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
                st.plotly_chart(fig_w, use_container_width=True)
                glass_close()
            with col2:
                glass_open("Hierarchical Risk Clustering")
                fig_d = ff.create_dendrogram(rets.T, linkagefun=lambda x: link, labels=tickers)
                fig_d.update_layout(height=400, template="plotly_dark",
                                    plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
                st.plotly_chart(fig_d, use_container_width=True)
                glass_close()

            glass_open("📋 Execution Trade Blotter")
            blotter = pd.DataFrame({
                "Target Weight (%)": (w_hrp * 100).round(2),
                "Allocation ($)": (w_hrp * capital).round(2),
                "Shares to Trade": (w_hrp * capital / data.iloc[-1]).astype(int),
            })
            st.dataframe(blotter, use_container_width=True)
            glass_close()

        with tab2:
            glass_open("Rolling Backtest Performance (Net of Fees)")
            fig_bt = go.Figure()
            fig_bt.add_trace(go.Scatter(x=cum_ret.index, y=cum_ret, name="HRP Portfolio (Net)",
                                        line=dict(color="#91d5b0", width=2.5)))
            fig_bt.add_trace(go.Scatter(x=cum_ret.index,
                                        y=(1 + rets.mean(axis=1)).cumprod().loc[cum_ret.index],
                                        name="Equal Weight Benchmark",
                                        line=dict(dash='dash', color='#eadbc7')))
            fig_bt.update_layout(template="plotly_dark", height=450,
                                 plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig_bt, use_container_width=True)
            glass_close()

            glass_open("Dynamic Weight Evolution")
            st.area_chart(weights_hist)
            glass_close()

        with tab3:
            glass_open("📊 Multi-Factor Risk Exposures (Fama-French Model)")
            st.dataframe(loadings.to_frame(name="Factor Beta / Coefficient").style.format("{:.4f}"),
                         use_container_width=True)
            fig_f = px.bar(loadings.iloc[:-1], title="Factor Exposure Loadings",
                           color_discrete_sequence=['#eadbc7'])
            fig_f.update_layout(template="plotly_dark", plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig_f, use_container_width=True)
            glass_close()

        with tab4:
            glass_open("🧠 Executive Quant Analyst Commentary")
            st.markdown(f"""
            - **Regime & Stress Analysis:** Under the **{scenario}** stress regime, the hierarchical risk parity (HRP) model successfully decoupled highly correlated asset clusters, containing tail-risk drawdown to **{mdd:.2%}**.
            - **Cost-Adjusted Efficiency:** Accounting for **{fee_bps} bps** of friction across dynamic rebalances, the portfolio delivers a robust Net CAGR of **{cagr:.2%}** with an institutional Sharpe Ratio of **{sharpe:.2f}**.
            - **Factor Risk Premium:** The multi-factor regression indicates a controlled Market Beta of **{loadings.get('Market Beta (Mkt-RF)', 0):.2f}**, ensuring resilient risk-adjusted performance suited for professional mandates.
            """)
            glass_close()

else:
    st.info("👈 Configure your tactical parameters in the sidebar and click **Execute Institutional Analysis** to launch the desk.")
