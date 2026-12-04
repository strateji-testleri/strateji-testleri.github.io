import pickle, numpy as np, pandas as pd
COST=0.001
def ind(d):
    c=d.Close
    e={p:c.ewm(span=p,adjust=False).mean() for p in (8,13,21,55)}
    lo3=np.minimum(np.minimum(e[8],e[13]),e[21]); hi3=np.maximum(np.maximum(e[8],e[13]),e[21])
    tr=pd.concat([d.High-d.Low,(d.High-c.shift()).abs(),(d.Low-c.shift()).abs()],axis=1).max(axis=1)
    atr=tr.ewm(alpha=1/14,adjust=False).mean()
    return (e[55]<lo3).values,(e[55]>hi3).values,atr.values

def run(d, variant, warm=165, start=None):
    O,H,L,C=[d[k].values for k in ('Open','High','Low','Close')]
    bot,top,atr=ind(d); n=len(C)
    s0=warm
    if start is not None: s0=max(s0,np.searchsorted(d.index,pd.Timestamp(start).tz_localize(d.index.tz)))
    ret=np.zeros(n); pos=False; trades=[]; i=s0
    pending=None  # 'buy'/'sell' to execute at open of next bar
    for t in range(s0,n):
        if pending=='buy':
            ep=O[t]; stop=ep-2*atr[t-1] if variant=='C' else None; risk=2*atr[t-1]/ep; et=t; pos=True; pending=None
            # intrabar
            if stop is not None and L[t]<=stop:
                xp=min(O[t],stop); ret[t]+=(xp*(1-COST))/(ep*(1+COST))-1; trades.append(((xp*(1-COST))/(ep*(1+COST))-1,risk,t-et)); pos=False; continue
            ret[t]+=C[t]/(ep*(1+COST))-1
        elif pending=='sell':
            xp=O[t]; ret[t]+=xp*(1-COST)/C[t-1]-1; trades.append(((xp*(1-COST))/(ep*(1+COST))-1,risk,t-et)); pos=False; pending=None
        elif pos:
            if stop is not None and L[t]<=stop:
                xp=min(O[t],stop); ret[t]+=xp*(1-COST)/C[t-1]-1; trades.append(((xp*(1-COST))/(ep*(1+COST))-1,risk,t-et)); pos=False; continue
            ret[t]+=C[t]/C[t-1]-1
        if t==n-1: break
        if pos:
            if (variant=='B' and not bot[t]) or (variant!='B' and top[t]): pending='sell'
        else:
            if bot[t] and not bot[t-1]: pending='buy'
    if pos:  # mark open trade at last close
        trades.append(((C[-1]*(1-COST))/(ep*(1+COST))-1,risk,n-1-et))
    bh=np.r_[np.zeros(s0+1),C[s0+1:]/C[s0:-1]-1]
    idx=d.index
    return pd.Series(ret,idx).iloc[s0:], pd.Series(bh,idx).iloc[s0:], trades, (pos_frac(ret[s0:]))
def pos_frac(r): return None

def stats(r, ppy):
    eq=(1+r).cumprod(); yrs=len(r)/ppy
    cagr=eq.iloc[-1]**(1/yrs)-1; dd=(eq/eq.cummax()-1).min()
    return eq.iloc[-1]-1,cagr,dd

def universe(dd, variant, ppy, start=None):
    S={};B={};T=[];beat=0;exp=[]
    for k,d in dd.items():
        s,b,tr,_=run(d,variant,start=start)
        if len(s)<ppy: continue
        S[k]=s;B[k]=b;T+=[(k,)+x for x in tr]
        if stats(s,ppy)[0]>stats(b,ppy)[0]: beat+=1
    Sd=pd.DataFrame(S);Bd=pd.DataFrame(B)
    ps=Sd.mean(axis=1,skipna=True).fillna(0); pb=Bd.mean(axis=1,skipna=True).fillna(0)
    tr=pd.DataFrame(T,columns=['k','ret','risk','bars']); tr['R']=tr.ret/tr.risk
    Rs=tr.R.sort_values()
    return dict(n=len(tr),avgR=tr.R.mean(),totR=tr.R.sum(),top5=Rs.iloc[:-5].sum(),win=(tr.ret>0).mean(),
                avgret=tr.ret.mean(),medbars=tr.bars.median(),beat=beat,N=len(S),
                port=stats(ps,ppy),bh=stats(pb,ppy),best=tr.sort_values('R').tail(5)[['k','R']].values.tolist()), ps, pb, tr
if __name__=='__main__':
    data=pickle.load(open('data.pkl','rb'))
    h=data['Kripto1h']
    c4={k:v.resample('4h').agg({'Open':'first','High':'max','Low':'min','Close':'last'}).dropna() for k,v in h.items()}
    sets=[('ABD',data['ABD'],252,'2016-01-01'),('QQQ',data['QQQ'],252,'2016-01-01'),('BIST',data['BIST'],252,'2016-01-01'),('XU100',data['XU100'],252,'2016-01-01'),
          ('Kripto 1G',data['Kripto'],365,None),('BTC 1G',{'BTC':data['Kripto']['BTC-USD']},365,None),('Kripto 4S',c4,6*365,None)]
    res={}
    for name,dd,ppy,st in sets:
        for v in 'ABC':
            r,ps,pb,tr=universe(dd,v,ppy,st); res[(name,v)]=(r,ps,pb,tr)
            print(f"{name:10s} {v} n={r['n']:5d} avgR={r['avgR']:+.2f} tot={r['totR']:+7.0f} ex5={r['top5']:+7.0f} win={r['win']:.0%} avg%={r['avgret']:+.1%} bars={r['medbars']:.0f} beat={r['beat']}/{r['N']} "
                  f"port={r['port'][0]:+.0%} cagr={r['port'][1]:+.1%} dd={r['port'][2]:.0%} | BH={r['bh'][0]:+.0%} cagr={r['bh'][1]:+.1%} dd={r['bh'][2]:.0%}")
    pickle.dump(res,open('res.pkl','wb'))
