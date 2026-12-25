# BIST ikinci kırılım: kâğıt üzerinde takip

Başlangıç 25 Aralık 2026 kapanışı, 10.000 TL sanal, 20 eşit parça. Kurallar `kod/bist-alsat/README.md` ile aynı, 25 Aralık'ta donduruldu. İşlemler kapanış fiyatından, yön başı %0,2 maliyet, tam adet.
Üç defter: **tum** bütün ikinci kırılım sinyalleri (çıkış EMA20), **filtreli** aynısı yalnız piyasa kuralı açıkken, **birlesik** ikinci kırılım + sessiz güç (çıkış EMA50, filtresiz). Üçüncüsü ilk kayıttan önce, 25 Aralık'ta eklendi.

Gerçek paraya geçiş ölçütü (sonuç görülmeden yazıldı): piyasa kuralı açık VE defterlerde en az 20 kapanmış işlem VE filtreli defter likit endeksin gerisinde değil. İlk tutar, kaybı göze alınan paranın yarısı.

**Kilit riski:** Eylül 2026'da PASEU, SELEC, ALKLC 13-25 gün taban kilidinde kaldı (-%84, -%78, -%94). Stop çalışmaz; tek koruma parça sayısı. Ağustos-Aralık 2026 provasında (10 parça) tum -%35, filtreli -%22; aynı dönemde likit eşit ağırlık yaklaşık -%47.
Tüm dönem 2018-26, filtreli: 10 parça +%56/yıl, düşüş -%32; 15 parça +%51, -%22; 20 parça +%44, -%17.

**Kural eki, 25 Aralık 2026 (kullanıcı isteği):** brüt takastaki hisseye yeni alış yapılmaz; liste `kod/brut_takas.csv`. Eldeki pozisyon zorla satılmaz. O güne kadarki işlemleri etkilemedi. Geçmiş tedbir verisi olmadığı için geriye dönük test edilemedi.
