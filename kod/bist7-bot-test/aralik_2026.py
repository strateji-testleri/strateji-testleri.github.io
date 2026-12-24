import sys, numpy as np, pandas as pd, yfinance as yf
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'canli', 'mag7-v2'))
from sanal import slice_for, SYMS, ASSETS
D=yf.download(SYMS,start='2024-06-01',end='2026-12-25',auto_adjust=False,progress=False)
C=D['Adj Close'].dropna(subset=['SPY']).ffill(); RAW=D['Close'].dropna(subset=['SPY']).ffill()
days=[d for d in C.index if d>=pd.Timestamp('2026-11-24')]
sl={d:slice_for(C,C.index.get_loc(d))[0] for d in days}
pick={d:slice_for(C,C.index.get_loc(d))[2] for d in days}
dec=[d for d in C.index if pd.Timestamp('2026-11-30')<=d<=pd.Timestamp('2026-12-24')]
def target(d,mode):
    if mode=='eski': return sl[d]
    i=C.index.get_loc(d); tr=[sl[C.index[i-2]],sl[C.index[i-1]],sl[d]]
    return {a:sum(t.get(a,0) for t in tr)/3 for a in ASSETS}
COST=0.0005
for mode in ['eski','yeni']:
    cash=10000.0; sh={a:0.0 for a in ASSETS}; rows=[]; fees=0; trades=[]
    for d in dec:
        px=RAW.loc[d]; val=cash+sum(sh[a]*px[a] for a in ASSETS); tg=target(d,mode)
        for a in ASSETS:
            diff=tg.get(a,0)*val-sh[a]*px[a]
            if abs(diff)<5: continue
            f=abs(diff)*COST; fees+=f; sh[a]+=diff/px[a]; cash-=diff+f
            trades.append((d.date(),'AL' if diff>0 else 'SAT',a,round(abs(diff))))
        val=cash+sum(sh[a]*px[a] for a in ASSETS)
        rows.append((d.date(),pick[d],round(val,2),{a:round(sh[a]*px[a]/val*100) for a in ASSETS if sh[a]*px[a]/val>0.005}))
    print(f'===== {"ESKİ mesaj (dilim %100 uygulanır)" if mode=="eski" else "DÜZELTİLMİŞ bot (3 gün ortalaması)"}')
    for r in rows: print(f'{r[0]}  lider={r[1] or "YOK":5s} kasa={r[2]:>9,.2f} $  {r[3]}')
    v=rows[-1][2]; print(f'Aralık sonucu (30 Kas kapanışı → 24 Ara kapanışı): {v-10000:+,.2f} $  ({v/10000-1:+.2%})  işlem sayısı={len(trades)}  maliyet={fees:.2f} $')
    print('İşlemler:'); [print('  ',*t) for t in trades]
for b in ['QQQ','SPY','META','AMZN']:
    r=RAW.loc[dec[-1],b]/RAW.loc[dec[0],b]-1; print(f'{b} al-tut aynı dönem: {r:+.2%}  ({10000*r:+,.0f} $)')
