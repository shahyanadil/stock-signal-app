from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from alpha_vantage import get_news_sentiment, get_daily_prices
from scorer import score_stocks
from ai_explainer import generate_ai_explanation

app = FastAPI()


@app.get("/")
def home():
    return {"message": "Stock Signal API running"}


@app.get("/signals")
def signals():
    news = get_news_sentiment()
    stock_signals = score_stocks(news)

    return {
        "message": "Stock signals generated",
        "total_stocks": len(stock_signals),
        "signals": stock_signals
    }


@app.get("/chart/{symbol}")
def chart(symbol: str):
    prices = get_daily_prices(symbol.upper())

    return {
        "symbol": symbol.upper(),
        "prices": prices
    }


@app.post("/ai-explanation")
def ai_explanation(stock: dict):
    explanation = generate_ai_explanation(stock)

    return {
        "ticker": stock.get("ticker"),
        "ai_explanation": explanation
    }


@app.get("/signals-view", response_class=HTMLResponse)
def signals_view():
    news = get_news_sentiment()
    stock_signals = score_stocks(news)

    html = """
    <html>
    <head>
        <title>Stock Signals</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background: #f4f6f8;
                padding: 30px;
                color: #111827;
            }
            .card {
                background: white;
                border-radius: 14px;
                padding: 18px 22px;
                margin-bottom: 16px;
                box-shadow: 0 4px 12px rgba(0,0,0,0.08);
            }
            summary {
                cursor: pointer;
                list-style: none;
                display: flex;
                align-items: center;
                justify-content: space-between;
            }
            .ticker {
                font-size: 30px;
                font-weight: bold;
                color: #2563eb;
            }
            .company {
                font-size: 18px;
                color: #374151;
            }
            .score {
                font-size: 22px;
                font-weight: bold;
            }
            .rating {
                font-weight: bold;
                color: #16a34a;
            }
            .metrics {
                margin-top: 18px;
                display: flex;
                gap: 20px;
                flex-wrap: wrap;
            }
            .metric {
                background: #f9fafb;
                padding: 10px 14px;
                border-radius: 10px;
            }
            .explanation {
                margin-top: 16px;
                padding: 14px;
                background: #eff6ff;
                border-left: 4px solid #2563eb;
                border-radius: 8px;
            }
            .news {
                margin-top: 16px;
                padding: 16px;
                background: #f9fafb;
                border-left: 4px solid #2563eb;
                border-radius: 8px;
            }
            a {
                color: #2563eb;
                text-decoration: none;
            }
            .summary {
                color: #374151;
                line-height: 1.45;
            }
            .small {
                font-size: 14px;
                color: #6b7280;
            }
        </style>
    </head>
    <body>
        <h1>Stock Signals</h1>
        <p>Click any stock to view news and explanation.</p>
    """

    for stock in stock_signals:
        html += f"""
        <div class="card">
            <details>
                <summary>
                    <div>
                        <div class="ticker">{stock['ticker']}</div>
                        <div class="company">{stock.get('company_name', stock['ticker'])}</div>
                    </div>
                    <div>
                        <div class="score">{stock['score']}</div>
                        <div class="rating">{stock['rating']}</div>
                    </div>
                </summary>

                <div class="metrics">
                    <div class="metric"><b>Price:</b> ${stock['price']}</div>
                    <div class="metric"><b>Change:</b> {stock['change_percent']}%</div>
                    <div class="metric"><b>Articles:</b> {stock['article_count']}</div>
                    <div class="metric"><b>Positive:</b> {stock['positive_articles']}</div>
                    <div class="metric"><b>Negative:</b> {stock['negative_articles']}</div>
                </div>

                <div class="explanation">
                    <b>Why this stock?</b><br>
                    {stock.get('explanation', 'No explanation available.')}
                </div>
        """

        for article in stock["news_used"]:
            html += f"""
                <div class="news">
                    <h3>
                        <a href="{article['url']}" target="_blank">
                            {article['title']}
                        </a>
                    </h3>
                    <p><b>Source:</b> {article['source']}</p>
                    <p><b>Sentiment:</b> {article.get('sentiment_label')} ({article.get('sentiment_score')})</p>
                    <p><b>Relevance:</b> {article.get('relevance_score')}</p>
                    <p><b>Weighted Score:</b> {article.get('weighted_score')}</p>
                    <p class="summary">{article['summary']}</p>
                    <p class="small"><b>Published:</b> {article.get('time_published')}</p>
                </div>
            """

        html += """
            </details>
        </div>
        """

    html += """
        <p class="small">
            Educational use only. Not financial advice.
        </p>
    </body>
    </html>
    """

    return html