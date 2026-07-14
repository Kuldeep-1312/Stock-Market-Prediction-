
def detect_fake_news(news):

    keywords = ["rumor", "fake", "hoax", "misleading"]

    results = []

    for headline in news:

        if any(word in headline.lower() for word in keywords):
            results.append("Fake")
        else:
            results.append("Real")

    return results

