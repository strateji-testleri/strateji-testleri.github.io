"""EMA15/150 kuralı yalnız 7 büyük hissede. BUGUN = bugünün 7 devi (geçmişi bilerek seçilmiş), YILLIK = her yıl bir önceki yıl sonunun en büyük 7'si.
Trenddeyse 1/7 pay, değilse nakit (BIL). Sinyal kapanış, işlem ertesi açılış, yön başı %0,05."""
import re, os, ast, pandas as pd, numpy as np, yfinance as yf
from sey import st
src=open('../mag7-v3-arastirma/arastirma.py').read(); PIT=ast.literal_eval(re.search(r'PIT=(\{.*?\})',src,re.S).group(1)); M7='AAPL MSFT GOOGL AMZN NVDA META TSLA'.split(); al=sorted(set(M7)|{x for v in PIT.values() for x in v.split()})
if not os.path.exists('yedi.pkl'): yf.download(al+['SPY','QQQ','BIL'],start='2010-01-01',auto_adjust=True,progress=False)[['Open','Close']].to_pickle('yedi.pkl')
d=pd.read_pickle('yedi.pkl'); d=d[d['Close']['SPY'].notna()].loc[:'2026-12-24']; O,C=d['Open'][al],d['Close'][al]; bil=d['Close']['BIL'].pct_change().fillna(0); ix=C.index
listede=lambda P:pd.DataFrame([[a in P[t.year].split() if t.year in P else False for a in al] for t in ix],ix,al)
SAB=pd.DataFrame(np.tile([a in M7 for a in al],(len(ix),1)),ix,al)&C.notna(); YIL=listede(PIT); print('YILLIK yıllar',min(PIT),max(PIT))
def ema(x,y): u=C.ewm(span=x,adjust=False).mean()>C.ewm(span=y,adjust=False).mean(); return u&(C.notna().rolling(y+10,min_periods=1).sum()>=y+10)
oc,co=C/O-1,O/C.shift()-1
def kos(E,sig,a='2014-01-02'):
    w=E&(sig.shift().fillna(False).astype(bool) if sig is not None else True); n=E.sum(axis=1).clip(lower=1); hed=w.div(n,axis=0).astype(float); h=np.zeros(len(al)); m=1.; o=[]; tr=0; i0=ix.searchsorted(pd.Timestamp(a)); ex=[]
    Hd,oc_,co_,b,sg=hed.values,oc.fillna(0).values,co.fillna(0).values,bil.values,(hed>0).values; ay=ix.month
    for t in range(i0,len(ix)):
        h=h*(1+co_[t]); m*=1+b[t]; v=h.sum()+m; dg=(sg[t]!=(h>0)) if t>i0 else np.ones(len(al),bool)
        if dg.any() or ay[t]!=ay[t-1]: y=np.where(dg|(ay[t]!=ay[t-1]),Hd[t]*v,h); y=y*min(1,v/max(y.sum(),1e-9)); c=.0005*np.abs(y-h).sum(); tr+=(dg&(sg[t]|(h>0))).sum(); h,m=y,v-y.sum()-c
        h=h*(1+oc_[t]); v=h.sum()+m; o.append(v); ex.append(h.sum()/v)
    return pd.Series(o,ix[i0:]),tr/((len(ix)-i0)/252),np.mean(ex)
def yaz(ad,e,n=0,x=1): a,b,c=st(e),st(e.loc[:'2019']),st(e.loc['2020':]); print(f'{ad:42s} {a[0]:+6.1f} {a[1]:4.0f} sh {a[2]:.2f} | 14-19 {b[0]:+6.1f} {b[1]:4.0f} | 20-26 {c[0]:+6.1f} {c[1]:4.0f} | {n:.0f} al/sat yıl, yatırılan %{100*x:.0f}'); return e
S15=ema(15,150)
yaz('BUGÜNÜN 7: EMA15/150',*kos(SAB,S15)); yaz('BUGÜNÜN 7: al-tut (eşit, aylık)',*kos(SAB,None)); R=kos(YIL,S15); yaz('YILLIK 7: EMA15/150',*R); yaz('YILLIK 7: al-tut (eşit, aylık)',*kos(YIL,None))
for k in('SPY','QQQ'): yaz(k,d['Close'][k].loc['2014-01-02':])
for x,y in ((10,100),(20,200),(30,150),(50,200)): yaz(f'YILLIK 7 komşu EMA{x}/{y}',*kos(YIL,ema(x,y)))
q=pd.DataFrame({'YILLIK EMA':R[0],'YILLIK al-tut':kos(YIL,None)[0],'BUGÜN EMA':kos(SAB,S15)[0]}); z=q.resample('YE').last(); print((100*(z/z.shift().fillna(1)-1)).round(0).set_axis(range(2014,2027)).T.to_string())
son=S15.iloc[-1]; print('şu an trendde:',[a for a in PIT[2026].split() if son[a]],'| değil:',[a for a in PIT[2026].split() if not son[a]],'| M7 trendde:',[a for a in M7 if son[a]]); pd.to_pickle({'YIL':R[0],'SAB':kos(SAB,S15)[0]},'R7.pkl')
print('kesişim tarihleri', {a:str(S15.index[(S15[a]!=S15[a].shift())][-1].date()) for a in sorted(set(M7)|set(PIT[2026].split()))})
