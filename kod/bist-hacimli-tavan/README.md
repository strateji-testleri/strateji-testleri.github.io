# BIST taraması: hacimli tavan/zirve kapanışı

Kural, 24 Aralık 2026 kapanışında GENIL, ISSEN, LKMNH, ONCSM, ULUUN çıksın diye **tersine kuruldu**; bir avantaj kanıtı değildir.
Koşullar: artış >= %8, kapanış = günün en yükseği, hacim >= dünün 2,5 katı, işlem hacmi >= 20 mn TL. `python3 tarama.py 2026-12-24`

Son 2 yıl, 1.847 sinyal, ertesi gün açılıştan alış (tavandan açılanlar hariç, maliyet %0,4 gidiş-dönüş):
1 gün net -%1,2 · 5 gün net -%0,9 · 10 gün net -%1,2 · kazanan oranı %36-40. Tek başına al sinyali olarak **KALDI**.
Not: Yahoo bölünmeleri düzeltmediği için %11,5'i aşan günlük hareketler sermaye işlemi sayılıp düzeltildi; liste bugün işlem gören hisselerden oluşur.
