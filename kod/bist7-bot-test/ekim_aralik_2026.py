import sys, numpy as np, pandas as pd, yfinance as yf
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'canli', 'mag7-v2'))
from sanal import slice_for, SYMS, ASSETS
D=yf.download(SYMS,start='2024-06-01',end='2026-12-25',auto_adjust=False,progress=False)
C=D['Adj Close'].dropna(subset=['SPY']).ffill(); idx=C.index
ends=[idx[idx<=pd.Timestamp(x)][-1] for x in ['2026-09-30','2026-10-31','2026-11-30']]+[idx[-1]]
names=['Ekim','Kasım','Aralık']
i0=idx.get_loc(ends[0]); SL={i:slice_for(C,i) for i in range(i0-2,len(idx))}
def month(d):
    for k in range(3):
        if d<=ends[k+1]: return names[k]
def run(mode,fee=1.5,thr=0.01):
    cash=10000.0; sh={a:0.0 for a in ASSETS}; vals={}; n={m:0 for m in names}; L=[]
    for i in range(i0,len(idx)):
        p=C.iloc[i]; val=cash+sum(sh[a]*p[a] for a in ASSETS); d=idx[i]; m=month(d) or 'Ekim'
        tg=SL[i][0] if mode=='eski' else {a:(SL[i-2][0].get(a,0)+SL[i-1][0].get(a,0)+SL[i][0].get(a,0))/3 for a in ASSETS}
        for a in sorted(ASSETS,key=lambda a: tg.get(a,0)*val-sh[a]*p[a]):
            diff=tg.get(a,0)*val-sh[a]*p[a]
            if abs(diff)<max(5,thr*val) and not (tg.get(a,0)==0 and sh[a]>0): continue
            if abs(diff)<1: continue
            sh[a]+=diff/p[a]; cash-=diff+fee; n[m]+=1
        vals[d]=cash+sum(sh[a]*p[a] for a in ASSETS); L.append((d,SL[i][2]))
    return pd.Series(vals),n,L
print(f"Dönem: {ends[0].date()} kapanışı → {ends[-1].date()} kapanışı · 10.000 $ · emir başı 1,5 $ · %1 eşik")
for mode,lab in [('yeni','Düzeltilmiş bot'),('eski','Eski mesaj')]:
    v,n,L=run(mode); v=pd.concat([pd.Series({ends[0]:10000.0}),v.iloc[1:]]) if False else v
    vals=[10000.0]+[v[e] for e in ends[1:]]
    parts=[f"{names[k]} {vals[k+1]/vals[k]-1:+6.2%} ({vals[k+1]-vals[k]:+5.0f} $, {n[names[k]]} emir)" for k in range(3)]
    print(f"{lab:16s} "+" | ".join(parts)+f" | 3 ay bileşik {vals[-1]/10000-1:+6.2%} → {vals[-1]:,.0f} $ · ücret {sum(n.values())*1.5:.0f} $ · en büyük düşüş {(v/v.cummax()-1).min():.1%}")
for b in ['QQQ','SPY']:
    s=C[b]; r=[s[ends[k+1]]/s[ends[k]]-1 for k in range(3)]; t=np.prod([1+x for x in r])
    print(f"{b+' al-tut':16s} "+" | ".join(f"{names[k]} {r[k]:+6.2%}" for k in range(3))+f" | 3 ay bileşik {t-1:+6.2%} → {10000*t:,.0f} $")
import itertools
v,n,L=run('yeni'); print('Liderler:', ' · '.join(f"{d.strftime('%d.%m')} {k or 'nakit'}" for k,g in itertools.groupby(L,key=lambda x:x[1]) for d,_ in [next(g)]))
