# Test 15: Dört sistemin birleşik portföyü (TL bazında)

**Soru:** Şimdiye kadarki en iyi dört sistem tek portföyde birleşirse, gerekirse kaldıraçla, −%30 sınırı içinde aylık %6'ya ulaşılır mı?

**Dört sistem:**
- Stoplu paçal (Test 10)
- Dünya ETF momentumu (Test 12)
- BTC saatlik SuperTrend (Test 13)
- ABD 12-1 hisse momentumu (Test 14)

**Sonuç**
- **Aylık %6, sınama döneminde (2023–26) yine yok.**
- Sistemler birbirinden neredeyse bağımsız. Eşit ağırlıklı birleşim, risk çok düşükken aylık **%3,6–4,0** veriyor:
  - En büyük düşüş −%6 ile −%10 arası.
  - En kötü 12 ay bile +%25.
- Kaldıraç:
  - 2019–22'de, borç ucuzken, 2–2,5x kaldıraç aylık %6–7 getirdi.
  - 2023–26'da TL faizi %40–50 civarındayken borç maliyeti kazancı yedi. Kaldıraç getiriyi artırmadı (%3,5–4,1).

## Sistemler tek tek (Nisan 2019 – Kasım 2026, 92 ay, aylık)

| Sistem | Aylık | %6+ ay | Eksi ay | En kötü ay | En büyük düşüş |
|---|---|---|---|---|---|
| Stoplu paçal | %2,3 | %8 | %12 | −%6 | −%6 |
| Dünya ETF mom. (SMH'li liste) | %4,6 | %45 | %27 | −%15 | −%16 |
| Dünya ETF mom. (geniş liste) | %3,7 | %28 | %22 | −%9 | −%14 |
| BTC SuperTrend | %3,8 | %30 | %39 | −%9 | −%21 |
| ABD momentum, en iyi 5 | %4,4 | %36 | %30 | −%18 | −%18 |
| ABD momentum, en iyi 10 | %3,9 | %30 | %28 | −%12 | −%12 |
| TL para piyasası | %1,7 | 0 | 0 | +%0,8 | 0 |

**Korelasyonlar**
- Paçal ile diğerleri arasında −0,06 ile 0,20 arası.
- BTC ile diğerleri arasında 0,21 ile 0,39 arası.
- Dünya ETF momentumu ile ABD momentumu arasında 0,61–0,69.

## Birleşik portföy

**Eşit ağırlık, aylık yeniden dengeleme.** Kaldıraç borcu = TL faizi + yıllık %5.

| Portföy | Kaldıraç | Aylık | %6+ ay | En kötü ay | En büyük düşüş | En kötü 12 ay | 2019–22 / 2023–26 |
|---|---|---|---|---|---|---|---|
| 4 sistem (dünya geniş, ABD 10) | 1x | %3,6 | %25 | −%6 | −%6 | +%26 | %3,6 / %3,6 |
| 〃 | 2x | %4,4 | %35 | −%13 | −%15 | +%16 | %5,3 / %3,5 |
| 4 sistem (dünya SMH'li, ABD 5) | 1x | %3,9 | %30 | −%10 | −%10 | +%25 | %3,9 / %3,9 |
| 〃 | 2x | %5,0 | %43 | −%21 | −%21 | +%13 | %6,0 / %4,1 |
| 〃 | 2,5x | %5,5 | %43 | −%26 | −%26 | +%1 | %6,9 / %4,1 |
| 3 sistem, paçalsız (dünya geniş, BTC, ABD 10) | 1x | %4,0 | %29 | −%8 | −%9 | +%28 | %4,2 / %3,7 |
| 〃 | 2,5x | %5,4 | %43 | −%21 | −%28 | +%2 | %7,2 / %3,6 |

**Ağırlık taraması.** 10'luk adımlarla 3.003 ağırlık kombinasyonu denendi.
- 2019–22'de en iyi ağırlık neredeyse tamamen dünya ETF momentumuna gidiyor.
- 2023–26'da bu seçim aylık %4,1 verdi. Eşit ağırlıktan daha iyi değil, daha riskli.
- Tam dönemde aylık %6'ya ulaşan ağırlık yok.

## Yorum

- Dört bağımsız sistemi birleştirmek getiriyi değil riski değiştiriyor. Tek tek −%12 ile −%21 düşen sistemler birlikte −%6 ile −%10 düşüyor.
- Kaldıraç, ancak borç maliyeti sistemin getirisinin belirgin altındaysa işe yarar. Bugünkü TL faizinde (yıllık %35–50) aylık %3,5–4'lük bir portföyü TL borçla kaldıraçlamak getiriye çok az ekliyor.
- Gerçekçi beklenti: düşük riskle aylık %3,5–4. Bu, TL para piyasasının yaklaşık 1,5 katı.

## Uyarılar

- Düşüşler aylık verilerden ölçüldü. Ay içindeki gerçek en kötü nokta daha derin olabilir.
- Her sistemin kendi uyarıları geçerli: hayatta kalma yanlılığı, geriye dönük varlık seçimi, vergi ve fonlama ücreti (Test 10, 12, 13, 14).
- Dört sistemi aynı anda yürütmek dört ayrı hesap gerektirir: BIST, yurt dışı ETF/hisse ve kripto vadeli.

## Dosyalar

- `aylik_getiriler.csv`: her sistemin aylık TL getirisi (%).
- `birlesik.py`: tablo, korelasyon, ağırlık taraması, kaldıraç.
- Çıktılar: `cikti.txt`, `agirlik_tarama.csv`.
