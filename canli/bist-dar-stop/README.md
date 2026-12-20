# BIST dar stop: canlı (sanal) ileri test

Güncel durum: [durum.md](durum.md)

Test 4'te tek gerçek avantaj buradan çıktı: Martin Luk pullback stratejisinde **sadece stopu %2,2 veya daha dar olan sinyalleri almak**. Ama bu sonuç geçmiş veriden geliyor ve yalnızca maliyet düşükken geçerli. Bu defter aynı kuralları **21 Aralık 2026'dan itibaren ileriye doğru** kâğıt üzerinde izliyor. Kurallar bugün donduruldu. Değişiklik gerekirse bu defter düzeltilmez, yeni bir defter açılır.

## Kurallar

1. **Aylık liste.** Her ay başında, önceki ay sonuna kadarki veriyle, aşağıdaki ~95 hisse arasından son 6 ayda (126 işlem günü) en çok yükselen 20 hisse seçilir.
2. **Kurulum (dünkü kapanışla).** Günlük kapanış 9 ve 21 EMA'nın üstünde, 9 EMA 21 EMA'nın üstünde ve günün dibi 9 EMA'ya değmiş (geri çekilme).
3. **Giriş.** Ertesi gün ilk saatlik çubuğun (Yahoo'da 09:30 etiketli) tepesi kırılınca alış. Fiyat boşlukla açılırsa giriş o çubuğun açılışından yapılır.
4. **Stop.** Girişe kadarki gün dibi.
5. **Dar stop filtresi.** Stop mesafesi %2,2'den genişse işlem alınmaz.
6. **Tekrar giriş.** Aynı gün stop olunca, gün tepesi tekrar kırılırsa bir kez daha girilir. Yeni stop, güncel gün dibidir.
7. **Çıkış.** Stop seviyesine gelince ya da günlük kapanış 21 EMA'nın altında kalınca, kapanıştan.
8. **Pozisyon.** İşlem başına sermayenin %0,5'i riske edilir. Tek pozisyon portföyün en fazla %25'i olur, kaldıraç yok. Nakit yetmezse sinyal atlanır.
9. **Maliyet.** Ana defterde yön başına %0,1 alınır. Aynı işlemler %0,2 ve %0,3 maliyetle de raporlanır.

Veri Yahoo Finance'in saatlik verisi. Günlük çubuklar da saatlikten üretilir, çünkü Yahoo'nun BIST günlük verisi bedelsiz bölünmeleri düzeltmiyor ve bu, hesaba sahte dev kazançlar sokuyor.

## Orijinal testle fark: dürüst not

Test 1–4'ün kodu bu depoda yok. Kurallar sitedeki açıklamadan yeniden kuruldu ve bazı ayrıntılar benim seçimim. Bunlar: aylık listenin 6 aylık getiriyle kurulması ve 20 hisse olması, açılış aralığının tanımı, tekrar giriş sınırı. Saatlik veri son 730 günle sınırlı olduğu için yeniden kurulan sürümün geçmiş testi Temmuz 2025 – Aralık 2026 dönemini kapsıyor.

| | Orijinal Test 4 (2024–2026) | Bu sürüm (Tem 2025 – Ara 2026) |
|---|---|---|
| Dar stop sinyali | 472 | 341 |
| İşlem başı (maliyet %0,1) | +0,69R | +1,87R |
| En iyi 5 hariç toplam | +128R | **+20R** |
| İlk yarı → ikinci yarı | +0,67R → +0,72R | **+2,62R → +0,33R** |
| Kazanan oranı | – | %15 |
| Son iki çeyrek (2026 Ç3, Ç4) | – | **−0,66R, −0,95R** |

Bu sürümde kârın neredeyse tamamı birkaç dev işlemden geliyor (DSTKF, KLRHO, KTLEV). Son 6 ayda strateji para kaybediyor. Portföy simülasyonunda en büyük düşüş −%16 ile −%18 arasında, en uzun kayıp serisi 32 işlem. 30 işlemlik pencerelerin %40'ında ortalama eksi.

**Bunun anlamı:** 3 ay ve 30 işlem, avantajın var olup olmadığını kanıtlamaya yetmez. İleri testin asıl işi şunlar:
- (a) Mekaniği ve gerçek maliyeti ölçmek.
- (b) Stratejinin bariz biçimde bozulduğunu erken yakalamak.

## Değerlendirme ölçütleri (sonuç görülmeden önce yazıldı, değiştirilmez)

R istatistikleri, portföyün nakit yüzünden atladıkları dahil bütün dar stop sinyalleri üzerinden hesaplanır (`sinyaller.csv`).

**Ara kontrol, 30 kapanan sinyal:** Ortalama −0,5R'den kötüyse uyarı verilir. Durulmaz.

**Ana değerlendirme, en az 60 kapanan sinyal (yaklaşık 3 ay):**
- **Geçer.** Üç koşulun hepsi tutmalı:
  - Ortalama ≥ +0,3R (maliyet %0,1).
  - Maliyet %0,2'de de ortalama > 0.
  - Sanal portföy düşüşü −%20'yi geçmemiş.

  Geçerse küçük tutarla gerçek hesaba geçilir (aşağıda).
- **Kalır.** Ortalama < 0 (maliyet %0,1) ya da portföy düşüşü −%20'yi geçmiş. Strateji bırakılır ve sonuç sitede "canlı testte kaldı" olarak yayınlanır.
- **Arada.** Ortalama 0 ile +0,3R arasındaysa test 120 sinyale uzatılır. Ölçütler aynı kalır.

**Erken durdurma:** Sanal portföy düşüşü −%20'yi geçerse 60 sinyal beklenmez.

## Gerçek hesaba geçiş (sadece "Geçer" olursa)

- **Küçük tutar:** İşlem başı risk sabit küçük bir TL tutarı olsun, örneğin 250 TL. Bu tutar kaybedilmesi sorun olmayan bir miktar olmalı.
- **Her işlemi yaz:** Tetik fiyatı, gerçek dolum fiyatı ve komisyon. Gerçek yön başı maliyet = komisyon + (dolum − tetik) / tetik.
- **Maliyet sınırı:** İlk 20 gerçek işlemde ölçülen ortalama yön başı maliyet %0,2'yi geçerse durulur. Testte avantaj %0,3'te sıfırlanıyor.
- **Robot:** Alış-stop emri her sabah ilk saat kapanınca girilmeli. Elle yapmak hata üretir. Bir sonraki adım bu kurallar için İdeal'de robot yazmak.

## Çalıştırma

```
pip install yfinance pandas tabulate
python3 defter.py            # her işlem günü kapanıştan sonra
python3 defter.py --gecmis   # geriye dönük kontrol
```

Defter her çalıştırmada başlangıçtan bugüne yeniden hesaplanır. Yazılan dosyalar:
- `durum.md`: portföy, R ortalaması, yarın izlenecek hisseler, açık pozisyonlar
- `islemler.csv`: portföyün alım, satım ve atladığı sinyaller
- `sinyaller.csv`: bütün dar stop sinyalleri ve R sonuçları
- `gunluk.csv`: günlük portföy değeri ve XU100
- `yarinki_izleme.csv`: ertesi gün kurulumu hazır olan hisseler

Yahoo saatlik veriyi geriye dönük düzeltebilir. Bu yüzden eski bir işlem nadiren birkaç kuruş değişebilir. Değişiklikler git geçmişinde görünür.

Yatırım tavsiyesi değildir.
