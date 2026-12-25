"""Seykota tarzı iki sistem, sabit ayar. EA: EMA15/EMA150 kesişimi. SR: 140 günlük zirve üstü kapanışta al, 20 günlük dip altı kapanışta sat.
Risk: pozisyon başına sermayenin %1'i; mesafe EA'da 5xATR20, SR'de girişteki 20g dibe uzaklık. Kaldıraç yok. İşlem ertesi açılış."""
import numpy as np, pandas as pd, sys, warnings; warnings.filterwarnings('ignore')
from multiprocessing import Pool
def prep(O,H,L,C,elig=None):
    pc=C.shift(); tr=np.maximum(H-L,np.maximum((H-pc).abs(),(L-pc).abs())); atr=tr.ewm(alpha=1/20,adjust=False).mean(); f=C.ewm(span=15,adjust=False).mean(); s=C.ewm(span=150,adjust=False).mean(); warm=C.notna().rolling(160,min_periods=1).sum()>=160
    e=warm if elig is None else warm&elig; lo=L.rolling(20).min().shift(); up_=(f>s)
    return dict(O=O.values,C=C.values,PC=pc.values,idx=C.index,EA=((up_&~up_.shift(fill_value=False)&e).values,(~up_).values,(5*atr).values),SR=((C>H.rolling(140).max().shift()).values&e.values,(C<lo).values,(C-lo).values))
def sim(P,sy,a,b,risk=.01,cost=.001,cash=None,seed=0,mx=.25,lim=None):
    O,C,PC=P['O'],P['C'],P['PC']; ent,ex,dist=P[sy]; ix=P['idx']; i0,i1=ix.searchsorted(pd.Timestamp(a)),ix.searchsorted(pd.Timestamp(b)); n=O.shape[1]; q=np.zeros(n); last=np.where(C[i0-1]>0,C[i0-1],0.); m=1.; eq=[];tr=[];ep=np.zeros(n); rng=np.random.default_rng(seed); expo=[]
    for t in range(i0,i1):
        o=np.where(O[t]>0,O[t],last); g=np.where(PC[t]>0,o/PC[t]-1,0); 
        if cash is not None: m*=1+cash[t]
        for j in np.where((q>0)&ex[t-1])[0]:
            if lim and g[j]<-lim: continue
            if not O[t,j]>0: continue
            m+=q[j]*o[j]*(1-cost/2); tr.append(o[j]/ep[j]*(1-cost)-1); q[j]=0
        v=m+(q*o).sum(); c=np.where(ent[t-1]&(q==0)&~ex[t-1]&(O[t]>0)&(dist[t-1]>0))[0]; rng.shuffle(c)
        for j in c:
            if lim and g[j]>lim: continue
            w=min(risk*v/(dist[t-1,j]/C[t-1,j]),mx*v,m)
            if w<.002*v: continue
            q[j]=w*(1-cost/2)/o[j]; ep[j]=o[j]; m-=w
        last=np.where(C[t]>0,C[t],last); x=(q*last).sum(); eq.append(m+x); expo.append(x/(m+x))
    return pd.Series(eq,ix[i0:i1]),np.array(tr),np.mean(expo)
def st(e,yr=252): r=e.pct_change().dropna(); return 100*((e.iloc[-1]/e.iloc[0])**(yr/len(e))-1),100*(e/e.cummax()-1).min(),r.mean()/r.std()*yr**.5
def show(n,e,tr=None,x=None): 
    h=e.loc[:'2016-12-31'],e.loc['2017-01-01':]; s=f"{n:34s} tüm {st(e)[0]:+6.1f}% dd {st(e)[1]:4.0f} sh {st(e)[2]:.2f} | "+' | '.join(f"{k} {st(y)[0]:+6.1f}% dd {st(y)[1]:4.0f} sh {st(y)[2]:.2f}" for k,y in zip(('-2016','2017-'),h) if len(y)>200)
    if tr is not None and len(tr): s+=f" | {len(tr)/(len(e)/252):.0f} işlem/yıl kaz %{100*(tr>0).mean():.0f} kazanan {100*tr[tr>0].mean():+.0f} kayb {100*tr[tr<=0].mean():+.0f} yatırılan %{100*x:.0f}"
    print(s,flush=True)
if __name__=='__main__':
    E=pd.read_pickle('etf.pkl'); bil=E['Close']['BIL'].pct_change().fillna(0); cs=bil.values; f=[x for x in E['Close'].columns if x not in('BIL',)]; PE=prep(*[E[k][f].ffill(limit=3) for k in ('Open','High','Low','Close')]); A,B='2008-01-02','2026-12-24'; R={}
    print('=== ÇEŞİTLENDİRİLMİŞ ABD fonları + BTC, dolar'); 
    for sy in ('EA','SR'):
        for rk in (.01,.02): e,tr,x=sim(PE,sy,A,B,risk=rk,cash=cs); R[sy,rk]=e; show(f'{sy} risk %{100*rk:.0f}',e,tr,x)
    nob=[x for x in f if x!='BTC-USD']; PN=prep(*[E[k][nob].ffill(limit=3) for k in ('Open','High','Low','Close')]); 
    for sy in ('EA','SR'): e,tr,x=sim(PN,sy,A,B,risk=.02,cash=cs); show(f'{sy} risk %2, BTC olmadan',e,tr,x)
    for k in ('SPY','QQQ'): show(k+' al-tut',E['Close'][k].loc[A:B])
    show('60/40 SPY/IEF',(1+.6*E['Close']['SPY'].pct_change()+.4*E['Close']['IEF'].pct_change()).loc[A:B].cumprod()); show('26 fon eşit ağırlık',(1+E['Close'][nob].pct_change().mean(axis=1)).loc[A:B].cumprod())
    print('=== ABD 78 büyük hisse, dolar'); S=pd.read_pickle('abd.pkl'); S=S.reindex(E.index); PS=prep(*[S[k] for k in ('Open','High','Low','Close')])
    for sy in ('EA','SR'): e,tr,x=sim(PS,sy,A,B,risk=.01,cash=cs,mx=.1); R['US',sy]=e; show(f'{sy} risk %1',e,tr,x)
    show('aynı 78 hisse eşit ağırlık',(1+S['Close'].pct_change().mean(axis=1)).loc[A:B].cumprod()); pd.to_pickle(R,'R.pkl')
