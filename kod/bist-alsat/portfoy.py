from aile import *
import itertools
from multiprocessing import Pool
xu=pd.read_pickle('xu.pkl').reindex(C.index).ffill(); o_,c_,l_=O.values,C.values,L.values; e20=E20.values; bad=J.values; T=len(C); i18=C.index.searchsorted(pd.Timestamp('2018-01-01')); i23=C.index.searchsorted(pd.Timestamp('2023-01-01')); gp=(O/C.shift()-1).values; LQv=LQ.values
def sinyal(a=3,b=15): return ((scan.shift(a).rolling(b-a+1).max()>0)&(C>H.shift().rolling(b).max())&(r<.09)&LQ).values
def sim(S,hold=20,ex='sure',stop=.10,N=10,cost=.004,i0=i18,i1=T,seed=0,ret=False):
    rng=np.random.default_rng(seed); cash=1.;pos={};eq=[];tr=[]
    for t in range(i0,i1):
        for j in list(pos):                                   # açılışta satışlar
            p=pos[j]
            if p['x'] and gp[t,j]>-.095 and o_[t,j]>0: px=o_[t,j]; cash+=p['q']*px*(1-cost/2); tr.append(px/p['e']*(1-cost)-1); del pos[j]
        val=cash+sum(p['q']*(o_[t,j] if o_[t,j]>0 else p['l']) for j,p in pos.items()); cand=np.where(S[t-1]&(gp[t]<.09)&~bad[t]&(o_[t]>0))[0]; rng.shuffle(cand)
        for j in cand:
            if len(pos)>=N: break
            if j in pos: continue
            a=min(val/N,cash); 
            if a<val/N*.5: break
            pos[j]=dict(q=a*(1-cost/2)/o_[t,j],e=o_[t,j],d=0,x=False,l=o_[t,j]); cash-=a
        for j,p in pos.items():
            if c_[t,j]>0: p['l']=c_[t,j]
            p['d']+=1; p['x']=p['x'] or p['d']>=hold or (stop and p['l']<p['e']*(1-stop)) or (ex=='ema' and p['l']<e20[t,j])
        eq.append(cash+sum(p['q']*p['l'] for p in pos.values()))
    q=pd.Series(eq,C.index[i0:i1]); y=len(q)/250; res=(100*(q.iloc[-1]**(1/y)-1),100*(q/q.cummax()-1).min(),len(tr)/y,100*np.mean(tr),100*np.mean(np.array(tr)>0),q.pct_change().mean()/q.pct_change().std()*250**.5); return (res,q,tr) if ret else res
def bench(x,a,b): q=x.iloc[a:b]/x.iloc[a-1]; return 100*(q.iloc[-1]**(250/len(q))-1),100*(q/q.cummax()-1).min(),q.pct_change().mean()/q.pct_change().std()*250**.5
S0=sinyal()
def job(a): k,kw=a; return k,np.median([sim(S0,i1=i23,seed=s,**kw) for s in range(5)],axis=0),np.median([sim(S0,i0=i23,seed=s,**kw) for s in range(5)],axis=0)
if __name__=='__main__':
    print('KIYAS 18-22 / 23-26 (yıllık, düşüş, sharpe): BIST100',np.round(bench(xu,i18,i23),2),np.round(bench(xu,i23,T),2),'| likit 200 eşit',np.round(bench(MI,i18,i23),2),np.round(bench(MI,i23,T),2))
    G=[(f'{ex} {h} gün stop {s}',dict(hold=h,ex=ex,stop=s)) for ex,h in (('sure',10),('sure',20),('sure',40),('ema',60)) for s in (0,.1)]
    with Pool(4) as p: R=p.map(job,G)
    print('yıllık %, düşüş %, işlem/yıl, işlem başı net %, kazanan %, sharpe')
    for k,a,b in R: print(f'{k:24s} 18-22',np.round(a,1),' 23-26',np.round(b,1))
