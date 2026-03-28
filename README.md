# 🤖 Market Intelligence Agent

Bireysel trader'lar için her sabah Telegram üzerinden kişiselleştirilmiş piyasa özeti gönderen, hafızalı ve soru-cevap yapabilen bir AI ajanıdır. 

**Gemini 2.5 Flash** modeliyle desteklenen bu bot, Investing.com'dan ekonomik takvim, haber kaynaklarından son gelişmeleri, Yahoo Finance üzerinden varlık fiyatlarını ve FRED üzerinden makro ekonomik verileri çekerek size özel yorumlanmış bir özet sunar.

## Özellikler

- **Sabah Özeti (07:00):** Her sabah otomatik olarak önemli ekonomik olayları ve varlık fiyatlarındaki değişimleri analiz edip gönderir.
- **Soru-Cevap (Hafızalı):** Gün içinde "Faiz kararı kriptoyu nasıl etkiler?" tarzı sorular sorabilirsiniz. Bot önceki mesajları hatırlar.
- **Kişiselleştirme:** İlgilendiğiniz varlıkları (`/ekle BTC`, `/cikar ETH`) belirleyebilirsiniz.
- **Gerçek Zamanlı Veri:** yfinance, FRED, Apify ve GNews ile güncel ve doğru veri akışı.

---

## Kurulum (Lokal)

Kendi bilgisayarınızda çalıştırmak için:

1. Bu depoyu klonlayın:
   ```bash
   git clone <repo-url>
   cd trade_agent
   ```

2. Gerekli bağımlılıkları yükleyin:
   ```bash
   python -m venv venv
   # Windows için:
   .\venv\Scripts\activate
   # Mac/Linux için:
   source venv/bin/activate
   
   pip install -r requirements.txt
   ```

3. `.env` dosyasını oluşturun:
   `.env.example` dosyasının adını `.env` olarak değiştirin ve içine kendi API anahtarlarınızı ekleyin:
   ```
   TELEGRAM_BOT_TOKEN=sizin_telegram_bot_tokeniniz
   GOOGLE_API_KEY=sizin_gemini_api_anahtariniz
   APIFY_API_TOKEN=sizin_apify_anahtariniz (Opsiyonel)
   GNEWS_API_KEY=sizin_gnews_anahtariniz (Opsiyonel)
   FRED_API_KEY=sizin_fred_anahtariniz (Opsiyonel)
   ```

4. Bot'u başlatın:
   ```bash
   python main.py
   ```

---

## 🚀 Sunucuya Yükleme (Deploy)

Bilgisayarınız kapalıyken bile botun 7/24 çalışıp sabahları mesaj atmasını sağlamak için projenizi bir bulut servisine (Render, Railway veya Heroku) yüklemeniz (deploy etmeniz) gerekir.

### Render.com ile Ücretsiz Deploy (Tavsiye Edilen)
1. Bu projeyi kendi GitHub hesabınıza yükleyin (push).
2. [Render.com](https://render.com/)'da hesap açın ve "New Web Service" yerine **"New Background Worker"** seçeneğine tıklayın.
3. GitHub deponuzu bağlayın.
4. Ayarları şu şekilde yapın:
   - **Environment:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python main.py` veya `worker: python main.py` (Procfile kullanılıyorsa)
5. **En Önemli Adım:** Render panelinde `Environment Variables` kısmına gelin ve `.env` dosyanızdaki **TÜM API Key'leri** (TELEGRAM_BOT_TOKEN, vb.) tek tek ekleyin.
6. "Create Worker" butonuna basın. Botunuz sunucuda başlayacaktır!

---

## 🛠️ Komutlar

- `/start` — Botu başlatır ve sisteme kaydınızı yapar.
- `/ozet` — O anki piyasa verileriyle sana özel yeni bir özet hazırlar.
- `/varlik` — Takip ettiğiniz tüm varlıkların listesini gösterir.
- `/ekle <sembol>` — Takip listenize yeni bir varlık ekler. (Örn: `/ekle TSLA`)
- `/cikar <sembol>` — Takip listenizden bir varlığı çıkarır. (Örn: `/cikar ETH`)
- `/yardim` — Tüm komutları sıralar.

---
*Not: API anahtarı girilmeyen veri kaynakları yerine boş liste döner ve sistem hata vermeden sadece olan verilerle özet oluşturmaya devam eder.*
