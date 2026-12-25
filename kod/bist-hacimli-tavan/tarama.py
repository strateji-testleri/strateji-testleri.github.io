"""BIST taraması: hacimli tavan/zirve kapanışı.  Kullanım: python3 tarama.py [YYYY-AA-GG ...]  (boşsa son TAMAMLANMIŞ gün)
Koşullar: günlük artış >= %3 · kapanış = günün en yükseği · hacim >= dünün 2,5 katı · işlem hacmi >= 15 milyon TL
ve >= 1 milyon lot · kapanış EMA20'nin üstünde"""
import os, sys, pandas as pd, yfinance as yf
T=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'hisseler.txt')).read().split()   # 25 Aralık 2026 listesi; yeni halka arzları elle ekleyin
d=yf.download(T,period='1y',auto_adjust=False,progress=False)
C,H,V=d['Close'],d['High'],d['Volume']; now=pd.Timestamp.now(tz='Europe/Istanbul')
# Yahoo bölünmeleri düzeltmiyor: %11,5'i aşan günlük hareket sermaye işlemi sayılıp geçmiş fiyat ve hacim düzeltilir
r=C/C.shift(); k=r.where((r<.885)|(r>1.115),1.).fillna(1.)[::-1].cumprod()[::-1].shift(-1).fillna(1.)
C,H,V=C*k,H*k,V/k; EMA=C.ewm(span=20,adjust=False).mean()
son=[t for t in C.index if t.date()<now.date() or now.hour*60+now.minute>=18*60+30][-1]
for g in [pd.Timestamp(x) for x in sys.argv[1:]] or [son]:
    i=C.index.get_loc(g); c,p=C.iloc[i],C.iloc[i-1]; a=100*(c/p-1); hk=V.iloc[i]/V.iloc[i-1]; tl=c*V.iloc[i]/1e6
    m=(a>=3)&(a<=11)&(c>=H.iloc[i]*.9995)&(hk>=2.5)&(tl>=15)&(V.iloc[i]>=1e6)&(c>EMA.iloc[i])
    s=pd.DataFrame({'kapanış':c,'artış %':a,'hacim/dün':hk,'hacim mn TL':tl})[m].round(2); s.index=s.index.str.replace('.IS',''); print(g.date(),len(s),'hisse'); print(s.sort_index().to_string())
