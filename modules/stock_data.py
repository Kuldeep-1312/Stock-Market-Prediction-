import yfinance as yf
import plotly.graph_objects as go


# -----------------------------
# GET STOCK PRICE + CHANGE %
# -----------------------------
def get_stock_price(ticker):

    try:
        stock = yf.Ticker(ticker)

        # ✅ Use 5 days (more reliable than 2d)
        data = stock.history(period="5d")

        # ❌ If no data
        if data.empty or len(data) < 2:
            return 0.0, 0.0

        # ✅ Latest close price
        current_price = float(data["Close"].iloc[-1])

        # ✅ Previous close price
        prev_price = float(data["Close"].iloc[-2])

        # ✅ Avoid divide by zero
        if prev_price == 0:
            change_percent = 0
        else:
            change_percent = ((current_price - prev_price) / prev_price) * 100

        return round(current_price, 2), round(change_percent, 2)

    except Exception as e:
        print("Stock price error:", e)
        return 0.0, 0.0


# -----------------------------
# GET CANDLESTICK CHART
# -----------------------------
def get_stock_chart(ticker):

    try:
        stock = yf.Ticker(ticker)

        # ✅ Use 3 months data
        data = stock.history(period="3mo")

        if data.empty:
            return "<p style='color:red;'>No chart data available</p>"

        fig = go.Figure(data=[go.Candlestick(
            x=data.index,
            open=data["Open"],
            high=data["High"],
            low=data["Low"],
            close=data["Close"],
            increasing_line_color="green",
            decreasing_line_color="red"
        )])

        fig.update_layout(
            title=f"{ticker} Price Chart",
            template="plotly_dark",
            height=400,
            margin=dict(l=10, r=10, t=40, b=10),
            xaxis_rangeslider_visible=False
        )

        return fig.to_html(full_html=False)

    except Exception as e:
        print("Chart error:", e)
        return "<p style='color:red;'>Chart unavailable</p>"