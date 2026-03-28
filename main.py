"""
Market Intelligence Agent — Ana Giriş Noktası
Veritabanını başlatır ve Telegram bot'unu çalıştırır.
"""

import asyncio
import logging
import sys

from dotenv import load_dotenv

# .env dosyasını en başta yükle
load_dotenv()

from config.settings import validate_config, LOG_FORMAT, LOG_LEVEL
from db.database import init_db
from bot.telegram_bot import create_bot

logger = logging.getLogger(__name__)


def main():
    """Ana giriş noktası."""
    sys.stdout.reconfigure(encoding='utf-8')

    # Loglama
    logging.basicConfig(format=LOG_FORMAT, level=getattr(logging, LOG_LEVEL))

    print("\n===================================================")
    print("     Market Intelligence Agent")
    print("     Kisisel Piyasa Asistaniniz")
    print("===================================================\n")

    # Konfigürasyonu doğrula
    warnings = validate_config()
    for w in warnings:
        logger.warning(f"  {w}")

    # Bot'u oluştur
    app = create_bot()

    # post_init callback ile DB'yi başlat
    async def post_init(application):
        await init_db()
        logger.info("Veritabani hazir")

    app.post_init = post_init

    # Bot'u çalıştır (kendi event loop'unu yönetir)
    logger.info("Bot baslatiliyor...")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
