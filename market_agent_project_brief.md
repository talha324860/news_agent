# Market Intelligence Agent — Proje Brief

## Ürün Özeti

Bireysel trader'lar için sabah 07:00'de (Türkiye saati) Telegram üzerinden kişiselleştirilmiş piyasa özeti gönderen, hafızalı ve soru-cevap yapabilen bir AI agent.

Basit bir haber botu değil — **agentic** bir sistem: veriyi yorumlar, bağlamı hatırlar, kullanıcı soru sorabilir.

---

## Problem

Trader'lar her sabah onlarca haber kaynağı, ekonomik takvim, Twitter/X ve Reddit'i takip etmek zorunda. Bu hem zaman alıcı hem de bilgi kirliliği yaratıyor. Mevcut araçlar (CryptoPanic, Messari, The Block) ya ham veri sunuyor ya da kurumsal kitleye hitap ediyor. Bireysel trader için kişiselleştirilmiş, AI destekli, Türkçe yorum yapan bir araç yok.

---

## Hedef Kullanıcı

- Bireysel trader / prosumer
- Kripto, FX, emtia veya hisse takip eden kişiler
- Öncelikli pazar: Türkiye + MENA (Türkçe, rakipsiz niş)

---

## Nasıl Çalışır

### 1. Veri toplama (her gün gece)
- Investing.com ekonomik takviminden **3 yıldızlı** (yüksek önemli) olaylar çekilir
- Apify Economic Calendar Actor kullanılır
- GNews / NewsAPI ile desteklenir (Trump konuşmaları, Fed açıklamaları, Japonya faizi vb.)
- Yahoo Finance / FRED API ile fiyat ve makro veri

### 2. Agentic yorum katmanı
Her veri için agent şunu üretir:
- Beklenti neydi?
- Önceki değer neydi?
- **Açıklanan veri beklentiden yüksek/düşük gelirse → ilgili varlık için POZİTİF mi NEGATİF mi?**
- Fiyat tahmini yapılmaz, kesin yön verilmez — sadece yansıma yönü

Örnek çıktı:
```
🇺🇸 PCE Enflasyon (15:30 TR)
Beklenti: %2.5 · Önceki: %2.4
→ Yüksek gelirse: Altın/BTC negatif · DXY pozitif
→ Düşük gelirse: Altın/BTC pozitif · DXY negatif
```

### 3. Kişiselleştirme
- Kullanıcı hangi varlıkları takip ettiğini belirtir (BTC, ETH, XAUUSD, NASDAQ, EURUSD vb.)
- Agent yalnızca o varlıkları etkileyen verileri öne çıkarır
- Kullanıcı profili veritabanında saklanır

### 4. Dağıtım — Telegram Bot (saat 07:00)
- Her sabah 07:00 TR saatinde otomatik mesaj
- Telegram Bot API (ücretsiz, geliştirici dostu)
- WhatsApp Business API ilerleyen aşamada eklenecek

---

## Otomasyondan Ayıran Şey — Agentic Fark

| Basit otomasyon | Bu agent |
|---|---|
| Haber çek → gönder | Veriyi yorumla, anlam üret |
| Herkese aynı mesaj | Her kullanıcıya kişisel özet |
| Günde bir tetikle | Beklenti sapması olursa anında flash alert |
| Kullanıcı pasif alıcı | Kullanıcı soru sorabilir, agent bağlamı hatırlar |
| Bağlam yok | Sabah özetini hafızada tutar, soru-cevapta kullanır |

### Hafıza Katmanları

1. **Kalıcı (DB — Supabase):** Kullanıcı profili, takip ettiği varlıklar, tercihler, son 30 gün özetleri
2. **Günlük (Redis):** O günün özeti, açıklanan veriler, beklenti vs gerçek sapmaları
3. **Oturum (Redis TTL 2 saat):** Son 10 mesaj — kullanıcı soru sorarken bağlam korunur
4. **Anlık (API çağrısı):** Kullanıcı soru sorarken canlı fiyat ve breaking news

### Kullanıcının Sorabileceği Soru Tipleri

**Veri yorumlama:**
- "Bu veri kripto için iyi mi kötü mü?"
- "Beklentiden çok sapınca ne olur?"
- "Fed bunu nasıl yorumlar?"

**Kaçırılan veriler:**
- "Gece ne açıklandı?"
- "Dün Fed ne dedi?"
- "Trump konuştu mu?"

**Varlık bazlı:**
- "BTC'yi bu hafta ne etkiler?"
- "Altın için bugün iyi gün mü?"
- "EURUSD neden düşüyor?"

**Gelecek olaylar:**
- "Bu hafta ne zaman dikkatli olmalıyım?"
- "Fed toplantısı ne zaman?"

**Kavram öğrenme:**
- "PCE nedir, CPI'dan farkı ne?"
- "Neden faiz artışı dolar güçlendirir?"

**Bot ayarları:**
- "BTC'yi listeme ekle"
- "Sadece kripto haberleri göster"

---

## Tech Stack

| Katman | Araç | Maliyet |
|---|---|---|
| Ekonomik takvim | Apify Economic Calendar Actor | ~$5/ay |
| Haber API | GNews veya NewsAPI | Ücretsiz plan |
| Fiyat verisi | Yahoo Finance (yfinance) | Ücretsiz |
| Makro veri | FRED API | Ücretsiz |
| AI özet | Claude API (Haiku → Sonnet) | ~$1-3/ay |
| Mesajlaşma | Telegram Bot API | Ücretsiz |
| Scheduler | Python APScheduler / cron | Ücretsiz |
| Hosting | Railway veya Render | ~$5/ay |
| Kullanıcı profilleri | SQLite → Supabase | Ücretsiz başlangıç |
| Oturum hafızası | Redis (Upstash) | Ücretsiz tier |

**MVP toplam maliyet: ~$10-15/ay**

---

## Sistem Prompt Yapısı

### Sabah özeti prompt'u (her sabah üretilen mesaj için)
```
Sen bir finansal piyasa asistanısın. Görevin bireysel trader'lara sabah piyasa özeti sunmak.

BUGÜNÜN VERİLERİ:
{ekonomik_takvim_verileri}

KULLANICI PROFİLİ:
Takip ettiği varlıklar: {btc, eth, xauusd, nasdaq}
Dil: Türkçe

KURALLAR:
- Her veri için sadece şunu söyle: beklenti ne, önceki ne
- Açıklanacak veri beklentiye göre yüksek/düşük gelirse bu varlıklar için
  POZİTİF mi NEGATİF mi yansır, sadece bunu belirt
- Fiyat tahmini yapma, kesin yön verme
- Sade ve kısa tut — trader sabah hızlı okur
- Kullanıcının takip ettiği varlıkları etkileyen verileri öne al
```

### Soru-cevap prompt'u (gün içi sorular için)
```
Sen bir finansal piyasa asistanısın.

BUGÜNÜN BAĞLAMI (sabah özeti):
{sabah_ozeti_metni}

AÇIKLANAN VERİLER (bugün):
{aciklanan_veriler_listesi}

KONUŞMA GEÇMİŞİ:
{son_6_mesaj}

KURALLAR:
- Bağlamı kullan, tekrar açıklama
- Kullanıcı kaçırdığı veriyi sorarsa bugünün verisinden cevap ver
- "Pozitif/negatif" basit dilini koru
- Eğer bilmiyorsan söyle, tahmin yürütme
- Kısa cevap ver — bu bir sohbet, rapor değil
```

---

## Build Yol Haritası

### Hafta 1–2: Veri pipeline + ilk özet
- Apify ile Investing.com 3★ eventleri çek
- FRED + GNews ile destekle
- Claude Haiku ile ilk özeti üret, kaliteyi test et

### Hafta 3–4: Telegram bot + scheduler
- Telegram botunu kur
- Her sabah 07:00'de otomatik gönderim (Turkey/Istanbul timezone)
- /start komutu ile kayıt, /varlik komutu ile takip listesi

### Hafta 5–6: Agentic katman — hafıza ve soru-cevap
- Redis ile günlük bağlam ve oturum hafızası
- Kullanıcı gün içinde soru sorabilsin
- Agent sabahki özeti bağlamda tutarak yanıtlasın

### Ay 2: Beta — ilk 50 kullanıcı
- Türk trader Telegram gruplarında organik paylaşım
- Türkçe özetle başla — bu pazarda rakip yok
- Geri bildirim topla, prompt'ları iyileştir

### Ay 3: Flash alert + sapma tespiti
- Beklenti vs gerçek fark büyükse (ör. CPI +0.5% sürpriz) anında alert
- Sapma skoru hesaplama
- Bu özellik en çok değer katan katman

### Ay 4+: Monetizasyon + WhatsApp
- Freemium model: günlük özet ücretsiz, flash alert + soru-cevap Pro ($9/ay)
- WhatsApp Business API entegrasyonu (task-specific bot olarak — Meta politikasına uygun)
- Stripe ile ödeme

---

## Rakip Konumlandırması

| Ürün | Hedef | Zayıf Yön |
|---|---|---|
| Messari | Kurumsal / Pro | Pahalı, bireysel değil |
| Kaito AI | Kripto araştırmacı | Genel, kişisel değil |
| The Block | Medya / kurumsal | Static, AI yorum yok |
| CryptoPanic | Bireysel | Ham veri, yorum yok, Türkçe yok |
| **Bu ürün** | **Bireysel trader** | **Kişisel AI özeti + hafıza + Türkçe** |

---

## Önemli Not — WhatsApp

Meta Ocak 2026'dan itibaren genel amaçlı AI chatbotlarını WhatsApp'ta yasakladı. Ancak **task-specific botlar** (belirli bir işlevi olan, asistan olmayan) bu yasak kapsamında değil. "Sabah piyasa özeti gönderen finansal haber botu" meşru bir use case. Bununla birlikte onay süreci 1–6 hafta sürebiliyor — bu yüzden önce Telegram'da doğrula, sonra WA'ya geç.

---

*Bu proje bireysel trader'lar için kişiselleştirilmiş, hafızalı, yorumlayan bir market intelligence agent'ı. Otomasyon değil — anlayan bir sistem.*
