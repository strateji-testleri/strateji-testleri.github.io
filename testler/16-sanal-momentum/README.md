# ABD ve dünya momentumu: sanal defter

Güncel durum: [durum.md](durum.md)

İki aylık rotasyon sistemi, 9 Aralık 2026 kapanışından sonra kağıt üzerinde izleniyor. Her defter 100.000 TL ile başlıyor.

| Defter | Kural | Test |
|---|---|---|
| ABD 12-1 momentum, en iyi 10 | 2018 sonunun en büyük ~100 ABD şirketi arasından son 12 ayın (son ay hariç) en güçlü 10'u, eşit ağırlık | [Test 14](../14-abd-momentum/) |
| Dünya ETF momentumu, en iyi 2 | SPY, EFA, EEM, GLD, TLT, DBC, XU030 arasından 12 aylık TL getirisi TL para piyasasından iyi olanların en güçlü 2'si; yer boş kalırsa TL para piyasası | [Test 12](../12-dunya-kripto/) |

**Takvim:** sinyal her ay sonu kapanışında, işlem ertesi iş günü kapanışında. Başlangıçta ilk portföy Kasım 2026 sonu sinyaliyle, 10 Aralık kapanışında kurulur.

**Gerçek hesapta uygulamak:** `hedef_portfoy.csv` her ay sonundan sonra bu ay tutulması gerekenleri ve ağırlıklarını gösterir. Yurt dışı hesabınızda aynı ağırlıklara getirmek yeterli; robot gerekmez.

## Çalıştırma

```
pip install yfinance pandas tabulate
python3 sanal_momentum.py
```

Betik başlangıçtan bugüne iki defteri aynı kurallarla yeniden hesaplar ve şu dosyaları yazar:
- `durum.md`: değerler, tutulanlar, karşılaştırmalar, hedef portföy
- `islemler.csv`: her dengelemede alış ve satışlar
- `gunluk.csv`: günlük TL değer
- `hedef_portfoy.csv`: son ay sonu sinyaline göre tutulacaklar

**Varsayımlar:**
- Fiyatlar Yahoo'nun düzeltilmiş kapanışı (temettü dahil), USDTRY ile TL'ye çevrilir.
- Maliyet yön başı: ABD hisseleri %0,2, ETF'ler %0,25.
- Nakit getirisi `FAIZ` tablosundaki yıllık oran × 0,9. 2026 sonrası bir varsayım; kendi para piyasası fonunuzun getirisini yazın.

## Değerlendirme ölçütleri (önceden)

Aylık rotasyonda işlem sayısı az, bu yüzden değerlendirme süreye bağlı:
- **En az 6 ay** izleyin. 12 ay daha anlamlıdır.
- Testteki beklenti: TL bazında aylık ~%3,5–4,5, para piyasasının belirgin üstü.
  - 6 ay sonunda iki defter birlikte TL para piyasasının gerisindeyse bu bir uyarıdır.
  - 12 ay sonunda hâlâ gerisindeyse sistemi bırakın.
- Defter içinde en büyük düşüş −%20'yi geçerse durun ve yeniden değerlendirin. Testte bu sistemlerin aylık bazda en kötü düşüşü −%12 ile −%16 arasıydı.

**Not:** Defter mekaniğini sınamak için başlangıç geçici olarak 9 Haziran 2026'ya alındı. Haziran–Aralık 2026'da:
- ABD defteri +%3,0, dünya defteri +%9,5 getirdi.
- Aynı dönemde S&P 500 (TL) +%8,8, XU030 −%12,7, TL para piyasası +%17,1 getirdi.

Yani her iki sistem de son 6 ayda para piyasasının gerisinde kaldı. Backtest'teki yıllık sonuçlar bu tür dönemleri de içeriyor (örneğin 2025'te ABD momentumu +%38, para piyasası ~%39). Yine de beklentiyi buna göre kurun.
