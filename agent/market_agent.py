"""
Market Agent — Gemini LLM entegrasyonu.
LangChain + Gemini 2.5 Flash ile sabah özeti üretimi ve soru-cevap.
"""

import logging
import os
from typing import Optional

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from config.settings import GOOGLE_API_KEY, GEMINI_MODEL, GEMINI_TEMPERATURE
from agent.prompts import MORNING_SUMMARY_PROMPT, QA_PROMPT

logger = logging.getLogger(__name__)

# Gemini API key'i ortam değişkenine ata
os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY or ""


def _get_llm() -> ChatGoogleGenerativeAI:
    """Gemini LLM instance'ı oluşturur."""
    return ChatGoogleGenerativeAI(
        model=GEMINI_MODEL,
        temperature=GEMINI_TEMPERATURE,
    )


async def generate_morning_summary(
    economic_calendar: str,
    news: str,
    prices: str,
    macro_data: str,
    user_assets: str,
) -> str:
    """
    Sabah piyasa özetini Gemini ile üretir.

    Args:
        economic_calendar: Ekonomik takvim verisi (string formatında)
        news: Haber özetleri (string formatında)
        prices: Fiyat verisi (string formatında)
        macro_data: Makro göstergeler (string formatında)
        user_assets: Kullanıcının takip ettiği varlıklar (virgülle ayrılmış)

    Returns:
        str: Telegram mesajı formatında sabah özeti
    """
    try:
        llm = _get_llm()

        prompt = ChatPromptTemplate.from_template(MORNING_SUMMARY_PROMPT)
        chain = prompt | llm | StrOutputParser()

        result = await chain.ainvoke({
            "economic_calendar": economic_calendar,
            "news": news,
            "prices": prices,
            "macro_data": macro_data,
            "user_assets": user_assets,
        })

        logger.info("Sabah özeti başarıyla üretildi")
        return result

    except Exception as e:
        logger.error(f"Sabah özeti üretim hatası: {e}")
        return (
            "⚠️ *Özet Üretim Hatası*\n\n"
            "Sabah özeti oluşturulurken bir hata meydana geldi. "
            "Lütfen daha sonra /ozet komutu ile tekrar deneyin."
        )


async def answer_question(
    question: str,
    morning_summary: str,
    conversation_history: str,
    user_assets: str,
) -> str:
    """
    Kullanıcının sorusunu sabah özeti bağlamında yanıtlar.

    Args:
        question: Kullanıcının sorusu
        morning_summary: Bugünün sabah özeti
        conversation_history: Son mesajlar (bağlam)
        user_assets: Kullanıcının takip ettiği varlıklar

    Returns:
        str: Yanıt metni
    """
    try:
        llm = _get_llm()

        prompt = ChatPromptTemplate.from_template(QA_PROMPT)
        chain = prompt | llm | StrOutputParser()

        result = await chain.ainvoke({
            "morning_summary": morning_summary or "Henüz bugün için özet üretilmedi.",
            "conversation_history": conversation_history or "Konuşma geçmişi yok.",
            "user_assets": user_assets,
            "question": question,
        })

        logger.info(f"Soru yanıtlandı: {question[:50]}...")
        return result

    except Exception as e:
        logger.error(f"Soru-cevap hatası: {e}")
        return (
            "⚠️ Yanıt üretilirken bir hata oluştu. "
            "Lütfen biraz sonra tekrar deneyin."
        )
