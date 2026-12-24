import pickle, numpy as np, pandas as pd
from bots import *
res={}
def show(name,r):
    s=stats(r); res[name]=r
    print(f"{name:42s} toplam={s['toplam']:+9.0%} yıllık={s['yillik']:+6.1%} maxDD={s['maxdd']:6.1%} vol={s['vol']:5.1%} sharpe={s['sharpe']:.2f}")
START='2014-01-01'
# ABD
CU=panel(["AAPL","MSFT","GOOGL","AMZN","NVDA","META","TSLA","AVGO","AMD","NFLX","SPY","QQQ","GLD","BIL"],"SPY")
RU=CU.pct_change().fillna(0)
W7=tranche3(mag7_weights(CU)); W10=mag10_weights(CU)
print('=== ABD (maliyet yön başı %0,05, sinyal ertesi gün kapanışta uygulanır)')
for lag in [1,0]:
    r,to=backtest(W7,RU[W7.columns],0.0005,lag); r=r[r.index>=START]; show(f'MAG-7 V2 lag={lag}',r); print('   yıllık devir',round(to/ (len(r)/252),1),'x')
    r,to=backtest(W10,RU[W10.columns],0.0005,lag); r=r[r.index>=START]; show(f'MAG-10 lag={lag}',r); print('   yıllık devir',round(to/(len(r)/252),1),'x')
st=res['MAG-7 V2 lag=1'].index[0]
for b in ['SPY','QQQ']: show(f'{b} al-tut',RU[b][RU.index>=st])
ew7=RU[["AAPL","MSFT","GOOGL","AMZN","NVDA","META","TSLA"]].mean(axis=1); show('MAG-7 eşit ağırlık (günlük dengeli)',ew7[ew7.index>=st])
ew10=RU[["AAPL","MSFT","NVDA","AMZN","GOOGL","META","TSLA","AVGO","AMD","NFLX"]].mean(axis=1); show('MAG-10 eşit ağırlık',ew10[ew10.index>=st])
# BIST
B=["THYAO.IS","ASELS.IS","TUPRS.IS","KCHOL.IS","AKBNK.IS","BIMAS.IS","FROTO.IS"]
CB=panel(B+["XU100.IS","TRY=X","GC=F"],"XU100.IS"); CB=CB.dropna()
altin=CB["GC=F"]*CB["TRY=X"]/31.1035
RB=CB[B].pct_change().fillna(0); RB["ALTIN"]=altin.pct_change().fillna(0); RB["PPF"]=ppf_series(CB.index)
WB=tranche3(bist7_weights(CB[B],CB["XU100.IS"],altin))
print('=== BIST (TL, maliyet yön başı %0,1; PPF ≈ politika faizinin %90ı, yaklaşık)')
usd=CB["TRY=X"].pct_change().fillna(0)
for lag in [1,0]:
    r,to=backtest(WB,RB[WB.columns],0.001,lag); r=r[r.index>=START]; show(f'BIST-7 V2 lag={lag} TL',r); print('   yıllık devir',round(to/(len(r)/252),1),'x')
    ru=(1+r)/(1+usd.reindex(r.index))-1; show(f'BIST-7 V2 lag={lag} USD',ru)
RB0=RB.copy(); RB0["PPF"]=0
r,_=backtest(WB,RB0[WB.columns],0.001,1); show('BIST-7 V2 PPF getirisi 0 (duyarlılık) TL',r[r.index>=START])
stb=res['BIST-7 V2 lag=1 TL'].index[0]
x=CB["XU100.IS"].pct_change().fillna(0); show('XU100 al-tut TL',x[x.index>=stb]); show('XU100 al-tut USD',((1+x)/(1+usd)-1)[x.index>=stb])
e=RB[B].mean(axis=1); show('BIST-7 eşit ağırlık TL',e[e.index>=stb]); show('Altın TL',RB.ALTIN[RB.index>=stb]); show('PPF yaklaşık TL',RB.PPF[RB.index>=stb])
show('BIST-7 eşit ağırlık USD',((1+e)/(1+usd)-1)[e.index>=stb])
pickle.dump(dict(res=res,W7=W7,W10=W10,WB=WB),open('res.pkl','wb'))
