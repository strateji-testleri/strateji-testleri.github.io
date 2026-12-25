# BIST 17:30 tavan emri: gerçek parayla küçük deneme

Bütçe 10.000 TL (Midas), hisse başına en çok 2.000 TL, günde en çok 5 emir. Emirleri kullanıcı elle verir; bu klasör yalnızca kayıttır.

**Amaç kâr değil, dolma oranını ölçmek.** Dolmayan emir de mutlaka yazılır.

Kurallar (28 Aralık 2026'dan önce donduruldu):
1. 17:30'da tavanda olan hisseye tavan fiyatından günlük limit emir.
2. Ertesi sabah açılış seansında (09:40-09:50) piyasa emriyle satış. Beklemek yok.
3. Durdurma: toplam zarar 1.000 TL'ye ulaşırsa.
4. 30 emirde karar: toplam net kâr artıda VE tavanı çözülmeyenlerde dolma oranı >= %10 ise devam, değilse bitir.

`emirler.csv`: `cozuldu` = tavan 17:30'dan sonra bozuldu mu (E/H). `python3 defter.py` özet verir.
