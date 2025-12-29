import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
import plotly.express as px

st.set_page_config(layout="wide")
st.title("📈 Stock Market Dashboard")

# Sidebar Inputs
stock = st.sidebar.text_input("Stock Symbol", "RELIANCE.NS")
period = st.sidebar.selectbox("Period", ["1mo", "3mo", "6mo", "1y"])

# Fetch data
data = yf.download(stock, period=period, progress=False)

if data.empty:
    st.error("No data found for this stock.")
else:

    # ============================
    # 1️⃣ Moving Averages
    # ============================
    data["MA20"] = data["Close"].rolling(20).mean()
    data["MA50"] = data["Close"].rolling(50).mean()

    # ============================
    # 2️⃣ RSI Calculation (14 day)
    # ============================
    delta = data["Close"].diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    avg_gain = gain.rolling(14).mean()
    avg_loss = loss.rolling(14).mean()
    rs = avg_gain / avg_loss
    data["RSI"] = 100 - (100 / (1 + rs))

    # ============================
    # 3️⃣ MACD Calculation
    # ============================
    data["EMA12"] = data["Close"].ewm(span=12, adjust=False).mean()
    data["EMA26"] = data["Close"].ewm(span=26, adjust=False).mean()
    data["MACD"] = data["EMA12"] - data["EMA26"]
    data["Signal"] = data["MACD"].ewm(span=9, adjust=False).mean()

    # ============================
    # 4️⃣ Candlestick Chart
    # ============================
    st.subheader("📌 Candlestick Chart")
    fig_candle = go.Figure(data=[go.Candlestick(
        x=data.index,
        open=data["Open"],
        high=data["High"],
        low=data["Low"],
        close=data["Close"]
    )])
    fig_candle.update_layout(height=500, xaxis_rangeslider_visible=False)
    st.plotly_chart(fig_candle, use_container_width=True)

    # ============================
    # 5️⃣ Line Chart with MA
    # ============================
    st.subheader("📌 Closing Price with Moving Averages")
    line_fig = go.Figure()
    line_fig.add_trace(go.Scatter(x=data.index, y=data["Close"], name="Close Price"))
    line_fig.add_trace(go.Scatter(x=data.index, y=data["MA20"], name="MA 20"))
    line_fig.add_trace(go.Scatter(x=data.index, y=data["MA50"], name="MA 50"))
    st.plotly_chart(line_fig, use_container_width=True)

    # ============================
    # 6️⃣ Volume Chart
    # ============================
    st.subheader("📌 Volume")
    vol_fig = px.bar(data, x=data.index, y="Volume")
    st.plotly_chart(vol_fig, use_container_width=True)

    # ============================
    # 7️⃣ RSI Chart
    # ============================
    st.subheader("📌 RSI Indicator")
    rsi_fig = go.Figure()
    rsi_fig.add_trace(go.Scatter(x=data.index, y=data["RSI"], name="RSI"))
    rsi_fig.update_layout(height=250)
    rsi_fig.add_hline(y=70, line_dash="dash", line_color="red")
    rsi_fig.add_hline(y=30, line_dash="dash", line_color="green")
    st.plotly_chart(rsi_fig, use_container_width=True)

    # ============================
    # 8️⃣ MACD Chart
    # ============================
    st.subheader("📌 MACD Indicator")
    macd_fig = go.Figure()
    macd_fig.add_trace(go.Scatter(x=data.index, y=data["MACD"], name="MACD"))
    macd_fig.add_trace(go.Scatter(x=data.index, y=data["Signal"], name="Signal"))
    st.plotly_chart(macd_fig, use_container_width=True)

    # ============================
    # 9️⃣ Metrics
    # ============================
    last_price = data["Close"].iloc[-1]
    first_price = data["Close"].iloc[0]
    change = last_price - first_price
    pct_change = (change / first_price) * 100

    col1, col2, col3 = st.columns(3)
    col1.metric("Current Price", f"₹{last_price:.2f}")
    col2.metric("Change", f"₹{change:.2f}")
    col3.metric("Change %", f"{pct_change:.2f}%")
