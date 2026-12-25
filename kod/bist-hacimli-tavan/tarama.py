"""BIST taraması: hacimli tavan/zirve kapanışı.  Kullanım: python3 tarama.py [YYYY-AA-GG]  (boşsa son TAMAMLANMIŞ gün)
Koşullar: günlük artış >= %5 · kapanış = günün en yükseği · hacim >= dünün 2,5 katı · işlem hacmi >= 15 milyon TL
ve >= 1 milyon lot · kapanış 5 günlük ortalamanın üstünde"""
import sys, pandas as pd, yfinance as yf
from yfinance import EquityQuery as Q
q=[];off=0
while True:
    r=yf.screen(Q('eq',['exchange','IST']),offset=off,size=250,sortField='ticker',sortAsc=True); x=r.get('quotes',[]); q+=x; off+=250
    if not x or off>=r.get('total',0): break
d=yf.download(sorted({i['symbol'] for i in q}),period='3mo',auto_adjust=False,progress=False)
C,H,V=d['Close'],d['High'],d['Volume']; now=pd.Timestamp.now(tz='Europe/Istanbul')
if len(sys.argv)>1: g=pd.Timestamp(sys.argv[1])
else: g=[t for t in C.index if t.date()<now.date() or now.hour*60+now.minute>=18*60+30][-1]
i=C.index.get_loc(g); c,p=C.iloc[i],C.iloc[i-1]; a=100*(c/p-1); hk=V.iloc[i]/V.iloc[i-1]; tl=c*V.iloc[i]/1e6
m=(a>=5)&(a<=11)&(c>=H.iloc[i]*.9995)&(hk>=2.5)&(tl>=15)&(V.iloc[i]>=1e6)&(c>C.iloc[i-4:i+1].mean())
s=pd.DataFrame({'kapanış':c,'artış %':a,'hacim/dün':hk,'hacim mn TL':tl})[m].round(2); s.index=s.index.str.replace('.IS',''); print(g.date(),len(s),'hisse'); print(s.sort_index().to_string())
