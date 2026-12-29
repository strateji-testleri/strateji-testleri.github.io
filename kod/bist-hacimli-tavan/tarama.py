"""BIST taraması: hacimli tavan/zirve kapanışı.  Kullanım: python3 tarama.py [YYYY-AA-GG ...]  (boşsa son TAMAMLANMIŞ gün)
Koşullar: kapanış = günün en yükseği · kapanış > önceki 3 günün zirvesi · hacim >= dünün 2,3 katı · kapanış > EMA20
işlem hacmi >= 5,3 mn TL · piyasa değeri >= 0,6 milyar TL · en az 20 işlem günü"""
import os, sys, pandas as pd, yfinance as yf
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from veri import indir
K=pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)),'hisseler.csv'),index_col=0).lot; T=list(K.index)   # 25 Aralık 2026 listesi; yeni halka arzları elle ekleyin
d=indir(T,period='1y')
C,H,V=d['Close'],d['High'],d['Volume']; now=pd.Timestamp.now(tz='Europe/Istanbul')
# Yahoo bölünmeleri düzeltmiyor: %11,5'i aşan günlük hareket sermaye işlemi sayılıp geçmiş fiyat ve hacim düzeltilir
r=C/C.shift(); k=r.where((r<.885)|(r>1.115),1.).fillna(1.)[::-1].cumprod()[::-1].shift(-1).fillna(1.)
C,H,V=C*k,H*k,V/k; EMA=C.ewm(span=20,adjust=False).mean()
son=[t for t in C.index if t.date()<now.date() or now.hour*60+now.minute>=18*60+30][-1]
for g in [pd.Timestamp(x) for x in sys.argv[1:]] or [son]:
    i=C.index.get_loc(g); c,p=C.iloc[i],C.iloc[i-1]; a=100*(c/p-1); hk=V.iloc[i]/V.iloc[i-1]; tl=c*V.iloc[i]/1e6
    m=(a>0)&(a<=11)&(c>=H.iloc[i]*.9995)&(c>H.iloc[i-3:i].max())&(c>EMA.iloc[i])&(hk>=2.3)&(tl>=5.3)&((C.iloc[i]*K.reindex(C.columns)).fillna(9e9)>=6e8)&(C.iloc[:i+1].notna().sum()>=20)
    s=pd.DataFrame({'kapanış':c,'artış %':a,'hacim/dün':hk,'hacim mn TL':tl})[m].round(2); s.index=s.index.str.replace('.IS',''); print(g.date(),len(s),'hisse'); print(s.sort_index().to_string())
