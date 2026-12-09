# Test 10: Paçal stratejisi portföy olarak + İdeal kodu

**Strateji:** AlgoMarket'teki Paçal Sistem Örnek'in (#91) kuralları. RSI(14) 30'u aşağıdan yukarı kestiğinde 1 birim alınır, ortalama maliyetin %5 üstünde hepsi satılır. Aralık 2026'da test edildi.

**Karar: ŞARTLI.**
- **Stoplu paçal (güncel varsayılan):** 3 birime kadar ekleme ve ortalama maliyete göre %10 stop, birim sermayenin %5'i.
  - 2019–2026'da yılda %31,9 getirdi; en büyük düşüş yalnızca −%10.
  - 8 yılın 7'sinde faizli nakitten iyi; tek istisna 2024.
  - XU030'u alıp tutmanın gerisinde (yılda %37), ama düşüşü üçte bir kadar.
  - Ayrıntılar: aşağıda "Paçala stop eklemek".
- **Stopsuz paçal:** Yüksek faizli 2024–2026'nın üçünde de parayı faizde tutmanın gerisinde kaldı.
- **Dolar bazında:** 8 yılda başa baş ile hafif zarar arası.

## Test nasıl kuruldu

- **Sermaye:** 30 BIST30 hissesi tek bir 100.000 TL'lik sermayeyi paylaşıyor. Her birim, portföy değerinin belirli bir yüzdesi.
- **Nakit sınırı:** Nakit yetmiyorsa sinyal atlanıyor. Çöküş günlerinde aynı anda çok sayıda hisse sinyal verir; bu kural o durumu gerçekçi biçimde yansıtıyor.
- **İşlem anı:** Sinyal kapanışta oluşuyor, işlem ertesi gün açılışta yapılıyor. Kâr al ve stop kontrolü de kapanış fiyatına göre.
- **Ortalama maliyet:** Gerçek ortalama maliyet (toplam TL / toplam adet).
- **Maliyet:** Yön başı %0,1.
- **Boştaki nakit faiz kazanıyor.** Faiz, para piyasası fonu getirisi olarak TCMB politika faizinin yaklaşık yıllık ortalamasının 0,9 katı alındı:

| 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|
| %19 | %10,5 | %17,5 | %12,5 | %22 | %49 | %43 | %35 (varsayım) |

Bu oranlar yaklaşık değerler. 2026 oranı bir varsayım; elimde güvenilir veri yok. Kendi rakamlarınızı `pacal_portfoy.py` içindeki `FAIZ` tablosuna yazabilirsiniz.

## Sonuçlar, 2019–2026

| | Yıllık getiri | Toplam getiri | Dolar bazında toplam | Azami düşüş |
|---|---|---|---|---|
| **Paçal, birim %10, hisse başı en çok 1 birim, %25 stop (önerilen)** | **%33,9** | +%913 | **+%5** | **−%21** |
| Paçal, birim %10, en çok 3 birim, stopsuz (orijinal paçal) | %31,5 | +%781 | −%9 | −%26 |
| Sadece nakit (faiz) | %26,4 | +%541 | −%34 | %0 |
| XU030 alıp tut | %37,1 | +%1.126 | +%27 | −%32 |
| 30 hisse eşit ağırlık alıp tut* | %52,1 | +%2.693 | +%188 | −%33 |

\* Bugünkü BIST30 listesiyle geriye dönük hesaplandığı için iyimser (hayatta kalma yanlılığı). Paçal sonuçları da aynı listeyi kullandığı için aynı yanlılığı taşır.

**12 ayar denendi.** Birim %5 ya da %10; hisse başı en çok 1 ya da 3 birim; stop yok, %15 ya da %25. Hepsi yılda %29,8 ile %35,7 arasında kaldı. Yani sonuç ayar seçimine pek bağlı değil, bu iyi bir işaret.

Tam tablo: [ayar_tablosu.csv](ayar_tablosu.csv)

**Şaşırtıcı bulgu: düşen hisseye ekleme yapmak, yani asıl "paçal", sonucu kötüleştiriyor.** Hisse başı tek birimle sınırlamak, 6 eşleştirmenin 5'inde daha iyi ya da eşit çıktı; kalan birinde fark 1,2 puan. Getiri, düşen hisseye ekleme yapmaktan değil, RSI 30 dönüşünde alıp %5'te satmaktan geliyor.

### Önerilen ayarın işlemleri

- 286 işlem, %91,6'sı kârlı.
- Ortalama kazanç +%7,3, ortalama kayıp −%25,7 (stop).
- Sermayenin ortalama %32'si hissede, kalanı nakitte.

Tüm işlemler: [islemler_varsayilan.csv](islemler_varsayilan.csv)

## Yıl yıl

| Yıl | Paçal (önerilen) | Orijinal paçal | Sadece nakit | XU030 | 30 hisse eşit ağırlık |
|---|---|---|---|---|---|
| 2019 | **+%55,9** | +%55,5 | +%18,6 | +%24,9 | +%45,0 |
| 2020 | +%7,9 | +%3,9 | +%9,9 | +%17,8 | +%46,1 |
| 2021 | **+%33,8** | +%21,4 | +%17,0 | +%23,8 | +%41,1 |
| 2022 | +%28,8 | +%36,9 | +%11,9 | **+%193,6** | +%235,2 |
| 2023 | +%30,7 | +%38,7 | +%21,8 | +%34,9 | +%49,5 |
| 2024 | +%46,4 | +%54,4 | **+%55,9** | +%34,1 | +%53,5 |
| 2025 | +%46,5 | +%27,7 | **+%47,2** | +%13,6 | +%19,5 |
| 2026 | +%24,8 | +%20,1 | **+%34,4** | +%11,5 | +%1,7 |

### Son 1 yıl ve düşüş dönemi

| | Son 1 yıl | Son 1 yıl, dolar bazında | XU030 düşüşü (11.05–25.11.2026) | Azami düşüş, son 1 yıl |
|---|---|---|---|---|
| Paçal (önerilen) | +%29,7 | +%8,0 | **+%11,7** | −%16,5 |
| Orijinal paçal | +%26,7 | +%5,6 | +%8,2 | −%18,9 |
| Sadece nakit | **+%37,6** | +%14,7 | **+%18,6** | %0 |
| XU030 | +%11,8 | −%6,8 | −%22,6 | −%22,6 |

## Ne anlama geliyor

1. **Düşüş ve testere piyasasında paçal gerçekten koruyor.** Endeks %22,6 düşerken önerilen ayar +%11,7 kazandı.
2. **Ama yüksek faiz döneminde nakitten kötü.** Faizin %40–50 olduğu 2024–2026'da, parayı hissede bağlamak faizden daha az getirdi. Paçalın üstünlüğü faizin düşük olduğu 2019–2023'te oluştu.
3. **Bu yüzden karar faize bağlı.** Faiz yüksek kaldığı sürece paçal, nakitte durmaya karşı ek getiri sağlamıyor. Faiz düşerse avantajı geri gelebilir.
4. **Stop şart.** Stopsuz orijinal paçal hem daha az kazandırdı hem daha derin düştü. Son 1 yılda SAHOL ve SASA gibi toparlanmayan hisselerde zarar büyüdü.

## Paçala stop eklemek

Asıl paçal (hisse başı 3 birime kadar ekleme) için stop seviyelerini ayrı test ettim. Stop, o hissedeki tüm birimlerin ortalama maliyetine göre çalışıyor: kapanış ortalama maliyetin %X altına inerse tüm birimler ertesi açılışta satılıyor.

| Birim | Stop | Yıllık getiri | En büyük düşüş | Dolar bazında 8 yıl | Son 1 yıl | XU030 düşüşü (Mayıs–Kasım 2026) | Ortalama hissede kalma |
|---|---|---|---|---|---|---|---|
| %5 | yok | %33,8 | −%22,8 | +%4 | +%31,6 | +%13,8 | %36 |
| **%5** | **%10** | **%31,9** | **−%10,4** | −%7 | **+%40,5** | **+%20,9** | %18 |
| %5 | %15 | %31,5 | −%14,5 | −%9 | +%37,1 | +%18,1 | %22 |
| %5 | %20 | %33,9 | −%17,9 | +%5 | +%34,8 | +%17,2 | %27 |
| %5 | %25 | %33,2 | −%20,6 | 0 | +%32,0 | +%13,9 | %28 |
| %10 | yok | %31,5 | −%26,1 | −%9 | +%26,7 | +%8,2 | %52 |
| %10 | %10 | %32,1 | −%19,4 | −%6 | +%32,2 | +%14,8 | %28 |
| %10 | %20 | %34,7 | −%20,3 | +%10 | +%29,8 | +%12,6 | %38 |
| Sadece nakit | – | %26,4 | %0 | −%34 | +%37,6 | +%18,6 | %0 |
| XU030 | – | %37,1 | −%32,2 | +%27 | +%11,8 | −%22,6 | %100 |

%30 ve %35 stoplar da test edildi. Tüm sonuçlar: [stop_tablosu.csv](stop_tablosu.csv)

**Ne gösteriyor:**
- **Stop yıllık getiriyi pek değiştirmiyor.** Bütün ayarlar yılda %30 ile %35 arasında; bu farklar gürültü düzeyinde.
- **Asıl etki düşüşte.** %10 stop, en büyük düşüşü −%23'ten −%10'a indiriyor.
- **Sıkı stop sermayeyi daha az bağlıyor.** Zararlı pozisyon erken kapanınca para nakde, yani faize dönüyor. Bu yüzden son 1 yılda ve 2026 düşüşünde stoplu paçal nakitten iyi çıktı (+%40,5'e karşı +%37,6 ve +%20,9'a karşı +%18,6).

**Güncel varsayılan: birim %5, en çok 3 birim, %10 stop.**
- 397 işlem, %77'si kârlı.
- Ortalama kazanç +%7,3, ortalama kayıp −%11,1.
- İşlemlerin 307'si tek birimde, 70'i iki birimde, 20'si üç birimde kapandı.

Tüm işlemler: [islemler_stoplu_pacal.csv](islemler_stoplu_pacal.csv)

| Yıl | Stoplu paçal | Sadece nakit | XU030 |
|---|---|---|---|
| 2019 | **+%39,3** | +%18,6 | +%24,9 |
| 2020 | +%13,1 | +%9,9 | **+%17,8** |
| 2021 | +%22,5 | +%17,0 | **+%23,8** |
| 2022 | +%20,3 | +%11,9 | **+%193,6** |
| 2023 | +%22,6 | +%21,8 | **+%34,9** |
| 2024 | +%47,9 | **+%55,9** | +%34,1 |
| 2025 | **+%54,8** | +%47,2 | +%13,6 |
| 2026 | **+%38,3** | +%34,4 | +%11,5 |

**Dikkat:**
- Stoplu paçalın nakde karşı üstünlüğü yılda birkaç puan. Bu fark, 2025–2026 için kullandığım faiz varsayımlarına bağlı.
- Yükseliş yıllarında, özellikle 2022'de, endeksin çok gerisinde kalıyor.
- Getirinin önemli kısmı boştaki nakdin faizinden geliyor; sermayenin ortalama %18'i hissede.

## İdeal kodu

İki parça var; ikisi de bu klasörde.

**1. [PACAL_RSI30_sistem.cs](PACAL_RSI30_sistem.cs): Sistem.**
- Her hissenin günlük grafiğinde çalışır.
- Grafikte ortalama maliyet, kâr al ve stop çizgilerini çizer.
- `Sistem.SayiListesi`'ne her gün olması gereken birim sayısını yazar.
- Varsayılan ayar: en çok 3 birim (paçal), %5 kâr al, ortalama maliyete göre %10 stop. `Stop = 0` yazarsanız stop kapanır; `MaksBirim = 1` yazarsanız ekleme yapılmaz.

**2. [PACAL_PORTFOY_robot.cs](PACAL_PORTFOY_robot.cs): Robot.**
- 30 hisse için sistemin dünkü kapanış hedefini okur ve pozisyonu ona eşitler.
- Her birim, `Sermaye × BirimOran` TL'lik piyasa emriyle alınır.
- Toplam birim sermayeyi aşacaksa yeni alım yapmaz.

**Kurulum:**
1. Sistemi `PACAL_RSI30` adıyla kaydedin.
2. Robotu kaydedin ve `Sermaye` ile `BirimOran`'ı kendinize göre girin.
3. **Önce sanal modda en az birkaç hafta çalıştırın.**

**Kodu nasıl doğruladım:**
- İki dosyayı İdeal'in `Sistem` nesnesini taklit eden bir sahte sınıfla C# derleyicisinde (Mono) derledim; derleme hatası yok.
- Sistem kodunu GARAN, SASA, THYAO, PETKM ve SAHOL'un 2019–2026 günlük verisiyle hem ilk ayarla hem güncel varsayılanla (3 birim, %10 stop) çalıştırdım. Ürettiği birim dizisi, Python testindeki kurallarla bütün barlarda birebir aynı çıktı.
- Robotu örnek bir senaryoyla denedim: doğru alış ve satış emirlerini verdi, ikinci çalışmada tekrar emir göndermedi.

İdeal'in kendisinde çalıştırmadım. `Sistem.RSI` gibi İdeal fonksiyonlarının iç hesabı küçük farklar gösterebilir.

**Python testiyle bilinen bir fark:** Robot bütçe dolu olduğu için bir alımı atlarsa, sistem o hisseyi elde varsayıp bir sonraki sinyali bekler. Python testinde ise atlanan hisse bir sonraki sinyalde alınabiliyor. Bu nadiren olur; sonucu küçük ölçüde değiştirir.

## Yeniden üretmek için

```
pip install yfinance pandas
python3 ../7-ideal-bist30/backtest.py   # veriyi indirir
python3 pacal_portfoy.py
```
