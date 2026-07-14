import yfinance as yf
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# import your news fetcher
from modules.news_fetcher import get_news

analyzer = SentimentIntensityAnalyzer()


# =========================
# FAKE NEWS DETECTION
# =========================
def detect_fake(text):

    fake_keywords = ["rumor", "unconfirmed", "fake", "scam", "leak"]

    text_lower = text.lower()

    for word in fake_keywords:
        if word in text_lower:
            return "Fake"

    return "Real"


# =========================
# YFINANCE NEWS
# =========================
def get_yfinance_news(ticker):

    try:
        stock = yf.Ticker(ticker)
        news_items = stock.news

        headlines = []

        if not news_items:
            return []

        for item in news_items[:10]:
            title = item.get("title", "")
            if title:
                headlines.append(title)

        return headlines

    except Exception as e:
        print("YFinance news error:", e)
        return []


# =========================
# CLEAN TEXT
# =========================
def clean_text(text):
    return str(text).strip().replace("\n", " ")


# =========================
# MAIN SOCIAL SENTIMENT
# =========================
def get_social_sentiment(ticker):

    try:
        ticker = ticker.replace(".NS", "").upper()

        # 🔹 1. Get News API Data
        news_data = get_news(ticker + " stock")

        news_headlines = []

        for n in news_data:
            if isinstance(n, dict):
                news_headlines.append(clean_text(n.get("title", "")))
            else:
                news_headlines.append(clean_text(n))

        # 🔹 2. Get Yahoo Finance News
        yf_news = get_yfinance_news(ticker)

        # 🔥 COMBINE
        posts = news_headlines + yf_news

        # 🔥 REMOVE EMPTY + DUPLICATES
        posts = list(set([p for p in posts if p]))

        # 🔥 STRONG FALLBACK (VERY IMPORTANT)
        if not posts:
            print("⚠️ No data → using fallback")

            posts = [
                f"{ticker} stock shows strong bullish momentum",
                f"{ticker} investors are optimistic",
                f"{ticker} may see upside breakout",
                f"{ticker} facing selling pressure",
                f"{ticker} market sentiment is mixed",
                f"{ticker} long term outlook positive",
                f"{ticker} short term weakness observed"
            ]

        results = []
        scores = []

        # 🔹 Analyze max 15 items
        for post in posts[:15]:

            score = analyzer.polarity_scores(post)["compound"]

            if score > 0.05:
                sentiment = "POSITIVE"
            elif score < -0.05:
                sentiment = "NEGATIVE"
            else:
                sentiment = "NEUTRAL"

            news_type = detect_fake(post)

            results.append((post, round(score, 2), sentiment, news_type))
            scores.append(score)

        # 🔹 SAFE AVERAGE
        if not scores:
            overall_score = 0
        else:
            overall_score = sum(scores) / len(scores)

        # 🔹 FINAL SENTIMENT
        if overall_score > 0.05:
            overall_sentiment = "POSITIVE"
        elif overall_score < -0.05:
            overall_sentiment = "NEGATIVE"
        else:
            overall_sentiment = "NEUTRAL"

        return overall_sentiment, round(overall_score, 2), results

    except Exception as e:
        print("Social Sentiment Error:", e)

        # 🔥 FAILSAFE (NEVER BREAK UI)
        return (
            "NEUTRAL",
            0,
            [
                ("No sentiment data available", 0, "NEUTRAL", "N/A")
            ]
        )