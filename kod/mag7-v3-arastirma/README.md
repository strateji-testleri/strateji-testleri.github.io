# MAG-7 V2'yi geliştirme araştırması (24 Aralık 2026)

Orijinal bota, sanal deftere ve Alpaca denemesine dokunulmadı.
Çalıştırma: `python3 arastirma.py` (1. tur), `python3 tur2.py` (2. tur).

- Seçim 2014-2019, sınav 2020-2026. Hisse listesi her yıl başında bir önceki yıl sonunun en büyük 7 ABD şirketi (elle derlendi, yaklaşık).
- Sinyal 1 gün gecikmeli, maliyet yön başı %0,05, %1 altı ayarlar atlanır.
- 1. tur: 7 fikirden C, D ve G seçim döneminde V2'yi geçti; sınav döneminde hiçbiri geçemedi. **Hiçbir değişiklik benimsenmedi.**
- 2. tur sınav verisi görüldükten sonra yapıldı, kanıtı daha zayıftır. 10 hisselik liste daha kötü; kaldıraç getiriyi artırıyor ama düşüşü de büyütüyor, Sharpe iyileşmiyor.
- V2 bu testte 2014-2026'da yıllık +%25,5, en büyük düşüş **-%35** (dondurulmuş 2014 listesinde -%27 idi).

## V2 + BTC günlük trend (`karma_btc.py`)

Test 9 kuralı BTC'ye uygulandı; paylar (%10/20/30) önceden sabitlendi, aylık dengeleme, BTC maliyeti yön başı %0,2.

- 2020-26, %20 pay: yıllık +%34,1 (V2 +%31,1), Sharpe 1,23 (1,06), en büyük düşüş -%37 (-%35). Günlük korelasyon 0,18.
- 2022-26: getiri artmıyor (+%20,2'ye karşı +%20,7). Kazancın kaynağı 2015-2021 BTC yükselişi.
- V2'nin en kötü döneminde (Kasım 2021 - Kasım 2022) BTC trend de -%46: **düşüşü azaltma beklentisi doğrulanmadı.**
- BTC trendinin fazla getirisi sıfır varsayılırsa karma +%24,8'e iner. Canlı denemeye eklenmedi.

## Ayar sağlamlığı (`saglamlik.py`) ve topluluk (`topluluk.py`)

- Tüm ayarlar rastgele ±%30 oynatıldı (200 deneme, 2014-26, yıllık güncel liste): medyan yıllık +%21,2, %5-%95 aralığı +%16,9 / +%25,0. V2 (+%25,5) kendi komşularının %97'sinden iyi: ayarlar şanslı bir noktada, **gerçekçi beklenti ~+%21**. Ayarların %88'i QQQ'nun getirisini (+%18,0), %55'i Sharpe'ını geçiyor.
- Aynı filtrelerle hisse rastgele seçilirse medyan +%10,0; V2 bunların %99,5'inden iyi: momentum seçimi işe yarıyor.
- 40 komşu ayarın ortalaması (4 bağımsız grup): +%21,1 ile +%22,3 arası, düşüş -%32 ile -%34, yılda ~600 emir. V2'den iyi değil, benimsenmedi.
