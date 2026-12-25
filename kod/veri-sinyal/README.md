# "Veri sinyal" listesi analizi (Ocak - Mayıs 2026, 63 satır)

`liste.csv` kullanıcının ekran fotoğrafından yazıldı (yalnız ay var). `esle.py`, `gun.py` günleri fiyat ve sıradan tahmin eder; `analiz.py`, `vekil.py` `kod/bist-alsat` içinden çalışır.

- İkinci fiyat kazananlarda çoğunlukla sinyal sonrası **zirve** (17 Haziran 2026'ya kadarki zirveyle %63 örtüşme); gerçekleşen satış değil.
- 56 kullanılabilir satır. Tablo ort. +%67. Aynı zirve ölçüsü: liste +%71, rastgele likit hisse +%36; 4.000 rastgele listenin hiçbiri geçemedi.
- Ertesi açılıştan alış, net: 20 gün +%15 (likit piyasa +%4), 60 gün +%28 (+%5); en iyi 3 hariç 60 gün +%10, medyan +%11. OZATD tek başına +%784. Mayıs grubu 60 günde -%15 (piyasa -%5).
- Satılmazsa 24 Aralık'a kadar -%44.
- Parmak izi: likit, EMA20/50 üstünde, oynak; ama değerler çok dağınık. Aynı profildeki hisseler piyasayı anlamlı geçmiyor. Kural fiyat-hacimden çözülemedi.
- Belirsizlik: tahmini günler; listenin sonradan düzenlenmediği doğrulanamaz.

## Kesin tarihli sinyaller ve Nisan tablosu (25 Aralık 2026)

- `kesin_tarihli.csv`: kullanıcının tek tek yazdıkları (`tek.py`). `nisan.csv`: 1-21 Nisan 2026 tablosu, 49 satır; alışların 49'u da o günün aralığında.
- Aynı alışlar iki tabloda da var: "Veri Sinyal" tablosu sonradan görülen zirveyi, Nisan tablosu fiilî kapatmayı yazıyor.
- Nisan tablosu: ort. +%4,0 (maliyetsiz), medyan +%2,0, en iyi 3 hariç +%2,2. Çoğu aynı gün kapanmış.
- Aynı alışlara mekanik çıkış (`saat_kural.py`): kâr al/zarar kes ayarlarında işlem başına net -%0,6..+%1,1.
- Benzer oynaklık, likidite ve trenddeki hisselerle eşli karşılaştırma (`esit.py`): 5 günde fark yok; 20 günde liste +%16,7'ye karşı +%8,7 (rastgelelerin %3-4'ü daha iyi).
- Profil (`kural.py`): likit, oynak, RSI>50, EMA20/50 üstü, son 10 günde tavan görmüş (%53'e karşı %21). "Yüksek risk" 7 hissenin 5'i bir gün önce tavan.
- Saatlik: MACD kesişimi ve 20 saatlik kırılım iki kat sık, ama sinyallerin ancak dörtte birinde.
- Profilin kendisi (`profil.py`) 2018-2026'da piyasayı geçmiyor (5 ve 20 günde hep geride). Kural olarak benimsenmedi.

## Kural denemesi (`taklit.py`, `sade.py`, `kontrol.py`)

- **Taklit modeli** (116 sinyal, lojistik): görmediği günlerde AUC 0,71; sinyalin %43'ü ilk 30'da (şans %10). Ama önerdikleri 2018-25'te rastgele likit hisseden kötü (2023-25: -%5'e karşı +%27). Kullanılmaz.
- **7 sade kural x 4 ayar:** 2018-22'ye göre seçilen "patlama + dinlenme" (tavan ya da 3 kat hacimli yükseliş, 2-10 gün sonra sakin hacim, EMA20/50 üstü, 20 gün tut, piyasa kuralı): 2018-22 +%69, 2023-26 +%17 (düşüş -%43). Patlamasız placebo +%14, rastgele yükselen hisse +%10.
- Elimizdeki ikinci kırılım aynı koşulda 2023-26 +%32, düşüş -%18. **Yeni kural benimsenmedi.**
