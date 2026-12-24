# MAG-7 V2: canlı (sanal) ileri test

Güncel durum: [durum.md](durum.md) · günlük kayıt: [gunluk.csv](gunluk.csv) · işlemler: [islemler.csv](islemler.csv)

Kaynak: `stratejitestleri/bist7-bot` deposundaki `mag7_v2_telegram_bot.py`. Kurallar 24 Aralık 2026'da donduruldu. Değişiklik gerekirse bu defter düzeltilmez, yeni defter açılır.

## Kurallar (botla birebir)

1. **Evren:** AAPL, MSFT, GOOGL, AMZN, NVDA, META, TSLA.
2. **Rejim:** SPY 200 günlük ortalamanın üstündeyse boğa, değilse savunma.
3. **Uygunluk:** Boğada kapanış > 50 EMA. Savunmada kapanış > 20 EMA, > 50 SMA ve 20 günlük getiri > %3.
4. **Skor:** (0,4×m20 + 0,4×m60 + 0,2×m120) ÷ (20 günlük yıllık volatilite + 0,05). Uygunlar içinde en yüksek skorlu tek hisse seçilir.
5. **Ağırlık:** min(1; 0,55 ÷ volatilite). Kapanış 20 EMA'nın altındaysa yarıya iner.
6. **Kalan pay:** Altın trendde ise (GLD > 50 SMA ve 20 günlük getiri > 0) GLD'ye, en fazla %50. Gerisi BIL (kısa vadeli hazine).
7. **3 dilim:** Portföy, son 3 işlem gününün dilimlerinin ortalamasına her gün dengelenir. Dilimler kayıttan değil, her gün fiyat verisinden yeniden hesaplanır (botun düzeltilmiş sürümüyle aynı).

> Not (24 Aralık 2026, ilk gün): Defter önce eksik dilimleri BIL sayarak açılmıştı (%33 AMZN). Botun dilim düzeltmesiyle uyumlu olsun diye ilk gün aynı gün içinde yeniden kaydedildi (%67 META, %33 AMZN). Sonuç görülmeden yapıldı; bundan sonra kurallar değişmez.
8. **İşlem:** Sinyal günü kapanış fiyatından, yön başı %0,05 maliyet. Başlangıç 100.000 $.

## Geçmiş test (2014–2026, maliyet dahil, 1 gün gecikmeli uygulama)

| | Yıllık | En büyük düşüş | Sharpe |
|---|---|---|---|
| MAG-7 V2 (bugünkü Mag-7 listesi) | +%66,6 | −%27,8 | 1,65 |
| Aynı kurallar, 2014 başının en büyük 7 hissesi | +%22,8 | −%27,2 | 1,03 |
| Aynı kurallar, 2019 başının en büyük 7 hissesi (2019–26) | +%31,4 | −%27,7 | 1,23 |
| QQQ al-tut (2014–26) | +%18,0 | −%35,1 | 0,87 |

Bugünkü listeyle çıkan +%67 geriye bakarak seçilmiş hisselerden şişiyor; kârın en büyük kısmı NVDA ve TSLA'dan geliyor. **Gerçekçi beklenti, geriye bakmadan seçilmiş listelerdeki sonuçtur: QQQ'dan yılda birkaç puan fazla, düşüşü daha sığ.**

## Değerlendirme ölçütleri (sonuç görülmeden önce yazıldı, değiştirilmez)

- **Durdurma:** Zirveden düşüş −%35'i geçerse (geçmiş testteki en kötü −%28) defter kapanır ve strateji "bozuldu" sayılır.
- **3 ay (Mart 2027 sonu):** Sadece mekanik kontrol: sinyal, işlem ve maliyet beklendiği gibi mi? Getiri karşılaştırması bu sürede anlamlı değil.
- **12 ay (Aralık 2027):** Portföy getirisi QQQ'nun en az 5 puan altındaysa ve düşüş QQQ'dan sığ değilse strateji başarısız sayılır.
- Gerçek paraya geçiş, en erken 12 aylık sonuçtan sonra ve ayrıca konuşularak.
