# Test 8: AlgoMarket'teki hazır sistemler

**Kaynak:** [iDeal Algo Market](https://www.algomarket.com.tr), İdeal Data'nın kullanıcı formül paylaşım sitesi. Aralık 2026'da tarandı ve test edildi.

**Karar: BAŞARISIZ.** 2. turda, sitedeki orijinal kodlardan çevrilen 22 stratejinin hiçbiri de alıp tutmayı geçemedi (aşağıda). 1. turda, açıklamalarından yeniden yazılan 14 stratejinin hiçbiri 2019–26 ya da 2022–26 döneminde BIST30 hisselerini alıp tutmayı geçemedi. 2025–26'da öne geçen tek strateji TKE oldu. Ayarlarını değiştirip yıllara bölünce bunun yatay geçen piyasadan kaynaklandığı, kalıcı bir avantaj olmadığı görüldü.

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

## 2. tur: üye girişiyle orijinal kodlar

Kullanıcı hesabıyla giriş yapıp 177 formülün kodunu okudum. Hesapta hiçbir değişiklik yapılmadı. Orijinal kodlar AlgoMarket üyelerine özel olduğu için depoya konmadı. Depoda yalnızca benim Python karşılıklarım var: [gercek_kod_testi.py](gercek_kod_testi.py)

### Kodlar ne çıkardı

**34 sistemden 19'unda test edilebilir al/sat kuralı var.** Buna 21 robotun içinden strateji barındıran 2'si de eklenince 21 strateji, paçal örneğiyle birlikte 22 test yapıldı.

Kalanlar strateji değil:
- **DarBant (#107):** En çok beğenilen formül, ama boş bir şablon. Yatay ve trend bölümlerinin içi yazılmamış.
- **Darvas BOX (#175):** Sinyal üretmiyor, yalnızca kutu çiziyor.
- **adad (#60):** Ortalama çizen bir gösterge.
- **Bakiyeli/limitli stratejiler (#152, #154):** Al/sat şartını kullanıcıya bırakıyor.
- **Gün sonu kapatan sistem (#20):** Gün içi verisi istiyor.
- **Üst periyottan yön alma (#180):** Başka bir sisteme bağlanan şablon.
- **Optimizasyon, getiri istatistiği ve stop/kâr al çizgileri (#105, #110, #90, #144):** Yardımcı kodlar.
- **Robotların 19'u:** Emir gönderme kalıbı.

**Kodlarda hatalar var:**
- **Örnek Sistem 4, Ichimoku (#18):** Al ve sat koşulunun ikisi de "A" yazıyor; sistem hiç satmıyor. Test dışı bırakıldı.
- **SistemABCD (#63):** Periyodu grafiğin son barına göre seçiyor. Bu, geçmiş testte geleceği görmek demek.
- **Volume Surge (#139):** Düşüş yönlü hareket hesabında `L[i] - L[i]` yazıyor; bu ifade hep sıfır. Hata testte korundu.
- **Mum Formasyonları (#179):** Ortalama mum gövdesini serinin en eski 20 mumundan hesaplıyor; bu yüzden sonuç grafiğin hangi tarihten başladığına bağlı.

### Sonuçlar (orijinal kodun mantığı, orijinal ayarlar)

Test standardı 1. turla aynı: 30 BIST30 hissesi, yalnızca uzun pozisyon (A = al, S/F = düz), işlem ertesi gün açılışta, yön başı %0,1 maliyet. "Geçen" sütunları, 30 hisseden kaçında stratejinin alıp tutmayı geçtiğini gösteriyor.

| Formül | 2019–26 medyan | 2019–26 geçen | 2022–26 medyan | 2025–26 medyan | 2025–26 geçen | 8 yıldan kaçında alıp tutmayı geçti |
|---|---|---|---|---|---|---|
| **Alıp tut** | **+%1.568** | – | **+%525** | **+%6,7** | – | – |
| Volume Surge Analysis (#139) | +%973 | 10 | +%358 | +%1,3 | 10 | 2 |
| UT Bot Alerts (#142, #151) | +%595 | 1 | +%99 | −%2,4 | 10 | 2 |
| SistemABCD (#63)* | +%524 | 1 | +%148 | −%13,6 | 6 | 2 |
| Super Trend (#3) | +%460 | 1 | +%177 | −%10,6 | 5 | 1 |
| Heikin Ashi + yatay filtre robotu (#177) | +%418 | 0 | +%139 | −%12,8 | 7 | 2 |
| DX_ATR_HLV (#29) | +%400 | 0 | +%140 | −%17,3 | 7 | 0 |
| QQE (#16) | +%380 | 2 | +%107 | −%11,1 | 9 | 2 |
| N-pole Gaussian filter (#200) | +%357 | 1 | +%136 | −%19,8 | 6 | 2 |
| Randevolution (#99) | +%349 | 0 | +%167 | −%7,6 | 8 | 1 |
| TRIX + StochRSI (#17) | +%327 | 1 | +%100 | −%9,8 | 11 | 1 |
| TKE (#198) | +%320 | 0 | +%91 | +%1,5 | 10 | 1 |
| PSAR + ADX + TTI (#15) | +%288 | 2 | +%150 | −%4,4 | 12 | 2 |
| Mum Formasyonları (#179) | +%233 | 0 | +%79 | −%19,0 | 6 | 1 |
| Turtle spot robotu (#32)** | +%213 | 0 | +%119 | −%9,2 | 6 | 2 |
| SistemMacd (#64) | +%210 | 0 | +%91 | −%15,2 | 7 | 1 |
| angle attack (#204) | +%195 | 1 | +%47 | −%5,6 | 8 | 1 |
| SMA20/80 + %2 stop (#19) | +%165 | 1 | +%55 | −%9,5 | 11 | 1 |
| Örnek Sistem Kurgusu (#72) | +%88 | 0 | +%50 | −%4,5 | 11 | 1 |
| SMA & Sideways Filter (#155) | +%72 | 0 | +%66 | −%7,5 | 8 | 1 |
| ZeroLag Volatility Breakout (#130) | +%32 | 0 | +%18 | −%4,6 | 11 | 1 |
| Paçal Sistem Örnek (#91) | +%25 | 0 | +%16 | +%9,6 | 17 | 2 |
| İzleyen Stop Kullanma (#93) | +%22 | 0 | +%7 | −%0,8 | 14 | 1 |

\* Geleceği gören hata koddaki gibi bırakıldı.
\** Piramitleme (aynı yönde 4 kata kadar ekleme) hariç tutuldu.

Tüm sütunlar: [sonuclar_gercek_kod.csv](sonuclar_gercek_kod.csv)

**Sonuç değişmedi.** 21 stratejinin hiçbiri 2019–26 ya da 2022–26'da medyan olarak alıp tutmaya yaklaşamadı. Yıl bazında da hiçbiri 8 yılın 2'sinden fazlasında alıp tutmayı geçemedi.

Volume Surge'ün yüksek rakamı bir avantaj değil. Hisse başına yalnızca 3–4 işlem yapıyor; yani ilk sinyalden sonra çoğunlukla alıp tutuyor ve yine de alıp tutmanın gerisinde kalıyor. Paçal örneği 2025–26'da öne geçiyor, ama uzun vadede alıp tutmanın çok gerisinde.

**Çeviri notları:**
- İdeal'in yerleşik fonksiyonları (ATR, ADX, QQE, OTT/TTI, "Variable" ortalama vb.) standart tanımlarıyla yazıldı. İdeal'in iç hesabı küçük farklar gösterebilir.
- Sistemlerdeki "S" (açığa satış) yönü, spot hisse için "düz" (pozisyonsuz) sayıldı.
- DX_ATR_HLV orijinalde 500. bardan başlıyor; günlük veride bu iki yıl kaybettireceği için 60. bardan başlatıldı.

## Ders

Bu kütüphane, İdeal'de sistem yazmayı ve robota bağlamayı öğrenmek için faydalı. Ama hazır göstergelerin hiçbiri tek başına, varsayılan ayarla, BIST30 hisselerinde alıp tutmayı geçmedi.

Not: Test, sistemin pozisyonda olmadığı günlerde nakdin faiz kazanmadığını varsayıyor. 2023–26'daki yüksek TL faizleri hesaba katılsaydı, az işlem yapan sistemler biraz daha iyi görünürdü. Ama aynı faiz tek başına bu stratejilerin çoğundan fazla kazandırırdı.
