"""2. tur: liste güncelleme, 10 hisse, kaldıraç, uygulama zamanı, fark şans mı (blok bootstrap)."""
import numpy as np, pandas as pd, yfinance as yf, os
import arastirma as A
EXTRA={2013:"JNJ CVX IBM",2014:"WMT CVX WFC",2015:"WMT GE PG",2016:"GE JNJ WFC",2017:"JNJ JPM GE",2018:"JPM XOM BAC",2019:"JPM V XOM",2020:"V JNJ WMT",2021:"V JNJ WMT",2022:"BRK-B UNH JPM",2023:"XOM V JPM",2024:"BRK-B LLY V",2025:"AVGO BRK-B WMT",2026:"TSLA BRK-B LLY"}
def row(n,r,ps):
    print(f"{n:44s}"+" | ".join("{} {:+6.1%} dd {:4.0%} sh {:.2f}".format(a[:4]+'-'+b[2:4],*A.st(r,a,b)) for a,b in ps))
P2=[A.TR,A.TE]
base=A.bt(A.weights())[0]
print('-- liste dondurulursa / her yıl güncellenirse'); P0=dict(A.PIT)
row('her yıl güncel',base,P2+[('2014-01-01','2026-12-24')])
for y in (2014,2017,2020):
    for k in A.PIT: A.PIT[k]=P0[max(y,2013)] if k>=y else P0[k]
    r=A.bt(A.weights())[0]; ps=[(f'{y}-01-01','2026-12-24')]; row(f'{y} listesi donmuş',r,ps); row(f'   aynı dönem güncel liste',base,ps)
A.PIT.update(P0)
print('-- uygulama zamanı'); row('aynı gün kapanış (Telegram/Alpaca gibi)',A.bt(A.weights(),lag=0)[0],P2); row('1 gün gecikme',base,P2)
print('-- maliyet'); [row(f'yön başı %{c*100:.2f}',A.bt(A.weights(),cost=c)[0],P2) for c in (.001,.002)]
print('-- kaldıraç (borç maliyeti: BIL + yıllık %1,5)')
for L in (1.25,1.5,2): row(f'{L}x',base*L-(L-1)*(A.R.BIL+.015/252),P2)
print('-- fark şans mı: 20 günlük blok bootstrap, yıllık getiri farkı (varyant - V2), 2020-26')
rng=np.random.default_rng(0); b=base['2020':].values; n=len(b); st=rng.integers(0,n-20,(4000,n//20)); ix=(st[:,:,None]+np.arange(20)).reshape(4000,-1)
for k in list(A.VAR)[1:]:
    x=A.bt(A.weights(**A.VAR[k]))[0]['2020':].values; d=(np.log1p(x)-np.log1p(b))[ix].mean(1)*252
    print(f"{k:28s} medyan {np.median(d):+.1%}  %90 aralık [{np.quantile(d,.05):+.1%}, {np.quantile(d,.95):+.1%}]  V2'den iyi olma olasılığı {(d>0).mean():.0%}")
q=A.R.QQQ['2020':].values; d=(np.log1p(b)-np.log1p(q))[ix].mean(1)*252; print(f"V2 - QQQ: medyan {np.median(d):+.1%} [{np.quantile(d,.05):+.1%}, {np.quantile(d,.95):+.1%}] olasılık {(d>0).mean():.0%}")
# 10 hisselik evren
new=sorted({s for v in EXTRA.values() for s in v.split()}-set(A.ALL)); pk=os.path.join(A.H,'px10.pkl')
if not os.path.exists(pk): yf.download(new,start='2012-06-01',end='2026-12-25',auto_adjust=True,progress=False)['Close'].reindex(A.idx).ffill().to_pickle(pk)
full=pd.concat([A.C,pd.read_pickle(pk)],axis=1); old=A.PK; tmp=os.path.join(A.H,'tmp10.pkl'); full.to_pickle(tmp)
src=open(os.path.join(A.H,'arastirma.py')).read().replace("'px.pkl'","'tmp10.pkl'").replace("ALL=sorted(","for _k in PIT: PIT[_k]+=' '+EXTRA[_k]\nALL=sorted(")
ns={'__name__':'u10','__file__':os.path.join(A.H,'arastirma.py'),'EXTRA':EXTRA}; exec(src,ns)
print('-- 10 hisselik yıllık liste'); row('V2 kuralları, en büyük 10',ns['bt'](ns['weights']())[0],P2)
