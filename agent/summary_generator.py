"""
Sabah Özeti Üretici.
Tüm veri kaynaklarını çeker, birleştirir ve Gemini ile kişiselleştirilmiş özet üretir.
"""

import logging
from typing import Optional

from data.economic_calendar import fetch_economic_calendar
from data.news_fetcher import fetch_financial_news
from data.price_fetcher import fetch_prices, format_price_change
from data.macro_fetcher import fetch_macro_data
from agent.market_agent import generate_morning_summary

logger = logging.getLogger(__name__)


def _format_calendar(events: list[dict]) -> str:
    """Ekonomik takvim olaylarını okunabilir string'e çevirir."""
    if not events:
        return "Bugün yüksek önemli ekonomik olay bulunmuyor."

    lines = []
    for event in events:
        lines.append(
            f"• {event['country']} {event['event_name']} "
            f"(Saat: {event['time']})\n"
            f"  Beklenti: {event['forecast']} | Önceki: {event['previous']} | "
            f"Açıklanan: {event['actual']}"
        )
    return "\n\n".join(lines)


def _format_news(articles: list[dict]) -> str:
    """Haberleri okunabilir string'e çevirir."""
    if not articles:
        return "Son 24 saatte önemli haber bulunamadı."

    lines = []
    for article in articles[:5]:  # En fazla 5 haber
        lines.append(
            f"• [{article['source']}] {article['title']}\n"
            f"  {article['description'][:150]}..."
            if len(article.get('description', '')) > 150
            else f"• [{article['source']}] {article['title']}\n"
                 f"  {article.get('description', '')}"
        )
    return "\n\n".join(lines)


def _format_prices(prices: list[dict]) -> str:
    """Fiyatları okunabilir string'e çevirir."""
    if not prices:
        return "Fiyat verisi alınamadı."

    lines = []
    for p in prices:
        change_str = format_price_change(p["change_pct"])
        lines.append(
            f"• {p['name']} ({p['symbol']}): ${p['price']:,.2f} | {change_str}"
        )
    return "\n".join(lines)


def _format_macro(macro_data: list[dict]) -> str:
    """Makro verileri okunabilir string'e çevirir."""
    if not macro_data:
        return "Makro veri alınamadı."

    lines = []
    for m in macro_data:
        prev = f"{m['previous_value']}" if m.get('previous_value') is not None else "—"
        lines.append(
            f"• {m['name']}: {m['latest_value']} (önceki: {prev}) — {m['date']}"
        )
    return "\n".join(lines)


async def create_summary_for_user(user_assets: list[str]) -> str:
    """
    Tek bir kullanıcı için kişiselleştirilmiş sabah özeti üretir.

    Args:
        user_assets: Kullanıcının takip ettiği varlık sembolleri

    Returns:
        str: Telegram mesajı formatında sabah özeti
    """
    logger.info(f"Özet üretimi başladı — Varlıklar: {user_assets}")

    # 1. Tüm veri kaynaklarını paralel olarak çek
    import asyncio

    calendar_task = fetch_economic_calendar()
    news_task = fetch_financial_news()
    prices_task = fetch_prices(user_assets)
    macro_task = fetch_macro_data()

    calendar, news, prices, macro = await asyncio.gather(
        calendar_task, news_task, prices_task, macro_task,
        return_exceptions=True
    )

    # Hata varsa boş veri kullan
    if isinstance(calendar, Exception):
        logger.error(f"Takvim hatası: {calendar}")
        calendar = []
    if isinstance(news, Exception):
        logger.error(f"Haber hatası: {news}")
        news = []
    if isinstance(prices, Exception):
        logger.error(f"Fiyat hatası: {prices}")
        prices = []
    if isinstance(macro, Exception):
        logger.error(f"Makro hatası: {macro}")
        macro = []

    # 2. Verileri formatlayarak string'e çevir
    calendar_str = _format_calendar(calendar)
    news_str = _format_news(news)
    prices_str = _format_prices(prices)
    macro_str = _format_macro(macro)
    assets_str = ", ".join(user_assets)

    # 3. Gemini ile özet üret
    summary = await generate_morning_summary(
        economic_calendar=calendar_str,
        news=news_str,
        prices=prices_str,
        macro_data=macro_str,
        user_assets=assets_str,
    )

    logger.info("Özet üretimi tamamlandı")
    return summary
