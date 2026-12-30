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

## 14 günlük veriyle son kural (25 Aralık 2026)

Yeni koşul: kapanış, önceki 2 günün en yükseğini aşıyor (36/36). EMA20 ve zirve kapanışı da 36/36. Lot koşulu yanlıştı, kaldırıldı.
Dolu 8 gün: 36 hissenin 33'ü bulunuyor, 1 fazla (OZRDN). Eksik üçü aynı günden (14 Aralık: EKOS 2,4x, IZENR 2,2x, PCILT 1,6x hacim).
Boş 6 günün 2'si boş çıkıyor; 7, 8, 18 ve 22 Aralık'ta toplam 8 fazla hisse var. Endeks, piyasa genişliği ve kârlılık bunu açıklamıyor.
Piyasa değeri (0,7 mr) ve işlem hacmi (5,3 mn) alt sınırları yaklaşıktır, birkaç küçük hisseyi elemek için konuldu.
**Liste görülmeden tahmin:** 3 Aralık kapanışı KNFRT (KRTEK sınırda); 2 Aralık kapanışı AKENR, ARENA, BIENY, KFEIN.
2 yıl, 1.672 sinyal, ertesi açılıştan alış, %0,4 maliyet: 1/5/20 gün net -%1,2 / -%1,2 / -%0,8. Kullanıcının gerçek listesi (30 işlem) ilk gün net -%3,6.

## 17 günlük veriyle güncel kural

Yeni listeler POLHO, ZERGY, KRTEK, SMART ve ESCAR ile önceki bazı koşulları çürüttü (10 günlük hacim ortalaması ve 3 günlük hacim zirvesi koşul değil).
**Kural:** kapanış = günün zirvesi; kapanış > önceki 3 günün zirvesi; hacim >= dünün 2,3 katı; kapanış > EMA20; işlem hacmi >= 5,3 mn TL; piyasa değeri >= 0,6 mr TL.
17 gün: 47 hissenin 44'ü bulunuyor, 11 fazla, 8 gün birebir. Eksik: ZERGY, IZENR, PCILT. Fazla: AKENR, ARENA, KFEIN, BIGEN, FZLGY, KRONT, IHEVA, OZRDN, SANEL, RTALB, TKNKA.
Son iki sınır yaklaşıktır. Kural bu 17 güne göre seçildi; gerçek başarı yeni günlerde biraz daha düşük olabilir.
Kör tahmin kaydı: 2 Aralık kapanışı 4 tahminden 1'i, 3 Aralık 1/1 (4 hisselik listede), 1 Aralık 5 tahminden 4'ü doğru (o sıradaki kuralla).
**Sıradaki kör tahminler:** 30 Kasım kapanışı BIENY, MOPAS; 27 Kasım kapanışı KTLEV; 26 Kasım kapanışı boş.

**Kör tahmin sonucu:** 30 Kasım kapanışı BIENY, BINHO, MOPAS birebir tuttu (3/3, eksik ve fazla yok). Kural değiştirilmedi. BINHO (2,31 kat hacim) 2,3 kat eşiğini destekliyor.
Güncel kümülatif: 18 günde 50 hissenin 47'si, 11 fazla, 9 gün birebir.

**Kör tahminler (kapanış tarihi, liste görülmeden, kural sabit):**

- 2026-11-27: KTLEV 
- 2026-11-26: 
- 2026-11-25: AKENR KATMR 
- 2026-11-24: 
- 2026-11-23: IHLGM MCARD 
- 2026-11-20: BIGEN CATES 

**Kör test sonucu (kural sabit, 7 gün: 20-30 Kasım kapanışları):** 10 hissenin 8'i bulundu, 2 fazla (BIGEN, CATES), 4 gün birebir. Kaçan: OTTO, HEKTS (ikisi de EMA20'nin altında).
24 gün toplamı: 57 hissenin 52'si, 13 fazla, 12 gün birebir. EMA10 denendi: 3 hisse daha buluyor ama 9 fazla daha getiriyor. EMA20 en iyi olmaya devam ediyor, kural değişmedi.

## 17:40 canlı tarama (`canli.py`)

Aynı kural kapanıştan önce çalışır, Yahoo verisi ~15 dk geridedir. 17:30 geçmiş testi (325 gün, 820 sinyal): günde 1,8 hisse, kapanış listesinin %60'ını yakalıyor, çıkanların %91'i kapanışta da listede, %94'ü o anda tavanda.
Ertesi açılışta satış, net: tavandakiler +%1,8 (emir dolarsa), tavan altındakiler -%0,1 (48 örnek).

## Kör sınav (Ağustos 2026) ve fazla hisseler

`sinav.csv`: 27 ve 14 Ağustos sabahları, bulunan 5/5, fazla 7. `fazla.py`: 23 günde kuralın verdiği 67 hissenin 50'si gerçek listede; 23 özellikten hiçbiri fazlaları ayırmıyor (AUC 0,35-0,60).
KPEKS ve TKNKA (26 Ağustos) 4-5 günlük halka arzdı: EMA20 en az 20 bar istemeli. Sınav sürdüğü için kural henüz değiştirilmedi.

**Brüt takas ipucu (kullanıcı):** gruptaki eksik koşul büyük olasılıkla bu. Fazla verilen BIGEN (4 Aralık) ve IHEVA (11 Aralık) o gün brüt takastaydı, OZRDN Alt Pazar'da (kaynaklar çelişkili). FLAP, IHLAS, GOODY, POLTK için kayıt bulunamadı; BJKAS'ın bilinen tedbiri 21 Ağustos'ta başlıyor ve brüt takas içermiyor, yani onu açıklamıyor. `kod/brut_takas.csv` eksiktir; adaylar tek tek aranmalı.

`kod/brut_cek.py` güncel listeyi gcmyatirim.com.tr'den okur (25 Aralık: 16 hisse). OZRDN 25 Aralık'ta brüt takasta; 3 Aralık ilk tedbirinin tarihi olduğundan, fazla verildiği 15 Aralık'ta brüt takasta olduğu kesin değil. 23 gerçek listedeki hisselerin hiçbiri `brut_takas.csv` içinde geçmiyor (kontrol edildi), ama bu liste eksik ve Ağustos için çok zayıf. Site Alt Pazar'ı ayrıca göstermiyor (IHEVA elle tutuluyor).

**Sınav 3 Ağustos 2026:** AKHAN ve ANHYT bulundu, SKYLP fazla, DUNYH kaçtı. DUNYH'nin Yahoo geçmişi 24 Aralık'a kadar donuk (109,10; hacim 0), kuralın ona uyup uymadığı bilinmiyor. 31 Temmuz'da böyle hacimsiz görünen 10 kod var; bir kısmı henüz halka açılmamış ya da işleme kapalı olabilir.

**Sınav bulgusu (6 Temmuz 2026'ya kadar 7 gün: 14 gerçek, 13 bulundu, 10 fazla):** fazlaların 3'ü yeni halka arz (BETAE 3, KPEKS 4, TKNKA 5 işlem günlük). 20 günü dolmamış hissede EMA20 hesaplanamaz; bizim kod yine de hesaplıyordu. Bulunan gerçek hisselerin en yenisi 118 günlük. Düzeltme (en az 20 işlem günü) sınav bitince yapılacak.

## Sınav sonucu (9 tarih, kural sınav boyunca donuktu)
23 gerçek hissenin 22'si bulundu (kaçan DUNYH: veri yok), 19 fazla. Sınavdan sonra tek değişiklik: en az 20 işlem günü (3 fazla elenir → 16).
- 62 fiyat/hacim özelliğinden hiçbiri fazlaları ayırmıyor (`ayirt.py`): 15 Haziran'da en iyi AUC 0,85, şansla beklenen de 0,85; diğer günlerde 0,46.
- Grup hisseleri ertesi sabah açılıştan alınsaydı (`getiri.py`, 67 hisse, 22 gün): aynı gün kapanışında ort. -%2,5, artıda biten %28, piyasaya göre gün ortalaması -%2,3 (t -2,8). Örnek küçük; çoğu gün Aralık düşüşünden.
- `kod/veri.py`: Yahoo sınır koyunca eksik gelen hisseler yeniden denenir, eksik kalırsa uyarı yazılır.

**Vur-kaç testi (`vurkac.py`, komisyon 0):** ertesi sabah açılıştan al, +%1 görünce sat, görmezse gün sonunda çık. Grup hisseleri (63 işlem): %73 hedefi gördü, işlem ort. -%0,92. Tarama 2023-26 (4.194 işlem): %82 hedefi gördü, kayıplı işlem ort. -%5,1, işlem ort. -%0,06. +%2 hedef: grup -%1,06, 2023-26 +%0,16 (toplam %0,2 kaymayla -%0,04). Stop'lu sonuçlar günlük mumla kötümser hesaplandı (önce stop varsayımı). Benimsenmedi.

**Vur-kaç, gün içi veriyle (`vurkac_ic.py`; +%2 kâr al, -%1 stop, komisyon 0, bilinen brüt takaslar hariç):** 5 dakikalık, 2 Kasım-25 Aralık 2026, 107 işlem: hedef %37, işlem ort. +%0,02 (sınırlar -0,29/+0,33). Saatlik, Ocak 2025-Aralık 2026, 1.952 işlem: hedef %39, ort. +%0,19 (sınırlar -0,31/+0,68). Orta değer, aynı mumda ikisi de görülenlerin yarı yarıya bölünmesidir; t değerleri bu varsayıma bağlı. Toplam %0,2 kaymayla -0,18 / -0,01. Stop tam fiyattan gerçekleşmiş sayıldı.

**28 Aralık 2026, önceden yazılmış tahmin:** tarama KCAER ve SMART verdi, grup tam bu ikisini paylaştı. "Grup brüt takası eliyor" fikri **çürüdü**: SMART 14 Aralık-13 Ocak arasında brüt takasta (KAP 1710680), yine de listedeydi. Yukarıdaki "eksik koşul büyük olasılıkla bu" notu geçersiz; fazlaların nedeni bilinmiyor. Brüt takastaki hisseyi almama kuralı bizim işlem kuralımız olarak sürüyor.

**29 Aralık 2026 (grup listesi 09:40'ta geldi, bizimki 09:20):** 9 hissenin 6'sı bulundu, fazla yok. ULUFA kaçtı çünkü lot sayısı `hisseler.csv`de boştu ve piyasa değeri şartı boş veriyi eliyordu; düzeltildi (lotu boş hisse artık elenmiyor: AGYO, ISGSY, KZGYO, O2X30, ULUFA). NETAS (saatlik veriyle hacim 1,6 kat) ve ANSGR (1,3 kat) hacim şartına takıldı. Eşiği düşürmek açıklamıyor: aynı gün KPEKS (2,2 kat, +%10) ve MANAS (1,5 kat, +%10) grupta yoktu. Kural değiştirilmedi.
Yahoo 29 Aralık'ta 28 Aralık'ın günlük verisini 624 hissede boş verdi; `kod/veri.py` eksik günü akşam yedeğinden (`canli/gunluk_yedek`), yoksa saatlik veriden tamamlıyor. 28 Aralık yedeği saatlik veridendir, 10 hissenin kapanışı ve 9 hissenin hacmi akşamki günlük değerle düzeltildi.

## Listeden kazanç arayışı (30 Aralık 2026, `kazanc.py`, `bekle.py`)
504 birleşim denendi (alış zamanı x tutma x hisse türü). 1-5 gün tutmak, düşüşte alım emri (%3, %6) ve ertesi kapanışta almak piyasa ortalamasını geçmiyor. Öne geçen tek küme: EMA20 altı kapanışa kadar tutmak. Portföy (10 pay, tavanda alış ve tabanda satış yok, maliyet %0,4; yıllık, 6 rastgele sıranın ortalaması):
| | 2018-22 | 2023-26 | düşüş 23-26 |
|---|---|---|---|
| Ertesi kapanış al, filtresiz | +%78 | +%25 | -%61 |
| Ertesi kapanış al, filtreli | +%80 | +%65 | -%28 |
| 3 gün bekle, hâlâ üstündeyse al, filtresiz | +%75 | +%46 | -%55 |
| 3 gün bekle, filtreli | +%84 | +%63 | -%24 |
| Kontrol (hacim/zirve şartsız) + 3 gün, filtreli | +%50 | +%73 | -%29 |

Okuma: filtre açıkken beklemek belirgin katkı vermiyor. 2023-26'da kontrol grubu da aynı işi görüyor; kazanç taramadan çok trend çıkışı ve filtreden geliyor. Filtre 2023-26 görülerek benimsendi, bu dönem onun için temiz sınav değil. İşlemlerin yaklaşık üçte biri kârlı, en iyi %5 çıkınca 2023-26 işlem ortalaması eksi. Batan hisseler veride yok, brüt takas dönemleri elenmedi.

## Listedeki hisseyi gün içinde al-sat (30 Aralık 2026)
`ic_indir.py`, `ic_kural.py`, `ic_ozet.py`: EMA 5/8, 8/13, 8/21, 9/21, 13/21, 20/50 (kesişim ve üstünde olma), 8>13>21 dizilimi, açılış aralığı kırılımı, VWAP, EMA21'e çekilme, iz süren stop; aynı gün çıkış ya da 5 güne kadar taşıma. Saatlik (2024-02 - 2026-12, 2.344 hisse-gün) ve 15 dakikalık (Ekim - Aralık 2026, 134 hisse-gün). Maliyet %0,2. 15 dakikalıkta 360 birleşimin 2'si, saatlikte 342'nin 33'ü artıda; **ikisinde birden artıda olan yok**. Aynı gün sabah al akşam sat: -%1,0 (saatlik).
`ic_bosluk.py`, `gece.py`: hisse ortalama +%2 yukarıda açılıp geriliyor; boşluk büyüdükçe sonuç kötü. "+%6-9 kapatanı al, sabah sat" ilk sürümde +%1,2 çıkmıştı: ileriye bakma hatasıydı (seçim kesin kapanışla, alış önceki mumdan). Düzeltince -%1,1.
**`aksam.py`, `aksam_portfoy.py`: taramayı 17:30'da yap, +%3..9 ve günün zirvesinde olanı kapanışta al, ertesi açılışta sat.** 632 işlem, net +%0,43, isabet %53, iki yarıda da +%0,43; 17:30 fiyatıyla +%0,32. Günlük veriyle 2018-20 +%0,30, 2021-24/1 +%0,34. Zayıflık: medyan +%0,05, kazanç küçük, maliyete duyarlı; kural bu veriye bakılarak bulundu; lot sayısı az tahtalarda açılışta satış kayması bilinmiyor; brüt takas geçmişi elenemedi.

## Açılışta nasıl alınmalı (30 Aralık 2026, `acilis.py`, `acilis_sinav.py`)
Tavan kapatan liste hissesi, ertesi gün. **Açılış dünkü kapanışın en çok %1 üstündeyse açılışta al, +%3 satış emri, dolmazsa gün sonu sat (stop yok):** net 2018-20 +%0,81, 2021-24/1 +%0,44, 2024/2-26 +%0,48; işlemlerin %68-74'ü kârlı. Eşik 2024-26 saatlik veride bulundu, önceki yıllar ayrı sınavdır. %3'ten yukarı açılanda aynı yöntem 2021'den beri ekside. Ne açılırsa alınca 2024-26'da +%0,05 (saatlik); ilk saati bekleyip almak -%0,74. Gün sonu çıkış tek başına kazandırmıyor. Sınır: stop yok, tek işlemde büyük kayıp olabilir; Yahoo günlük açılışlarının yaklaşık dörtte biri dünkü kapanışa eşit, hatalı kayıt olabilir; brüt takas günleri elenmedi.
