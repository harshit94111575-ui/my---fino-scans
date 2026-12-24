import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(page_title="VolumeLens Style F&O Scanner", layout="wide")
st.title("📊 F&O Live Market Scanner & SMC Chart")

stocks = {
    "NIFTY 50": "^NSEI",
    "BANKNIFTY": "^NSEBANK",
    "RELIANCE": "RELIANCE.NS",
    "HDFCBANK": "HDFCBANK.NS",
    "ICICIBANK": "ICICIBANK.NS",
    "INFY": "INFY.NS",
    "TCS": "TCS.NS",
    "SBIN": "SBIN.NS",
    "TATAMOTORS": "TATAMOTORS.NS",
    "BHARTIARTL": "BHARTIARTL.NS"
}

@st.cache_data(ttl=60)
def get_market_data():
    results = []
    for name, ticker in stocks.items():
        try:
            df = yf.download(ticker, period="2d", interval="15m", progress=False)
            if not df.empty and len(df) > 1:
                if isinstance(df.columns, pd.MultiIndex):
                    df.columns = df.columns.get_level_values(0)
                last_close = float(df['Close'].iloc[-1])
                prev_close = float(df['Close'].iloc[0])
                chg = ((last_close - prev_close) / prev_close) * 100
                results.append({"Stock": name, "Ticker": ticker, "Price": round(last_close, 2), "Change %": round(chg, 2)})
        except Exception:
            pass
    return pd.DataFrame(results)

df_rank = get_market_data()

col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("🔥 Strongest to Weakest")
    if not df_rank.empty:
        df_rank = df_rank.sort_values(by="Change %", ascending=False).reset_index(drop=True)
        st.dataframe(df_rank[["Stock", "Price", "Change %"]], use_container_width=True)
        selected_stock = st.selectbox("चार्ट देखने के लिए स्टॉक चुनें:", df_rank["Stock"].tolist())
    else:
        st.warning("डेटा लोड हो रहा है या मार्केट बंद है।")
        selected_stock = "NIFTY 50"

with col2:
    st.subheader(f"📈 {selected_stock} - SMC Chart (FVG & Liquidity)")
    show_fvg = st.checkbox("Fair Value Gap (FVG) दिखाएँ", value=True)
    show_liq = st.checkbox("Liquidity (High/Low) दिखाएँ", value=True)
    
    ticker = stocks[selected_stock]
    chart_df = yf.download(ticker, period="5d", interval="15m", progress=False)
    if isinstance(chart_df.columns, pd.MultiIndex):
        chart_df.columns = chart_df.columns.get_level_values(0)
    chart_df = chart_df.tail(60).reset_index()
    time_col = chart_df.columns[0]

    fig = go.Figure(data=[go.Candlestick(
        x=chart_df[time_col],
        open=chart_df['Open'], high=chart_df['High'],
        low=chart_df['Low'], close=chart_df['Close'], name="Price"
    )])

    if show_fvg:
        for i in range(2, len(chart_df)):
            if chart_df['Low'].iloc[i] > chart_df['High'].iloc[i-2]:
                fig.add_shape(type="rect", x0=chart_df[time_col].iloc[i-2], x1=chart_df[time_col].iloc[-1],
                              y0=chart_df['High'].iloc[i-2], y1=chart_df['Low'].iloc[i],
                              fillcolor="rgba(0, 255, 0, 0.2)", line_width=0)
            elif chart_df['High'].iloc[i] < chart_df['Low'].iloc[i-2]:
                fig.add_shape(type="rect", x0=chart_df[time_col].iloc[i-2], x1=chart_df[time_col].iloc[-1],
                              y0=chart_df['High'].iloc[i], y1=chart_df['Low'].iloc[i-2],
                              fillcolor="rgba(255, 0, 0, 0.2)", line_width=0)

    if show_liq:
        fig.add_hline(y=chart_df['High'].max(), line_dash="dash", line_color="yellow", annotation_text="Buy-side Liquidity")
        fig.add_hline(y=chart_df['Low'].min(), line_dash="dash", line_color="cyan", annotation_text="Sell-side Liquidity")

    fig.update_layout(template="plotly_dark", xaxis_rangeslider_visible=False, height=500)
    st.plotly_chart(fig, use_container_width=True)
