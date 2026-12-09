# Test 8: AlgoMarket stratejileri. Önce ../7-ideal-bist30/backtest.py ile veriyi indirin,
# data_*.csv dosyalarını bu klasöre kopyalayın, sonra: python3 strateji_testleri.py
import pandas as pd, numpy as np, itertools
T="AEFES AKBNK ASELS ASTOR BIMAS EKGYO ENKAI EREGL FROTO GARAN GUBRF ISCTR KCHOL KRDMD MGROS PETKM PGSUS SAHOL SASA SISE TAVHL TCELL THYAO TOASO TRALT TRMET TTKOM TUPRS VAKBN YKBNK".split()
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

def sma(s,n): return s.rolling(n).mean()
def rsi(c,n=14):
    d=c.diff(); u=d.clip(lower=0).ewm(alpha=1/n,adjust=False).mean(); l=(-d.clip(upper=0)).ewm(alpha=1/n,adjust=False).mean()
    return 100-100/(1+u/l)
def state(buy,sell,idx):
    s=pd.Series(np.nan,index=idx); s[sell.fillna(False)]=0; s[buy.fillna(False)]=1
    return s.ffill().fillna(0).astype(int)
def cross_up(a,b): return (a>b)&(a.shift()<=b.shift())
def cross_dn(a,b): return (a<b)&(a.shift()>=b.shift())
def s_supertrend(d): return sig_st(d,10,3)
def utbot(d,key=1,n=10,src=None):
    c=(d.Close if src is None else src).values; a=atr(d,n).values*key; ts=np.zeros(len(c)); pos=np.zeros(len(c),int)
    ts[0]=c[0]
    for i in range(1,len(c)):
        if c[i]>ts[i-1] and c[i-1]>ts[i-1]: ts[i]=max(ts[i-1],c[i]-a[i])
        elif c[i]<ts[i-1] and c[i-1]<ts[i-1]: ts[i]=min(ts[i-1],c[i]+a[i])
        elif c[i]>ts[i-1]: ts[i]=c[i]-a[i]
        else: ts[i]=c[i]+a[i]
        pos[i]=1 if (c[i-1]<ts[i-1] and c[i]>ts[i-1]) else (0 if (c[i-1]>ts[i-1] and c[i]<ts[i-1]) else pos[i-1])
    return pd.Series(pos,index=d.index)
def heikin(d):
    hc=(d.Open+d.High+d.Low+d.Close)/4; ho=hc.copy(); ho.iloc[0]=(d.Open.iloc[0]+d.Close.iloc[0])/2
    v=ho.to_numpy().copy(); h=hc.to_numpy()
    for i in range(1,len(v)): v[i]=(v[i-1]+h[i-1])/2
    return pd.Series(v,index=d.index),hc
def s_utbot_ha(d): return utbot(d,src=heikin(d)[1])
def s_turtle20(d): return sig_don(d,20,10)
def s_turtle55(d): return sig_don(d,55,20)
def s_darvas(d,n=5):
    # kutu: n günlük tepe + n gün aşılmadıysa üst; dip benzer. Üst kırılım al, alt kırılım sat.
    h=d.High.values; l=d.Low.values; c=d.Close.values; top=np.nan; bot=np.nan; pos=np.zeros(len(c),int); ct=0; cand=None
    for i in range(n,len(c)):
        hh=h[i-n:i].max()
        if h[i-n]==hh and h[i-n]>=h[i-n+1:i+1].max(): cand=h[i-n]; bt=l[i-n:i+1].min(); top,bot=cand,bt
        pos[i]=pos[i-1]
        if not np.isnan(top) and c[i]>top and pos[i-1]==0: pos[i]=1
        if not np.isnan(bot) and c[i]<bot: pos[i]=0
    return pd.Series(pos,index=d.index)
def s_ichimoku(d):
    tk=(d.High.rolling(9).max()+d.Low.rolling(9).min())/2; kj=(d.High.rolling(26).max()+d.Low.rolling(26).min())/2
    sa=((tk+kj)/2).shift(26); sb=((d.High.rolling(52).max()+d.Low.rolling(52).min())/2).shift(26)
    top=pd.concat([sa,sb],axis=1).max(axis=1)
    return state(cross_up(tk,kj)&(d.Close>top), cross_dn(tk,kj)|(d.Close<pd.concat([sa,sb],axis=1).min(axis=1)), d.index)
def s_qqe(d,n=14,sf=5,q=4.236):
    r=ema(rsi(d.Close,n),sf); dar=ema(ema((r-r.shift()).abs(),2*n-1),2*n-1)*q
    rv=r.values; dv=dar.values; tl=np.zeros(len(rv)); tl[:]=np.nan; t=rv[0] if not np.isnan(rv[0]) else 50
    out=[]
    for i in range(len(rv)):
        if np.isnan(rv[i]) or np.isnan(dv[i]): out.append(np.nan); continue
        up=rv[i]-dv[i]; dn=rv[i]+dv[i]; prev=out[-1] if out and not np.isnan(out[-1]) else rv[i]
        pr=rv[i-1]
        if pr>prev and rv[i]>prev: t=max(prev,up)
        elif pr<prev and rv[i]<prev: t=min(prev,dn)
        elif rv[i]>prev: t=up
        else: t=dn
        out.append(t)
    tl=pd.Series(out,index=d.index)
    return state(cross_up(r,tl),cross_dn(r,tl),d.index)
def s_macd(d):
    m=ema(d.Close,12)-ema(d.Close,26); s=ema(m,9); return (m>s).astype(int)
def s_psar(d,af0=0.02,afm=0.2):
    h=d.High.values;l=d.Low.values; n=len(h); ps=np.zeros(n); up=True; ep=h[0]; af=af0; ps[0]=l[0]; pos=np.zeros(n,int)
    for i in range(1,n):
        ps[i]=ps[i-1]+af*(ep-ps[i-1])
        if up:
            ps[i]=min(ps[i],l[i-1],l[i-2] if i>1 else l[i-1])
            if l[i]<ps[i]: up=False; ps[i]=ep; ep=l[i]; af=af0
            elif h[i]>ep: ep=h[i]; af=min(af+af0,afm)
        else:
            ps[i]=max(ps[i],h[i-1],h[i-2] if i>1 else h[i-1])
            if h[i]>ps[i]: up=True; ps[i]=ep; ep=h[i]; af=af0
            elif l[i]<ep: ep=l[i]; af=min(af+af0,afm)
        pos[i]=int(up)
    return pd.Series(pos,index=d.index)
def adx(d,n=14):
    up=d.High.diff(); dn=-d.Low.diff()
    pdm=pd.Series(np.where((up>dn)&(up>0),up,0.0),index=d.index); ndm=pd.Series(np.where((dn>up)&(dn>0),dn,0.0),index=d.index)
    a=atr(d,n); pdi=100*pdm.ewm(alpha=1/n,adjust=False).mean()/a; ndi=100*ndm.ewm(alpha=1/n,adjust=False).mean()/a
    dx=100*(pdi-ndi).abs()/(pdi+ndi); return dx.ewm(alpha=1/n,adjust=False).mean()
def s_sma_side(d): return ((d.Close>sma(d.Close,50))&(adx(d)>20)).astype(int)
def s_ha(d):
    o,c=heikin(d); g=(c>o); gp=g.shift(fill_value=False).astype(bool); return state(g&gp,(~g)&(~gp),d.index)
def s_tke(d,n=14):
    c,h,l,v=d.Close,d.High,d.Low,d.Volume
    mom=c/c.shift(n)*100; tp=(h+l+c)/3; cci=(tp-sma(tp,n))/(0.015*tp.rolling(n).apply(lambda x: np.mean(np.abs(x-x.mean())),raw=True))
    r=rsi(c,n); wr=(h.rolling(n).max()-c)/(h.rolling(n).max()-l.rolling(n).min())*-100
    st=(c-l.rolling(n).min())/(h.rolling(n).max()-l.rolling(n).min())*100
    bp=c-pd.concat([l,c.shift()],axis=1).min(axis=1); tr=pd.concat([h,c.shift()],axis=1).max(axis=1)-pd.concat([l,c.shift()],axis=1).min(axis=1)
    uo=100*(4*bp.rolling(7).sum()/tr.rolling(7).sum()+2*bp.rolling(14).sum()/tr.rolling(14).sum()+bp.rolling(28).sum()/tr.rolling(28).sum())/7
    rmf=tp*v; pf=rmf.where(tp>tp.shift(),0).rolling(n).sum(); nf=rmf.where(tp<tp.shift(),0).rolling(n).sum(); mfi=100-100/(1+pf/nf)
    t=(mom+cci+r+wr+st+uo+mfi)/7; e=ema(t,5)
    return state(cross_up(t,e)&(t<20+10), cross_dn(t,e)&(t>80-10), d.index)
def run_pacal(d,start,end,lim=0.05):
    """RSI 30'u yukarı kestikçe 1 birim al; ort. maliyetin %5 üstünde hepsini sat. Getiri: kullanılan azami sermayeye göre."""
    r=rsi(d.Close); x=cross_up(r,pd.Series(30,index=d.index)).shift(1).fillna(False)
    m=(d.index>=start)&(d.index<end); dd=d[m]; x=x[m].values; o=dd.Open.values; hi=dd.High.values
    units=[]; pnl=0; maxu=0; trades=0
    for i in range(len(dd)):
        if units:
            avg=np.mean(units)
            if hi[i]>=avg*(1+lim):
                px=max(o[i],avg*(1+lim)); pnl+=sum(px*(1-COST)/u/(1+COST)-1 for u in units); trades+=1; units=[]
        if x[i]: units.append(o[i]); maxu=max(maxu,len(units))
    if units: pnl+=sum(dd.Close.values[-1]*(1-COST)/u/(1+COST)-1 for u in units)
    return trades, pnl/max(maxu,1), maxu
STRAT={"SuperTrend (10,3)":s_supertrend,"UT Bot (1,10)":lambda d:utbot(d),"UT Bot Heikin Ashi":s_utbot_ha,
 "Turtle 20/10":s_turtle20,"Turtle 55/20":s_turtle55,"Darvas Box":s_darvas,"Ichimoku":s_ichimoku,"QQE (14,5,4.236)":s_qqe,
 "MACD (12,26,9)":s_macd,"Parabolic SAR":s_psar,"SMA50 + ADX>20 yatay filtre":s_sma_side,"Heikin Ashi renk":s_ha,"TKE":s_tke}

import sys
P={"2019-26":("2019-01-01","2027-01-01"),"2022-26":("2022-04-01","2027-01-01"),"2025-26":("2025-01-01","2027-01-01")}
rows=[]
for name,fn in STRAT.items():
    S={t:fn(D[t]) for t in T}
    row={"strateji":name}
    for k,(a,b) in P.items():
        r=[run(D[t],S[t],a,b) for t in T]; bhv=[bh(D[t],a,b) for t in T]
        row[k+" medyan %"]=np.median([x[1] for x in r])*100; row[k+" işlem"]=np.median([x[0] for x in r])
        row[k+" BH geçen"]=int(sum(x[1]>y for x,y in zip(r,bhv)))
    rows.append(row); print(name,flush=True)
row={"strateji":"Paçal RSI30 / +%5 (paçal örneği)"}
for k,(a,b) in P.items():
    r=[run_pacal(D[t],a,b) for t in T]; bhv=[bh(D[t],a,b) for t in T]
    row[k+" medyan %"]=np.median([x[1] for x in r])*100; row[k+" işlem"]=np.median([x[0] for x in r]); row[k+" BH geçen"]=int(sum(x[1]>y for x,y in zip(r,bhv)))
rows.append(row)
row={"strateji":"Alıp tut (karşılaştırma)"}
for k,(a,b) in P.items(): row[k+" medyan %"]=np.median([bh(D[t],a,b) for t in T])*100; row[k+" işlem"]=1; row[k+" BH geçen"]=np.nan
rows.append(row)
R=pd.DataFrame(rows); pd.set_option("display.width",250); print(R.round(1).to_string()); R.to_csv("am_sonuc.csv",index=False)
for k,(a,b) in P.items(): print(k,"USDTRY çarpanı",round(usdchg(a,b),2))

def tke_val(d,n=14):
    c,h,l,v=d.Close,d.High,d.Low,d.Volume
    mom=c/c.shift(n)*100; tp=(h+l+c)/3; cci=(tp-sma(tp,n))/(0.015*tp.rolling(n).apply(lambda x: np.mean(np.abs(x-x.mean())),raw=True))
    r=rsi(c,n); wr=(h.rolling(n).max()-c)/(h.rolling(n).max()-l.rolling(n).min())*-100
    st=(c-l.rolling(n).min())/(h.rolling(n).max()-l.rolling(n).min())*100
    bp=c-pd.concat([l,c.shift()],axis=1).min(axis=1); tr=pd.concat([h,c.shift()],axis=1).max(axis=1)-pd.concat([l,c.shift()],axis=1).min(axis=1)
    uo=100*(4*bp.rolling(7).sum()/tr.rolling(7).sum()+2*bp.rolling(14).sum()/tr.rolling(14).sum()+bp.rolling(28).sum()/tr.rolling(28).sum())/7
    rmf=tp*v; pf=rmf.where(tp>tp.shift(),0).rolling(n).sum(); nf=rmf.where(tp<tp.shift(),0).rolling(n).sum(); mfi=100-100/(1+pf/nf)
    return (mom+cci+r+wr+st+uo+mfi)/7
TV={(t,n):tke_val(D[t],n) for t in T for n in (10,14,20)}
def sg(t,n,lo,hi):
    x=TV[(t,n)]; e=ema(x,5); return state(cross_up(x,e)&(x<lo),cross_dn(x,e)&(x>hi),D[t].index)
rows=[]
for n in (10,14,20):
  for lo,hi in ((20,80),(30,70),(40,60),(25,75)):
    S={t:sg(t,n,lo,hi) for t in T}; row={"n":n,"bant":f"{lo}/{hi}"}
    for y in ("2019","2020","2021","2022","2023","2024","2025","2026"):
        a,b=f"{y}-01-01",f"{int(y)+1}-01-01"
        TT=[t for t in T if ((D[t].index>=a)&(D[t].index<b)).sum()>100]; r=[run(D[t],S[t],a,b)[1] for t in TT]; bb=[bh(D[t],a,b) for t in TT]
        row[y]=round(np.median(r)*100-np.median(bb)*100,1)
    rows.append(row)
R=pd.DataFrame(rows); print("Yıllık medyan getiri FARKI (TKE - alıp tut), puan"); print(R.to_string())
print("Yıl bazında TKE'nin alıp tutmayı geçtiği yıl sayısı (8 yılda):"); print((R.iloc[:,2:]>0).sum(axis=1).tolist())
