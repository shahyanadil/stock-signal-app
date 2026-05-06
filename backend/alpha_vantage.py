import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY")
BASE_URL = "https://www.alphavantage.co/query"

def get_news_sentiment():
    params = {
        "function": "NEWS_SENTIMENT",
        "topics": "financial_markets,technology,earnings",
        "sort": "LATEST",
        "limit": 20,
        "apikey": API_KEY
    }

    response = requests.get(BASE_URL, params=params)
    data = response.json()
    print(data)
    return data
    # return response.json()


def get_quote(symbol):
    params = {
        "function": "GLOBAL_QUOTE",
        "symbol": symbol,
        "apikey": API_KEY
    }

    response = requests.get(BASE_URL, params=params).json()

    try:
        quote = response.get("Global Quote", {})
        return {
            "price": float(quote.get("05. price", 0)),
            "change_percent": float(quote.get("10. change percent", "0%").replace("%", ""))
        }
    except:
        return {
            "price": 0,
            "change_percent": 0
        }
    
def get_daily_prices(symbol):
    params = {
        "function": "TIME_SERIES_DAILY",
        "symbol": symbol,
        "outputsize": "compact",
        "apikey": API_KEY
    }

    response = requests.get(BASE_URL, params=params).json()
    time_series = response.get("Time Series (Daily)", {})

    prices = []

    for date, values in time_series.items():
        prices.append({
            "date": date,
            "close": float(values.get("4. close", 0))
        })

    prices = sorted(prices, key=lambda x: x["date"])

    return prices[-30:]