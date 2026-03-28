"""
Async SQLite veritabanı yöneticisi.
Kullanıcı profilleri, varlık listesi, özetler ve konuşma geçmişi işlemleri.
"""

import os
import logging
from datetime import datetime, date
from typing import Optional

import aiosqlite

from config.settings import DATABASE_PATH, DEFAULT_ASSETS
from db.models import SCHEMA_SQL

logger = logging.getLogger(__name__)


async def init_db():
    """Veritabanını oluşturur ve tabloları başlatır."""
    # data klasörünü oluştur
    db_dir = os.path.dirname(DATABASE_PATH)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)

    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.executescript(SCHEMA_SQL)
        await db.commit()
    logger.info(f"Veritabanı başlatıldı: {DATABASE_PATH}")


async def _get_db():
    """Veritabanı bağlantısı döner."""
    db = await aiosqlite.connect(DATABASE_PATH)
    db.row_factory = aiosqlite.Row
    return db


# ─── Kullanıcı İşlemleri ─────────────────────────────────────────────────────

async def get_user(chat_id: int) -> Optional[dict]:
    """Kullanıcıyı chat_id ile getirir."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM users WHERE chat_id = ?", (chat_id,)
        )
        row = await cursor.fetchone()
        return dict(row) if row else None


async def create_user(chat_id: int, username: str = None, first_name: str = None) -> dict:
    """Yeni kullanıcı kaydeder ve varsayılan varlıkları atar."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (chat_id, username, first_name) VALUES (?, ?, ?)",
            (chat_id, username, first_name)
        )

        # Varsayılan varlıkları ekle
        for symbol in DEFAULT_ASSETS:
            await db.execute(
                "INSERT OR IGNORE INTO user_assets (chat_id, symbol) VALUES (?, ?)",
                (chat_id, symbol.upper())
            )

        await db.commit()

    logger.info(f"Yeni kullanıcı kaydedildi: {chat_id} ({first_name})")
    return await get_user(chat_id)


async def get_all_users() -> list[dict]:
    """Tüm kayıtlı kullanıcıları döner."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("SELECT * FROM users")
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


# ─── Varlık İşlemleri ────────────────────────────────────────────────────────

async def get_user_assets(chat_id: int) -> list[str]:
    """Kullanıcının takip ettiği varlıkları döner."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute(
            "SELECT symbol FROM user_assets WHERE chat_id = ? ORDER BY added_at",
            (chat_id,)
        )
        rows = await cursor.fetchall()
        return [row[0] for row in rows]


async def add_asset(chat_id: int, symbol: str) -> bool:
    """Kullanıcıya varlık ekler. Eklendiyse True döner."""
    symbol = symbol.upper().strip()
    async with aiosqlite.connect(DATABASE_PATH) as db:
        try:
            await db.execute(
                "INSERT INTO user_assets (chat_id, symbol) VALUES (?, ?)",
                (chat_id, symbol)
            )
            await db.commit()
            logger.info(f"Varlık eklendi: {chat_id} → {symbol}")
            return True
        except aiosqlite.IntegrityError:
            return False  # Zaten mevcut


async def remove_asset(chat_id: int, symbol: str) -> bool:
    """Kullanıcıdan varlık çıkarır. Çıkarıldıysa True döner."""
    symbol = symbol.upper().strip()
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute(
            "DELETE FROM user_assets WHERE chat_id = ? AND symbol = ?",
            (chat_id, symbol)
        )
        await db.commit()
        return cursor.rowcount > 0


# ─── Günlük Özet İşlemleri ───────────────────────────────────────────────────

async def save_summary(chat_id: int, summary_text: str):
    """Günlük özeti kaydeder."""
    today = date.today().isoformat()
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            "INSERT INTO daily_summaries (chat_id, date, summary_text) VALUES (?, ?, ?)",
            (chat_id, today, summary_text)
        )
        await db.commit()


async def get_last_summary(chat_id: int) -> Optional[str]:
    """Kullanıcının en son özetini döner."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute(
            "SELECT summary_text FROM daily_summaries WHERE chat_id = ? ORDER BY created_at DESC LIMIT 1",
            (chat_id,)
        )
        row = await cursor.fetchone()
        return row[0] if row else None


async def get_today_summary(chat_id: int) -> Optional[str]:
    """Bugünün özetini döner."""
    today = date.today().isoformat()
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute(
            "SELECT summary_text FROM daily_summaries WHERE chat_id = ? AND date = ? ORDER BY created_at DESC LIMIT 1",
            (chat_id, today)
        )
        row = await cursor.fetchone()
        return row[0] if row else None


# ─── Konuşma Geçmişi İşlemleri ──────────────────────────────────────────────

async def save_message(chat_id: int, role: str, content: str):
    """Mesajı konuşma geçmişine kaydeder."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            "INSERT INTO conversations (chat_id, role, content) VALUES (?, ?, ?)",
            (chat_id, role, content)
        )
        await db.commit()


async def get_recent_messages(chat_id: int, limit: int = 10) -> list[dict]:
    """Son N mesajı döner (eski → yeni sırada)."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            """SELECT role, content, created_at FROM conversations
               WHERE chat_id = ?
               ORDER BY created_at DESC
               LIMIT ?""",
            (chat_id, limit)
        )
        rows = await cursor.fetchall()
        messages = [dict(row) for row in rows]
        messages.reverse()  # Eski → yeni sıra
        return messages


async def clear_old_conversations(chat_id: int, keep_last: int = 10):
    """Eski konuşmaları temizler, son N mesajı tutar."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            """DELETE FROM conversations WHERE chat_id = ? AND id NOT IN (
                SELECT id FROM conversations WHERE chat_id = ?
                ORDER BY created_at DESC LIMIT ?
            )""",
            (chat_id, chat_id, keep_last)
        )
        await db.commit()
