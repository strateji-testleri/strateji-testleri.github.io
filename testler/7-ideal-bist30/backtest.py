# Test 7: İdeal BIST30 videosu. Çalıştırma: pip install yfinance pandas; python3 backtest.py
# Önce veriyi indirir (data_*.csv), sonra hisse başı optimizasyon + ileri testi yazdırır.
import yfinance as yf, pandas as pd, time
T="AEFES AKBNK ASELS ASTOR BIMAS EKGYO ENKAI EREGL FROTO GARAN GUBRF ISCTR KCHOL KRDMD MGROS PETKM PGSUS SAHOL SASA SISE TAVHL TCELL THYAO TOASO TRALT TRMET TTKOM TUPRS VAKBN YKBNK".split()
out={}
for t in T+["XU030","XU100","USDTRY=X"]:
    s=t if t.endswith("=X") else t+".IS"
    for i in range(4):
        try:
            d=yf.download(s,start="2019-01-01",interval="1d",progress=False,auto_adjust=True)
            if len(d): break
        except Exception as e: print(e)
        time.sleep(3)
    d.columns=[c[0] for c in d.columns]
    print(t,len(d),d.index[0].date() if len(d) else None)
    d.to_csv(f"data_{t.replace('=X','')}.csv")

import pandas as pd, numpy as np, itertools
T=pd.read_csv("video_rakamlari.csv").t.tolist()
D={t:pd.read_csv(f"data_{t}.csv",index_col=0,parse_dates=True).dropna() for t in T}
USD=pd.read_csv("data_USDTRY.csv",index_col=0,parse_dates=True).Close
COST=0.001  # yön başı %0,1 (komisyon+kayma)
def ema(s,n): return s.ewm(span=n,adjust=False).mean()
def atr(d,n):
    pc=d.Close.shift(); tr=pd.concat([d.High-d.Low,(d.High-pc).abs(),(d.Low-pc).abs()],axis=1).max(axis=1)
    return tr.ewm(alpha=1/n,adjust=False).mean()
def sig_ema(d,a,b): return (ema(d.Close,a)>ema(d.Close,b)).astype(int)
def sig_most(d,n,p):
    e=ema(d.Close,n).values; p/=100; st=np.zeros(len(e)); tr=np.ones(len(e),int)
    st[0]=e[0]*(1-p)
    for i in range(1,len(e)):
        if tr[i-1]==1:
            st[i]=max(st[i-1],e[i]*(1-p)); tr[i]=1
            if e[i]<st[i]: tr[i]=0; st[i]=e[i]*(1+p)
        else:
            st[i]=min(st[i-1],e[i]*(1+p)); tr[i]=0
            if e[i]>st[i]: tr[i]=1; st[i]=e[i]*(1-p)
    return pd.Series(tr,index=d.index)
def sig_st(d,n,m):
    a=atr(d,n).values; c=d.Close.values; h=(d.High.values+d.Low.values)/2
    up=h-m*a; dn=h+m*a; tr=np.ones(len(c),int); fu=up.copy(); fd=dn.copy()
    for i in range(1,len(c)):
        fu[i]=max(up[i],fu[i-1]) if c[i-1]>fu[i-1] else up[i]
        fd[i]=min(dn[i],fd[i-1]) if c[i-1]<fd[i-1] else dn[i]
        tr[i]=1 if c[i]>fd[i-1] else (0 if c[i]<fu[i-1] else tr[i-1])
    return pd.Series(tr,index=d.index)
def sig_don(d,a,b):
    hh=d.High.rolling(a).max().shift(); ll=d.Low.rolling(b).min().shift()
    s=pd.Series(np.nan,index=d.index); s[d.Close>hh]=1; s[d.Close<ll]=0
    return s.ffill().fillna(0).astype(int)
FAM={"EMA":(sig_ema,[(a,b) for a in (5,8,10,13,20,30) for b in (21,30,50,80,100,150,200) if a<b]),
     "MOST":(sig_most,[(n,p) for n in (3,5,8,13,21) for p in (2,3,4,5,6,8,10,12,15)]),
     "SUPERTREND":(sig_st,[(n,m) for n in (7,10,14,21) for m in (1.5,2,2.5,3,3.5,4,5)]),
     "DONCHIAN":(sig_don,[(a,b) for a in (10,20,40,55,80,120) for b in (5,10,20,40,60) if b<=a])}
def run(d,sig,start,end):
    """sinyal kapanışta, işlem ertesi gün açılışta; tam sermaye bileşik"""
    s=sig.shift(1).fillna(0)  # pozisyon o günün açılışında alınmış
    m=(d.index>=start)&(d.index<end); d=d[m]; s=s[m].values.copy(); s[0]=0
    o=d.Open.values; c=d.Close.values; tr=[]; eq=[1.0]; inpos=False
    for i in range(1,len(d)):
        if s[i]==1 and not inpos: ent=o[i]*(1+COST); inpos=True
        if s[i]==0 and inpos: tr.append(o[i]*(1-COST)/ent-1); inpos=False
        eq.append(eq[-1])
    if inpos: tr.append(c[-1]*(1-COST)/ent-1)
    tr=np.array(tr); tot=np.prod(1+tr)-1 if len(tr) else 0.0
    return len(tr),tot,tr
def bh(d,start,end):
    d=d[(d.index>=start)&(d.index<end)]; return d.Close.iloc[-1]/d.Open.iloc[0]-1
def usdchg(start,end):
    u=USD[(USD.index>=start)&(USD.index<end)]; return u.iloc[-1]/u.iloc[0]
SIG={}
def sig(t,f,p):
    k=(t,f,p)
    if k not in SIG: SIG[k]=FAM[f][0](D[t],*p)
    return SIG[k]

S,M,E="2022-04-01","2025-01-01","2027-01-01"
rows=[]
for t in T:
    best=None; bestIS=None
    for f,(fn,grid) in FAM.items():
        for p in grid:
            n,g,_=run(D[t],sig(t,f,p),S,E)
            if 15<=n<=35 and (best is None or g>best[2]): best=(f,p,g,n)
            n2,g2,_=run(D[t],sig(t,f,p),S,M)
            if 8<=n2<=22 and (bestIS is None or g2>bestIS[2]): bestIS=(f,p,g2)
    n3,g3,_=run(D[t],sig(t,*bestIS[:2]),M,E)
    rows.append(dict(t=t,full_fam=best[0],full_p=best[1],full_ret=best[2]*100,full_n=best[3],
        bh_full=bh(D[t],S,E)*100, is_ret=bestIS[2]*100, oos_ret=g3*100, oos_n=n3, bh_oos=bh(D[t],M,E)*100))
R=pd.DataFrame(rows); pd.set_option("display.width",250)
print(R.round(1).to_string())
v=pd.read_csv("video_rakamlari.csv")
print("\nVideo medyan",v.ret.median()," | Hisse başı optimize (tüm dönem) medyan",R.full_ret.median().round(1)," B&H",R.bh_full.median().round(1))
print("Optimize 2022-24 medyan",R.is_ret.median().round(1)," -> 2025-26 görmediği dönem medyan",R.oos_ret.median().round(1)," B&H 2025-26",R.bh_oos.median().round(1))
print("OOS'ta B&H'yi geçen hisse:",(R.oos_ret>R.bh_oos).sum(),"/30 ; OOS zarar eden:",(R.oos_ret<0).sum())
u=usdchg(M,E); print("2025-26 USDTRY çarpanı",round(u,3),"OOS medyan USD bazında",round(((1+R.oos_ret.median()/100)/u-1)*100,1))
u2=usdchg(S,E); print("2022-26 USD çarpanı",round(u2,3),"video medyanı USD bazında",round(((1+v.ret.median()/100)/u2-1)*100,1))
R.to_pickle("t2.pkl")

S,M,E="2022-04-01","2025-01-01","2027-01-01"
res=[]
bho=np.median([bh(D[t],M,E) for t in T])
for f,(fn,grid) in FAM.items():
    for p in grid:
        a=[run(D[t],sig(t,f,p),S,M) for t in T]; b=[run(D[t],sig(t,f,p),M,E) for t in T]
        res.append((f,str(p),np.median([x[1] for x in a])*100,np.median([x[1] for x in b])*100,np.median([x[0] for x in b]),
                    np.mean([x[1]>bh(D[t],M,E) for x,t in zip(b,T)])))
R=pd.DataFrame(res,columns="fam p IS_med OOS_med OOS_islem OOS_BHgecen".split())
R["IS_rank"]=R.IS_med.rank(ascending=False)
print(R.sort_values("IS_med",ascending=False).head(10).round(2).to_string())
print("\nOOS en iyi 5:");print(R.sort_values("OOS_med",ascending=False).head(5).round(2).to_string())
print("OOS B&H medyan",round(bho*100,1)," | OOS medyanı B&H'yi geçen ayar oranı",(R.OOS_med>bho*100).mean().round(2),"/",len(R))
R.to_pickle("t3.pkl")
