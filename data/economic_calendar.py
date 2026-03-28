"""
Ekonomik Takvim Verisi — Apify Economic Calendar Actor.
Investing.com'dan yüksek önemli (3★) ekonomik olayları çeker.
"""

import logging
from datetime import datetime, timedelta
from typing import Optional

from config.settings import APIFY_API_TOKEN

logger = logging.getLogger(__name__)

# Doğru Apify actor ismi
APIFY_ACTOR_ID = "pintostudio/economic-calendar-data-investing-com"


async def fetch_economic_calendar() -> list[dict]:
    """
    Apify Economic Calendar Actor ile bugünün ve yarının
    yüksek önemli ekonomik olaylarını çeker.

    Returns:
        list[dict]: Her olay için {event_name, country, importance,
                    time, forecast, previous, actual}
    """
    if not APIFY_API_TOKEN:
        logger.warning("APIFY_API_TOKEN tanımlı değil — ekonomik takvim atlanıyor")
        return []

    try:
        from apify_client import ApifyClient
        import asyncio

        client = ApifyClient(APIFY_API_TOKEN)

        # Tarih aralığı: bugün ve yarın (dd/mm/yyyy formatı)
        today = datetime.now()
        tomorrow = today + timedelta(days=1)

        run_input = {
            "fromDate": today.strftime("%d/%m/%Y"),
            "toDate": tomorrow.strftime("%d/%m/%Y"),
            "importance": ["high"],
        }

        logger.info(f"Apify Economic Calendar çalıştırılıyor: {APIFY_ACTOR_ID}")

        # Apify senkron client — asyncio ile sarmalıyoruz
        def _run_actor():
            run = client.actor(APIFY_ACTOR_ID).call(run_input=run_input)
            items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
            return items

        items = await asyncio.get_event_loop().run_in_executor(None, _run_actor)

        events = []
        for item in items:
            events.append({
                "event_name": item.get("event", item.get("name", "Bilinmeyen")),
                "country": item.get("country", ""),
                "importance": item.get("importance", "high"),
                "time": item.get("time", item.get("dateTime", "")),
                "forecast": item.get("forecast", "—"),
                "previous": item.get("previous", "—"),
                "actual": item.get("actual", "Henüz açıklanmadı"),
            })

        logger.info(f"{len(events)} ekonomik olay çekildi")
        return events

    except Exception as e:
        logger.error(f"Ekonomik takvim hatası: {e}")
        return []  # Hata durumunda boş liste — sahte veri üretme
