"""Topluluk: V2'nin ±%30 oynatılmış 40 ayarının eşit ağırlıklı ortalaması. Ayar seçimi yok; 4 ayrı tohumla tekrar."""
import numpy as np, pandas as pd, arastirma as A
from multiprocessing import Pool
S=A.S
def member(seed):
    r=np.random.default_rng(seed); j=lambda x:max(2,int(round(x*r.uniform(.7,1.3))))
    a=[j(20),j(60),j(120)]; w=np.array([.4,.4,.2])*r.uniform(.5,1.5,3); w/=w.sum()
    A.sc_o=sum(w[i]*A.m(a[i]) for i in range(3))/(A.v20+.05); A.e20=A.ema(j(20)); e5=A.ema(j(50)); s5=S.rolling(j(50)).mean()
    A.okb=(S>e5).values; A.oka=((S>A.e20)&(S>s5)&(A.m(a[0])>.03*r.uniform(.5,1.5))).values; A.bull=(A.C.SPY>A.C.SPY.rolling(j(200)).mean()).values
    return A.weights(tv=.55*r.uniform(.7,1.3))
PS=[A.TR,A.TE,('2022-01-01','2026-12-24'),('2014-01-01','2026-12-24')]
def row(n,r,t): print(f"{n:22s}"+" | ".join("{}-{} {:+6.1%} dd {:4.0%} sh {:.2f}".format(p[0][:4],p[1][2:4],*A.st(r,*p)) for p in PS)+f" | {t['2014':].sum()/13:.0f} emir/yıl")
if __name__=='__main__':
    v,t=A.bt(A.weights()); row('V2',v,t); row('V2 maliyet %0,1',*A.bt(A.weights(),cost=.001))
    with Pool(4) as p: M=p.map(member,range(1000,1160))
    for g in range(4):
        W=np.mean(M[g*40:g*40+40],axis=0); r,t=A.bt(W); row(f'topluluk {g+1}',r,t)
        if g==0: E=r; W0=W; row('  maliyet %0,1',*A.bt(W,cost=.001)); row('  %3 eşik',*A.bt(W,thr=.03)); row('  aynı gün',*A.bt(W,lag=0))
    n=len(v['2014':]); rng=np.random.default_rng(0); st=rng.integers(0,n-20,(4000,n//20)); ix=(st[:,:,None]+np.arange(20)).reshape(4000,-1)
    p,q=E['2014':].values[ix],v['2014':].values[ix]; s=lambda z:z.mean(1)/z.std(1)
    print('topluluk vs V2: getiri yüksek {:.0%}, Sharpe yüksek {:.0%}'.format((p.mean(1)>q.mean(1)).mean(),(s(p)>s(q)).mean()))
    qq=A.R.QQQ['2014':].values[ix]; print('topluluk vs QQQ: getiri {:.0%}, Sharpe {:.0%} | V2 vs QQQ getiri {:.0%}'.format((np.log1p(p).mean(1)>np.log1p(qq).mean(1)).mean(),(s(p)>s(qq)).mean(),(np.log1p(q).mean(1)>np.log1p(qq).mean(1)).mean()))
    Y=pd.DataFrame({'V2':v,'topluluk':E,'QQQ':A.R.QQQ})['2014':]; print(((1+Y).groupby(Y.index.year).prod()-1).mul(100).round(0).astype(int).T.to_string())
