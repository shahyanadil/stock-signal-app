from collections import defaultdict
from alpha_vantage import get_quote


def get_company_name(ticker):
    company_names = {
        "ALAB": "Astera Labs",
        "FLY": "Firefly Aerospace",
        "PAYC": "Paycom Software",
        "CSGP": "CoStar Group",
        "TXN": "Texas Instruments",
        "NVDA": "NVIDIA",
        "AMZN": "Amazon",
        "AAPL": "Apple",
        "MSFT": "Microsoft",
        "META": "Meta Platforms",
        "GOOGL": "Alphabet",
        "QCOM": "Qualcomm",
        "ON": "ON Semiconductor",
        "ADI": "Analog Devices",
        "MCHP": "Microchip Technology",
        "ORCL": "Oracle",
        "IBM": "IBM",
        "HPE": "Hewlett Packard Enterprise",
        "ANET": "Arista Networks",
        "CSCO": "Cisco Systems",
        "EBAY": "eBay",
        "FDX": "FedEx",
        "UPS": "United Parcel Service",
        "ETN": "Eaton",
        "JPM": "JPMorgan Chase",
        "UBER": "Uber",
        "LYFT": "Lyft",
    }

    return company_names.get(ticker, ticker)


def build_explanation(data, final_score, quote):
    reasons = []

    if data["positive_articles"] > data["negative_articles"]:
        reasons.append(f"{data['positive_articles']} positive news articles")

    if data["negative_articles"] > 0:
        reasons.append(f"{data['negative_articles']} negative articles to watch")

    if final_score >= 70:
        reasons.append("strong overall news sentiment")

    if quote["change_percent"] > 0:
        reasons.append(f"positive price momentum of {quote['change_percent']}%")

    if quote["change_percent"] < 0:
        reasons.append(f"negative price movement of {quote['change_percent']}%")

    if data["article_count"] >= 3:
        reasons.append("multiple news sources mentioning the stock")

    if not reasons:
        return "Neutral signal based on recent news sentiment and relevance."

    return "This stock is ranked because of " + ", ".join(reasons) + "."


def score_stocks(news_data):
    stock_scores = defaultdict(lambda: {
        "ticker": "",
        "total_score": 0.0,
        "article_count": 0,
        "positive_articles": 0,
        "negative_articles": 0,
        "news": []
    })

    feed = news_data.get("feed", [])

    for article in feed:
        title = article.get("title", "")
        url = article.get("url", "")
        summary = article.get("summary", "")
        source = article.get("source", "")
        time_published = article.get("time_published", "")

        ticker_sentiments = article.get("ticker_sentiment", [])

        for item in ticker_sentiments:
            ticker = item.get("ticker")

            if not ticker:
                continue

            try:
                sentiment = float(item.get("ticker_sentiment_score", 0))
                relevance = float(item.get("relevance_score", 0))
            except ValueError:
                sentiment = 0
                relevance = 0

            weighted_score = sentiment * relevance

            stock_scores[ticker]["ticker"] = ticker
            stock_scores[ticker]["total_score"] += weighted_score
            stock_scores[ticker]["article_count"] += 1

            if sentiment > 0.15:
                stock_scores[ticker]["positive_articles"] += 1
            elif sentiment < -0.15:
                stock_scores[ticker]["negative_articles"] += 1

            stock_scores[ticker]["news"].append({
                "title": title,
                "url": url,
                "summary": summary,
                "source": source,
                "time_published": time_published,
                "sentiment_score": sentiment,
                "sentiment_label": item.get("ticker_sentiment_label"),
                "relevance_score": relevance,
                "weighted_score": round(weighted_score, 4)
            })

    sorted_stock_items = sorted(
        stock_scores.items(),
        key=lambda x: x[1]["total_score"] / x[1]["article_count"],
        reverse=True
    )

    results = []

    for i, (ticker, data) in enumerate(sorted_stock_items):
        avg_score = data["total_score"] / data["article_count"]
        final_score = round((avg_score + 1) * 50, 2)

        # Only call quote API for top 5 to avoid Alpha Vantage free-tier limit
        if i < 5:
            quote = get_quote(ticker)
        else:
            quote = {
                "price": 0,
                "change_percent": 0
            }

        if final_score >= 70 and quote["change_percent"] > 0:
            rating = "Strong Watch (Momentum + News)"
        elif final_score >= 70:
            rating = "Strong Watch"
        elif final_score >= 55:
            rating = "Watch"
        elif final_score >= 45:
            rating = "Neutral"
        else:
            rating = "Avoid / Weak Signal"

        results.append({
            "ticker": ticker,
            "company_name": get_company_name(ticker),
            "score": final_score,
            "rating": rating,
            "price": quote["price"],
            "change_percent": quote["change_percent"],
            "article_count": data["article_count"],
            "positive_articles": data["positive_articles"],
            "negative_articles": data["negative_articles"],
            "explanation": build_explanation(data, final_score, quote),
            "news_used": data["news"]
        })

    return results