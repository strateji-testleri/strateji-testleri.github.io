# Stoplu paçal: sanal test planı

Güncel durum için: [durum.md](durum.md)

## İki parça

**1. İdeal'de sanal mod (siz yapacaksınız).** Amaç: robotun emirleri doğru verdiğini görmek.
1. `PACAL_RSI30_sistem.cs` dosyasını `PACAL_RSI30` adıyla sistem olarak kaydedin.
2. Sistemi bir hissenin günlük grafiğine ekleyin. Sistem 9 Aralık 2026'dan önceki alım sinyallerini yok sayar (`Baslangic`), böylece robot ilk açılışta eski döngülerdeki pozisyonları birden almaz ve defterle aynı yerden başlar. Grafikte geçmiş işlemleri görmek isterseniz `Baslangic`'ı geçici olarak `new DateTime(2019, 1, 1)` yapın, robotu çalıştırmadan önce geri alın.
3. `PACAL_PORTFOY_robot.cs` dosyasını robot olarak kaydedin. Defterle karşılaştırmak için `Sermaye` 100.000 kalsın. Robot hafta sonu ve seans dışında emir göndermez; hafta sonu kurup açmanızda sakınca yok.
4. Robotu **sanal modda** başlatın ve seans boyunca açık bırakın.

**2. Bağımsız sanal defter.** `sanal_takip.py`, aynı kurallarla 9 Aralık 2026 kapanışından başlayan 100.000 TL'lik bir kağıt portföyü tutar. Her işlem günü kapanıştan sonra çalıştırın:

```
pip install yfinance pandas tabulate
python3 sanal_takip.py
```

Betik şu dosyaları yazar:
- `durum.md`: portföy, nakit, açık pozisyonlar, yarının emirleri
- `yarinki_emirler.csv`: İdeal robotunun ertesi sabah vermesi gereken emirler
- `islemler.csv` ve `gunluk.csv`: tüm işlemler ve günlük portföy değeri

**Her sabah kontrol:** İdeal sanal hesabındaki emirler `yarinki_emirler.csv` ile aynı mı? Hisse ve yön aynı olmalı. Lot sayısı ve fiyat, birim tutarı ve açılış fiyatı yüzünden biraz farklı olabilir.

## Canlıya geçiş ölçütleri

Bu ölçütler sonuç görülmeden önce yazıldı; sonradan değiştirmeyin.

1. **En az 3 ay ve en az 20 kapanan işlem.** Daha kısa bir süre, para kazandırıp kazandırmadığı konusunda hiçbir şey söylemez. Yıllık %30 ile %35 arasındaki farkı ayırt etmek yıllar alır. Sanal dönemin asıl amacı mekaniği doğrulamaktır.
2. **Mekanik hatasız.** İdeal'in verdiği emirler, defterin listesiyle bütün günlerde aynı olmalı. Kaçan, çift giden ya da yanlış yönde emir olmamalı.
3. **Sonuç testle uyumlu.**
   - İşlemlerin en az %65'i kârlı olmalı (testte %77).
   - Hiçbir işlem stop seviyesinin çok altında kapanmamalı; −%15'ten kötü bir işlem, gap ya da emir sorunu demektir.
   - Portföy düşüşü −%12'yi geçmemeli (testte en kötü −%10).
4. **Faize karşı:** Sanal dönem sonunda portföy, aynı sürede para piyasası fonundan belirgin biçimde geride olmamalı.

Ölçütler tutarsa bile:
- Küçük bir tutarla başlayın.
- Robotun pozisyon tablosunu elle değiştirmeyin.
- Sermaye büyüdükçe `Sermaye` parametresini güncelleyin.

## Bilinen sınırlar

- Defterdeki nakit faizi yıllık %31,5 net varsayımıyla hesaplanıyor. Kendi fonunuzun getirisini `FAIZ_YILLIK_NET`'e yazın.
- Defter Yahoo Finance verisini kullanıyor; İdeal'in verisiyle küçük farklar olabilir.
- Geriye dönük test, gelecekteki getiriyi garanti etmez. 2019–2026 sonuçları bugünkü BIST30 listesiyle hesaplandığı için biraz iyimser.
