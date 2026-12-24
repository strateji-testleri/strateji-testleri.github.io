"""MAG-7 V2 üzerine eklemeler: seçim 2014-2019, sınav 2020-2026. Orijinal bota dokunmaz.
Yıllık listeler: önceki yıl sonunda piyasa değerine göre en büyük 7 ABD şirketi (elle derlendi, yaklaşık)."""
import os, pickle, numpy as np, pandas as pd, yfinance as yf
H=os.path.dirname(os.path.abspath(__file__)); PK=os.path.join(H,'px.pkl')
PIT={2013:"AAPL XOM GOOGL MSFT BRK-B WMT GE",2014:"AAPL XOM GOOGL MSFT BRK-B GE JNJ",2015:"AAPL XOM MSFT BRK-B GOOGL JNJ WFC",
2016:"AAPL GOOGL MSFT BRK-B XOM AMZN META",2017:"AAPL GOOGL MSFT BRK-B XOM AMZN META",2018:"AAPL GOOGL MSFT AMZN META BRK-B JNJ",
2019:"MSFT AAPL AMZN GOOGL BRK-B META JNJ",2020:"AAPL MSFT GOOGL AMZN META BRK-B JPM",2021:"AAPL MSFT AMZN GOOGL TSLA META BRK-B",
2022:"AAPL MSFT GOOGL AMZN TSLA META NVDA",2023:"AAPL MSFT GOOGL AMZN BRK-B UNH JNJ",2024:"AAPL MSFT GOOGL AMZN NVDA META TSLA",
2025:"AAPL NVDA MSFT GOOGL AMZN META TSLA",2026:"NVDA AAPL GOOGL MSFT AMZN META AVGO"}
MAG="AAPL MSFT GOOGL AMZN NVDA META TSLA".split()
ALL=sorted(set(MAG)|{s for v in PIT.values() for s in v.split()})
if not os.path.exists(PK):
    d=yf.download(ALL+['SPY','QQQ','GLD','BIL'],start='2012-06-01',end='2026-12-25',auto_adjust=True,progress=False)['Close']
    d.dropna(subset=['SPY']).ffill().to_pickle(PK)
C=pd.read_pickle(PK); R=C.pct_change().fillna(0); S=C[ALL]; idx=C.index
ema=lambda n:S.ewm(span=n,adjust=False).mean()
e20,e50,s50=ema(20),ema(50),S.rolling(50).mean()
m=lambda n:S/S.shift(n)-1
v20=S.pct_change().rolling(20).std()*np.sqrt(252)
bull=(C.SPY>C.SPY.rolling(200).mean()).values
g=C.GLD; gold=((g>g.rolling(50).mean())&(g/g.shift(20)>1)).values
sc_o=(.4*m(20)+.4*m(60)+.2*m(120))/(v20+.05)
sc_l=((S.shift(20)/S.shift(250)-1)+m(120))/2/(v20+.05)      # uzun vade momentum
okb,oka=(S>e50).values,((S>e20)&(S>s50)&(m(20)>.03)).values
COLS=ALL+['SPY','QQQ','GLD','BIL']; J={c:i for i,c in enumerate(COLS)}; RM=R[COLS].values
def weights(uni='pit',top=1,hyst=0.,slices=3,score='kisa',idle='orj',tv=.55):
    sc=(sc_o if score=='kisa' else sc_l if score=='uzun' else (sc_o.rank(axis=1)+sc_l.rank(axis=1))).values
    W=np.zeros((len(idx),len(COLS))); held=[]
    V,E,P=v20.values,e20.values,S.values; masks={y:np.isin(ALL,PIT[y].split()) for y in PIT}; mm=np.isin(ALL,MAG)
    for t in range(260,len(idx)):
        u=mm if uni=='mag7' else masks[idx[t].year]
        ok=u&(okb[t] if bull[t] else oka[t])&~np.isnan(sc[t]); c=[i for i in np.argsort(-np.where(ok,sc[t],-9e9)) if ok[i]]
        if hyst and c:                                       # eldeki hisse, fark eşikten küçükse korunur
            keep=[h for h in held if ok[h]]; adj={i:sc[t][i]+(hyst if i in keep else 0) for i in c}; c=sorted(c,key=lambda i:-adj[i])
        pick=c[:top]; held=pick; tot=0
        for i in pick:
            w=min(1,tv/max(V[t][i],.05))/top*(.5 if P[t][i]<E[t][i] else 1); W[t,i]=w; tot+=w
        rem=1-tot
        if idle=='qqq' and bull[t] and rem>0: W[t,J['QQQ']]+=rem     # boğada boş nakit endekse
        elif gold[t]: x=min(.5,rem); W[t,J['GLD']]=x; W[t,J['BIL']]=rem-x
        else: W[t,J['BIL']]=rem
    return pd.DataFrame(W).rolling(slices).mean().values
def bt(W,cost=.0005,lag=1,thr=.01):
    cur=np.zeros(len(COLS)); cur[J['BIL']]=1; out=np.zeros(len(idx)); tr=np.zeros(len(idx))
    for t in range(265,len(idx)):
        tg=W[t-1-lag]; d=tg-cur; do=(abs(d)>=thr)|((tg<1e-9)&(cur>1e-9)); d=np.where(do,d,0)
        cur=cur+d; cur[J['BIL']]+=1-cur.sum()                 # küçük artık nakitte
        c=abs(d).sum()*cost; tr[t]=do.sum(); r=(cur*RM[t]).sum(); out[t]=r-c; cur=cur*(1+RM[t])/(1+r)
    return pd.Series(out,idx),pd.Series(tr,idx)
def st(r,a,b):
    r=r[a:b]; e=(1+r).cumprod(); return e.iloc[-1]**(252/len(r))-1,(e/e.cummax()-1).min(),r.mean()/r.std()*252**.5
TR,TE=('2014-01-01','2019-12-31'),('2020-01-01','2026-12-24')
VAR={'V2 (orijinal)':{},'A: ilk 2 hisse':dict(top=2),'B: ilk 3 hisse':dict(top=3),'C: lideri koru (0,25)':dict(hyst=.25),
'D: 5 dilim':dict(slices=5),'E: uzun vade momentum':dict(score='uzun'),'F: kısa+uzun karma':dict(score='karma'),
'G: boş nakit QQQ (boğada)':dict(idle='qqq')}
if __name__=='__main__':
    def row(n,r,t=None):
        a,b=st(r,*TR),st(r,*TE); print(f"{n:32s} 2014-19 {a[0]:+6.1%} dd {a[1]:4.0%} sh {a[2]:.2f} | 2020-26 {b[0]:+6.1%} dd {b[1]:4.0%} sh {b[2]:.2f}"+(f" | {t['2014':].sum()/13:.0f} emir/yıl" if t is not None else ''))
    for u in ['pit','mag7']:
        print('== evren',u)
        for n,k in VAR.items(): row(n,*bt(weights(uni=u,**k)))
    row('QQQ',R.QQQ); row('SPY',R.SPY)
    ew=pd.Series([R.iloc[t][PIT[idx[t].year].split()].mean() if idx[t].year in PIT else 0. for t in range(len(idx))],idx); row('PIT 7 eşit ağırlık',ew)
