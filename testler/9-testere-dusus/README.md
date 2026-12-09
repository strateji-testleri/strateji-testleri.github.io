# Test 9: Testere ve düşüş piyasasında tüm stratejiler (son 1 yıl)

**Dönem:** 9 Aralık 2025 – 9 Aralık 2026. Aralık 2026'da test edildi.

**Kapsam:** Test 7 ve Test 8'deki 38 stratejinin hepsi aynı standartla yeniden hesaplandı:
- 30 BIST30 hissesi, günlük veri, yalnızca uzun pozisyon
- İşlem ertesi gün açılışta, yön başı %0,1 maliyet
- Optimizasyon gerektirenlerde ayar, test penceresinden önceki veriyle seçildi

**Karar: KISMEN.**
- **Düşüşte ve testerede:** Stratejilerin çoğu alıp tutmaktan daha az kaybetti; birkaçı hafif artıda.
- **Kâr eden yok:** En iyi sonuç TL bazında +%4,9. Dolar/TL bu dönemde %20 arttı, yani bu dolar bazında zarar.
- **İstisna, paçal:** 2019–2026'nın tüm düşüş ve testere yıllarında tutarlı biçimde küçük kâr etti (aşağıda "Ek inceleme"). Ancak stopsuz olduğu için kuyruk riski taşıyor.
- **Avantaj kalıcı değil:** Kayıptan koruyanlar zamanın çoğunda piyasa dışında kalıyor. Aynı stratejiler yükselen hisselerde ve önceki yıllarda alıp tutmanın çok gerisinde.

## Son 1 yılda piyasa

- **XU030:** Yılı +%11,8 ile bitirdi. Aylık getiriler +%24 ile −%10 arasında sürekli yön değiştirdi. 11 Mayıs – 25 Kasım arasında −%22,6 düştü.
- **Hisseler:** Yıl sonundaki değişimlerine göre üç gruba ayrıldı.

| Grup | Tanım | Hisseler | Alıp tut medyanı | Azami düşüş medyanı |
|---|---|---|---|---|
| **Düşüş** | Yılda −%10'dan fazla düşen | AKBNK, EKGYO, FROTO, GUBRF, ISCTR, MGROS, PETKM, PGSUS, SAHOL, SASA, SISE, TCELL, TTKOM, YKBNK (14) | −%20,2 | −%43 |
| **Testere** | Yılı ±%10 içinde bitirdi, yol boyunca %40–90 salındı | AEFES, ENKAI, GARAN, KCHOL, TAVHL, TRALT, TRMET, VAKBN (8) | −%0,2 | −%33 |
| Yükseliş (kıyas) | Yılda +%10'dan fazla çıkan | ASELS, ASTOR, BIMAS, EREGL, KRDMD, THYAO, TOASO, TUPRS (8) | +%41,1 | −%29 |

Bu gruplama yılın sonunda bakılarak yapıldı. Gerçekte bir hissenin hangi gruba gireceğini önceden bilemezsiniz. Bu yüzden asıl ölçü, aşağıdaki "30 hissenin tamamı" tablosu.

## Sonuçlar

Tablolarda "Strateji azami düşüşü", yani sermayenin zirveden en fazla ne kadar gerilediği, düşüş ve testere piyasasında getiri kadar önemli.

### Düşüş hisseleri (14 hisse): alıp tut −%20,2

| Strateji | Medyan getiri | Alıp tutmayı geçen | Strateji azami düşüşü |
|---|---|---|---|
| Paçal Sistem Örnek (#91) | +%4,9 | 14/14 | – |
| Örnek Sistem Kurgusu (#72) | +%4,0 | 13/14 | −%6 |
| İzleyen Stop Kullanma (#93) | +%3,4 | 14/14 | −%7 |
| UT Bot Alerts (#142) | +%0,8 | 13/14 | −%24 |
| SuperTrend (21,2), Test 7 adayı | −%3,0 | 13/14 | −%26 |
| Hisse başı optimize (videodaki yöntem) | −%12,2 | 13/14 | −%27 |
| DX_ATR_HLV (#29), en kötü | −%27,9 | 5/14 | −%43 |

### Testere hisseleri (8 hisse): alıp tut −%0,2

| Strateji | Medyan getiri | Alıp tutmayı geçen | Strateji azami düşüşü |
|---|---|---|---|
| angle attack (#204) | +%13,0 | 6/8 | −%17 |
| Paçal Sistem Örnek (#91) | +%5,3 | 5/8 | – |
| Ichimoku | +%4,3 | 5/8 | −%17 |
| SuperTrend (21,2), Test 7 adayı | −%10,8 | 1/8 | −%29 |
| Örnek Sistem 1: PSAR+ADX+TTI (#15), en kötü | −%16,3 | 1/8 | −%31 |

Testerede trend takip sistemleri (SuperTrend, QQE, PSAR, Heikin Ashi) en çok zarar eden grup oldu. Sürekli yön değiştiren fiyat bu sistemlere geç girip geç çıkarttı.

### XU030 düşüş dönemi, 30 hisse (11.05–25.11.2026): alıp tut −%25,4

| Strateji | Medyan getiri | Alıp tutmayı geçen | Strateji azami düşüşü |
|---|---|---|---|
| Paçal Sistem Örnek (#91) | +%4,8 | 28/30 | – |
| Örnek Sistem Kurgusu (#72) | %0,0 | 23/30 | −%2 |
| ZeroLag Volatility Breakout (#130) | %0,0 | 26/30 | %0 (hiç işlem yok) |
| İzleyen Stop Kullanma (#93) | −%1,7 | 27/30 | −%7 |
| SuperTrend (21,2), Test 7 adayı | −%13,9 | 19/30 | −%18 |
| Parabolic SAR, en kötü | −%25,1 | 21/30 | −%26 |

### 30 hissenin tamamı, son 1 yıl: alıp tut −%9,1

| Strateji | Medyan getiri | Alıp tutmayı geçen | Piyasada kalma süresi |
|---|---|---|---|
| Paçal Sistem Örnek (#91) | +%4,9 | 19/30 | düşük |
| Örnek Sistem Kurgusu (#72) | +%2,4 | 18/30 | %11 |
| Ichimoku | +%1,6 | 18/30 | %20 |
| UT Bot Alerts (#142) | +%1,6 | 17/30 | %51 |
| TKE (#198) | +%1,1 | 17/30 | %48 |
| angle attack (#204) | %0,0 | 20/30 | %23 |
| SuperTrend (21,2), Test 7 adayı | −%2,7 | 16/30 | %47 |
| Hisse başı optimize (videodaki yöntem) | −%7,1 | 17/30 | %51 |
| DX_ATR_HLV (#29), en kötü | −%11,5 | 11/30 | %52 |

38 stratejinin tamamı: [son1yil_tum30.csv](son1yil_tum30.csv) ve [rejim_sonuclari.csv](rejim_sonuclari.csv)

### Yükseliş hisseleri (8 hisse): aynı stratejilerin bedeli

Bu grupta alıp tutmanın medyanı +%41,1. Düşüşte koruyan stratejiler burada yükselişi neredeyse tamamen kaçırdı:

| Strateji | Yükselişteki medyan getiri |
|---|---|
| Paçal (#91) | +%4,9 |
| Örnek Sistem Kurgusu (#72) | +%1,7 |
| İzleyen Stop Kullanma (#93) | +%1,3 |
| angle attack (#204) | +%1,4 |
| Ichimoku | +%0,9 |

Yükseliş grubunda en iyisi Randevolution (+%38,5) oldu, ama düşüş grubunda −%22,3 ile en kötülerdendi.

**Hiçbir strateji üç rejimin üçünde de iyi değil.** Düşüşte koruyan yükselişi kaçırıyor, yükselişi yakalayan düşüşte batıyor.

### Endekste (XU030) trend takibi: son 1 yıl iyi, önceki yıllar kötü

Son 1 yılda XU030 üzerinde Parabolic SAR +%28 (endeks +%12), SuperTrend (21,2) +%21 kazandı; SuperTrend'in azami düşüşü −%9, endeksinki −%23. Aynı sistemlerin yıl yıl endeksle farkı (puan):

| Strateji | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|
| Parabolic SAR | −4 | −6 | +11 | −103 | −44 | −32 | −22 | +17 |
| SuperTrend (21,2) | +10 | +5 | −4 | −56 | −45 | −36 | −28 | +7 |
| UT Bot Heikin Ashi | 0 | +10 | +10 | −85 | −23 | −26 | −13 | +14 |
| SistemMacd (#64) | −7 | +1 | 0 | −116 | −29 | −14 | −34 | +8 |

2026'daki başarı, 2022–2025'te her yıl yaşanan büyük geride kalışı telafi etmiyor.

Ayrıntılar: [xu030_yillik.csv](xu030_yillik.csv)

## Ek inceleme: Paçal ve angle attack, 2019–2026'nın tüm düşüş ve testere yılları

Son 1 yıl tek başına küçük bir örnek. Bu yüzden 2019–2026 arasındaki her hisse-yılını aynı kurala göre sınıflandırdım:
- Düşüş: yılda −%10'dan fazla düşüş, 37 hisse-yılı
- Testere: yılı ±%10 içinde bitirme, 40 hisse-yılı
- Yükseliş: 159 hisse-yılı

| | Düşüş yılları | Testere yılları | Yükseliş yılları |
|---|---|---|---|
| Alıp tut, medyan | −%14,6 | −%0,5 | +%56,7 |
| **Paçal**, medyan | **+%7,6** | **+%6,3** | +%4,8 |
| Paçal, artıda biten yıl | **%81** | **%88** | %76 |
| Paçal, alıp tutmayı geçen | **%97** | **%73** | %1 |
| Paçal, en kötü yıl | −%12,7 | −%6,4 | −%6,3 |
| angle attack, medyan | %0,0 | %0,0 | %0,0 |
| angle attack, artıda biten yıl | %32 | %38 | %48 |
| angle attack, en kötü yıl | −%33,1 | −%32,9 | −%34,2 |

Hisse-yılı bazında tüm veri: [pacal_angle_hisse_yili.csv](pacal_angle_hisse_yili.csv)

**Paçal: düşüş ve testerede tutarlı, ama küçük ve riskli bir kazanç.**
- 77 düşüş/testere yılının yaklaşık beşte dördünde artıda bitti. Bu, test edilen 38 strateji arasında rejimden bağımsız tutarlılık gösteren tek sonuç.
- Kazancın büyüklüğü sınırlı: işlem başına hedef %5, yılda medyan +%6–8.
- Sermaye zamanın çoğunda boşta: düşüş yıllarında günlerin yalnız %15'inde, testere yıllarında %7'sinde pozisyonda. Boştaki para faizde tutulabilirse paçal, faizin üstüne birkaç puan ekleyen bir yöntem olarak düşünülebilir.
- **Stop yok, risk kuyrukta.** Düşüş yıllarının %27'si elde zararda pozisyonla bitti. Yıl içi anlık zarar en kötü durumda −%41'e indi. Son 1 yılda SASA (−%12,7), PETKM (−%11,1) ve SAHOL (−%7,8) zararla kapandı. Toparlanmayan bir hissede zarar sınırsız büyüyebilir.
- Yükseliş yıllarında da artıda, ama alıp tutmanın çok gerisinde (+%4,8'e karşı +%56,7).

**angle attack: son 1 yıldaki sonuç şanstı.** 8 testere hissesindeki +%13, 40 testere yılının tamamına bakınca medyan %0'a iniyor; yılların yalnız %38'i artıda. Düşüş yıllarında da üçte ikisi sıfırda ya da ekside. Ayrıca son 1 yıldaki düşüş grubunda bazı hisselerde ağır zarar etti: AKBNK −%28, SASA −%30, ISCTR −%17.

## Dikkat edilmesi gerekenler

- **Nakit faiz hesaba katılmadı.** Test, pozisyonsuz günlerde paranın faiz kazanmadığını varsayıyor. 2026'da TL mevduat ve para piyasası faizleri yüksekti. Zamanın %50–90'ında piyasa dışında kalan bir stratejinin +%0–5'lik sonucu, parayı faizde tutmanın çok gerisinde kalır.
- **Dolar bazında herkes zararda.** Dolar/TL +%20. En iyi strateji (+%4,9 TL) dolar bazında yaklaşık −%13.
- **Paçal sisteminin getirisi farklı ölçülüyor.** Getiri, kullandığı en yüksek sermayeye oranlanıyor ve çoğu zaman sermayenin büyük kısmı boşta duruyor. Azami düşüşü bu yüzden hesaplanmadı.
- **Örnek küçük.** Tek bir yıl, 8–14 hisselik gruplar. Bu kadar az veriyle bir stratejinin "işe yaradığı" söylenemez.

## Ders

Düşüş ve testere piyasasında bu sistemlerin işe yarayan tek yanı, zamanın çoğunda piyasa dışında kalmaları. Bu bir kâr kaynağı değil, kayıp azaltma. Bunun bedeli de yükseliş yıllarında ödeniyor: 2022–2025 boyunca aynı sistemler alıp tutmanın çok gerisinde kaldı.

Rejimi önceden bilmeden, bu kütüphanedeki hiçbir strateji alıp tutmaya ya da faize karşı güvenilir bir üstünlük sağlamıyor.

## Yeniden üretmek için

```
pip install yfinance pandas
python3 ../7-ideal-bist30/backtest.py   # veriyi indirir
python3 rejim_testi.py
```
