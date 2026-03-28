"""
Zamanlayıcı — Sabah 07:00 otomatik özet gönderimi.
python-telegram-bot JobQueue (APScheduler wrapper) kullanır.
"""

import logging
from datetime import time
import pytz

from telegram.ext import ContextTypes
from telegram.constants import ParseMode

from config.settings import TIMEZONE, MORNING_SUMMARY_HOUR, MORNING_SUMMARY_MINUTE
from db.database import get_all_users, get_user_assets, save_summary
from agent.summary_generator import create_summary_for_user

logger = logging.getLogger(__name__)


async def send_morning_summary(context: ContextTypes.DEFAULT_TYPE):
    """
    Tüm kayıtlı kullanıcılara sabah özetini gönderir.
    Bu fonksiyon JobQueue tarafından her sabah 07:00'de çağrılır.
    """
    logger.info("🌅 Sabah özeti gönderimi başlıyor...")

    try:
        users = await get_all_users()
        if not users:
            logger.info("Kayıtlı kullanıcı yok, özet atlanıyor.")
            return

        success_count = 0
        error_count = 0

        for user in users:
            chat_id = user["chat_id"]
            try:
                # Kullanıcının varlıklarını al
                assets = await get_user_assets(chat_id)
                if not assets:
                    logger.info(f"Kullanıcı {chat_id} varlık listesi boş, atlanıyor.")
                    continue

                # Özet üret
                summary = await create_summary_for_user(assets)

                # Kaydet
                await save_summary(chat_id, summary)

                # Gönder
                try:
                    await context.bot.send_message(
                        chat_id=chat_id,
                        text=summary,
                        parse_mode=ParseMode.MARKDOWN,
                    )
                except Exception:
                    # Markdown hatası olursa düz metin olarak gönder
                    await context.bot.send_message(
                        chat_id=chat_id,
                        text=summary,
                    )

                success_count += 1
                logger.info(f"✅ Özet gönderildi: {chat_id}")

            except Exception as e:
                error_count += 1
                logger.error(f"❌ Özet gönderilemedi ({chat_id}): {e}")
                continue

        logger.info(
            f"🌅 Sabah özeti tamamlandı — "
            f"Başarılı: {success_count}, Hatalı: {error_count}"
        )

    except Exception as e:
        logger.error(f"Sabah özeti genel hatası: {e}")


def setup_scheduler(application):
    """
    Sabah 07:00 TR saatinde çalışacak zamanlayıcıyı kurar.

    Args:
        application: python-telegram-bot Application instance
    """
    tz = pytz.timezone(TIMEZONE)
    summary_time = time(
        hour=MORNING_SUMMARY_HOUR,
        minute=MORNING_SUMMARY_MINUTE,
        tzinfo=tz,
    )

    application.job_queue.run_daily(
        callback=send_morning_summary,
        time=summary_time,
        name="morning_summary",
    )

    logger.info(
        f"⏰ Zamanlayıcı kuruldu — Her gün {MORNING_SUMMARY_HOUR:02d}:"
        f"{MORNING_SUMMARY_MINUTE:02d} ({TIMEZONE})"
    )
