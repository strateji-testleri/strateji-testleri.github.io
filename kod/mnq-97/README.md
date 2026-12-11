# Test 11–12: "%97 kazanma oranı" (MNQ, NY sabah seansı)

Kaynak: @zoofxing'in X videosu. Gösterge (MAXALGO / Simple Signals) kapalı kaynak; ayarlar videodaki ekrandan okunup yaklaşık kodlandı.

Sırayla: `python3 fetch.py` (Yahoo NQ=F 1/2/5 dk), `python3 run.py` (ana test ve varyantlar), `python3 rand.py` (aynı stop dağılımıyla rastgele giriş), `python3 charts.py` (img/16–17).

Kurallar: düşen mum(lar)dan sonraki ilk yeşil mum + MACD uyumsuzluğu (son 10 mum / önceki 20 mum), giriş sonraki mumun açılışı, stop sinyal mumunun 2 tik ötesi, hedef 5 puan, 08:30–11:00 NY. Maliyet: 1,24 $ komisyon + 1 tik kayma (giriş ve stop).
Not: Yahoo 1 dk veriyi sadece son 30 gün için veriyor; sonuçlar indirme tarihine göre değişir.

## Renko 64/16 (videodaki grafik)
`python3 renko2.py`: 1 dk barlardan UniRenko benzeri tuğla (trend 16 tik, dönüş 64 tik) üretir, dönüş tuğlası + MACD uyumsuzluğu sinyalinde bir sonraki dakikanın açılışında girer. İki dakika içi fiyat sırası varsayımı (`close`, `flip`) × kötümser/iyimser. `charts.py`'den önce çalıştırılmalı.
`run_renko.py`: girişin tuğla kapanışında yapıldığı sürüm; dakika içi yolu düz çizgi varsaydığı için ileriyi görme etkisi taşır, sadece karşılaştırma için.
