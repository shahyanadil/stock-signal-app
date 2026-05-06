import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(base_url = "https://aigateway.vivantilabs.com",
    api_key=os.getenv("OPENAI_API_KEY"))


def generate_ai_explanation(stock):
    news_summaries = []

    for article in stock.get("news_used", [])[:5]:
        news_summaries.append({
            "title": article.get("title", ""),
            "summary": article.get("summary", ""),
            "source": article.get("source", ""),
            "sentiment": article.get("sentiment_label", ""),
            "weighted_score": article.get("weighted_score", 0)
        })

    prompt = f"""
You are a stock research assistant. Explain why this stock is appearing as a signal.

Important:
- Do not give financial advice.
- Do not say "buy this stock".
- Use clear, simple language.
- Mention both opportunity and risk.
- Keep it under 120 words.

Stock:
Ticker: {stock.get("ticker")}
Company: {stock.get("company_name")}
Score: {stock.get("score")}
Rating: {stock.get("rating")}
Price: {stock.get("price")}
Change percent: {stock.get("change_percent")}
Positive articles: {stock.get("positive_articles")}
Negative articles: {stock.get("negative_articles")}

News used:
{news_summaries}
"""

    response = client.responses.create(
        model="gpt-4o-mini",
        input=prompt
    )

    return response.output_text