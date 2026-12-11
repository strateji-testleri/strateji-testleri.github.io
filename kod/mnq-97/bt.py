import pandas as pd, numpy as np
TICK=0.25; PT=2.0; COMM=1.24/PT
def macd(c): return c.ewm(span=12,adjust=False).mean()-c.ewm(span=26,adjust=False).mean()
def signals(d, div=10, look=30, minrun=2, need_div=True, strong=False):
    O,H,L,C=[d[k].values for k in 'Open High Low Close'.split()]; m=macd(d.Close).values
    n=len(C); sig=np.zeros(n,int); red=C<O; grn=C>O
    for t in range(look+div,n):
        if grn[t] and red[t-minrun:t].all() and (not strong or C[t]>H[t-1]):
            ok=True
            if need_div:
                a=t-div; i_new=a+np.argmin(L[a:t+1]); p0=t-look; i_old=p0+np.argmin(L[p0:a])
                ok = L[i_new]<L[i_old] and m[i_new]>m[i_old]
            if ok: sig[t]=1
        if red[t] and grn[t-minrun:t].all() and (not strong or C[t]<L[t-1]):
            ok=True
            if need_div:
                a=t-div; i_new=a+np.argmax(H[a:t+1]); p0=t-look; i_old=p0+np.argmax(H[p0:a])
                ok = H[i_new]>H[i_old] and m[i_new]<m[i_old]
            if ok: sig[t]=-1
    return sig
def run(d, sig, tgt=5.0, trail=False, slip=1, worst=True, comm=True, start='08:30', end='11:00'):
    O,H,L,C=[d[k].values for k in 'Open High Low Close'.split()]; idx=d.index
    tm=idx.strftime('%H:%M'); day=idx.date; n=len(C); T=[]; t=0
    while t<n-1:
        s=sig[t]
        if s==0 or not (start<=tm[t]<end) or day[t+1]!=day[t]: t+=1; continue
        e=O[t+1]+s*slip*TICK
        stop=(L[t]-2*TICK) if s>0 else (H[t]+2*TICK); risk=(e-stop)*s
        if risk<TICK: t+=1; continue
        tp=e+s*tgt; be=False; j=t+1; res=None
        while j<n and day[j]==day[t]:
            hs = (L[j]<=stop) if s>0 else (H[j]>=stop)
            ht = (H[j]>=tp) if s>0 else (L[j]<=tp)
            if hs and (not ht or worst or be):
                x=min(O[j],stop) if s>0 else max(O[j],stop); res=(x-e)*s-slip*TICK; break
            if ht and not trail: res=tgt; break
            if ht and trail and not be: be=True; stop=e
            if be:
                ts=L[j] if s>0 else H[j]
                if j-1>t: ts=min(L[j-1],L[j]) if s>0 else max(H[j-1],H[j])
                stop=max(stop,ts) if s>0 else min(stop,ts)
            j+=1
        if res is None: j-=1; res=(C[j]-e)*s-slip*TICK
        p=res-(COMM if comm else 0)
        T.append(dict(time=idx[t],side=s,risk=risk,pts=p,R=p/risk))
        t=j+1
    return pd.DataFrame(T)
def summ(tr,label):
    if len(tr)==0: print(label,'işlem yok'); return {}
    w=(tr.pts>0).mean(); srt=tr.pts.sort_values()
    r=dict(n=len(tr),days=tr.time.dt.date.nunique(),win=w,risk=tr.risk.mean(),avg=tr.pts.mean(),tot=tr.pts.sum(),usd=tr.pts.sum()*PT*5,R=tr.R.mean(),ex5=srt.iloc[:-5].sum(),be=(tr.risk.mean()+COMM)/(tr.risk.mean()+5))
    print(f"{label:40s} n={r['n']:4d} gün={r['days']:3d} win={w:5.1%} (başabaş {r['be']:.0%}) risk={r['risk']:5.1f}p ort={r['avg']:+6.2f}p top={r['tot']:+8.1f}p ${r['usd']:+8.0f} R={r['R']:+.3f} ex5={r['ex5']:+.1f}p")
    return r
