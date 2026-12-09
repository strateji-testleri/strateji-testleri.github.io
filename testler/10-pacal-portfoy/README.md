# Test 10: Paçal stratejisi portföy olarak + İdeal kodu

**Strateji:** AlgoMarket'teki Paçal Sistem Örnek'in (#91) kuralları. RSI(14) 30'u aşağıdan yukarı kestiğinde 1 birim alınır, ortalama maliyetin %5 üstünde hepsi satılır. Aralık 2026'da test edildi.

**Karar: ŞARTLI.**
- **2019–2026:** Faizli nakitten iyi (yılda %34'e karşı %26). XU030'u alıp tutmanın biraz gerisinde (%37), ama düşüşleri daha sığ.
- **Yüksek faizli 2024–2026:** Paranın tamamını faizde tutmanın gerisinde kaldı.
- **Dolar bazında:** 8 yılda yaklaşık başa baş.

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

## İdeal kodu

İki parça var; ikisi de bu klasörde.

**1. [PACAL_RSI30_sistem.cs](PACAL_RSI30_sistem.cs): Sistem.**
- Her hissenin günlük grafiğinde çalışır.
- Grafikte ortalama maliyet, kâr al ve stop çizgilerini çizer.
- `Sistem.SayiListesi`'ne her gün olması gereken birim sayısını yazar.
- Varsayılan ayar: en çok 1 birim, %5 kâr al, %25 stop. `MaksBirim = 3` ve `Stop = 0` yazarsanız orijinal paçala döner.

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
- Sistem kodunu GARAN, SASA ve THYAO'nun 2019–2026 günlük verisiyle çalıştırdım. Ürettiği birim dizisi, Python testindeki kurallarla bütün barlarda birebir aynı çıktı.
- Robotu örnek bir senaryoyla denedim: doğru alış ve satış emirlerini verdi, ikinci çalışmada tekrar emir göndermedi.

İdeal'in kendisinde çalıştırmadım. `Sistem.RSI` gibi İdeal fonksiyonlarının iç hesabı küçük farklar gösterebilir.

**Python testiyle bilinen bir fark:** Robot bütçe dolu olduğu için bir alımı atlarsa, sistem o hisseyi elde varsayıp bir sonraki sinyali bekler. Python testinde ise atlanan hisse bir sonraki sinyalde alınabiliyor. Bu nadiren olur; sonucu küçük ölçüde değiştirir.

## Yeniden üretmek için

```
pip install yfinance pandas
python3 ../7-ideal-bist30/backtest.py   # veriyi indirir
python3 pacal_portfoy.py
```
