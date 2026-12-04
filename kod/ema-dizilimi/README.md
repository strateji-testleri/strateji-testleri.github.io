# Test 7–10: 8/13/21/55 EMA dizilimi

Sırayla: `python3 fetch.py` (Yahoo Finance verisi → data.pkl), `python3 bt.py` (3 varyant × 7 veri seti → res.pkl), `python3 robust.py` (dönem bölme ve alternatif filtreler), `python3 charts.py` (img/13–15).

Kurallar: 55 EMA diğer üçünün altına geçince kapanışta sinyal, ertesi açılışta alış; 55 EMA diğerlerinin üstüne geçince ertesi açılışta satış. Yön başı %0,1 maliyet. R = girişteki 2×ATR(14).
Varyant B: 55 en altta olmaktan çıkınca sat. Varyant C: A + 2×ATR stop.
