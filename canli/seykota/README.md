# Seykota tarzı sanal defter (100.000 TL)

**DURDURULDU (25 Aralık 2026):** kullanıcı isteğiyle, başlamadan kapatıldı. Hiç işlem kaydı yok; sabah görevi kapalı.

`defter.py` salı-cumartesi sabahı çalışır; ilk alış **28 Aralık 2026 açılışı**. Gerçek para yok. Kurallar deneme bitene kadar değişmez.

- **BIST yarısı:** en likit 200 hisse; kapanış 140 günlük zirveyi aşarsa ertesi açılışta al, 20 günlük dibin altına inerse sat. Risk %0,5, hisse başına en çok %10, tam lot. Açılış tavana/tabana %9,5'ten yakınsa işlem yapılamaz. Yön başı %0,2.
- **ABD yarısı:** 78 büyük hisse; EMA15, EMA150'yi yukarı kesince al, altına inince sat. Risk %1 (5xATR), en çok %10, kesirli adet. Yön başı %0,05. Boştaki dolar BIL getirisi alır; boştaki TL faiz almaz.
- **Eşitleme:** ayın ilk işlem gününde, paylar 50/50'den %5 puandan fazla saptıysa (`kod/seykota/esitleme.py`: aylıkla aynı sonuç).
- **Başlangıç:** testteki sistemin 24 Aralık 2026'da taşıdığı pozisyonlar (`baslangic.json`); ilk açılışa kadar çıkış sinyali verenler alınmaz, bir lotu paya sığmayan alınmaz (DOCO).
- Aday çoksa sıra güne bağlı sabit rastgele sayıyla. BIST temettüsü sayılmaz, ABD'ninki sayılır. Midas'ın 1,5 $ ücreti getiriye dahil değildir, ayrıca gösterilir.

**Karar ölçütü (baştan sabit):** en az 6 ay ve 40 kapanmış işlem; "yarı BIST100 yarı SPY"den geride değilse gerçek para konuşulur. TL bazında düşüş %35'i geçerse deneme başarısız sayılır (testte en büyük %21-22).

Deneme: `DEFTER=klasor BOS=1 BASLANGIC=2026-06-01 python3 defter.py`
