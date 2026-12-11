import pandas as pd, numpy as np, pickle
from bt import *
rng=np.random.default_rng(1)
def run_fixed(d, entries, risks, tgt=5.0, worst=True, slip=1):
    O,H,L,C=[d[k].values for k in 'Open High Low Close'.split()]; day=d.index.date; n=len(C); T=[]; busy=-1
    for (t,s),rk in zip(entries,risks):
        if t<=busy or t+1>=n or day[t+1]!=day[t]: continue
        e=O[t+1]+s*slip*TICK; stop=e-s*rk; tp=e+s*tgt; j=t+1; res=None
        while j<n and day[j]==day[t]:
            hs=(L[j]<=stop) if s>0 else (H[j]>=stop); ht=(H[j]>=tp) if s>0 else (L[j]<=tp)
            if hs and (not ht or worst): x=min(O[j],stop) if s>0 else max(O[j],stop); res=(x-e)*s-slip*TICK; break
            if ht: res=tgt; break
            j+=1
        if res is None: j-=1; res=(C[j]-e)*s-slip*TICK
        T.append(res-COMM); busy=j
    return np.array(T)
out=pickle.load(open('out.pkl','rb'))
for iv in ['1m','2m','5m']:
    d=pd.read_pickle(f'nq{iv}.pkl').dropna(); tr=out[(iv,'main')]
    tm=d.index.strftime('%H:%M'); pool=np.where((tm>='08:30')&(tm<'11:00'))[0]
    for worst in [True,False]:
        sim=[]
        for k in range(500):
            ts=np.sort(rng.choice(pool,size=len(tr)*2,replace=False)); ss=rng.choice([-1,1],size=len(ts))
            rk=rng.choice(tr.risk.values,size=len(ts)); p=run_fixed(d,list(zip(ts,ss)),rk,worst=worst)
            sim.append(((p>0).mean(),p.mean(),len(p)))
        sim=np.array(sim); real=run(d,signals(d,minrun=1),worst=worst)
        print(f"{iv} {'kötümser' if worst else 'iyimser '} sinyal: win={(real.pts>0).mean():.1%} ort={real.pts.mean():+.2f}p | rastgele (aynı stop dağılımı, 500 sim): win medyan={np.median(sim[:,0]):.1%} [%5-%95: {np.percentile(sim[:,0],5):.0%}-{np.percentile(sim[:,0],95):.0%}] ort medyan={np.median(sim[:,1]):+.2f}p  sinyal ortalamasından iyi sim payı={(sim[:,1]>real.pts.mean()).mean():.0%}")
        out[(iv,'rand2',worst)]=sim
pickle.dump(out,open('out.pkl','wb'))
