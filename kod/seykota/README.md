# Seykota tarzı trend takibi: BIST + ABD

Çalıştırma: `indir.py`, `sey.py`, `bist.py`, `birlesik.py`, `komsu.py` (BIST verisi `kod/bist-alsat` içinden).

- **EA:** EMA15, EMA150 üstüne çıkınca al, altına inince sat. **SR:** 140 günlük zirve üstü kapanışta al, 20 günlük dip altında sat. İşlem ertesi açılış, kaldıraç yok, açığa satış yok, pozisyon başına risk ABD %1, BIST %0,5.
- Ayarlar hatırlanan örneklerden; seykota.com'a erişilemediği için birincil kaynaktan DOĞRULANMADI. ATR katsayısı ve risk oranı bizim seçimimiz.

| 2018-2026, TL | yıllık | en büyük düşüş |
|---|---|---|
| BIST SR | +%47 | -%41 |
| ABD 78 hisse EA | +%51 | -%29 |
| yarı yarıya | +%52 | -%21 |
| yarı BIST100 yarı SPY al-tut | +%42 | -%29 |
| SPY al-tut | +%52 | -%36 |

- Dolar bazında yarı yarıya +%13,4, düşüş -%30; SPY +%13,5, -%34. Aylık korelasyon 0,11.
- 2008-2026 dolar: ABD hisse EA +%12,9 (-%26); aynı 78 hisseyi tutmak +%15,4 (-%46). Hisse listesi bugünden seçildi: hayatta kalma yanlılığı var.
- Komşu ayarlar (ABD): EA +%12..+%15, SR +%10.
- BIST'te EA zayıf (2023-26 +%13, -%62); BIST için SR sonuçlar görüldükten sonra seçildi.
