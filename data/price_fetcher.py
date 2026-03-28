"""
Fiyat Verisi — Yahoo Finance (yfinance).
Varlık fiyatlarını ve 24 saatlik değişimleri çeker.
"""

import logging
import asyncio
from typing import Optional

from config.settings import ASSET_TICKER_MAP, ASSET_NAMES

logger = logging.getLogger(__name__)


async def fetch_prices(symbols: list[str]) -> list[dict]:
    """
    yfinance ile istenen varlıkların güncel fiyatlarını ve 24s değişimini çeker.

    Args:
        symbols: Kullanıcı-dostu sembol listesi (ör: ["BTC", "ETH", "XAUUSD"])

    Returns:
        list[dict]: Her varlık için {symbol, name, price, change_24h, change_pct}
    """
    try:
        import yfinance as yf

        tickers = []
        symbol_map = {}  # ticker → user symbol
        for s in symbols:
            s_upper = s.upper()
            ticker = ASSET_TICKER_MAP.get(s_upper)
            if ticker:
                tickers.append(ticker)
                symbol_map[ticker] = s_upper
            else:
                logger.warning(f"Bilinmeyen sembol: {s}")

        if not tickers:
            return []

        def _fetch():
            results = []
            for ticker_symbol in tickers:
                try:
                    ticker = yf.Ticker(ticker_symbol)
                    hist = ticker.history(period="2d")

                    if hist.empty or len(hist) < 1:
                        continue

                    current_price = hist["Close"].iloc[-1]

                    if len(hist) >= 2:
                        prev_price = hist["Close"].iloc[-2]
                        change = current_price - prev_price
                        change_pct = (change / prev_price) * 100
                    else:
                        change = 0
                        change_pct = 0

                    user_symbol = symbol_map[ticker_symbol]
                    results.append({
                        "symbol": user_symbol,
                        "name": ASSET_NAMES.get(user_symbol, user_symbol),
                        "price": round(current_price, 2),
                        "change_24h": round(change, 2),
                        "change_pct": round(change_pct, 2),
                    })
                except Exception as e:
                    logger.error(f"Fiyat hatası ({ticker_symbol}): {e}")
                    continue

            return results

        prices = await asyncio.get_event_loop().run_in_executor(None, _fetch)
        logger.info(f"{len(prices)} varlık fiyatı çekildi")
        return prices

    except Exception as e:
        logger.error(f"Fiyat çekme genel hatası: {e}")
        return _get_fallback_prices(symbols)


def format_price_change(change_pct: float) -> str:
    """Fiyat değişimini emoji ile formatlar."""
    if change_pct > 0:
        return f"🟢 +{change_pct:.2f}%"
    elif change_pct < 0:
        return f"🔴 {change_pct:.2f}%"
    else:
        return f"⚪ {change_pct:.2f}%"


def _get_fallback_prices(symbols: list[str]) -> list[dict]:
    """Test aşaması için örnek fiyat verisi."""
    fallback = {
        "BTC": {"price": 87250.00, "change_24h": 1250.00, "change_pct": 1.45},
        "ETH": {"price": 2035.50, "change_24h": -45.30, "change_pct": -2.18},
        "XAUUSD": {"price": 3058.40, "change_24h": 12.80, "change_pct": 0.42},
        "NASDAQ": {"price": 19850.00, "change_24h": -120.00, "change_pct": -0.60},
        "EURUSD": {"price": 1.0825, "change_24h": 0.0015, "change_pct": 0.14},
        "DXY": {"price": 104.25, "change_24h": -0.35, "change_pct": -0.34},
    }

    results = []
    for s in symbols:
        s_upper = s.upper()
        if s_upper in fallback:
            data = fallback[s_upper]
            results.append({
                "symbol": s_upper,
                "name": ASSET_NAMES.get(s_upper, s_upper),
                "price": data["price"],
                "change_24h": data["change_24h"],
                "change_pct": data["change_pct"],
            })
    return results
