import pickle, numpy as np, pandas as pd
P=pickle.load(open('px.pkl','rb'))
# --- PPF yaklaşık getirisi: TCMB politika faizinin ~%90'ı (yıllık ortalama, yaklaşık; 2026 varsayım)
PPF_RATE={2013:6.5,2014:9,2015:8.75,2016:8.3,2017:11.5,2018:17.5,2019:20,2020:10.5,2021:17.5,2022:12,2023:19,2024:49,2025:44,2026:38}
def ppf_series(idx,scale=0.9):
    return pd.Series([ (1+scale*PPF_RATE[d.year]/100)**(1/252)-1 for d in idx],idx)

def panel(syms,base):
    idx=P[base].index
    return pd.DataFrame({s:P[s].reindex(idx).ffill() for s in syms})

# ---------- MAG-7 V2 ----------
def mag7_weights(C):
    STOCKS=["AAPL","MSFT","GOOGL","AMZN","NVDA","META","TSLA"]
    spy=C.SPY; regime=spy>spy.rolling(200).mean()
    S=C[STOCKS]; e20=S.ewm(span=20,adjust=False).mean(); e50=S.ewm(span=50,adjust=False).mean(); s50=S.rolling(50).mean()
    m20=S/S.shift(20)-1; m60=S/S.shift(60)-1; m120=S/S.shift(120)-1
    v20=S.pct_change().rolling(20).std()*np.sqrt(252)
    sc=(0.4*m20+0.4*m60+0.2*m120)/(v20+0.05)
    okb=S>e50; oka=(S>e20)&(S>s50)&(m20>0.03)
    g=C.GLD; gtr=(g>g.rolling(50).mean())&(g/g.shift(20)-1>0)
    W=pd.DataFrame(0.0,index=C.index,columns=STOCKS+["GLD","BIL"])
    for t in range(200,len(C)):
        ok=okb.iloc[t] if regime.iloc[t] else oka.iloc[t]
        s=sc.iloc[t][ok.values].dropna()
        rem=1.0
        if len(s):
            p=s.idxmax(); w=min(1.0,0.55/max(v20.iloc[t][p],0.05))
            if S.iloc[t][p]<e20.iloc[t][p]: w*=0.5
            W.iloc[t,W.columns.get_loc(p)]=w; rem=max(0,1-w)
        if rem>1e-6:
            if gtr.iloc[t]: gw=min(.5,rem); W.iloc[t,W.columns.get_loc("GLD")]=gw; W.iloc[t,W.columns.get_loc("BIL")]=rem-gw
            else: W.iloc[t,W.columns.get_loc("BIL")]=rem
    W.iloc[:200]=np.nan
    return W

# ---------- MAG-10 ----------
def mag10_weights(C):
    U=["AAPL","MSFT","NVDA","AMZN","GOOGL","META","TSLA","AVGO","AMD","NFLX"]
    S=C[U]; r=S.pct_change(); parts=[]
    for lb in (20,60,120):
        mom=S/S.shift(lb)-1; vol=r.rolling(lb).std()*np.sqrt(252); parts.append(mom/vol)
    sc=sum(parts)/3
    W=pd.DataFrame(np.nan,index=C.index,columns=U+["BIL"])
    month=C.index.to_period('M'); first=np.r_[True,month[1:]!=month[:-1]]
    for t in range(130,len(C)):
        if not first[t]: continue
        s=sc.iloc[t].dropna().sort_values(ascending=False)
        picks=[k for k in s.index[:2] if s[k]>0]
        w=pd.Series(0.0,index=W.columns)
        if picks: w[picks]=1/len(picks)
        else: w["BIL"]=1
        W.iloc[t]=w.values
    return W   # NaN = hold (drift)

# ---------- BIST-7 V2 ----------
def bist7_weights(C, xu, altin):
    B=["THYAO.IS","ASELS.IS","TUPRS.IS","KCHOL.IS","AKBNK.IS","BIMAS.IS","FROTO.IS"]
    S=C[B]; e20=S.ewm(span=20).mean(); e50=S.ewm(span=50).mean(); s50=S.rolling(50).mean()
    x200=xu.rolling(200).mean(); ae50=altin.ewm(span=50).mean(); am20=altin.pct_change(20)
    m20=S.pct_change(20); m60=S.pct_change(60); m120=S.pct_change(120)
    v20=S.pct_change().rolling(20).std()*np.sqrt(252); sc=(0.4*m20+0.4*m60+0.2*m120)/(v20+0.05)
    W=pd.DataFrame(0.0,index=C.index,columns=B+["ALTIN","PPF"])
    for t in range(200,len(C)):
        bull=xu.iloc[t]>x200.iloc[t]
        el=(S.iloc[t]>e50.iloc[t]) if bull else ((S.iloc[t]>e20.iloc[t])&(S.iloc[t]>s50.iloc[t])&(m20.iloc[t]>0.03))
        v=sc.iloc[t][el.values].dropna(); ew=0
        if len(v):
            p=v.idxmax(); ew=min(1,0.35/max(v20.iloc[t][p],0.05))*(0.5 if S.iloc[t][p]<e20.iloc[t][p] else 1)
            W.iloc[t,W.columns.get_loc(p)]=ew
        rem=max(0,1-ew)
        if rem>0.01:
            if altin.iloc[t]>ae50.iloc[t] and am20.iloc[t]>0.01:
                aw=min(rem,.5); W.iloc[t,W.columns.get_loc("ALTIN")]=aw
                if rem-aw>0.01: W.iloc[t,W.columns.get_loc("PPF")]=rem-aw
            else: W.iloc[t,W.columns.get_loc("PPF")]=rem
    W.iloc[:200]=np.nan
    return W

def tranche3(W):
    return W.rolling(3).mean()   # 3 dilim: son 3 günün hedeflerinin ortalaması

def backtest(W, R, cost, lag=1, hold_drift=False):
    """W: t günü kapanışında hesaplanan hedef; t+lag kapanışında uygulanır. R: günlük getiriler."""
    W=W.shift(lag)
    idx=R.index; cols=W.columns; cur=np.zeros(len(cols)); eq=[1.0]; to_sum=0; rets=[]
    started=False
    for t in range(1,len(idx)):
        tgt=W.iloc[t-1].values  # pozisyon t-1 kapanışında kuruldu, t günü getirisi alınır
        if not started:
            if np.isnan(tgt).all(): rets.append(np.nan); continue
            started=True
        if not np.isnan(tgt).all():
            if not hold_drift or True:
                tgt=np.nan_to_num(tgt); to=np.abs(tgt-cur).sum(); cur=tgt.copy()
            c=to*cost; to_sum+=to
        else: c=0
        r=R.iloc[t].values; pr=(cur*r).sum()-c
        cur=cur*(1+r)/(1+(cur*r).sum()) if cur.sum()>0 else cur
        rets.append(pr)
    s=pd.Series(rets,idx[1:]).dropna()
    return s, to_sum
def stats(r):
    eq=(1+r).cumprod(); yrs=len(r)/252
    cagr=eq.iloc[-1]**(1/yrs)-1; dd=(eq/eq.cummax()-1).min(); vol=r.std()*np.sqrt(252)
    sh=(r.mean()*252)/vol if vol>0 else 0
    return dict(toplam=eq.iloc[-1]-1,yillik=cagr,maxdd=dd,vol=vol,sharpe=sh)
