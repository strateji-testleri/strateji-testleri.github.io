import pandas as pd, numpy as np
TICK=0.25; PT=2.0; COMM=1.24/PT
def path(d, order='close'):
    """1 dk barından fiyat yolu: (zaman, fiyat) noktaları. order: 'close' = kapanışa göre (yeşil: O-L-H-C), 'worst'/'best' trade bazlı değil, yol sabit."""
    O,H,L,C=[d[k].values for k in 'Open High Low Close'.split()]; ts=[];px=[]
    for i,t in enumerate(d.index):
        seq=[O[i],L[i],H[i],C[i]] if C[i]>=O[i] else [O[i],H[i],L[i],C[i]]
        if order=='flip': seq=[seq[0],seq[2],seq[1],seq[3]]
        ts+= [t]*4; px+=seq
    return np.array(ts), np.array(px)
def bricks(ts, px, T=16*TICK, R=64*TICK):
    """UniRenko benzeri: trend yönünde T, ters yönde R kadar hareket yeni tuğla. Her tuğla: kapanış zamanı, yön, kapanış, high, low, yol indeksi"""
    B=[]; last=px[0]; dirn=0; hi=lo=px[0]; 
    for k in range(1,len(px)):
        a,b=px[k-1],px[k]; step=TICK if b>a else -TICK
        if a==b: continue
        p=a
        # walk segment in brick-size jumps
        while True:
            up_lvl = last+ (T if dirn>=0 else R); dn_lvl = last-(T if dirn<=0 else R)
            if b>a and b>=up_lvl and up_lvl>p-1e-9:
                hi=max(hi,up_lvl); B.append((ts[k],1,up_lvl,hi,lo,k,dirn==-1)); last=up_lvl; dirn=1; hi=lo=up_lvl; p=up_lvl
            elif b<a and b<=dn_lvl and dn_lvl<p+1e-9:
                lo=min(lo,dn_lvl); B.append((ts[k],-1,dn_lvl,hi,lo,k,dirn==1)); last=dn_lvl; dirn=-1; hi=lo=dn_lvl; p=dn_lvl
            else:
                hi=max(hi,b); lo=min(lo,b); break
    return pd.DataFrame(B,columns=['time','dir','close','high','low','k','rev'])
def macd(c): return c.ewm(span=12,adjust=False).mean()-c.ewm(span=26,adjust=False).mean()
def signals(b, div=10, look=30, need_div=True):
    m=macd(b.close).values; Hh=b.high.values; Ll=b.low.values; sig=np.zeros(len(b),int)
    for t in range(look,len(b)):
        if not b.rev.iloc[t]: continue
        s=b.dir.iloc[t]
        if not need_div: sig[t]=s; continue
        a=t-div; p0=t-look
        if s>0:
            i_new=a+np.argmin(Ll[a:t+1]); i_old=p0+np.argmin(Ll[p0:a])
            if Ll[i_new]<Ll[i_old] and m[i_new]>m[i_old]: sig[t]=1
        else:
            i_new=a+np.argmax(Hh[a:t+1]); i_old=p0+np.argmax(Hh[p0:a])
            if Hh[i_new]>Hh[i_old] and m[i_new]<m[i_old]: sig[t]=-1
    return sig
def trade(ts, px, b, sig, tgt=5.0, slip=1, start='08:30', end='11:00', trail=False):
    T=[]; busy=-1
    tm=pd.DatetimeIndex(b.time).strftime('%H:%M'); days=pd.DatetimeIndex(ts).date
    for i in np.where(sig!=0)[0]:
        k=b.k.iloc[i]
        if k<=busy or not (start<=tm[i]<end): continue
        s=sig[i]; e=b.close.iloc[i]+s*slip*TICK
        stop=(b.low.iloc[i]-2*TICK) if s>0 else (b.high.iloc[i]+2*TICK)
        # reversal brick: candle spans from prior extreme -> stop beyond it
        risk=(e-stop)*s
        if risk<TICK: continue
        tp=e+s*tgt; best=e; res=None; d0=days[k]; be=False
        segs=[(b.close.iloc[i],px[k],k)]
        j=k
        while j+1<len(px) and days[j+1]==d0: segs.append((px[j],px[j+1],j+1)); j+=1
        last=k
        for a,c,jj in segs:
            last=jj; lo_,hi_=min(a,c),max(a,c); hits=[]
            if lo_<=stop<=hi_: hits.append((abs(stop-a),'stop'))
            if (not be) and lo_<=tp<=hi_: hits.append((abs(tp-a),'tp'))
            hits.sort()
            if hits:
                if hits[0][1]=='stop': res=(stop-e)*s-(0 if be else slip*TICK); break
                if not trail: res=tgt; break
                be=True; stop=e+s*TICK
            if trail and be:
                best=max(best,c) if s>0 else min(best,c)
                stop=max(stop,best-16*TICK) if s>0 else min(stop,best+16*TICK)
        j=last
        if res is None: res=(px[j]-e)*s-slip*TICK
        p=res-COMM; T.append(dict(time=b.time.iloc[i],side=s,risk=risk,pts=p,R=p/risk)); busy=j
    return pd.DataFrame(T)
def summ(tr,label):
    if len(tr)==0: print(label,'işlem yok'); return
    w=(tr.pts>0).mean(); srt=tr.pts.sort_values(); be=(tr.risk.mean()+COMM)/(tr.risk.mean()+5)
    print(f"{label:42s} n={len(tr):4d} gün={tr.time.dt.date.nunique():3d} win={w:5.1%} (başabaş {be:.0%}) risk={tr.risk.mean():5.1f}p ort={tr.pts.mean():+6.2f}p top={tr.pts.sum():+8.1f}p ${tr.pts.sum()*PT*5:+8.0f} R={tr.R.mean():+.3f} ex5={srt.iloc[:-5].sum():+.1f}p")
