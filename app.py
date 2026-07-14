from flask import Flask, render_template, request, redirect, session
import sqlite3
import yfinance as yf
import csv
import warnings
import traceback

warnings.filterwarnings("ignore")

# MODULES
from modules.stock_data import get_stock_price, get_stock_chart
from modules.news_fetcher import get_news
from modules.sentiment_analysis import analyze_sentiment
from modules.fake_news_detector import detect_fake_news
from modules.trading_signal import get_signal
from modules.social_sentiment import get_social_sentiment

app = Flask(__name__)
app.secret_key = "stock_secret"

@app.after_request
def add_header(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


# -----------------------------
# DATABASE SETUP
# -----------------------------
def create_table():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        email TEXT,
        password TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS portfolio(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        ticker TEXT,
        quantity INTEGER,
        price REAL,
        action TEXT
    )
    """)

    conn.commit()
    conn.close()

create_table()


# -----------------------------
# STOCK LIST
# -----------------------------
def load_indian_stocks():
    stocks = []

    try:
        with open("EQUITY_L.csv", encoding="utf-8") as f:
            reader = csv.DictReader(f)

            for row in reader:
                stocks.append({
                    "symbol": row["SYMBOL"].strip().upper(),
                    "name": row["NAME OF COMPANY"],
                    "market": "NSE"
                })

    except Exception as e:
        print("NSE Load Error:", e)

    return stocks


def load_us_stocks():
    return [
        {"symbol":"AAPL","name":"Apple","market":"US"},
        {"symbol":"TSLA","name":"Tesla","market":"US"},
        {"symbol":"NVDA","name":"Nvidia","market":"US"},
        {"symbol":"AMZN","name":"Amazon","market":"US"},
        {"symbol":"GOOGL","name":"Google","market":"US"},
        {"symbol":"META","name":"Meta","market":"US"},
        {"symbol":"AMD","name":"AMD","market":"US"},
        {"symbol":"NFLX","name":"Netflix","market":"US"},
        {"symbol":"MSFT","name":"Microsoft","market":"US"}
    ]


def load_all_stocks():
    return load_indian_stocks() + load_us_stocks()


# -----------------------------
# MARKET DATA
# -----------------------------
def get_market_lists():

    nse = [
        "RELIANCE.NS","TCS.NS","INFY.NS",
        "HDFCBANK.NS","ICICIBANK.NS","SBIN.NS","ITC.NS","LT.NS"
    ]

    us = [
        "AAPL","TSLA","NVDA",
        "AMZN","GOOGL","MSFT","META","NFLX"
    ]

    def fetch(tickers):

        data = []

        for t in tickers:
            try:
                hist = yf.download(t, period="1d", interval="1d", progress=False)

                if not hist.empty:
                    o = float(hist["Open"].iloc[-1])
                    c = float(hist["Close"].iloc[-1])
                    change = ((c - o) / o) * 100
                    data.append((t.replace(".NS",""), round(change, 2)))
                else:
                    data.append((t.replace(".NS",""), 0))

            except:
                data.append((t.replace(".NS",""), 0))

        sorted_desc = sorted(data, key=lambda x: x[1], reverse=True)
        sorted_asc = sorted(data, key=lambda x: x[1])

        gainers, losers, used = [], [], set()

        for stock in sorted_desc[:5]:
            gainers.append(stock)
            used.add(stock[0])

        for stock in sorted_asc:
            if stock[0] not in used and len(losers) < 5:
                losers.append(stock)

        trending = sorted(data, key=lambda x: abs(x[1]), reverse=True)

        return (
            [x[0] for x in trending[:5]],
            gainers,
            losers
        )

    return (*fetch(nse), *fetch(us))


# -----------------------------
# ROUTES
# -----------------------------
@app.route("/")
def home():
    return render_template("login.html")


@app.route("/login", methods=["POST"])
def login():

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM users WHERE email=? AND password=?",
        (request.form["email"], request.form["password"])
    )

    user = cur.fetchone()
    conn.close()

    if user:
        session["user"] = user[1]
        return redirect("/dashboard")

    return render_template("login.html", error="Invalid Login")


@app.route("/signup", methods=["GET","POST"])
def signup():

    if request.method == "POST":

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO users(username,email,password) VALUES(?,?,?)",
            (request.form["username"], request.form["email"], request.form["password"])
        )

        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("signup.html")


@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/")

    data = get_market_lists()

    return render_template(
        "dashboard.html",
        stocks=load_all_stocks(),
        nse_trending=data[0],
        nse_gainers=data[1],
        nse_losers=data[2],
        us_trending=data[3],
        us_gainers=data[4],
        us_losers=data[5]
    )


# -----------------------------
# ANALYZE
# -----------------------------
@app.route("/analyze", methods=["POST"])
def analyze():
    ticker = request.form.get("ticker","").upper()
    source = request.form.get("source","news")
    return redirect(f"/stock/{ticker}?source={source}")


# -----------------------------
# STOCK PAGE (FIXED)
# -----------------------------
@app.route("/stock/<ticker>")
def stock_page(ticker):

    if "user" not in session:
        return redirect("/")

    source = request.args.get("source", "news")
    error = request.args.get("error")

    try:
        ticker = ticker.upper()

        stocks = load_all_stocks()
        market = next((s["market"] for s in stocks if s["symbol"] == ticker), None)

        if market == "NSE":
            ticker += ".NS"

        price, change = get_stock_price(ticker)
        chart = get_stock_chart(ticker)

        # ✅ SAFE NEWS HANDLING
        if source == "social":
            sentiment, sentiment_score, combined_data = get_social_sentiment(
                ticker.replace(".NS","")
            )
        else:
            try:
                news = get_news(ticker.replace(".NS","") + " stock market")

                sentiment, sentiment_data, sentiment_score = analyze_sentiment(news)
                fake_news = detect_fake_news(news)

                combined_data = [
                    (sentiment_data[i][0],
                     sentiment_data[i][1],
                     sentiment_data[i][2],
                     fake_news[i])
                    for i in range(len(sentiment_data))
                ]

            except Exception as e:
                print("NEWS ERROR:", e)

                sentiment_score = 0
                combined_data = [
                    ("News unavailable (API timeout)", 0, "NEUTRAL", "N/A")
                ]

        # PORTFOLIO
        conn = sqlite3.connect("database.db")
        cur = conn.cursor()

        cur.execute("""
        SELECT 
            SUM(CASE WHEN action='BUY' THEN quantity ELSE 0 END),
            SUM(CASE WHEN action='SELL' THEN quantity ELSE 0 END)
        FROM portfolio
        WHERE username=? AND ticker=?
        """, (session.get("user"), ticker.replace(".NS","")))

        res = cur.fetchone()
        conn.close()

        buy = res[0] if res[0] else 0
        sell = res[1] if res[1] else 0
        holdings = buy - sell

        signal_data = get_signal(sentiment_score)
        signal = signal_data.get("signal", "HOLD")
        signal_color = signal_data.get("color", "gray")

    except Exception as e:
        print("ERROR:", e)
        traceback.print_exc()

        price = "N/A"
        change = 0
        chart = "Chart unavailable"
        sentiment_score = 0
        combined_data = [("Error loading data", 0, "NEUTRAL", "N/A")]
        signal = "HOLD"
        signal_color = "gray"
        holdings = 0

    return render_template(
        "stock.html",
        ticker=ticker.replace(".NS",""),
        price=price,
        change=change,
        chart=chart,
        sentiment_score=sentiment_score,
        sentiment_data=combined_data,
        signal=signal,
        signal_color=signal_color,
        source=source,
        holdings=holdings,
        error=error
    )


# -----------------------------
# TRADE
# -----------------------------
@app.route("/trade", methods=["POST"])
def trade():

    if "user" not in session:
        return redirect("/")

    username = session["user"]
    ticker = request.form["ticker"]
    quantity = int(request.form["quantity"])
    price = float(request.form["price"])
    action = request.form["action"]

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("""
        SELECT 
            SUM(CASE WHEN action='BUY' THEN quantity ELSE 0 END),
            SUM(CASE WHEN action='SELL' THEN quantity ELSE 0 END)
        FROM portfolio
        WHERE username=? AND ticker=?
    """, (username, ticker))

    result = cur.fetchone()

    total_buy = result[0] if result[0] else 0
    total_sell = result[1] if result[1] else 0

    current_holdings = total_buy - total_sell

    if action == "SELL" and quantity > current_holdings:
        conn.close()
        return redirect(
            f"/stock/{ticker}?error=Cannot sell {quantity}. You only have {current_holdings} shares"
        )

    cur.execute("""
        INSERT INTO portfolio(username,ticker,quantity,price,action)
        VALUES(?,?,?,?,?)
    """, (username, ticker, quantity, price, action))

    conn.commit()
    conn.close()

    return redirect(f"/stock/{ticker}")


# -----------------------------
# PORTFOLIO
# -----------------------------
@app.route("/portfolio")
def portfolio():

    if "user" not in session:
        return redirect("/")

    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute(
        "SELECT ticker, quantity, price, action FROM portfolio WHERE username=?",
        (session["user"],)
    )

    data = cur.fetchall()
    conn.close()

    return render_template("portfolio.html", data=data)


# -----------------------------
# LOGOUT
# -----------------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# -----------------------------
# RUN
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)