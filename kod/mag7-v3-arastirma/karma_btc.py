"""V2 (yıllık güncel liste) + BTC günlük trend (Test 9 kuralı: 8/13/21/55 EMA). Aylık dengeleme.
BTC sinyali UTC gün kapanışıyla, 1 gün gecikmeli; maliyet yön başı %0,2. Paylar önceden sabit: %10/20/30."""
import os, numpy as np, pandas as pd, yfinance as yf, arastirma as A
pk=os.path.join(A.H,'btc.pkl')
if not os.path.exists(pk):
    d=yf.download('BTC-USD',start='2014-09-17',end='2026-12-25',progress=False,auto_adjust=True)['Close']; (d.iloc[:,0] if hasattr(d,'columns') else d).dropna().to_pickle(pk)
b=pd.read_pickle(pk); b.index=pd.to_datetime(b.index).tz_localize(None)
def trend(b):
    e=[b.ewm(span=n,adjust=False).mean() for n in (8,13,21,55)]; lo=pd.concat(e[:3],axis=1).min(axis=1); hi=pd.concat(e[:3],axis=1).max(axis=1)
    x=pd.Series(np.nan,b.index); x[e[3]<lo]=1; x[e[3]>hi]=0; x.iloc[:165]=0; return x.ffill().fillna(0)
pos=trend(b).shift(2).fillna(0)          # t kapanış sinyali -> t+1 kapanışında işlem -> t+2 getirisi
rb=b.pct_change().fillna(0); cash=A.R.BIL.reindex(b.index).fillna(0)
rt=pos*rb+(1-pos)*cash-pos.diff().abs().fillna(0)*.002
toUS=lambda r:((1+r).cumprod().reindex(A.idx,method='ffill').pct_change()).fillna(0)
v2=A.bt(A.weights())[0]; T=toUS(rt); H=toUS(rb)
def mix(a,x,w,c=.001):
    va,vx=1-w,w; out=[]; mon=A.idx.month
    for t in range(len(a)):
        n0=va+vx
        if t and mon[t]!=mon[t-1]: z=abs(vx-w*n0); va,vx=(1-w)*n0-z*c,w*n0-z*c
        va*=1+a.iloc[t]; vx*=1+x.iloc[t]; out.append((va+vx)/n0-1)
    return pd.Series(out,a.index)
PS=[('2015-04-01','2019-12-31'),('2020-01-01','2026-12-24'),('2022-01-01','2026-12-24')]
def row(n,r): print(f"{n:30s}"+" | ".join("{}-{} {:+6.1%} dd {:4.0%} sh {:.2f}".format(p[0][:4],p[1][2:4],*A.st(r,*p)) for p in PS))
if __name__=='__main__':
    row('V2 tek başına',v2); row('BTC trend tek başına',T); row('BTC al-tut',H)
    for w in (.1,.2,.3):
        row(f'V2 + %{w*100:.0f} BTC trend',mix(v2,T,w)); row(f'V2 + %{w*100:.0f} BTC al-tut',mix(v2,H,w)); row(f'V2 + %{w*100:.0f} altın',mix(v2,A.R.GLD,w)); row(f'V2 + %{w*100:.0f} nakit',mix(v2,A.R.BIL,w))
    x=pd.concat([v2,T],axis=1)['2020':]; print('günlük korelasyon 2020-26: %.2f, haftalık %.2f'%(x.corr().iloc[0,1],((1+x).resample('W').prod()-1).corr().iloc[0,1]))
    # ihtiyat: BTC trendinin 2020-26 fazla getirisi yok sayılırsa (ortalama = nakit)
    T0=T.copy(); k=T0['2020':].index; T0[k]=T0[k]-T0[k].mean()+A.R.BIL[k].mean(); row('V2 + %20 BTC trend, getirisi 0',mix(v2,T0,.2))
    T1=T.copy(); T1[k]=T1[k]-T1[k].mean()/2; row('V2 + %20 BTC trend, getiri yarı',mix(v2,T1,.2))
    m=mix(v2,T,.2); Y=pd.DataFrame({'V2':v2,'V2+%20BTCt':m,'BTC trend':T,'QQQ':A.R.QQQ})['2015-04-01':]; print(((1+Y).groupby(Y.index.year).prod()-1).mul(100).round(0).astype(int).to_string())
    e=(1+v2['2020':]).cumprod(); dd=e/e.cummax()-1; dip=dd.idxmin(); tep=e[:dip].idxmax(); print('V2 en kötü düşüş',tep.date(),dip.date(),f"{dd.min():.0%}; aynı günlerde BTC trend {(1+T[tep:dip].iloc[1:]).prod()-1:+.0%}, karma %20 {(1+m[tep:dip].iloc[1:]).prod()-1:+.0%}")
    rng=np.random.default_rng(0); n=len(v2['2020':]); st=rng.integers(0,n-20,(4000,n//20)); ix=(st[:,:,None]+np.arange(20)).reshape(4000,-1); p,q=m['2020':].values[ix],v2['2020':].values[ix]
    s=lambda z:z.mean(1)/z.std(1); print('karma %20 vs V2: getirisi yüksek olma ol. {:.0%}, Sharpe yüksek olma ol. {:.0%}'.format((np.log1p(p).mean(1)>np.log1p(q).mean(1)).mean(),(s(p)>s(q)).mean())); print('BTC trend işlem/yıl',round(pos.diff().abs().sum()/11.7,1))
