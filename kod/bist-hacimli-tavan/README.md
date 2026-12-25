# BIST taraması: hacimli tavan/zirve kapanışı

Kural, 24 Aralık 2026 kapanışında GENIL, ISSEN, LKMNH, ONCSM, ULUUN çıksın diye **tersine kuruldu**; bir avantaj kanıtı değildir.
Koşullar: artış >= %8, kapanış = günün en yükseği, hacim >= dünün 2,5 katı, işlem hacmi >= 20 mn TL. `python3 tarama.py 2026-12-24`

Son 2 yıl, 1.847 sinyal, ertesi gün açılıştan alış (tavandan açılanlar hariç, maliyet %0,4 gidiş-dönüş):
1 gün net -%1,2 · 5 gün net -%0,9 · 10 gün net -%1,2 · kazanan oranı %36-40. Tek başına al sinyali olarak **KALDI**.
Not: Yahoo bölünmeleri düzeltmediği için %11,5'i aşan günlük hareketler sermaye işlemi sayılıp düzeltildi; liste bugün işlem gören hisselerden oluşur.

## İkinci günle teyit

Kural değiştirilmeden 21 Aralık 2026 kapanışına uygulandı ve kullanıcının listesiyle birebir eşleşti: EGEPO, ORZAX, OZYSR, SMRTG, VEYAS.
İki günü de aynen veren eşik aralıkları (tek tek değiştirilince): artış %6-8, zirveye uzaklık en fazla %0,2, hacim 2,45-2,55 kat, işlem hacmi 19-25 mn TL.
Bu, taramanın kuralını teyit eder; kazandırdığını göstermez.

## Üçüncü gün: kural düzeltildi

17 Aralık listesinde (ATATP, ENJSA, PKART, PENGD) ilk kural ENJSA ve PENGD'yi kaçırdı. Yeni kural üç günü de birebir veriyor:
artış >= %5, kapanış = zirve, hacim >= dünün 2,5 katı, işlem hacmi >= 15 mn TL ve >= 1 mn lot, kapanış > SMA5.
Sağlam olan: zirve kapanışı ve 2,5 kat hacim. Son iki koşul yalnızca birer hisseyi (SANEL, DMSAS) eliyor; başka günle doğrulanmalı.
Piyasa değeri >= ~1 milyar TL de aday, ancak sınır tam 0,98'e denk geliyor. Ayırt edici gün: 14 Aralık kapanışı.

## Boş günler ve 15 Aralık tahmini (liste görülmeden yazıldı)

Kullanıcıya göre 18, 22 ve 23 Aralık kapanışlarında tarama boş. `tarama.py` ise 18'inde BEYAZ, FLAP; 22'sinde ANGEN, RTALB, TKNKA veriyor: **kural eksik**, en az bir koşul daha var.
Elenen adaylar: endeks filtresi (18 Aralık'ta XU100 +%1,1), piyasa değeri sınırı, tek başına kârlılık (PENGD ve EGEPO zararda).
15 Aralık kapanışı tahmini: HATSN güçlü; GOZDE ve SOHOE olası; ANGEN, YKSLN zayıf; diğer ham adaylar BANVT, DERHL, NETGL, PEKGY, RTALB, SUNTK.

## 15 Aralık sonucu: EMA20 koşulu bulundu (güncel kural)

Gerçek liste: ANGEN, HATSN, YKSLN, BANVT, GOZDE, NETGL, RTALB. Tahminde HATSN, GOZDE, ANGEN, YKSLN tuttu, SOHOE tutmadı.
**Güncel kural:** kapanış = günün zirvesi, hacim >= dünün 2,5 katı, kapanış > EMA20, işlem hacmi >= 15 mn TL, >= 1 mn lot, artış >= %3.
Dolu dört günü (21 hisse) birebir, 23 Aralık'ı boş verir. EMA'da yalnız 17-20 uyuyor, SMA hiç uymuyor. Artış eşiği %0-5,5 arası her değerde aynı sonucu veriyor, yani hiç olmayabilir.
Açık kalan: 18 Aralık (BEYAZ, FLAP) ve 22 Aralık (ANGEN, RTALB, TKNKA) kullanıcıya göre boş.
Son 2 yıl, 1.590 sinyal, ertesi açılıştan alış: 1/5/10 gün net -%1,2 / -%0,8 / -%0,9; kazanan %37-39. Al sinyali olarak **KALDI**.
