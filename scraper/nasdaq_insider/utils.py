import json
from pathlib import Path

DEFAULT_TEST_TICKERS = ["AAPL", "MSFT", "NVDA"]


def load_tickers(tickers=None, tickers_file=None):
    if tickers:
        return [t.strip().upper() for t in tickers.split(",") if t.strip()]
    if tickers_file:
        result = []
        seen = set()
        with Path(tickers_file).open(encoding="utf-8") as file:
            for line in file:
                if not line.strip():
                    continue
                ticker = json.loads(line).get("ticker")
                if ticker:
                    normalized = ticker.strip().upper()
                    if normalized not in seen:
                        seen.add(normalized)
                        result.append(normalized)
        return result
    return list(DEFAULT_TEST_TICKERS)
