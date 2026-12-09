# Test 13: BTC gün içi algo — X paylaşımındaki gibi bir sistem kurulabilir mi?

**Çıkış noktası:** [@akertisci, 4 Aralık 2026](https://x.com/akertisci/status/2128749973504454959). İdeal'de BTC, yaklaşık 10 dakikalık barlar, uzun/kısa. 23 Kasım–4 Aralık arasında 23 işlem, %82,6 isabet, profit factor 8,63, net +16.670 puan (1 BTC başına ~%28).

**Sonuç**
- Paylaşımdaki istatistik 10 günlük bir pencereye ait ve tekrar edilebilir bir başarı göstermiyor.
  - Aynı pencerede %75+ isabet ve PF 5+ veren 8 sistem bulduk (hepsi RSI/Bollinger dönüş sistemi).
  - Bu 8 sistemin hepsi 2019–2026'da ayda yaklaşık −%8 kaybettirip hesabı sıfırladı.
- Taranan 1.425 sistemin hiçbiri aylık %6'ya ulaşmadı.
- Ayakta kalan tek makul aday: **saatlik SuperTrend(21,5) uzun/kısa + %0,5 stop.**
  - Dolar bazında aylık %1,6–2,3 (maliyete göre), en büyük düşüş −%21 ile −%24, 8 yılın 8'i artı.
  - TL bazında aylık ~%4–4,8. Bunun yaklaşık %2,5'i doların TL karşısındaki yükselişinden geliyor.

## Kurulum

**Veri:** Binance BTCUSDT, 5 dakikalık, 1 Ocak 2019 – 8 Aralık 2026 (834 bin bar). 15 dakikalık ve 1 saatlik barlar bundan üretildi. Paylaşımdaki grafikle aynı fiyatlar: 23 Kasım ~61.000, 4 Aralık ~51.200.

**Kurallar:**
- Sinyal bar kapanışında oluşur, işlem sonraki barın açılışında yapılır.
- Kâr al ve stop bar içinde kontrol edilir; ikisi aynı barda olursa stop sayılır.
- Kaldıraç 1x.

**Maliyet:** yön başı %0,07 (vadeli komisyon + kayma). Ayrıca %0,04 ve %0,02 ile de denendi. Fonlama ücreti yok sayıldı.

**Taranan sistemler:**
- Zaman dilimleri: 5 dk, 15 dk, 1 saat
- Trend: EMA kesişimi (5/20 … 50/200), SuperTrend (10,2 … 21,5), Donchian kırılımı (20/55/100)
- Dönüş: RSI aşırı alım/satım dönüşü, Bollinger bandı dönüşü
- Kâr al {yok, %0,5, %1, %2, %4} × stop {yok, %0,5, %1, %2, %4}

Toplam 3 × 19 × 25 = **1.425 sistem.**

## Bulgular

**1. Paylaşım penceresi tekrar edilebilir bir başarı göstermiyor.**

| Sistem (15 dk) | Pencere: işlem / isabet / PF | 2019–26: işlem / isabet / PF | Aylık | En büyük düşüş |
|---|---|---|---|---|
| RSI7 20/80 dönüş | 13 / %85 / 7,7 | 2473 / %65 / 0,8 | −%7,6 | −%100 |
| RSI14 30/70 dönüş | 14 / %100 / ∞ | 2946 / %86 / 0,6 | −%8,4 | −%100 |
| Bollinger 50,2.5 dönüş | 13 / %100 / ∞ | 3318 / %84 / 0,6 | −%8,5 | −%100 |

- Yüksek isabetli dönüş sistemleri çoğu zaman küçük kazançlar toplar. Sert bir trendde tek seferde büyük kaybeder.
- 10 günlük, 23 işlemlik bir pencere hangi sistemin iyi olduğunu ayırt etmeye yetmez. Bu pencerede 8 sistem paylaşıma benzer sonuç verdi ve hepsi uzun vadede battı.

**2. Bütün tarama.**
- Gün içi sistemlerin çoğunu maliyet eritiyor. Medyan aylık getiri −%7,8.
- 5 dakikalık sistemlerin hepsi sıfırlandı.
- Tam dönemde en iyi sonuç (geriye dönük seçimle) aylık %3,1. Bu, 1 saatlik Donchian100 + %1 stop ile geliyor ve en büyük düşüşü −%48.

**3. İleri test.**
- Yöntem: her çeyrek başında son 12 ayın en iyisi seçilip o çeyrek uygulandı.
- Sonuç: dolar bazında aylık −%3,2 ile +%0,5 arası, en büyük düşüş −%57 ile −%97.
- Bu yöntemle "geçen dönemin şampiyonunu seçmek" işe yaramadı.

**4. Aday: 1 saatlik SuperTrend(21,5) + %0,5 stop**

| Maliyet (yön başı) | USD aylık | En büyük düşüş | TL aylık | Yıllar (USD) |
|---|---|---|---|---|
| %0,07 | %1,6 | −%24 | %4,0 | 19:+19 20:+62 21:+7 22:+4 23:+14 24:+22 25:+1 26:+55 |
| %0,04 | %2,0 | −%22 | %4,5 | hepsi artı |
| %0,02 | %2,3 | −%21 | %4,8 | hepsi artı |

- Ayda ~7 işlem yapıyor.
- İsabet sadece **%12**: ortalama kayıp −%0,64, ortalama kazanç +%6,9, en büyük kazanç +%36,8.
- En uzun kayıp serisi **38 işlem**. En uzun zirve altı süre **342 gün**.
- Paylaşım penceresinde 6 işlem, toplam −%3,8.
- Düşük maliyette (%0,02) bu ayar 2019–22 verisiyle seçilseydi, 2023–26'da aylık %2,4 ve −%16 düşüşle aynı kalitede devam etti.
- Aylık %6 için kaldıracı yaklaşık 3x'e çıkarmak gerekir. Bu, en büyük düşüşü −%30 sınırının çok üstüne taşır.

## İdeal kodu

`BTC_SUPERTREND_1S_sistem.cs`: SuperTrend(21,5), uzun/kısa, %0,5 stop.
- Derleme ve sinyal kontrolü: C# kodu 2019–26 saatlik veride Python'la aynı 337 alış ve 338 açığa satış sinyalini üretti.
- Fark: İdeal'de giriş sinyal barının kapanışından, Python'da sonraki barın açılışından yapılıyor.
- Önce sanal modda izleyin.

## Uyarılar

- 1.425 sistem arasından en iyiyi seçmek kendi başına şans payı taşır. Adayın 2019–22 / 2023–26 bölünmesinde ayakta kalması bu riski azaltır ama sıfırlamaz.
- Vadeli fonlama ücreti, borsa riski ve vergi hesaba katılmadı.
- %12 isabetle 38 işlemlik kayıp serisi, kuralına sadık kalmayı zorlaştırır.

## Dosyalar

- `indir.py`: veriyi indirir.
- `btc_gun_ici.py`: motor ve tarama.
- `analiz.py`: paylaşım penceresi, özet, ileri test.
- `tarama_ozet_maliyet007.csv`, `tarama_ozet_maliyet002.csv`: 1.425 sistemin özetleri (iki maliyet seviyesi).
