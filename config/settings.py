"""
Market Intelligence Agent — Konfigürasyon
Tüm ayarlar ve API key'leri bu modülden yönetilir.
"""

import os
from dotenv import load_dotenv

# .env dosyasını yükle
load_dotenv()


# ─── API Key'leri ────────────────────────────────────────────────────────────

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
APIFY_API_TOKEN = os.getenv("APIFY_API_TOKEN")
GNEWS_API_KEY = os.getenv("GNEWS_API_KEY")
FRED_API_KEY = os.getenv("FRED_API_KEY")


# ─── Gemini Model ────────────────────────────────────────────────────────────

GEMINI_MODEL = "gemini-2.5-flash"
GEMINI_TEMPERATURE = 0.3  # Düşük temperature — tutarlı, güvenilir çıktı


# ─── Varsayılan Varlık Listesi ───────────────────────────────────────────────

DEFAULT_ASSETS = ["BTC", "ETH", "XAUUSD", "NASDAQ", "EURUSD", "DXY"]

# yfinance sembol eşleme (kullanıcı-dostu isim → yfinance ticker)
ASSET_TICKER_MAP = {
    "BTC": "BTC-USD",
    "ETH": "ETH-USD",
    "XAUUSD": "GC=F",
    "NASDAQ": "NQ=F",
    "EURUSD": "EURUSD=X",
    "DXY": "DX-Y.NYB",
    "SP500": "ES=F",
    "USDTRY": "TRY=X",
}

# Varlık Türkçe isimleri
ASSET_NAMES = {
    "BTC": "Bitcoin",
    "ETH": "Ethereum",
    "XAUUSD": "Altın (XAU/USD)",
    "NASDAQ": "NASDAQ 100",
    "EURUSD": "Euro/Dolar",
    "DXY": "Dolar Endeksi",
    "SP500": "S&P 500",
    "USDTRY": "Dolar/TL",
}


# ─── Zamanlama ───────────────────────────────────────────────────────────────

TIMEZONE = "Europe/Istanbul"
MORNING_SUMMARY_HOUR = 7   # Sabah 07:00
MORNING_SUMMARY_MINUTE = 0


# ─── Veritabanı ──────────────────────────────────────────────────────────────

DATABASE_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "market_agent.db")


# ─── Haber Anahtar Kelimeleri ────────────────────────────────────────────────

NEWS_KEYWORDS = [
    "Federal Reserve", "Fed", "ECB", "interest rate", "inflation",
    "CPI", "PCE", "GDP", "unemployment", "nonfarm payrolls",
    "Trump", "tariff", "trade war", "sanctions",
    "Bitcoin", "crypto", "cryptocurrency",
    "gold", "oil", "crude",
    "Bank of Japan", "BOJ", "PBOC",
    "recession", "rally", "crash",
]


# ─── FRED Serileri ───────────────────────────────────────────────────────────

FRED_SERIES = {
    "FEDFUNDS": "Fed Faiz Oranı",
    "CPIAUCSL": "Tüketici Fiyat Endeksi (CPI)",
    "UNRATE": "İşsizlik Oranı",
    "DGS10": "10 Yıllık ABD Tahvil Faizi",
    "T10YIE": "10 Yıllık Enflasyon Beklentisi",
}


# ─── Loglama ─────────────────────────────────────────────────────────────────

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"


# ─── Doğrulama ───────────────────────────────────────────────────────────────

def validate_config():
    """Zorunlu API key'lerinin mevcut olduğunu doğrular."""
    errors = []
    if not TELEGRAM_BOT_TOKEN:
        errors.append("TELEGRAM_BOT_TOKEN tanımlı değil")
    if not GOOGLE_API_KEY:
        errors.append("GOOGLE_API_KEY tanımlı değil")
    if errors:
        raise ValueError(
            "Eksik konfigürasyon:\n" + "\n".join(f"  • {e}" for e in errors)
        )

    warnings = []
    if not APIFY_API_TOKEN:
        warnings.append("APIFY_API_TOKEN yok — ekonomik takvim çalışmayacak")
    if not GNEWS_API_KEY:
        warnings.append("GNEWS_API_KEY yok — haber çekme çalışmayacak")
    if not FRED_API_KEY:
        warnings.append("FRED_API_KEY yok — makro veri çalışmayacak")

    return warnings
