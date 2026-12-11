import pandas as pd, numpy as np, pickle
from bt import *
rng=np.random.default_rng(0); out={}
for iv in ['1m','2m','5m']:
    d=pd.read_pickle(f'nq{iv}.pkl').dropna(); sig=signals(d,minrun=1)
    print(f'== {iv}  {d.index[0].date()}..{d.index[-1].date()}')
    out[(iv,'main')]=tr=run(d,sig); summ(tr,'5p hedef, maliyet dahil, kötümser')
    summ(run(d,sig,worst=False),'5p hedef, maliyet dahil, iyimser')
    summ(run(d,sig,worst=False,slip=0,comm=False),'maliyetsiz + iyimser (videodaki gibi)')
    out[(iv,'trail')]=t2=run(d,sig,trail=True); summ(t2,'5p sonra BE + 2 mum iz')
    summ(tr[tr.time.dt.date>=pd.Timestamp('2026-12-07').date()],'sadece 7–10 Aralık')
    summ(run(d,signals(d,minrun=1,need_div=False)),'uyumsuzluk filtresi yok')
    for tg in [3,10,20]: summ(run(d,sig,tgt=tg),f'hedef {tg}p')
    rs=[]
    for k in range(300):
        r=np.zeros(len(d),int); pos=rng.choice(len(d),size=int((sig!=0).sum()),replace=False); r[pos]=rng.choice([-1,1],size=len(pos))
        t=run(d,r); rs.append(((t.pts>0).mean(),t.pts.mean(),len(t)))
    rs=np.array(rs); out[(iv,'rand')]=rs
    print(f"{'RASTGELE yön+zaman (300 sim)':40s} n~{np.median(rs[:,2]):.0f} win medyan={np.median(rs[:,0]):5.1%} ort medyan={np.median(rs[:,1]):+5.2f}p  win>=%90 olan sim: {(rs[:,0]>=.9).mean():.0%}")
pickle.dump(out,open('out.pkl','wb'))
