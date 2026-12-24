import sys, numpy as np, pandas as pd, yfinance as yf
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'canli', 'mag7-v2'))
from sanal import slice_for, SYMS, ASSETS
D=yf.download(SYMS,start='2013-01-01',end='2026-12-25',auto_adjust=False,progress=False)
C=D['Adj Close'].dropna(subset=['SPY']).ffill(); RAW=D['Close'].dropna(subset=['SPY']).ffill()
ADJ=C  # toplam getiri için düzeltilmiş fiyatla değerleme (temettü dahil)
idx=C.index; first=idx.get_loc(idx[idx>=pd.Timestamp('2014-01-01')][0])
SL={}
for i in range(first-3,len(idx)): SL[i]=slice_for(C,i)[0]
def sim(start,end,mode,fee=1.5,thr=5.0,cap=10000.0,pct=0.0):
    i0=idx.get_loc(idx[idx>=pd.Timestamp(start)][0]); i1=idx.get_loc(idx[idx<=pd.Timestamp(end)][-1])
    cash=cap; sh={a:0.0 for a in ASSETS}; n=0; fees=0; vals=[]
    for i in range(i0,i1+1):
        px=ADJ.iloc[i]; val=cash+sum(sh[a]*px[a] for a in ASSETS)
        tg=SL[i] if mode=='eski' else {a:(SL[i-2].get(a,0)+SL[i-1].get(a,0)+SL[i].get(a,0))/3 for a in ASSETS}
        for a in ASSETS:
            diff=tg.get(a,0)*val-sh[a]*px[a]
            full_exit = tg.get(a,0)==0 and sh[a]>0
            if abs(diff)<thr and not full_exit: continue
            if abs(diff)<1: continue
            f=fee+abs(diff)*pct; fees+=f; n+=1; sh[a]+=diff/px[a]; cash-=diff+f
        vals.append(cash+sum(sh[a]*px[a] for a in ASSETS))
    v=pd.Series(vals,idx[i0:i1+1]); dd=(v/v.cummax()-1).min(); yrs=len(v)/252
    return v.iloc[-1], n, fees, dd, (v.iloc[-1]/cap)**(1/yrs)-1 if yrs>0.5 else None
print('=== ARALIK 2026, 10.000 $, işlem başı 1,5 $ (30 Kas → 24 Ara)')
for mode,lab in [('eski','Eski mesaj (dilim %100)'),('yeni','Düzeltilmiş bot')]:
    for thr in [5,100,250]:
        v,n,f,dd,_=sim('2026-11-30','2026-12-24',mode,thr=thr)
        print(f'{lab:26s} eşik {thr:>3}$: sonuç {v-10000:+8.2f} $ ({v/10000-1:+.2%}) · {n:2d} işlem · ücret {f:6.2f} $')
q=RAW.loc['2026-12-24','QQQ']/RAW.loc['2026-11-30','QQQ']-1; print(f'QQQ al-tut: {q*10000:+.0f} $ ({q:+.2%}) (1 işlem, 1,5 $)')
print('\n=== UZUN DÖNEM, 10.000 $ ile başlayıp, işlem başı 1,5 $')
for st in ['2014-01-01','2021-01-01','2025-01-01']:
    for mode,lab in [('eski','Eski mesaj'),('yeni','Düzeltilmiş bot')]:
        for thr in [5,100]:
            v,n,f,dd,cg=sim(st,'2026-12-24',mode,thr=thr)
            print(f'{st[:4]}– {lab:16s} eşik {thr:>3}$: son değer {v:>12,.0f} $ · yıllık {cg:+.1%} · düşüş {dd:.1%} · {n} işlem ({n/((idx<=pd.Timestamp("2026-12-24")).sum()-(idx<pd.Timestamp(st)).sum())*252:.0f}/yıl) · ücret {f:,.0f} $')
    i0=idx[idx>=pd.Timestamp(st)][0]; q=ADJ.loc['2026-12-24','QQQ']/ADJ.loc[i0,'QQQ']; print(f'{st[:4]}– QQQ al-tut: {10000*q:,.0f} $')
