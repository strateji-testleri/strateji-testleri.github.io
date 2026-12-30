# Açılış sanal defteri
10.000 TL sanal, ilk işlem günü 31 Aralık 2026. Kurallar 30 Aralık 2026'da, sonuç görülmeden donduruldu.
- **Aday:** kapanış listesindeki hisselerden o gün tavan kapatanlar (en az +%9). Liste `canli/vurkac/adaylar.csv`den okunur.
- **Alış:** açılış seansı fiyatı, yalnız dünkü kapanışın en çok %1 üstündeyse (fiyat adımına aşağı yuvarlanır). Sonradan sınıra inerse alınmaz. Brüt takastaki alınmaz. Piyasa filtresi uygulanmaz.
- **Satış:** +%3 satış emri; dolmazsa günün son fiyatı. Stop yok.
- **Tutar:** hisse başına defterin en çok %20'si, tam adet. Komisyon 0, işlem başına toplam %0,2 fiyat farkı.
- **Karar ölçütü:** en az 100 işlemden önce sonuç çıkarılmaz. 100 işlemde net işlem ortalaması sıfırın üstünde değilse yöntem bırakılır.
- **Sınır:** tabanda kapanan hisse son fiyattan satılmış sayılır, gerçekte satılamayabilir.

Geçmiş test: `kod/bist-hacimli-tavan/acilis.py`, `acilis_sinav.py` (net işlem başına +%0,44 ile +%0,81).
