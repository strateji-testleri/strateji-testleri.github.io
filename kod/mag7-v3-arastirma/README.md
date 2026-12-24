# MAG-7 V2'yi geliştirme araştırması (24 Aralık 2026)

Orijinal bota, sanal deftere ve Alpaca denemesine dokunulmadı.
Çalıştırma: `python3 arastirma.py` (1. tur), `python3 tur2.py` (2. tur).

- Seçim 2014-2019, sınav 2020-2026. Hisse listesi her yıl başında bir önceki yıl sonunun en büyük 7 ABD şirketi (elle derlendi, yaklaşık).
- Sinyal 1 gün gecikmeli, maliyet yön başı %0,05, %1 altı ayarlar atlanır.
- 1. tur: 7 fikirden C, D ve G seçim döneminde V2'yi geçti; sınav döneminde hiçbiri geçemedi. **Hiçbir değişiklik benimsenmedi.**
- 2. tur sınav verisi görüldükten sonra yapıldı, kanıtı daha zayıftır. 10 hisselik liste daha kötü; kaldıraç getiriyi artırıyor ama düşüşü de büyütüyor, Sharpe iyileşmiyor.
- V2 bu testte 2014-2026'da yıllık +%25,5, en büyük düşüş **-%35** (dondurulmuş 2014 listesinde -%27 idi).
