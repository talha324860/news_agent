"""
Haber Verisi — GNews API.
Finansal piyasaları etkileyen haberleri çeker.
"""

import logging
from typing import Optional

from config.settings import GNEWS_API_KEY, NEWS_KEYWORDS

logger = logging.getLogger(__name__)


async def fetch_financial_news(max_results: int = 10) -> list[dict]:
    """
    GNews API ile son 24 saatin önemli finansal haberlerini çeker.

    Args:
        max_results: Maksimum haber sayısı

    Returns:
        list[dict]: Her haber için {title, description, source, published_at, url}
    """
    if not GNEWS_API_KEY:
        logger.warning("GNEWS_API_KEY tanımlı değil — haber çekme atlanıyor")
        return []

    try:
        import asyncio
        import requests

        # Anahtar kelimelerin ilk 5'ini kullan (API limiti)
        query = " OR ".join(NEWS_KEYWORDS[:5])

        def _fetch():
            url = "https://gnews.io/api/v4/search"
            params = {
                "q": query,
                "lang": "en",
                "country": "us",
                "max": max_results,
                "apikey": GNEWS_API_KEY,
                "sortby": "publishedAt",
            }
            response = requests.get(url, params=params, timeout=15)
            response.raise_for_status()
            return response.json()

        data = await asyncio.get_event_loop().run_in_executor(None, _fetch)

        articles = []
        for article in data.get("articles", []):
            articles.append({
                "title": article.get("title", ""),
                "description": article.get("description", ""),
                "source": article.get("source", {}).get("name", ""),
                "published_at": article.get("publishedAt", ""),
                "url": article.get("url", ""),
            })

        logger.info(f"{len(articles)} haber çekildi")
        return articles

    except Exception as e:
        logger.error(f"Haber çekme hatası: {e}")
        return []


def _get_fallback_news() -> list[dict]:
    """Test aşaması için örnek haber verisi."""
    return [
        {
            "title": "Fed Başkanı Powell: 'Faiz indirimi acele edilmemeli'",
            "description": "Federal Reserve Başkanı Jerome Powell, enflasyondaki ilerlemenin yavaşladığını belirterek faiz indirimlerinde temkinli olunması gerektiğini vurguladı.",
            "source": "Reuters",
            "published_at": "2026-03-28T08:00:00Z",
            "url": "https://example.com/fed-powell",
        },
        {
            "title": "Trump yeni gümrük tarifeleri açıklayabilir",
            "description": "ABD Başkanı Trump, Çin'e yönelik yeni gümrük tarifelerini bu hafta açıklayabileceği sinyalini verdi. Piyasalar temkinli.",
            "source": "Bloomberg",
            "published_at": "2026-03-28T06:00:00Z",
            "url": "https://example.com/trump-tariffs",
        },
        {
            "title": "Bitcoin 95.000$ seviyesini test ediyor",
            "description": "Bitcoin, kurumsal talep ve ETF girişleri ile 95.000 dolar seviyesini test ediyor. Analistler 100K hedefini koruyor.",
            "source": "CoinDesk",
            "published_at": "2026-03-28T05:00:00Z",
            "url": "https://example.com/bitcoin-rally",
        },
    ]
