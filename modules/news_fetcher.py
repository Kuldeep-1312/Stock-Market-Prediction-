
import requests

API_KEY = "cc037e236c1243b8b3069fe0e9d2f3eb"


# =========================
# GET NEWS (SAFE VERSION)
# =========================
def get_news(ticker):

    try:
        url = f"https://newsapi.org/v2/everything?q={ticker}&language=en&sortBy=publishedAt&pageSize=10&apiKey={API_KEY}"

        response = requests.get(url, timeout=5)

        # ❌ If request fails
        if response.status_code != 200:
            print("News API Error:", response.status_code)
            return fallback_news(ticker)

        data = response.json()

        # ❌ If no articles key
        if "articles" not in data:
            print("Invalid API response")
            return fallback_news(ticker)

        headlines = []

        for article in data["articles"]:
            title = article.get("title")

            if title:
                headlines.append(title.strip())

        # ❌ If empty results
        if not headlines:
            return fallback_news(ticker)

        return headlines

    except Exception as e:
        print("News Fetch Error:", e)
        return fallback_news(ticker)


# =========================
# FALLBACK NEWS (VERY IMPORTANT)
# =========================
def fallback_news(ticker):

    print("⚠️ Using fallback news")

    return [
        f"{ticker} stock shows mixed performance in recent sessions",
        f"{ticker} investors are closely watching market trends",
        f"{ticker} may face volatility in short term",
        f"{ticker} outlook remains uncertain amid market conditions",
        f"{ticker} gaining attention among traders",
        f"{ticker} shows potential breakout signals",
        f"{ticker} under pressure due to market sentiment",
        f"{ticker} long term growth remains stable",
        f"{ticker} analysts suggest cautious approach",
        f"{ticker} stock demand fluctuating in market"
    ]