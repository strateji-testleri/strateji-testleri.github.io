# Test 11: Aylık %6 getiri, en fazla %30 düşüşle mümkün mü?

**Soru:** VİOP (kaldıraç) dahil, portföyün en kötü düşüşü −%30'u geçmeden aylık %6 ve üzeri (yıllık ~%100) getiren bir sistem kurulabilir mi?

**Sonuç: BAŞARISIZ.** Test edilen 438 varyantın hiçbiri 2019–2026'da aylık %6 ortalamaya ulaşmadı, düşüş sınırı gözetilmeden ve geriye dönük en iyi seçimle bile. Parametreyi 2019–22'de seçip 2023–26'da sınayınca, −%30 sınırını koruyan en iyi sonuç aylık ~%3. Para piyasası aynı dönemde aylık %2,8 verdi.

## Ne test edildi

| Grup | Varyant | Açıklama |
|---|---|---|
| VİOP XU030 vadeli | 369 | Kapanış>EMA(10–200), EMA kesişimi, SuperTrend, Donchian, al-tut; kaldıraç 1x–5x ya da hedef oynaklık %20/%30/%40 (en çok 5x); yalnız uzun ve uzun/kısa |
| Momentum rotasyonu | 36 | Her ay sonu son 1/3/6/12 ayın en güçlü 3/5/10 BIST30 hissesi; XU030 trend filtresi var/yok; kaldıraçsız |
| Paçal ve karma | 33 | Stoplu paçal (birim %5/%10/%15) ve paçalın nakdini teminat yapıp üstüne 1x–3x trend vadeli |

**Varsayımlar:**
- Vadeli, XU030 endeksinden yaklaşık olarak hesaplandı: teminat para piyasasında net faiz kazanır, vadeli getirisi endeks getirisi eksi brüt faiz (taşıma maliyeti) olarak alındı.
- Vadeli maliyeti yön başı %0,05, iki ayda bir vade devri %0,05. Hisse maliyeti yön başı %0,1.
- Sinyal kapanışta. Vadeli ertesi gün, hisse ertesi açılışta uygulanır.
- Faiz tablosu Test 10'dakiyle aynı ve yaklaşık; 2026 değeri varsayım.

**Ölçütler:**
- *Aylık geo:* dönemin bileşik aylık getirisi.
- *%6+ ay:* ayların yüzde kaçında %6 tuttu.
- *En kötü 12 ay:* herhangi bir 12 aylık pencerenin en kötü getirisi.

## Sonuçlar (TL, aylık)

**Referans**

| | 2019–22 aylık | En büyük düşüş | 2023–26 aylık | %6+ ay | En büyük düşüş |
|---|---|---|---|---|---|
| Para piyasası | %1,1 | 0 | %2,8 | %0 | 0 |
| XU030 al-tut | %3,6 | −%32 | %1,7 | %29 | −%23 |

**Seçim 2019–22'de (düşüş ≥ −%30), sınama 2023–26'da**

| Strateji | 2019–22 aylık | 2023–26 aylık | %6+ ay (23–26) | En kötü ay | En büyük düşüş (23–26) |
|---|---|---|---|---|---|
| Vadeli: Kapanış>EMA10, hedef oynaklık %40 | %6,3 | %1,8 | %21 | −%12 | −%26 |
| Vadeli: Kapanış>EMA10, 1,5x | %5,6 | %2,0 | %21 | −%15 | −%26 |
| Momentum 3 ay, en iyi 3 | %6,7 | %1,2 | %31 | −%19 | **−%33** |
| Momentum 6 ay, en iyi 5 | %6,3 | %2,2 | %31 | −%19 | **−%31** |
| Paçal %10 + vadeli Kapanış>EMA50 1x | %4,8 | %1,4 | %35 | −%16 | −%27 |
| Stoplu paçal %5 (Test 10) | %1,8 | %2,9 | %13 | −%6 | −%8 |

2019–22 dönemi, 2022'deki %194'lük endeks yükselişi nedeniyle çok sayıda stratejiyi aylık %6'nın üstünde gösteriyor. Aynı ayarlar 2023–26'da aylık %1–2'ye iniyor, yani para piyasasının altına düşüyor. Momentum seçimleri sınama döneminde −%30 sınırını da aştı.

**Kontroller:**
- Düşüş sınırı gözetilmezse en iyi tam dönem sonucu aylık %5,5. Bu, Kapanış>EMA10 vadeli 5x uzun/kısa ile geliyor ve en büyük düşüşü −%78.
- −%30 sınırı içinde 2019–26'nın en iyi sonucu, geriye dönük seçimle aylık ~%4,1 (6 ay momentum, en iyi 5; düşüş −%31).
- 2023–26'da −%30 sınırını tutan en iyi sonuç aylık %3,0 (Kapanış>EMA10 uzun/kısa, hedef oynaklık %20, düşüş −%14). Ancak bu ayar 2019–22'de seçilecek ayar değildi.

## Uyarılar

- Momentum testi bugünkü BIST30 listesini kullanıyor (hayatta kalma yanlılığı), bu yüzden sonuçları olduğundan iyi gösteriyor. Gerçek sonuç daha zayıf olur.
- Vadeli modeli yaklaşık. Gerçek VİOP baz farkı, temettü ve gece seansı hesaba katılmadı.
- Aylık %6–10'u eksi ay vermeden sunan bir ürün, bu verilere göre piyasanın sağlayabileceği bir şey değil. Görünen düzgünlük genelde gizli riski gösterir.

## Dosyalar

- `aylik6.py` (Test 10 betiğindeki paçal simülasyonunu ve göstergeleri kullanır)
- `vadeli.csv`, `momentum.csv`, `pacal_karma.csv`, `referans.csv`
  - Ön ekler: `is_` = 2019–22, `oos_` = 2023–26, `tum_` = 2019–26.
