"""Vur-kaç, gün içi veriyle: sabah açılıştan al; +tp ya da -sl hangisi önce gelirse çık; hiçbiri gelmezse gün sonu. Aynı mumda ikisi varsa alt/üst sınır verilir."""
import os,sys,time,numpy as np,pandas as pd,yfinance as yf,warnings; warnings.filterwarnings('ignore')
D=os.path.dirname(os.path.abspath(__file__)); K=pd.read_csv(D+'/hisseler.csv',index_col=0).lot; ARA=sys.argv[1]; BAS=pd.Timestamp(sys.argv[2]); ON=os.environ['ONBELLEK']
d=pd.read_pickle(D+'/../bist-alsat/g.pkl'); C,H,V,O=[d[k] for k in('Close','High','Volume','Open')]; C=C.where(C>0); ham=C.copy()
r=C/C.shift(); k=r.where((r<.795)|(r>1.205),1.).fillna(1.)[::-1].cumprod()[::-1].shift(-1).fillna(1.); C,H,V=C*k,H*k,V/k; r=C/C.shift()
m=(r>1)&(r<=1.11)&(C>=H*.9995)&(C>H.rolling(3).max().shift())&(C>C.ewm(span=20,adjust=False).mean())&(V>=2.3*V.shift())&(C*V>=5.3e6)&(C.notna().cumsum()>=20)&(C*K.reindex(C.columns)>=6e8)
BT=pd.read_csv(D+'/../brut_takas.csv'); s=[(i,j) for i,j in np.argwhere(m.values) if C.index[i]>=BAS and i+1<len(C)]
s=[(i,j) for i,j in s if not any(q.hisse+'.IS'==C.columns[j] and q.baslangic<=str(C.index[i+1].date())<=q.bitis for q in BT.itertuples())]
T=sorted({C.columns[j] for i,j in s}); P=f'{ON}/{ARA}.pkl'
if not os.path.exists(P):
    o=[]
    for a in range(0,len(T),60):
        x=yf.download(T[a:a+60],interval=ARA,start=str(BAS.date()),auto_adjust=False,progress=False,threads=6); o.append(x); time.sleep(1)
    pd.concat(o,axis=1).to_pickle(P)
x=pd.read_pickle(P); x.index=x.index.tz_convert('Europe/Istanbul') if x.index.tz else x.index; gn=pd.Series(x.index.normalize().tz_localize(None),x.index); yer={g:np.flatnonzero(gn.values==g) for g in gn.unique()}
oo,hh,ll,cc=[x[k] for k in('Open','High','Low','Close')]; B=[]
for i,j in s:
    t=C.columns[j]; g=C.index[i+1]; ix=yer.get(np.datetime64(g)) if yer.get(np.datetime64(g)) is not None else yer.get(pd.Timestamp(g))
    if ix is None or t not in oo: continue
    q=pd.DataFrame({'o':oo[t].iloc[ix],'h':hh[t].iloc[ix],'l':ll[t].iloc[ix],'c':cc[t].iloc[ix]}).dropna()
    if len(q)<4: continue
    a=q.o.iloc[0]; ref=ham.iat[i,j]
    if not(ref*.88<a<ref*1.095): continue   # tavandan açılan alınamaz, bölünme günü atlanır
    B.append((g,t,a,q))
def cik(a,q,tp,sl,iyi):
    for n,(o,h,l,c) in enumerate(q.values):
        if n and o>=a*(1+tp): return 100*(o/a-1)
        if n and sl and o<=a*(1-sl): return 100*(o/a-1)
        u=h>=a*(1+tp)*(1-1e-9); z=sl and l<=a*(1-sl)*(1+1e-9)
        if u and z: return 100*tp if iyi else -100*sl
        if u: return 100*tp
        if z: return -100*sl
    return 100*(q.c.iloc[-1]/a-1)
print(ARA,'işlem',len(B),'gün',len({b[0] for b in B}),'|',min(b[0] for b in B).date(),max(b[0] for b in B).date()); R=[]
for tp,sl in((.01,0),(.01,.01),(.02,.01),(.02,0),(.02,.02),(.03,.01),(.05,.02),(9,0)):
    e=pd.DataFrame([(g,cik(a,q,tp,sl,0),cik(a,q,tp,sl,1)) for g,t,a,q in B],columns=['g','k','i']); o=(e.k+e.i)/2; G=o.groupby(e.g).mean()
    R.append((f'%{100*tp:.0f}' if tp<9 else 'yok (gün sonu)',f'%{100*sl:.0f}' if sl else 'yok',100*((e.k>=99.9*tp).mean()+(e.i>=99.9*tp).mean())/2,100*(e.k!=e.i).mean(),e.k.mean(),e.i.mean(),o.mean(),o.mean()-.2,G.mean(),G.mean()/G.std()*len(G)**.5))
print(pd.DataFrame(R,columns=['kâr al','stop','hedef %','belirsiz %','kötümser','iyimser','orta','kaymalı(-0.2)','gün ort','t']).round(2).to_string(index=False))
