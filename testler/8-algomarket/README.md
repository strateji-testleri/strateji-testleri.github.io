# Test 8: AlgoMarket'teki hazır sistemler

**Kaynak:** [iDeal Algo Market](https://www.algomarket.com.tr), İdeal Data'nın kullanıcı formül paylaşım sitesi. Aralık 2026'da tarandı ve test edildi.

**Karar: BAŞARISIZ.** Test edilen 14 stratejinin hiçbiri 2019–26 ya da 2022–26 döneminde BIST30 hisselerini alıp tutmayı geçemedi. 2025–26'da öne geçen tek strateji TKE oldu. Ayarlarını değiştirip yıllara bölünce bunun yatay geçen piyasadan kaynaklandığı, kalıcı bir avantaj olmadığı görüldü.

## Sitede ne var

177 formül var: 71 indikatör, 34 sistem, 33 tarama, 21 robot ve 18 diğer. Tam liste: [algomarket_katalog.csv](algomarket_katalog.csv)

- **Formül kodları yalnızca üye girişiyle görülüyor.** Bu yüzden test edilen sistemleri, sitedeki açıklamalarına ve bilinen standart tanımlarına göre yeniden yazdım. Sitedeki kodun birebir aynısı değiller.
- **Robotların neredeyse hepsi strateji değil, emir gönderme kalıbı.** Hisse robot kalıbı, bakiyeli robot, parçalı emir, kademeye emir yazma ve Telegram bildirimi gibi araçlar bunlar. Kendi başlarına kâr üretmiyorlar; bir sistemin sinyalini borsaya iletiyorlar.
- **Getiri iddiası yok.** Sitedeki hiçbir formülde performans rakamı yayınlanmamış.
- **Kuralı açıklanmayan sistemler test dışı kaldı.** Angle attack, N-pole Gaussian, Randevolution, DarBant, DX_ATR_HLV ve ABCD bunlardan bazıları. Kodlarına erişilirse bunlar da aynı yöntemle test edilebilir.

## Test standardı

- **Hisseler:** BIST30'un 30 hissesi (Test 7'dekilerle aynı), günlük veri, Yahoo Finance.
- **İşlem:** Yalnızca uzun pozisyon. Sinyal kapanışta oluşuyor, işlem ertesi gün açılışta yapılıyor.
- **Maliyet:** Yön başı %0,1.
- **Ayarlar:** Her stratejinin bilinen varsayılan ayarı kullanıldı. Optimizasyon yapılmadı, böylece geçmişe uydurma yok.
- **Ölçü:** 30 hissedeki medyan getiri ve stratejinin alıp tutmayı geçtiği hisse sayısı.

## Sonuçlar

Her dönem için iki sayı var: medyan getiri ve stratejinin alıp tutmayı geçtiği hisse sayısı (30 hisse üzerinden).

| Strateji | 2019–26 medyan | 2019–26 geçen | 2022–26 medyan | 2022–26 geçen | 2025–26 medyan | 2025–26 geçen |
|---|---|---|---|---|---|---|
| **Alıp tut** | **+%1.568** | – | **+%525** | – | **+%6,7** | – |
| Darvas Box | +%685 | 3 | +%233 | 1 | −%12,7 | 7 |
| UT Bot (1, 10) | +%617 | 1 | +%99 | 2 | −%2,4 | 10 |
| UT Bot Heikin Ashi | +%589 | 3 | +%213 | 3 | −%10,5 | 9 |
| SuperTrend (10, 3) | +%551 | 2 | +%182 | 2 | −%12,4 | 9 |
| Parabolic SAR | +%413 | 0 | +%138 | 2 | −%3,3 | 10 |
| MACD (12, 26, 9) | +%392 | 1 | +%162 | 2 | −%8,4 | 10 |
| Heikin Ashi renk | +%389 | 0 | +%117 | 1 | −%11,4 | 5 |
| QQE | +%380 | 2 | +%107 | 2 | −%11,1 | 9 |
| TKE | +%317 | 3 | +%157 | 2 | **+%15,0** | **18** |
| SMA50 + ADX filtresi | +%238 | 0 | +%94 | 1 | −%19,5 | 6 |
| Turtle 55/20 | +%217 | 0 | +%135 | 1 | −%11,9 | 9 |
| Turtle 20/10 | +%185 | 0 | +%91 | 2 | −%8,9 | 6 |
| Ichimoku | +%102 | 0 | +%51 | 1 | −%6,6 | 10 |
| Paçal (RSI 30 al, +%5 sat) | +%25 | 0 | +%16 | 1 | +%9,6 | 17 |

Aynı dönemlerde dolar/TL ×9,7, ×3,5 ve ×1,44 oldu. 2025–26'daki en iyi sonuç olan TKE'nin +%15'i, dolar bazında yaklaşık −%20 ediyor.

Ayrıntılar: [sonuclar.csv](sonuclar.csv)

### TKE neden kazanan sayılmıyor

TKE'yi 12 ayar varyasyonuyla yıl yıl alıp tutmayla karşılaştırdım. 2019–2024 arasındaki 6 yılın neredeyse hepsinde gerideydi; 2022'de 15 ile 158 puan arası geride kaldı. Öne geçtiği yıllar yalnızca 2025 ve 2026, yani piyasanın yatay gittiği dönem.

TKE bir dipten alım sistemi. Yatay piyasada iyi, trend piyasasında kötü çalışıyor. Bugün hangi piyasada olduğumuzu önceden bilemediğimiz sürece bu bir avantaj değil.

Paçal örneği de az işlem yapıyor (2025–26'da medyan 3) ve uzun vadede alıp tutmanın çok gerisinde.

## Ders

Bu kütüphane, İdeal'de sistem yazmayı ve robota bağlamayı öğrenmek için faydalı. Ama hazır göstergelerin hiçbiri tek başına, varsayılan ayarla, BIST30 hisselerinde alıp tutmayı geçmedi.

Not: Test, sistemin pozisyonda olmadığı günlerde nakdin faiz kazanmadığını varsayıyor. 2023–26'daki yüksek TL faizleri hesaba katılsaydı, az işlem yapan sistemler biraz daha iyi görünürdü. Ama aynı faiz tek başına bu stratejilerin çoğundan fazla kazandırırdı.
