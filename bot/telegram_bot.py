"""
Telegram Bot — Ana bot dosyası.
Handler'ları kaydeder, scheduler'ı başlatır ve bot'u çalıştırır.
"""

import logging

from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    filters,
)

from config.settings import TELEGRAM_BOT_TOKEN, LOG_LEVEL, LOG_FORMAT
from bot.handlers import (
    start_command,
    varlik_command,
    ekle_command,
    cikar_command,
    ozet_command,
    yardim_command,
    handle_message,
)
from bot.scheduler import setup_scheduler

logger = logging.getLogger(__name__)


def create_bot():
    """
    Telegram bot'unu oluşturur, handler'ları ve scheduler'ı kaydeder.

    Returns:
        Application: Çalışmaya hazır bot instance'ı
    """
    # Bot oluştur
    application = (
        ApplicationBuilder()
        .token(TELEGRAM_BOT_TOKEN)
        .build()
    )

    # ─── Komut Handler'ları ──────────────────────────────────────────────
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("varlik", varlik_command))
    application.add_handler(CommandHandler("ekle", ekle_command))
    application.add_handler(CommandHandler("cikar", cikar_command))
    application.add_handler(CommandHandler("ozet", ozet_command))
    application.add_handler(CommandHandler("yardim", yardim_command))
    application.add_handler(CommandHandler("help", yardim_command))  # İngilizce alias

    # ─── Metin Mesaj Handler'ı (Soru-Cevap) ────────────────────────────
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )

    # ─── Zamanlayıcı ────────────────────────────────────────────────────
    setup_scheduler(application)

    logger.info("🤖 Bot oluşturuldu ve handler'lar kaydedildi")
    return application


def run_bot():
    """Bot'u polling modunda başlatır."""
    app = create_bot()

    logger.info("🚀 Market Intelligence Agent başlatılıyor...")
    logger.info("Bot çalışıyor — Durdurmak için Ctrl+C")

    app.run_polling(drop_pending_updates=True)
