import os
from urllib.parse import urlencode, quote
from urllib.request import Request
from .http_client import fetch_json

BASE_URL = "https://data.alpaca.markets/v2"


def fetch_bars(symbol, start, end, timeframe="1Day",
               feed="iex", page_size=1000, max_pages=100):
    params = {
        "timeframe": timeframe,
        "start": start,
        "end": end,
        "feed": feed,
        "limit": page_size,
    }

    headers = {
        "APCA-API-KEY-ID": os.environ["APCA_API_KEY_ID"],
        "APCA-API-SECRET-KEY": os.environ["APCA_API_SECRET_KEY"],
    }

    bars = []
    seen_tokens = set()

    for _ in range(max_pages):
        url = f"{BASE_URL}/stocks/{quote(symbol, safe='')}/bars?{urlencode(params)}"
        request = Request(url, headers=headers)

        data = fetch_json(request)

        bars.extend(data.get("bars") or [])
        token = data.get("next_page_token")

        if not token:
            return {
                "symbol": symbol,
                "feed": feed,
                "timeframe": timeframe,
                "bars": bars,
            }

        if token in seen_tokens:
            raise RuntimeError("Repeated pagination token")

        seen_tokens.add(token)
        params["page_token"] = token

    raise RuntimeError("Maximum page limit reached")


if __name__ == "__main__":
    data = fetch_bars(
        "AAPL", "2025-12-15", "2025-12-19", page_size=2
    )
    print("Symbol:", data["symbol"])
    print("Records received:", len(data["bars"]))
