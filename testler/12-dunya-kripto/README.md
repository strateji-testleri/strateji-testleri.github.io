# Test 12: Dünya borsaları, emtia ve kripto — TL bazında aylık %6, en büyük düşüş −%30

**Soru:** BIST dışına çıkınca (ABD ve dünya endeksleri, sektörler, altın, gümüş, petrol, tahvil, 3x kaldıraçlı ETF'ler, kripto), en kötü düşüşü −%30'u geçmeden aylık %6 getiri mümkün mü?

**Sonuç: aylık %6 yine yok. Ama dünya, BIST'ten belirgin daha iyi.**
- Düşüşü sınırlı en iyi gerçekçi sistem, *varlıklar arası 12 ay momentum rotasyonu*.
  - TL bazında aylık ~%3,5–4,5 getirdi; en büyük düşüş −%14 ile −%25 arası.
  - Karşılaştırma: TL para piyasası aylık %2,0 (2023–26'da %2,8), USD tutmak aylık %2,4.
- Aylık %6'nın üstüne çıkan her şey, kripto ve 3x ETF ağırlıklı. Bunların düşüşü −%45 ile −%94 arası.

## Kurulum

**Evren (26 varlık + XU030):**
- Hisse ETF'leri: SPY, QQQ, IWM, EFA, EEM, VGK, EWJ, INDA, EWZ, FXI, SMH, XLE
- Emtia/tahvil: GLD, SLV, USO, DBC, TLT
- 3x ETF: TQQQ, UPRO, SOXL
- Kripto: BTC, ETH, SOL, BNB, XRP, DOGE

**Hesaplama:**
- Tüm getiriler TL'ye çevrildi (fiyat × USDTRY).
- Pozisyon yokken para TL para piyasasında durur (Test 10/11 faiz tablosu × 0,9).
- Maliyet yön başı %0,25 (döviz çevirme dahil), kripto için %0,3.
- Kaldıraçlı pozisyonun USD finansman maliyeti yıllık %8.
- Vergi hesaba katılmadı.

**Dönemler:** parametre seçimi 2019–22'de (IS), sınama 2023–26'da (OOS).

**Test edilenler:**
1. **Tek varlık** (328 varyant): al-tut ve Kapanış>EMA(20/50/100/200) trendi, 1x/2x/3x kaldıraç.
2. **Rotasyon** (96 varyant): her ay sonu son 1/3/6/12 ayın en iyi 1/2/3/5 varlığı. Mutlak filtre var ya da yok (nakitten kötü olan elenir). Üç evren: hisse+emtia, tümü, sadece kripto.

## Sonuçlar (TL, aylık bileşik)

**Al-tut, 2019–26**

| Varlık | Aylık | En büyük düşüş |
|---|---|---|
| SOL | %8,0 | −%94 |
| BNB | %7,1 | −%74 |
| BTC | %5,2 | −%62 |
| TQQQ | %5,0 | −%75 |
| SMH | %4,9 | −%35 |
| QQQ | %4,0 | −%31 |
| SPY | %3,6 | −%32 |
| GLD | %3,5 | −%34 |
| XU030 | %2,6 | −%32 |
| USD | %2,4 | −%35 |

**Rotasyon: 2019–22'de seçim (düşüş ≥ −%30), 2023–26'da sınama**

| Strateji | 2019–22 | 2023–26 | En büyük düşüş (23–26) |
|---|---|---|---|
| Hisse+emtia, 12 ay, en iyi 1 | %5,4 | %4,4 | −%19 |
| Hisse+emtia, 12 ay, en iyi 2 | %5,1 | %3,8 | −%14 |
| Hisse+emtia, 12 ay, en iyi 3 | %4,5 | %3,8 | −%13 |
| Sadece kripto, 1 ay, en iyi 5, filtreli | %9,9 | %3,8 | −%27 (en kötü ay −%23) |

**Sağlamlık (`aday_saglamlik.py`)**
- *Gecikme:* "Hisse+emtia 12 ay" ailesi işlem ay sonundan 3 ya da 7 gün sonra yapılsa da aynı kaldı (aylık %4,0–4,7, düşüş −%14 ile −%23). Her yıl artıda bitti (TL): 2020 +%39–94, 2022 +%86–160, 2026 +%18–41.
- *SMH'nin payı:* En iyi 1'de ayların %36'sında SMH tutuldu. SMH çıkarılınca aylık %3,7–4,0. Sadece geniş varlıklarla (SPY, EFA, EEM, GLD, TLT, DBC, XU030) aylık %3,3–3,8; 2023–26 düşüşü −%7 ile −%13. Gerçekçi beklenti bu aralık.
- *Kripto ve 3x ETF'li rotasyon:*
  - "Tümü, 1 ay, en iyi 5" tam dönemde aylık %7,3, ama düşüşü −%45. Sonucu tek bir yıl taşıyor (2021'de TL bazında +%2213).
  - 7 gün gecikmeyle 2023–26'da aylık %3,2'ye iniyor, düşüş −%39.
  - −%30 sınırını tutmuyor ve gecikmeye çok duyarlı.

## Uyarılar

- Varlık listesini bugünden bakarak ben seçtim. SOL, SMH gibi kazananları listeye koymak geriye dönük yanlılık yaratır. Kripto sonuçlarına bu yüzden ayrıca temkinli bakın.
- TL bazındaki getirinin önemli kısmı TL'nin değer kaybından geliyor. USD'yi tutmak bile aylık %2,4 verdi. Strateji ancak bu çıtanın üstünde kaldığı kadar değer katıyor.
- Yurt dışı ETF almak yurt dışı hesap, döviz çevirme ve yıllık beyanname (değer artış vergisi) gerektirir. Bunların maliyeti testte yalnızca kaba olarak var.
- Aylık rotasyonda emir ayda bir verilir, bu yüzden robota gerek yoktur. Ay sonunda bir tablo bakmak yeter.

## Dosyalar

- `indir.py`: veriyi indirir.
- `dunya.py`: tüm testler; çıktısı `tek_varlik.csv`, `rotasyon.csv`, `referans.csv`.
- `aday_saglamlik.py`: gecikme, yıllık kırılım ve tutulan varlıklar.
