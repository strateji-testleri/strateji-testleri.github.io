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

## Sessiz güç taraması (`topla.py`, `sessiz.py`)

Amaç: toplanmış, harekete yakın hisse; 10 gün - 3 ay tutma. Altı aile denendi, 2018-22 ile E seçildi.
**Kural:** likit ilk 200; 6 aylık getiri sıralamasında ilk %30; fiyat 60 günlük zirvenin en çok %5 altında; 20 günlük oynaklık kendi son 120 gününün en düşük %30'unda; gün artıda ve < %9; 20 gündür ilk sinyal. Çıkış: kapanış < EMA50 ya da 60 gün.
15 parça: 2018-22 +%52 (düşüş -%19), 2023-26 +%41 (-%33). İkinci kırılımla birlikte 20 parça: +%54 / +%57 (-%34). Komşu ayarlar sınavda +%23 ile +%41.
Zayıflık: işlemlerin %39'u kârlı; en iyi %5 çıkınca işlem ort. +%0,3; en kötü işlem -%98 (taban kilidi).
OBV/yukarı hacim ile ölçülen "mal toplama" filtresi getiriyi artırmadı. Gerçek takas verisi (kurum dağılımı) denenmedi: ücretsiz kaynak yok.
Örnekler: MERCN 25.07.2025 yakalandı (+%14, hisse ağustosta zirve yaptı); KBORU ikinci kırılım 22.08.2025, -%7. Haziran 2025 başlangıçları yakalanmadı.

**İkinci kırılımda hacim şartı (`hacim2.py`, 20 parça, filtresiz):** eklenmedi. Şartsız 2018-22 +%58, 2023-26 +%36; hacim >= 20 günlük ortalama şartıyla +%49 / +%10. Hacim ilk taramada gerekli: o şart kalkınca 2023-26 +%18, düşüş -%56.
