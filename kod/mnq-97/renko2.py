import pandas as pd, numpy as np
from renko import path, bricks, signals, TICK, PT, COMM
d=pd.read_pickle('nq1m.pkl').dropna()
O,H,L,C=[d[k].values for k in 'Open High Low Close'.split()]; idx=d.index; day=idx.date
pos={t:i for i,t in enumerate(idx)}
def run_next_open(b,sig,worst,tgt=5.0,slip=1,start='08:30',end='11:00'):
    T=[]; busy=-1; tm=pd.DatetimeIndex(b.time).strftime('%H:%M')
    for i in np.where(sig!=0)[0]:
        t=pos[b.time.iloc[i]]
        if t<=busy or t+1>=len(C) or day[t+1]!=day[t] or not (start<=tm[i]<end): continue
        s=sig[i]; e=O[t+1]+s*slip*TICK; stop=(b.low.iloc[i]-2*TICK) if s>0 else (b.high.iloc[i]+2*TICK)
        risk=(e-stop)*s
        if risk<TICK: continue
        tp=e+s*tgt; j=t+1; res=None
        while j<len(C) and day[j]==day[t]:
            hs=(L[j]<=stop) if s>0 else (H[j]>=stop); ht=(H[j]>=tp) if s>0 else (L[j]<=tp)
            if hs and (not ht or worst): x=min(O[j],stop) if s>0 else max(O[j],stop); res=(x-e)*s-slip*TICK; break
            if ht: res=tgt; break
            j+=1
        if res is None: j-=1; res=(C[j]-e)*s-slip*TICK
        p=res-COMM; T.append(dict(time=b.time.iloc[i],side=s,risk=risk,pts=p,R=p/risk)); busy=j
    return pd.DataFrame(T)
def summ(tr,label):
    w=(tr.pts>0).mean(); be=(tr.risk.mean()+COMM)/(tr.risk.mean()+5); srt=tr.pts.sort_values()
    print(f"{label:46s} n={len(tr):4d} win={w:5.1%} (başabaş {be:.0%}) risk={tr.risk.mean():5.1f}p ort={tr.pts.mean():+6.2f}p ${tr.pts.sum()*PT*5:+8.0f} R={tr.R.mean():+.3f} ex5R={(srt.iloc[:-5]/tr.risk.mean()).sum():+.1f}")
    return tr
import pickle; out={}
for order in ['close','flip']:
    ts,px=path(d,order); b=bricks(ts,px)
    for nd,lab in [(True,'uyumsuzluklu'),(False,'filtresiz')]:
        sig=signals(b,need_div=nd)
        for w in [True,False]:
            out[(order,nd,w)]=summ(run_next_open(b,sig,w),f"yol={order} {lab} {'kötümser' if w else 'iyimser'}")
pickle.dump(out,open('renko2.pkl','wb'))
