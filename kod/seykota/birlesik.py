"""BIST SR (%0,5 risk) + ABD hisse EA + ABD fon EA; TL ve dolar bazında, ay başı eşitleme."""
import pandas as pd, numpy as np, yfinance as yf
from sey import st
R=pd.read_pickle('R.pkl'); B=pd.read_pickle('Rb.pkl'); E=pd.read_pickle('etf.pkl'); xu=pd.read_pickle('../bist-alsat/xu.pkl')
fx=yf.download('TRY=X',start='2017-12-01',auto_adjust=True,progress=False)['Close'].squeeze(); fx=fx[(fx/fx.rolling(5,center=True,min_periods=1).median()-1).abs()<.08]
ix=B['SR',.005].index; g=lambda s:s.reindex(s.index.union(ix)).ffill().reindex(ix); f=g(fx)
S={'BIST SR':B['SR',.005],'ABD hisse EA':g(R['US','EA'])*f,'ABD fon EA':g(R['EA',.01])*f,'SPY':g(E['Close']['SPY'])*f,'BIST100':g(xu),'dolar nakit':f}
def mix(w):
    r=pd.DataFrame({k:S[k].pct_change().fillna(0) for k in w}); v=pd.Series(w,dtype=float); o=[]; m=None
    for d,x in r.iterrows():
        if m is not None and d.month!=m: v=pd.Series(w,dtype=float)*v.sum()
        m=d.month; v=v*(1+x); o.append(v.sum())
    return pd.Series(o,r.index)
S['%50 BIST SR + %50 ABD hisse EA']=mix({'BIST SR':.5,'ABD hisse EA':.5}); S['üçte bir (BIST, hisse, fon)']=mix({'BIST SR':1/3,'ABD hisse EA':1/3,'ABD fon EA':1/3}); S['%50 BIST100 + %50 SPY al-tut']=mix({'BIST100':.5,'SPY':.5})
print('kur',round(f.iloc[0],2),round(f.iloc[-1],2)); print('                                    TL: yıllık, düşüş | 2018-22 | 2023-26 | DOLAR: yıllık, düşüş')
for k,s in S.items(): a=st(s);b=st(s.loc[:'2022']);c=st(s.loc['2023':]);u=st(s/f); print(f'{k:34s} {a[0]:+6.1f} {a[1]:4.0f} | {b[0]:+6.1f} {b[1]:4.0f} | {c[0]:+6.1f} {c[1]:4.0f} | {u[0]:+6.1f} {u[1]:4.0f}')
print('aylık getiri korelasyonu BIST SR / ABD hisse EA (TL)',round(pd.DataFrame({k:S[k].resample('ME').last().pct_change() for k in('BIST SR','ABD hisse EA')}).corr().iloc[0,1],2))
print(pd.DataFrame({k:100*(S[k].resample('YE').last()/S[k].resample('YE').last().shift().fillna(S[k].iloc[0])-1) for k in ('BIST SR','ABD hisse EA','%50 BIST SR + %50 ABD hisse EA','BIST100')}).round(0).set_axis(range(2018,2027)).T.to_string())
