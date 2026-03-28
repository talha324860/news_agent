"""
Veritabanı tablo tanımları — SQL şemaları.
"""

SCHEMA_SQL = """
-- Kullanıcılar tablosu
CREATE TABLE IF NOT EXISTS users (
    chat_id     INTEGER PRIMARY KEY,
    username    TEXT,
    first_name  TEXT,
    language    TEXT DEFAULT 'tr',
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Kullanıcı takip ettiği varlıklar
CREATE TABLE IF NOT EXISTS user_assets (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id     INTEGER NOT NULL,
    symbol      TEXT NOT NULL,
    added_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (chat_id) REFERENCES users(chat_id),
    UNIQUE(chat_id, symbol)
);

-- Günlük özetler
CREATE TABLE IF NOT EXISTS daily_summaries (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id      INTEGER NOT NULL,
    date         TEXT NOT NULL,
    summary_text TEXT NOT NULL,
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (chat_id) REFERENCES users(chat_id)
);

-- Konuşma geçmişi (soru-cevap bağlamı)
CREATE TABLE IF NOT EXISTS conversations (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id     INTEGER NOT NULL,
    role        TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
    content     TEXT NOT NULL,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (chat_id) REFERENCES users(chat_id)
);

-- İndeksler
CREATE INDEX IF NOT EXISTS idx_user_assets_chat ON user_assets(chat_id);
CREATE INDEX IF NOT EXISTS idx_summaries_chat_date ON daily_summaries(chat_id, date);
CREATE INDEX IF NOT EXISTS idx_conversations_chat ON conversations(chat_id, created_at);
"""
