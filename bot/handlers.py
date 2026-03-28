"""
Telegram Bot — Komut ve mesaj handler'ları.
/start, /varlik, /ekle, /cikar, /ozet, /yardim komutları ve serbest metin soru-cevap.
"""

import logging

from telegram import Update
from telegram.ext import ContextTypes
from telegram.constants import ParseMode

from config.settings import ASSET_NAMES, ASSET_TICKER_MAP
from db.database import (
    get_user, create_user, get_user_assets,
    add_asset, remove_asset, get_today_summary,
    save_summary, save_message, get_recent_messages,
)
from agent.prompts import WELCOME_MESSAGE, HELP_MESSAGE
from agent.summary_generator import create_summary_for_user
from agent.market_agent import answer_question

logger = logging.getLogger(__name__)


# ─── /start ──────────────────────────────────────────────────────────────────

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Kullanıcı kaydı ve hoş geldin mesajı."""
    chat_id = update.effective_chat.id
    user = update.effective_user

    # Kullanıcıyı kaydet veya getir
    existing = await get_user(chat_id)
    if not existing:
        await create_user(
            chat_id=chat_id,
            username=user.username,
            first_name=user.first_name,
        )
        logger.info(f"Yeni kullanıcı: {user.first_name} ({chat_id})")

    # Varlık listesini al
    assets = await get_user_assets(chat_id)
    assets_display = "\n".join(
        f"  • {s} — {ASSET_NAMES.get(s, s)}" for s in assets
    )

    welcome = WELCOME_MESSAGE.format(assets_list=assets_display)

    await update.message.reply_text(
        welcome,
        parse_mode=ParseMode.MARKDOWN,
    )


# ─── /varlik ─────────────────────────────────────────────────────────────────

async def varlik_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Takip edilen varlıkları gösterir."""
    chat_id = update.effective_chat.id
    assets = await get_user_assets(chat_id)

    if not assets:
        await update.message.reply_text(
            "📋 Takip listende hiç varlık yok.\n"
            "/ekle <sembol> ile varlık ekleyebilirsin.",
        )
        return

    assets_display = "\n".join(
        f"  • {s} — {ASSET_NAMES.get(s, s)}" for s in assets
    )

    await update.message.reply_text(
        f"📊 *Takip Listesi:*\n\n{assets_display}\n\n"
        f"_Desteklenen: {', '.join(ASSET_TICKER_MAP.keys())}_",
        parse_mode=ParseMode.MARKDOWN,
    )


# ─── /ekle ───────────────────────────────────────────────────────────────────

async def ekle_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Varlık ekleme komutu."""
    chat_id = update.effective_chat.id

    if not context.args:
        await update.message.reply_text(
            "❌ Kullanım: /ekle <sembol>\n"
            f"Örnek: /ekle SP500\n\n"
            f"Desteklenen: {', '.join(ASSET_TICKER_MAP.keys())}",
        )
        return

    symbol = context.args[0].upper()

    if symbol not in ASSET_TICKER_MAP:
        await update.message.reply_text(
            f"❌ '{symbol}' desteklenmiyor.\n\n"
            f"Desteklenen varlıklar: {', '.join(ASSET_TICKER_MAP.keys())}",
        )
        return

    added = await add_asset(chat_id, symbol)
    if added:
        name = ASSET_NAMES.get(symbol, symbol)
        await update.message.reply_text(f"✅ {name} ({symbol}) takip listene eklendi!")
    else:
        await update.message.reply_text(f"ℹ️ {symbol} zaten takip listende var.")


# ─── /cikar ──────────────────────────────────────────────────────────────────

async def cikar_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Varlık çıkarma komutu."""
    chat_id = update.effective_chat.id

    if not context.args:
        await update.message.reply_text(
            "❌ Kullanım: /cikar <sembol>\n"
            "Örnek: /cikar DXY",
        )
        return

    symbol = context.args[0].upper()
    removed = await remove_asset(chat_id, symbol)

    if removed:
        name = ASSET_NAMES.get(symbol, symbol)
        await update.message.reply_text(f"✅ {name} ({symbol}) takip listenden çıkarıldı.")
    else:
        await update.message.reply_text(f"❌ '{symbol}' takip listende bulunamadı.")


# ─── /ozet ───────────────────────────────────────────────────────────────────

async def ozet_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Manuel sabah özeti üretir."""
    chat_id = update.effective_chat.id

    # Kullanıcıyı kontrol et
    user = await get_user(chat_id)
    if not user:
        await update.message.reply_text(
            "❌ Önce /start komutu ile kayıt olmalısın.",
        )
        return

    # Bekle mesajı
    wait_msg = await update.message.reply_text(
        "⏳ Piyasa özeti hazırlanıyor... Bu birkaç saniye sürebilir."
    )

    try:
        assets = await get_user_assets(chat_id)
        if not assets:
            await wait_msg.edit_text(
                "❌ Takip listende varlık yok. /ekle ile varlık ekle."
            )
            return

        # Özet üret
        summary = await create_summary_for_user(assets)

        # Özeti kaydet
        await save_summary(chat_id, summary)

        # Gönder — çok uzunsa böl
        await _send_long_message(update, summary)

        # Bekle mesajını sil
        await wait_msg.delete()

    except Exception as e:
        logger.error(f"Özet hatası ({chat_id}): {e}")
        await wait_msg.edit_text(
            "⚠️ Özet üretilirken bir hata oluştu. Lütfen tekrar deneyin."
        )


# ─── /yardim ─────────────────────────────────────────────────────────────────

async def yardim_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Yardım mesajını gösterir."""
    await update.message.reply_text(
        HELP_MESSAGE,
        parse_mode=ParseMode.MARKDOWN,
    )


# ─── Serbest Metin — Soru-Cevap ─────────────────────────────────────────────

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Kullanıcının serbest metin mesajlarını işler — Soru-cevap modu."""
    chat_id = update.effective_chat.id
    question = update.message.text

    # Kullanıcıyı kontrol et
    user = await get_user(chat_id)
    if not user:
        await update.message.reply_text(
            "❌ Önce /start komutu ile kayıt ol.",
        )
        return

    # Typing göstergesi
    await update.effective_chat.send_action("typing")

    try:
        # Kullanıcının sorusunu kaydet
        await save_message(chat_id, "user", question)

        # Bağlamları topla
        assets = await get_user_assets(chat_id)
        morning_summary = await get_today_summary(chat_id)
        recent_msgs = await get_recent_messages(chat_id, limit=10)

        # Konuşma geçmişini formatlama
        history_str = ""
        for msg in recent_msgs[:-1]:  # Son mesaj (şu anki soru) hariç
            role = "Kullanıcı" if msg["role"] == "user" else "Asistan"
            history_str += f"{role}: {msg['content']}\n"

        # Gemini ile yanıt üret
        answer = await answer_question(
            question=question,
            morning_summary=morning_summary or "",
            conversation_history=history_str,
            user_assets=", ".join(assets),
        )

        # Yanıtı kaydet
        await save_message(chat_id, "assistant", answer)

        # Gönder
        await _send_long_message(update, answer)

    except Exception as e:
        logger.error(f"Mesaj işleme hatası ({chat_id}): {e}")
        await update.message.reply_text(
            "⚠️ Yanıt üretilirken bir hata oluştu. Lütfen tekrar deneyin."
        )


# ─── Yardımcı Fonksiyonlar ──────────────────────────────────────────────────

async def _send_long_message(update: Update, text: str, max_length: int = 4096):
    """Telegram mesaj limitini aşan uzun mesajları bölerek gönderir."""
    if len(text) <= max_length:
        try:
            await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)
        except Exception:
            # Markdown parse hatası olursa düz metin olarak gönder
            await update.message.reply_text(text)
        return

    # Uzun mesajı parçala
    chunks = []
    while text:
        if len(text) <= max_length:
            chunks.append(text)
            break

        # En yakın satır sonuna göre böl
        split_pos = text.rfind("\n", 0, max_length)
        if split_pos == -1:
            split_pos = max_length

        chunks.append(text[:split_pos])
        text = text[split_pos:].lstrip("\n")

    for chunk in chunks:
        try:
            await update.message.reply_text(chunk, parse_mode=ParseMode.MARKDOWN)
        except Exception:
            await update.message.reply_text(chunk)
