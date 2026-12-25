# BIST ikinci kırılım stratejisi (25 Aralık 2026)

Sıra: `indir.py`, `aile.py` (8 aile), `portfoy.py` (çıkış kuralları), `kir.py` (zorlama testleri), `gec.py`. Günlük: `bugun.py`.

**Kural:** hisse hacimli tavan taramasına girer (alınmaz). 3-15 işlem günü sonra, %9'dan az artışla, önceki 15 günün zirvesini aşınca alınır. Yalnız likit ilk 200. Kapanış EMA20 altına inince (ya da 60 gün sonra) satılır. 10 eşit pozisyon. Yeni alış yalnız likit endeks EMA50 üstündeyken.

Seçim 2018-22, sınav 2023-26; maliyet %0,4; rakamlar yıllık TL, farklı sıraların ortancası:
| | 2018-22 | 2023-26 | düşüş 23-26 |
|---|---|---|---|
| Filtresiz | +%69 | +%32 | -%38 |
| Piyasa filtreli | +%68 | +%55 | -%32 |
| Tarama şartı olmadan aynı kırılım | +%58 | +%6 | -%62 |
| BIST 100 | +%36 | +%19 | -%30 |

**Taban kilidi:** Eylül 2026'da pozisyonlar -%78 ile -%94 kaybettirdi, satılamadı (test bunu içeriyor). 20 parça önerilir.

Dikkat: filtre seçim döneminde fark yaratmıyor, sınavdaki katkısı görülerek benimsendi, kanıtı zayıf. Kâr az sayıda büyük işlemden geliyor (en iyi %5 çıkınca 2023-26 işlem ort. -%2,8; kazanan oranı %32). 5 pozisyonla 2023-26 +%2'ye iniyor. Bugünkü hisse listesi kullanıldı, batanlar yok. Nakitteki para faizsiz sayıldı.
