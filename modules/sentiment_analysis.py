from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

analyzer=SentimentIntensityAnalyzer()

def analyze_sentiment(news):

    results=[]
    total=0

    for headline in news:

        score=analyzer.polarity_scores(headline)["compound"]

        total+=score

        if score>=0.05:
            sentiment="Positive"

        elif score<=-0.05:
            sentiment="Negative"

        else:
            sentiment="Neutral"

        results.append((headline,score,sentiment))

    avg=total/len(news)

    if avg>=0.05:
        overall="Positive"
    elif avg<=-0.05:
        overall="Negative"
    else:
        overall="Neutral"

    return overall,results,avg