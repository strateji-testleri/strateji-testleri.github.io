import pickle, numpy as np, pandas as pd, bots
from bots import *
def mag7_generic(C,STOCKS):
    src=bots.mag7_weights.__code__
    # aynı kurallar, farklı evren
    spy=C.SPY; regime=spy>spy.rolling(200).mean()
    S=C[STOCKS]; e20=S.ewm(span=20,adjust=False).mean(); e50=S.ewm(span=50,adjust=False).mean(); s50=S.rolling(50).mean()
    m20=S/S.shift(20)-1; m60=S/S.shift(60)-1; m120=S/S.shift(120)-1
    v20=S.pct_change().rolling(20).std()*np.sqrt(252); sc=(0.4*m20+0.4*m60+0.2*m120)/(v20+0.05)
    okb=S>e50; oka=(S>e20)&(S>s50)&(m20>0.03); g=C.GLD; gtr=(g>g.rolling(50).mean())&(g/g.shift(20)-1>0)
    W=pd.DataFrame(0.0,index=C.index,columns=STOCKS+["GLD","BIL"])
    for t in range(200,len(C)):
        ok=okb.iloc[t] if regime.iloc[t] else oka.iloc[t]; s=sc.iloc[t][ok.values].dropna(); rem=1.0
        if len(s):
            p=s.idxmax(); w=min(1.0,0.55/max(v20.iloc[t][p],0.05))
            if S.iloc[t][p]<e20.iloc[t][p]: w*=0.5
            W.iloc[t,W.columns.get_loc(p)]=w; rem=max(0,1-w)
        if rem>1e-6:
            if gtr.iloc[t]: gw=min(.5,rem); W.iloc[t,W.columns.get_loc("GLD")]=gw; W.iloc[t,W.columns.get_loc("BIL")]=rem-gw
            else: W.iloc[t,W.columns.get_loc("BIL")]=rem
    W.iloc[:200]=np.nan; return tranche3(W)
def line(n,r):
    s=stats(r); print(f"{n:52s} yıllık={s['yillik']:+6.1%} toplam={s['toplam']:+8.0%} maxDD={s['maxdd']:6.1%} sharpe={s['sharpe']:.2f}")
allu=["AAPL","MSFT","GOOGL","AMZN","NVDA","META","TSLA","AVGO","AMD","NFLX","XOM","BRK-B","GE","JNJ","WFC","CVX","WMT","SPY","QQQ","GLD","BIL"]
C=panel(allu,"SPY"); R=C.pct_change().fillna(0)
U14=["AAPL","XOM","GOOGL","MSFT","BRK-B","GE","JNJ"]   # 2013 sonu piyasa değeri en büyük 7 (o gün bilinen liste)
W=mag7_generic(C,U14); r,_=backtest(W,R[W.columns],0.0005,1); r=r[r.index>='2014-01-01']
print('--- 2014 başında bilinen en büyük 7 ABD hissesi:',U14); line('MAG-7 V2 kuralları',r)
line('Aynı 7 hisse eşit ağırlık',R[U14].mean(axis=1)[r.index]); line('SPY al-tut',R.SPY[r.index]); line('QQQ al-tut',R.QQQ[r.index])
U19=["MSFT","AAPL","AMZN","GOOGL","BRK-B","META","JNJ"]  # 2018 sonu en büyük 7
W=mag7_generic(C,U19); r,_=backtest(W,R[W.columns],0.0005,1); r=r[r.index>='2019-01-01']
print('--- 2019 başında bilinen en büyük 7:',U19); line('MAG-7 V2 kuralları 2019–2026',r)
line('Aynı 7 eşit ağırlık',R[U19].mean(axis=1)[r.index]); line('QQQ al-tut',R.QQQ[r.index])
# gerçek MAG-7: dönem bölme ve katkı
d=pickle.load(open('res.pkl','rb')); r7=d['res']['MAG-7 V2 lag=1']
for a,b in [('2014','2019'),('2020','2022'),('2023','2026')]:
    x=r7[(r7.index>=a)&(r7.index<=b+'-12-31')]; line(f'MAG-7 V2 {a}–{b}',x); line(f'   QQQ {a}–{b}',R.QQQ[x.index])
# maliyet duyarlılığı
W7=d['W7']
for c in [0.0005,0.001,0.002]:
    r,_=backtest(W7,R[W7.columns],c,1); line(f'MAG-7 V2 maliyet yön başı %{c*100:.2f}',r[r.index>='2014-01-01'])
# NVDA'sız
Cn=C.copy(); 
W=mag7_generic(C,["AAPL","MSFT","GOOGL","AMZN","META","TSLA"]); r,_=backtest(W,R[W.columns],0.0005,1); line('MAG-7 V2 NVDA hariç (6 hisse)',r[r.index>='2014-01-01'])
W=mag7_generic(C,["AAPL","MSFT","GOOGL","AMZN","META"]); r,_=backtest(W,R[W.columns],0.0005,1); line('MAG-7 V2 NVDA ve TSLA hariç (5 hisse)',r[r.index>='2014-01-01'])
# katkı
Wl=W7.shift(1); contrib=(Wl.shift(1)*R[W7.columns]).loc['2014':].sum().sort_values(ascending=False); print('log-olmayan katkı toplamı (günlük ağırlık×getiri):'); print((contrib).round(2).to_string())
