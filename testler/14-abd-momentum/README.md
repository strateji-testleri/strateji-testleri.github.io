# Test 14: ABD hisse momentumu (TL bazında)

**Soru:** ABD'nin büyük şirketleri arasında her ay en güçlü hisselere geçen bir sistem, −%30 düşüş sınırı içinde aylık %6'ya ulaşır mı?

**Sonuç**
- Aylık %6'ya ulaşan tek bir varyant çıkmadı (120 varyant).
- Ama bugüne kadarki en sağlam tek sistem bu. **Klasik 12-1 momentum** (son 12 ayın getirisi, son ay hariç), **en iyi 5–10 hisse, kaldıraçsız**:
  - TL bazında aylık **%3,9–4,4**, aylık kapanışlara göre en büyük düşüş **−%12 ile −%18**.
  - 2020–2026'nın her yılı artı: TL bazında +%38 ile +%109.
- Karşılaştırma (aynı dönem, TL bazında aylık): S&P 500 al-tut %3,6, 100 hisse eşit ağırlık %3,6, TL para piyasası %2,0.

## Kurulum

**Evren:** 2018 sonunun en büyük ~100 ABD şirketi (S&P 100 benzeri), yani dönemin başında bilinen bir liste.
- Sonradan kötü gidenler de listede: Intel, GE, Boeing, Pfizer, Walgreens.
- Yahoo'da verisi olmayan WBA ve BK testten düştü.
- Birleşmeyle çıkanlar (Celgene, Allergan, United Technologies) listede yok.
- Bu nedenle küçük bir hayatta kalma yanlılığı kalıyor.

**Kurallar:**
- Her ay sonu hisseler sıralanır. İşlem 1 gün sonra kapanıştan yapılır; 3 ve 7 gün gecikmeyle de denendi.
- Maliyet yön başı %0,2.
- Kaldıraçta borç maliyeti yıllık %8 (USD).
- S&P 500 trend filtresi (SPY > EMA200) devredeyken para TL para piyasasında bekler.
- Getiriler USDTRY ile TL'ye çevrildi.

**Varyantlar:** bakış süresi {1, 3, 6, 12, 12-1 ay} × hisse sayısı {3, 5, 10, 20} × filtre {yok, SPY>EMA200} × kaldıraç {1, 1,5, 2}.

## Sonuçlar (TL, aylık)

**12-1 momentum, 1 gün gecikme**

| | Tüm dönem | En büyük düşüş | %6+ ay | 2023–26 |
|---|---|---|---|---|
| En iyi 5, 1x | %4,3 | −%18 | %35 | %4,5 |
| En iyi 10, 1x | %3,9 | −%12 | %30 | %4,0 |
| En iyi 5, 1,5x | %4,7 | −%28 | %43 | %5,1 |
| En iyi 10, 1,5x | %4,1 | −%21 | %38 | %4,6 |

**Sağlamlık**
- *Gecikme:* 3 ya da 7 gün gecikmede de sonuç aynı (aylık %3,9–4,8).
- *Yıllar:* en iyi 5, 1x için 2020 +%105, 2021 +%82, 2022 +%61, 2023 +%87, 2024 +%109, 2025 +%38, 2026 +%47.
- *Yıldız hisseler:* NVIDIA çıkarılınca aylık %3,7–4,0. NVIDIA, Broadcom ve Eli Lilly birlikte çıkarılınca %3,4–3,9.
- *En sık tutulanlar (en iyi 5):* NVDA, AVGO, GE, NFLX, OXY, COP, LLY, AAPL, META.
- *Trend filtresi:* hiçbir ayarda getiriyi artırmadı.
- *Kaldıraç:* 1,5x getiriyi biraz artırıyor ama düşüşü −%28/−%37'ye çıkarıyor. 2x'te tam dönem düşüş −%30'u aşıyor.

## Uyarılar

- Düşüşler aylık kapanışlardan ölçüldü. Ay içindeki gerçek en kötü nokta daha derin olabilir.
- TL bazındaki getirinin yaklaşık %2,4/ay kadarı doların TL karşısındaki yükselişinden geliyor.
- ABD hissesi almak yurt dışı hesap, döviz çevirme ve yıllık beyanname (değer artış kazancı vergisi) gerektirir. Vergi hesaba katılmadı.

## Dosyalar

- `indir.py`: veriyi indirir.
- `abd_momentum.py`: test; çıktısı `sonuclar.csv`.
