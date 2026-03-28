"""
Makro Ekonomik Veri — FRED API.
ABD makro göstergelerini çeker (Fed faizi, CPI, işsizlik, tahvil faizi).
"""

import logging
import asyncio
from typing import Optional

from config.settings import FRED_API_KEY, FRED_SERIES

logger = logging.getLogger(__name__)


async def fetch_macro_data() -> list[dict]:
    """
    FRED API ile temel makro göstergeleri çeker.

    Returns:
        list[dict]: Her seri için {series_id, name, latest_value, previous_value, date}
    """
    if not FRED_API_KEY:
        logger.warning("FRED_API_KEY tanımlı değil — makro veri atlanıyor")
        return []

    try:
        from fredapi import Fred

        def _fetch():
            fred = Fred(api_key=FRED_API_KEY)
            results = []

            for series_id, name in FRED_SERIES.items():
                try:
                    data = fred.get_series(series_id)
                    if data is not None and len(data) >= 2:
                        latest = data.iloc[-1]
                        previous = data.iloc[-2]
                        results.append({
                            "series_id": series_id,
                            "name": name,
                            "latest_value": round(float(latest), 2),
                            "previous_value": round(float(previous), 2),
                            "date": str(data.index[-1].date()),
                        })
                    elif data is not None and len(data) >= 1:
                        results.append({
                            "series_id": series_id,
                            "name": name,
                            "latest_value": round(float(data.iloc[-1]), 2),
                            "previous_value": None,
                            "date": str(data.index[-1].date()),
                        })
                except Exception as e:
                    logger.error(f"FRED serisi hatası ({series_id}): {e}")
                    continue

            return results

        macro_data = await asyncio.get_event_loop().run_in_executor(None, _fetch)
        logger.info(f"{len(macro_data)} makro gösterge çekildi")
        return macro_data

    except Exception as e:
        logger.error(f"Makro veri genel hatası: {e}")
        return []


def _get_fallback_macro() -> list[dict]:
    """Test aşaması için örnek makro veri."""
    return [
        {
            "series_id": "FEDFUNDS",
            "name": "Fed Faiz Oranı",
            "latest_value": 4.33,
            "previous_value": 4.33,
            "date": "2026-03-01",
        },
        {
            "series_id": "CPIAUCSL",
            "name": "Tüketici Fiyat Endeksi (CPI)",
            "latest_value": 315.6,
            "previous_value": 314.9,
            "date": "2026-02-01",
        },
        {
            "series_id": "UNRATE",
            "name": "İşsizlik Oranı",
            "latest_value": 4.1,
            "previous_value": 4.0,
            "date": "2026-02-01",
        },
        {
            "series_id": "DGS10",
            "name": "10 Yıllık ABD Tahvil Faizi",
            "latest_value": 4.25,
            "previous_value": 4.30,
            "date": "2026-03-27",
        },
        {
            "series_id": "T10YIE",
            "name": "10 Yıllık Enflasyon Beklentisi",
            "latest_value": 2.35,
            "previous_value": 2.32,
            "date": "2026-03-27",
        },
    ]
