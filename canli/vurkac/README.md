# Vur-kaç sanal defteri
10.000 TL sanal, ilk işlem günü 28 Aralık 2026. Kurallar 25 Aralık 2026'da, sonuç görülmeden donduruldu.
- **Aday:** `kod/bist-hacimli-tavan/tarama.py`nin kapanış listesi, ertesi işlem günü. Liste akşamdan `adaylar.csv`ye yazılır.
- **Alış:** açılış seansı fiyatı (09:55). Brüt takastaki ve tavandan açılan hisse alınmaz.
- **Satış:** +%2 kâr al, -%1 stop; ikisi de gelmezse gün sonu. Sıra 1 dakikalık mumdan okunur (yoksa 5 dakikalık). Aynı mumda ikisi de görülürse stop sayılır. Boşlukla geçilirse mumun açılış fiyatı kullanılır.
- **Tutar:** hisse başına defterin en çok %20'si; 5'ten çok hissede eşit bölünür. Tam adet.
- **Maliyet:** komisyon 0, işlem başına toplam %0,2 fiyat farkı.
- **Karar ölçütü:** en az 100 işlemden önce sonuç çıkarılmaz. 100 işlemde net işlem ortalaması sıfırın üstünde değilse yöntem bırakılır.

Geçmiş test (`kod/bist-hacimli-tavan/vurkac_ic.py`) başa baş gösteriyordu: maliyet sonrası işlem başına -%0,18 ve -%0,01.

Not: deneme günlerinde işlemlerin çoğu 10:00-10:05 arasında kapandı; elle yapılması gerçekçi değil, emirlerin önceden hazır olması gerekir.

29 Aralık 2026, veri düzeltmesi (alım-satım kuralı aynı): lotu bilinmeyen hisse artık taramada elenmiyor; Yahoo önceki günü vermezse kapanış `canli/gunluk_yedek`ten okunuyor. ULUFA 29 Aralık'a sonradan eklenmedi.
