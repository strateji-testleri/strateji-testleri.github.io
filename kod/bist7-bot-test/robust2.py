import pickle, numpy as np, pandas as pd
from bots import *
from robust import mag7_generic, line
def mag10_generic(C,U):
    S=C[U]; r=S.pct_change(); parts=[]
    for lb in (20,60,120):
        parts.append((S/S.shift(lb)-1)/(r.rolling(lb).std()*np.sqrt(252)))
    sc=sum(parts)/3; W=pd.DataFrame(np.nan,index=C.index,columns=U+["BIL"])
    month=C.index.to_period('M'); first=np.r_[True,month[1:]!=month[:-1]]
    for t in range(130,len(C)):
        if not first[t]: continue
        s=sc.iloc[t].dropna().sort_values(ascending=False); picks=[k for k in s.index[:2] if s[k]>0]
        w=pd.Series(0.0,index=W.columns)
        if picks: w[picks]=1/len(picks)
        else: w["BIL"]=1
        W.iloc[t]=w.values
    return W
U=["AAPL","MSFT","GOOGL","AMZN","NVDA","META","TSLA","AVGO","AMD","NFLX","XOM","BRK-B","GE","JNJ","WFC","CVX","WMT","SPY","QQQ","GLD","BIL"]
C=panel(U,"SPY"); R=C.pct_change().fillna(0)
U14=["AAPL","XOM","GOOGL","MSFT","BRK-B","GE","JNJ","WFC","CVX","WMT"]
W=mag10_generic(C,U14); r,_=backtest(W,R[W.columns],0.0005,1); r=r[r.index>='2014-01-01']
print('--- MAG-10 kuralları, 2014 başının en büyük 10 hissesi'); line('MAG-10 kuralları',r); line('Aynı 10 eşit ağırlık',R[U14].mean(axis=1)[r.index]); line('QQQ',R.QQQ[r.index])
d=pickle.load(open('res.pkl','rb')); res=d['res']
r10=res['MAG-10 lag=1']
for a,b in [('2014','2019'),('2020','2022'),('2023','2026')]:
    x=r10[(r10.index>=a)&(r10.index<=b+'-12-31')]; line(f'MAG-10 {a}–{b}',x)
# yıllık tablo
def yearly(r): return (1+r).groupby(r.index.year).prod()-1
W14=mag7_generic(C,["AAPL","XOM","GOOGL","MSFT","BRK-B","GE","JNJ"]); r14,_=backtest(W14,R[W14.columns],0.0005,1); r14=r14[r14.index>='2014']
T=pd.DataFrame({'MAG-7 V2':yearly(res['MAG-7 V2 lag=1']),'MAG-7 kuralı (2014 listesi)':yearly(r14),'MAG-10':yearly(r10),'QQQ':yearly(R.QQQ['2014':]),
                'BIST-7 TL':yearly(res['BIST-7 V2 lag=1 TL']),'XU100 TL':yearly(res['XU100 al-tut TL']),'BIST-7 USD':yearly(res['BIST-7 V2 lag=1 USD']),'BIST7 EŞİT TL':yearly(res['BIST-7 eşit ağırlık TL'])})
print((T*100).round(0).to_string())
T.to_csv('yillik.csv'); pickle.dump(dict(r14=r14),open('res2.pkl','wb'))
