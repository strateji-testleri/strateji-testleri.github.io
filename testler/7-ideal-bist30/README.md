# Test 7: İdeal'de BIST30 "birleşik getiri" videosu

**Kaynak:** @dblx34'ün 9 Aralık 2026 tarihli #ALGO paylaşımı (2 dk 11 sn video). Aralık 2026'da test edildi.

**Karar: BAŞARISIZ.** Videodaki rakamlar, her hisseye geçmişe bakılarak ayrı ayar seçildiğinde kolayca çıkıyor. Aynı yöntem görmediği dönemde zarar ediyor ve alıp tutmanın gerisinde kalıyor. Canlıya bağlanabilecek, bu getirileri veren bir sistem bulamadım.

## Videoda ne var

- İdeal'de günlük grafik, BIST30'un 30 hissesi. Her hissede 15 ile 34 arası işlem, +%45 ile +%1.842 arası "birleşik getiri".
- 30 hissenin hepsi artıda. Medyan getiri +%435, ortalama 24 işlem.
- **Sistemin kuralları videoda yok.** Gösterge, ayar, maliyet ve test dönemi belirtilmemiş. Grafikte görünen pencere Nisan 2022 ile Aralık 2026 arası.
- **"Aylık geo. ort." aylık değil, işlem başı.** Örneğin AEFES'te 1,064^24 = 4,43, yani +%343. Bu da ekrandaki +%346,2 ile tutuyor. Gerçek aylık ortalama bunun yaklaşık yarısı.

Rakamların tamamı: [video_rakamlari.csv](video_rakamlari.csv)

## Bağlam: TL bazında her şey yükseldi

Nisan 2022'den bugüne (Yahoo Finance, günlük veri):

| | Getiri |
|---|---|
| 30 hisseyi alıp tutmak (medyan) | **+%525** |
| Videodaki sistem (medyan) | +%435 |
| XU030 endeksi | +%445 |
| Dolar/TL | +%248 |

Videodaki medyan getiri dolar bazında yaklaşık **+%54** ediyor. Bu da 4,7 yılda yıllık %10'a yakın. Alıp tutmak aynı dönemde daha fazla kazandırdı.

## Ne test ettim

Dört yaygın trend sistemi: EMA kesişimi, MOST, SuperTrend ve Donchian kırılımı. Toplam 136 ayar denendi.

- Yalnızca uzun pozisyon. Sinyal kapanışta oluşuyor, işlem ertesi gün açılışta yapılıyor.
- Her işlemde tüm sermaye kullanılıyor ve getiri bileşik hesaplanıyor.
- Maliyet: yön başı %0,1 (komisyon ve kayma).

### 1. Her hisseye ayrı ayar, tüm dönem: videoyu yeniden üretmek

Her hisse için 15 ile 35 işlem arasında kalan en kârlı ayarı seçtim. Sonuç: medyan +%312, 30 hissenin hepsi artıda. Rakamlar videodakilere çok benziyor: ASTOR +%2.148, ISCTR +%936. Ama bu yöntem sonucu önceden bilerek ayar seçiyor.

### 2. Aynı yöntemin dürüst sınavı

Ayarları 2022–2024 verisiyle seçtim, sonra 2025–2026'da (sistemin görmediği dönem) çalıştırdım.

| | 2022–24 (ayar seçilen dönem) | 2025–26 (görmediği dönem) |
|---|---|---|
| Medyan getiri | +%340 | **−%12,9** |
| Zarar eden hisse | 0 / 30 | **21 / 30** |
| Alıp tutmayı geçen hisse | – | 6 / 30 |
| Alıp tutma medyanı | – | +%6,7 |

2025–26'daki medyan sonuç dolar bazında −%40.

Ayrıntılar: [hisse_basi_optimizasyon.csv](hisse_basi_optimizasyon.csv)

### 3. Tüm hisselerde tek ortak ayar

136 ayarın **hiçbiri** 2025–26'da alıp tutmanın medyanını (+%6,7) geçemedi. 2022–24'ün en iyi ayarı EMA 30/200 idi. Görmediği dönemde −%0,7 verdi ve bu sürede yalnızca 3 işlem yaptı.

Ayrıntılar: [ortak_ayar_ileri_test.csv](ortak_ayar_ileri_test.csv)

## İdeal'e bağlanacak aday: SuperTrend(21, 2)

Videodaki işlem sıklığına (yaklaşık 30 işlem) en yakın ve görmediği dönemde en az kötü sonuç veren ayar buydu.

- **Tüm dönem:** medyan +%192, 31 işlem. Alıp tutmanın medyanı +%525.
- **2025–26:** medyan −%2,4. Alıp tutmanın medyanı +%6,7. 30 hissenin 12'sinde alıp tutmayı geçti.

Ayrıntılar: [aday_supertrend_21_2.csv](aday_supertrend_21_2.csv)

İdeal kodu: [SuperTrend_21_2_ideal.cs](SuperTrend_21_2_ideal.cs). Kod İdeal'in "Sistem" editörüne yapıştırılıp günlük grafikte çalıştırılır.

Önerim: önce otomatik emir kapalıyken kağıt üzerinde izleyin. Bu test, sistemin para kazandıracağını göstermiyor.

> İdeal'in belge sayfalarına bu ortamdan erişemedim. Bu yüzden kodda yalnızca temel çağrılar kullanıldı: `Sistem.GrafikVerileri`, `Sistem.Yon`, `Sistem.Cizgiler`. Göstergeler kodun içinde hesaplanıyor. İdeal sürümünüzde bu adlar farklıysa derleyici hangi satırın düzeltileceğini gösterir.

## Ders

Hisse hisse optimize edilmiş geçmiş getiri ekranı, sistemin kalitesini değil, ayarın geçmişe ne kadar iyi uydurulduğunu ölçer. Bir sistemi ancak ayarını seçmediğiniz dönemdeki sonuç ve alıp tutmayla kıyas sınar. Bu test o sınavı geçen bir ayar bulamadı.

## Yeniden üretmek için

```
pip install yfinance pandas
python3 backtest.py
```
