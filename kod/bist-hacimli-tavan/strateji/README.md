# Tavan hisselerinden kazanç stratejisi araştırması (25 Aralık 2026)

Saatlik Yahoo verisi, Ocak 2025 - Aralık 2026, 485 gün. Maliyet gidiş-dönüş %0,4. Sıra: `saat.py 0|1|2` (indir, birleştir), `strat.py`, `tavan.py`, `son30.py`, `saatler.py`.

| Fikir | Net / işlem | Karar |
|---|---|---|
| Sabah listesini açılıştan alıp kapanışta satmak | -%1,1 | KALDI |
| Gün içi 3 günlük zirve kırılımında alış | -%0,1 ... -%0,6 | KALDI |
| 17:30'da tavan altındaki güçlü hisseyi almak | -%0,1 ... -%0,2 | KALDI |
| Tavana ilk değdiğinde sıraya girmek (kesin dolanlar) | -%2,3 | KALDI |
| 17:30'da hâlâ tavanda olana tavandan emir, ertesi açılışta satış | dolma oranına bağlı | ADAY |

Aday: 3.545 örnek; %97'si tavanda kapanıyor. Son 30 dk'da çözülen (kesin dolan, %10) -%0,3; çözülmeyen +%3,2. Dolma %5 ise ort. +%0,8, %10 ise +%1,4, %20 ise +%2,0.
**Bilinmeyen: gerçek dolma oranı.** Hiç dolmazsa (yalnız çözülenler) portföy -%19. Satışta ek %1 kayma olursa başabaş dolma oranı %20-40 arasına çıkıyor.
Sınırlar: Yahoo son 30 dk barı 325 günde var; ilk saat hacmi yok; bugünkü hisse listesi; son 30 dk hacmi ortanca 0,8 mn TL.
