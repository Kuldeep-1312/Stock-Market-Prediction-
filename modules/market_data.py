
import yfinance as yf


def get_market_lists():

    # popular stocks for tracking
    tickers = [
        "AAPL","TSLA","NVDA","AMZN","GOOGL",
        "META","AMD","NFLX","INTC","BABA",
        "PYPL","UBER","DIS","MSFT","ORCL"
    ]

    data = []

    for t in tickers:

        try:
            stock = yf.Ticker(t)
            info = stock.history(period="1d")

            if not info.empty:

                close = info["Close"].iloc[-1]
                open_price = info["Open"].iloc[-1]

                change = ((close - open_price) / open_price) * 100

                data.append((t, round(change,2)))

        except:
            pass

    # sort gainers and losers
    data_sorted = sorted(data, key=lambda x: x[1], reverse=True)

    gainers = data_sorted[:5]
    losers = data_sorted[-5:]

    trending = [x[0] for x in data_sorted[:5]]

    return trending, gainers, losers
