import sys, math, numpy as np, pandas as pd, yfinance as yf
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'canli', 'mag7-v2'))
from sanal import slice_for, SYMS, ASSETS
D=yf.download(SYMS,start='2023-06-01',end='2026-12-25',auto_adjust=False,progress=False)
C=D['Adj Close'].dropna(subset=['SPY']).ffill(); RAW=D['Close'].dropna(subset=['SPY']).ffill()
idx=C.index; i0=idx.get_loc(idx[idx>=pd.Timestamp('2025-01-02')][0])
SL={i:slice_for(C,i)[0] for i in range(i0-2,len(idx))}
FEES={
 'Midas (1,5 $ sabit, parçalı)':        (lambda side,q,v: 1.5, True),
 'PhillipCapital (0,99 $+BSMV/SEC)':     (lambda side,q,v: 0.99*1.05 if side>0 else 0.99+v*27.8e-6, False),
 'Osmanlı (0,01 $/hisse, min 2 $)':      (lambda side,q,v: max(2.0,0.01*q), False),
 'IBKR Pro sabit (0,005 $/hisse, min 1 $)': (lambda side,q,v: min(max(1.0,0.005*q),0.01*v), True),
}
def sim(cap,feefn,frac,thr=0.01):
    cash=cap; sh={a:0.0 for a in ASSETS}; n=0; fees=0
    for i in range(i0,len(idx)):
        px=RAW.iloc[i]; f_adj=C.iloc[i]/RAW.iloc[i]   # temettü etkisi için düzeltilmiş fiyatla değerleme
        p=C.iloc[i]
        val=cash+sum(sh[a]*p[a] for a in ASSETS)
        tg={a:(SL[i-2].get(a,0)+SL[i-1].get(a,0)+SL[i].get(a,0))/3 for a in ASSETS}
        for a in sorted(ASSETS,key=lambda a: tg.get(a,0)*val-sh[a]*p[a]):   # önce satışlar
            want=tg.get(a,0)*val*0.995/p[a]; d=want-sh[a]
            if not frac: d=math.floor(want)-sh[a] if want>=sh[a] else math.ceil(want)-sh[a]
            full_exit= tg.get(a,0)==0 and sh[a]>0
            if abs(d*p[a])<max(5,thr*val) and not full_exit: continue
            if abs(d)<1e-9: continue
            v=abs(d*p[a]); f=feefn(1 if d>0 else -1,abs(d),v); fees+=f; n+=1; sh[a]+=d; cash-=d*p[a]+f
    val=cash+sum(sh[a]*C.iloc[-1][a] for a in ASSETS)
    return val,n,fees
yrs=(len(idx)-i0)/252
for cap in [10000,100000]:
    print(f'=== {cap:,} $ · 2 Oca 2025 → 24 Ara 2026 ({yrs:.1f} yıl) · %1 eşik')
    base=None
    for name,(fn,frac) in FEES.items():
        v,n,f=sim(cap,fn,frac)
        print(f'{name:42s} son değer {v:>11,.0f} $ · {n} emir · toplam ücret {f:>7,.0f} $ (yılda {f/yrs:,.0f} $, hesabın %{f/yrs/cap*100:.1f}\'i)')
    v,n,f=sim(cap,lambda s,q,v:0.0,True); print(f'{"Ücretsiz (Alpaca sanal hesap gibi)":42s} son değer {v:>11,.0f} $')
