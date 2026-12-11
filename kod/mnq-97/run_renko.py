import pandas as pd, numpy as np, pickle
from renko import *
d=pd.read_pickle('nq1m.pkl').dropna()
res={}
for order in ['close','flip']:
    ts,px=path(d,order); b=bricks(ts,px); sig=signals(b)
    ny=pd.DatetimeIndex(b.time).strftime('%H:%M'); m=(ny>='08:30')&(ny<'11:00')
    nd=pd.DatetimeIndex(b.time[m]).date; nd=len(set(nd))
    print(f'== yol={order} tuğla={len(b)} dönüş tuğlası NY/gün={(b.rev.values&m).sum()/nd:.1f} sinyal NY/gün={((sig!=0)&m).sum()/nd:.1f}')
    tr=trade(ts,px,b,sig); summ(tr,'Renko 64/16, 5p hedef'); res[order]=tr
    summ(tr[tr.time.dt.date>=pd.Timestamp('2026-12-07').date()],'sadece 7–10 Aralık')
    summ(trade(ts,px,b,sig,trail=True),'5p sonra iz süren stop')
    summ(trade(ts,px,b,signals(b,need_div=False)),'uyumsuzluk filtresi yok')
    for tg in [3,10,16]: summ(trade(ts,px,b,sig,tgt=tg),f'hedef {tg}p')
pickle.dump(res,open('renko_res.pkl','wb'))
