# stratejitestleri/bist7-bot: üç botun geçmiş testi

Sırayla: `fetch.py`, `fetch2.py` (Yahoo fiyatları), `run.py` (üç bot + kıyaslar), `robust.py` (MAG-7 kurallarını geriye bakmadan seçilmiş listelerle, dönem bölme, maliyet, NVDA/TSLA hariç), `robust2.py` (MAG-10 aynı testi + `yillik.csv`).
Maliyet: ABD yön başı %0,05, BIST %0,1. Sinyal t günü kapanışıyla hesaplanır, t+1 kapanışında uygulanır (lag=1); lag=0 da raporlanır.
BIST-7'de PPF getirisi TCMB politika faizinin yaklaşık %90'ı olarak varsayıldı (yıllık ortalamalar elle, 2026 için %38 varsayım); PPF=0 duyarlılığı ayrıca var.
