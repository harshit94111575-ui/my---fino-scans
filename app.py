import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(page_title="VolumeLens Pro F&O Board", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
    .stApp { background-color: #0b0f14; color: #e2e8f0; }
    .block-container { padding-top: 1rem; padding-bottom: 1rem; max-width: 98%; }
    .top-card { background: #111822; border: 1px solid #1e293b; border-radius: 8px; padding: 12px; border-left: 4px solid #10b981; }
    .top-card-red { border-left: 4px solid #ef4444; }
    .stock-card-green { background: rgba(16, 185, 129, 0.12); border: 1px solid rgba(16, 185, 129, 0.4); border-radius: 6px; padding: 10px; margin-bottom: 8px; }
    .stock-card-red { background: rgba(239, 68, 68, 0.12); border: 1px solid rgba(239, 68, 68, 0.4); border-radius: 6px; padding: 10px; margin-bottom: 8px; }
    .badge-bos { background: rgba(16, 185, 129, 0.2); color: #34d399; padding: 2px 6px; border-radius: 4px; font-size: 11px; font-weight: bold; }
    .badge-choch { background: rgba(239, 68, 68, 0.2); color: #f87171; padding: 2px 6px; border-radius: 4px; font-size: 11px; font-weight: bold; }
    .sector-row { background: #111822; padding: 6px 10px; border-radius: 5px; margin-bottom: 5px; border: 1px solid #1e293b; display: flex; justify-content: space-between; font-size: 13px; }
</style>
""", unsafe_allow_html=True)

fno_universe = [
    ("BHARTIARTL", "BHARTIARTL.NS", "TELECOM"), ("HINDPETRO", "HINDPETRO.NS", "OIL & GAS"),
    ("MARUTI", "MARUTI.NS", "AUTO"), ("INDUSINDBK", "INDUSINDBK.NS", "BANK"),
    ("HINDALCO", "HINDALCO.NS", "METALS"), ("ICICIBANK", "ICICIBANK.NS", "BANK"),
    ("GAIL", "GAIL.NS", "OIL & GAS"), ("RELIANCE", "RELIANCE.NS", "OIL & GAS"),
    ("BAJAJFINSV", "BAJAJFINSV.NS", "FINANCE"), ("LUPIN", "LUPIN.NS", "PHARMA"),
    ("EICHERMOT", "EICHERMOT.NS", "AUTO"), ("HDFCBANK", "HDFCBANK.NS", "BANK"),
    ("TECHM", "TECHM.NS", "IT"), ("INFY", "INFY.NS", "IT"),
    ("TCS", "TCS.NS", "IT"), ("SBIN", "SBIN.NS", "PSU BANK"),
    ("PNB", "PNB.NS", "PSU BANK"), ("CANBK", "CANBK.NS", "PSU BANK"),
    ("NTPC", "NTPC.NS", "POWER"), ("TATAMOTORS", "TATAMOTORS.NS", "AUTO"),
    ("JSWSTEEL", "JSWSTEEL.NS", "METALS"), ("AXISBANK", "AXISBANK.NS", "BANK"),
    ("SUNPHARMA", "SUNPHARMA.NS", "PHARMA"), ("WIPRO", "WIPRO.NS", "IT")
]

indices = {"NIFTY 50": "^NSEI", "BANKNIFTY": "^NSEBANK", "SENSEX": "^BSESN"}

@st.cache_data(ttl=60)
def fetch_all_data():
    idx_data = {}
    for name, sym in indices.items():
        try:
            df = yf.download(sym, period="2d", interval="15m", progress=False)
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            if len(df) > 2:
                curr = float(df['Close'].iloc[-1])
                prev = float(df['Close'].iloc[0])
                chg = ((curr - prev) / prev) * 100
                bos = "BOS ↑" if curr > float(df['High'].iloc[-5:-1].max()) else "BOS ↓"
                idx_data[name] = {"price": curr, "chg": chg, "bos": bos, "high": float(df['High'].max()), "low": float(df['Low'].min())}
        except Exception:
            pass

    stock_list = []
    for name, sym, sec in fno_universe:
        try:
            df = yf.download(sym, period="2d", interval="15m", progress=False)
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            if len(df) > 2:
                curr = float(df['Close'].iloc[-1])
                prev = float(df['Close'].iloc[0])
                chg = ((curr - prev) / prev) * 100
                structure = "BOS ↑" if chg >= 0 else "CHOCH ↓"
                stock_list.append({"Symbol": name, "Ticker": sym, "Sector": sec, "Price": round(curr, 2), "Change": round(chg, 2), "Structure": structure})
        except Exception:
            pass
    return idx_data, pd.DataFrame(stock_list)

idx_info, df_stocks = fetch_all_data()

st.markdown("### ⚡ VolumeLens Style — Live F&O Market Structure Board")
top_cols = st.columns(3)
for i, (idx_name, data) in enumerate(idx_info.items()):
    color = "#10b981" if data['chg'] >= 0 else "#ef4444"
    card_cls = "top-card" if data['chg'] >= 0 else "top-card top-card-red"
    with top_cols[i]:
        st.markdown(f"""
        <div class="{card_cls}">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <span style="font-weight:bold; font-size:15px;">{idx_name}</span>
                <span style="background:#1e293b; padding:2px 8px; border-radius:4px; font-size:13px; font-weight:bold;">{data['price']:,.2f}</span>
            </div>
            <div style="margin-top:6px; display:flex; justify-content:space-between; align-items:center;">
                <span style="color:{color}; font-size:18px; font-weight:bold;">{data['chg']:+.2f}%</span>
                <span class="badge-bos">{data['bos']}</span>
            </div>
            <div style="font-size:11px; color:#94a3b8; margin-top:6px;">PDH: {data['high']:,.1f} | PDL: {data['low']:,.1f}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
left_col, right_col = st.columns([1.1, 2.4])

if not df_stocks.empty:
    df_stocks = df_stocks.sort_values(by="Change", ascending=False).reset_index(drop=True)
    bullish_count = len(df_stocks[df_stocks['Change'] >= 0])
    bearish_count = len(df_stocks[df_stocks['Change'] < 0])
    sec_df = df_stocks.groupby("Sector")["Change"].mean().reset_index().sort_values(by="Change", ascending=False)
    leading_sec = sec_df.iloc[0]
    lagging_sec = sec_df.iloc[-1]

    with left_col:
        st.markdown(f"""
        <div style="background:#111822; border:1px solid #1e293b; border-radius:8px; padding:12px; margin-bottom:10px;">
            <div style="font-size:12px; color:#94a3b8;">LEADING SECTOR</div>
            <div style="font-size:16px; font-weight:bold; color:#10b981;">{leading_sec['Sector']} ({leading_sec['Change']:+.2f}%)</div>
            <hr style="border-color:#1e293b; margin:8px 0;">
            <div style="font-size:12px; color:#94a3b8;">LAGGING SECTOR</div>
            <div style="font-size:16px; font-weight:bold; color:#ef4444;">{lagging_sec['Sector']} ({lagging_sec['Change']:+.2f}%)</div>
        </div>
        """, unsafe_allow_html=True)

        b1, b2 = st.columns(2)
        b1.markdown(f"<div style='background:#064e3b; padding:10px; border-radius:6px; text-align:center;'><div style='font-size:11px;'>BULLISH</div><div style='font-size:22px; font-weight:bold; color:#34d399;'>{bullish_count}</div></div>", unsafe_allow_html=True)
        b2.markdown(f"<div style='background:#7f1d1d; padding:10px; border-radius:6px; text-align:center;'><div style='font-size:11px;'>BEARISH</div><div style='font-size:22px; font-weight:bold; color:#f87171;'>{bearish_count}</div></div>", unsafe_allow_html=True)

        st.markdown("<br>**📊 SECTOR STRENGTH RANKING**", unsafe_allow_html=True)
        for _, row in sec_df.iterrows():
            s_col = "#10b981" if row['Change'] >= 0 else "#ef4444"
            st.markdown(f"<div class='sector-row'><span>{row['Sector']}</span><span style='color:{s_col}; font-weight:bold;'>{row['Change']:+.2f}%</span></div>", unsafe_allow_html=True)

    with right_col:
        st.markdown("**🔥 LIVE F&O STOCKS RANKED (STRONGEST TOP → WEAKEST BOTTOM)**")
        grid_cols = st.columns(4)
        for idx, row in df_stocks.iterrows():
            col_target = grid_cols[idx % 4]
            is_pos = row['Change'] >= 0
            c_class = "stock-card-green" if is_pos else "stock-card-red"
            t_color = "#34d399" if is_pos else "#f87171"
            b_class = "badge-bos" if is_pos else "badge-choch"
            with col_target:
                st.markdown(f"""
                <div class="{c_class}">
                    <div style="display:flex; justify-content:space-between; font-size:13px; font-weight:bold;">
                        <span>{row['Symbol']}</span>
                        <span style="color:{t_color};">{row['Change']:+.2f}%</span>
                    </div>
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-top:8px;">
                        <span class="{b_class}">{row['Structure']}</span>
                        <span style="font-size:12px; color:#cbd5e1;">₹{row['Price']}</span>
                    </div>
                    <div style="font-size:10px; color:#64748b; margin-top:4px;">{row['Sector']}</div>
                </div>
                """, unsafe_allow_html=True)

st.markdown("---")
st.subheader("📈 One-Click SMC Chart (Order Block, FVG, Liquidity & VWAP)")
c_sel, c_ob, c_fvg, c_liq, c_vwap = st.columns([2, 1, 1, 1, 1])

all_symbols = {"NIFTY 50": "^NSEI", "BANKNIFTY": "^NSEBANK"}
for name, sym, _ in fno_universe:
    all_symbols[name] = sym

selected_name = c_sel.selectbox("स्टॉक या इंडेक्स चुनें:", list(all_symbols.keys()))
show_ob = c_ob.checkbox("Order Block", value=True)
show_fvg = c_fvg.checkbox("Fair Value Gap", value=True)
show_liq = c_liq.checkbox("Liquidity (PDH/PDL)", value=True)
show_vwap = c_vwap.checkbox("VWAP", value=True)

chart_df = yf.download(all_symbols[selected_name], period="5d", interval="15m", progress=False)
if isinstance(chart_df.columns, pd.MultiIndex):
    chart_df.columns = chart_df.columns.get_level_values(0)
chart_df = chart_df.tail(75).reset_index()
time_col = chart_df.columns[0]

fig = go.Figure(data=[go.Candlestick(
    x=chart_df[time_col], open=chart_df['Open'], high=chart_df['High'],
    low=chart_df['Low'], close=chart_df['Close'], name="Price",
    increasing_line_color='#10b981', decreasing_line_color='#ef4444'
)])

if show_fvg:
    for i in range(2, len(chart_df)):
        if float(chart_df['Low'].iloc[i]) > float(chart_df['High'].iloc[i-2]):
