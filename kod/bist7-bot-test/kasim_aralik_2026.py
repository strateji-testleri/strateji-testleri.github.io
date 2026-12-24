import sys, numpy as np, pandas as pd, yfinance as yf
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'canli', 'mag7-v2'))
from sanal import slice_for, SYMS, ASSETS
D=yf.download(SYMS,start='2024-06-01',end='2026-12-25',auto_adjust=False,progress=False)
C=D['Adj Close'].dropna(subset=['SPY']).ffill()
idx=C.index
start=idx[idx<=pd.Timestamp('2026-10-31')][-1]; nov_end=idx[idx<=pd.Timestamp('2026-11-30')][-1]; end=idx[-1]
i0=idx.get_loc(start); SL={i:slice_for(C,i) for i in range(i0-2,len(idx))}
def run(mode,fee=1.5,thr=0.01):
    cash=10000.0; sh={a:0.0 for a in ASSETS}; vals={}; n={'Kasım':0,'Aralık':0}; f={'Kasım':0.0,'Aralık':0.0}; leaders=[]
    for i in range(i0,len(idx)):
        p=C.iloc[i]; val=cash+sum(sh[a]*p[a] for a in ASSETS); d=idx[i]
        tg=SL[i][0] if mode=='eski' else {a:(SL[i-2][0].get(a,0)+SL[i-1][0].get(a,0)+SL[i][0].get(a,0))/3 for a in ASSETS}
        m='Kasım' if d<=nov_end else 'Aralık'
        for a in sorted(ASSETS,key=lambda a: tg.get(a,0)*val-sh[a]*p[a]):
            diff=tg.get(a,0)*val-sh[a]*p[a]
            if abs(diff)<max(5,thr*val) and not (tg.get(a,0)==0 and sh[a]>0): continue
            if abs(diff)<1: continue
            sh[a]+=diff/p[a]; cash-=diff+fee; n[m]+=1; f[m]+=fee
        vals[d]=cash+sum(sh[a]*p[a] for a in ASSETS); leaders.append((d.date(),SL[i][2]))
    v=pd.Series(vals); return v,n,f,leaders
def show(lab,v,n,f):
    a=10000; b=v[nov_end]; c=v[end]
    print(f"{lab:34s} Kasım {b/a-1:+6.2%} ({b-a:+7.0f} $, {n['Kasım']} emir) | Aralık {c/b-1:+6.2%} ({c-b:+7.0f} $, {n['Aralık']} emir) | 2 ay bileşik {c/a-1:+6.2%}: 10.000 → {c:,.0f} $ · ücret {f['Kasım']+f['Aralık']:.0f} $ · en büyük düşüş {(v/v.cummax()-1).min():.1%}")
print(f"Dönem: {start.date()} kapanışı → {nov_end.date()} → {end.date()} kapanışı · 10.000 $ · emir başı 1,5 $ · %1 eşik")
for mode,lab in [('yeni','Düzeltilmiş bot (şu anki mesaj)'),('eski','Eski mesaj (dilim %100)')]:
    v,n,f,L=run(mode); show(lab,v,n,f)
for b in ['QQQ','SPY']:
    s=C[b]; x=s[nov_end]/s[start]-1; y=s[end]/s[nov_end]-1; print(f"{b+' al-tut':34s} Kasım {x:+6.2%} | Aralık {y:+6.2%} | 2 ay bileşik {(1+x)*(1+y)-1:+6.2%}: 10.000 → {10000*(1+x)*(1+y):,.0f} $")
v,n,f,L=run('yeni')
import itertools
print('Lider değişimleri:', ' · '.join(f"{d.strftime('%d.%m')} {k or 'YOK'}" for k,g in itertools.groupby(L,key=lambda x:x[1]) for d,_ in [next(g)]))
