"""Fazlaları gerçeklerden ayıran özellik araması. 15 Haziran 2026 (6 gerçek, 9 fazla) keşif günü; diğer günler doğrulama."""
import os,ast,warnings,numpy as np,pandas as pd,yfinance as yf; warnings.filterwarnings('ignore')
D=os.path.dirname(os.path.abspath(__file__)); K=pd.read_csv(D+'/hisseler.csv',index_col=0).lot
L=[ast.literal_eval(n.value) for n in ast.walk(ast.parse(open(D+'/fazla.py').read())) if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='L'][0]
L.update({'2026-07-31':'AKHAN ANHYT DUNYH','2026-07-27':'KARTN PASEU RYSAS','2026-07-17':'ULUSE','2026-07-10':'CATES','2026-07-03':'ICUGS','2026-06-16':'DITAS NETAS PSGYO','2026-06-15':'SKTAS DAGI SELEC BASGZ TRGYO DNISI'})
d=yf.download(list(K.index),period='2y',auto_adjust=False,progress=False,threads=8); O,C,H,Lw,V=[d[k] for k in('Open','Close','High','Low','Volume')]
r=C/C.shift(); k=r.where((r<.885)|(r>1.115),1.).fillna(1.)[::-1].cumprod()[::-1].shift(-1).fillna(1.); O,C,H,Lw,V=O*k,C*k,H*k,Lw*k,V/k
E=lambda n:C.ewm(span=n,adjust=False).mean(); S=lambda n:C.rolling(n).mean(); dl=C.diff(); up=dl.clip(lower=0); dn=-dl.clip(upper=0)
rsi=lambda n:100-100/(1+up.ewm(alpha=1/n,adjust=False).mean()/dn.ewm(alpha=1/n,adjust=False).mean()); macd=E(12)-E(26); sig=macd.ewm(span=9,adjust=False).mean()
tp=(H+Lw+C)/3; mf=tp*V; pos=mf.where(tp>tp.shift(),0).rolling(14).sum(); neg=mf.where(tp<tp.shift(),0).rolling(14).sum(); obv=(np.sign(dl)*V).fillna(0).cumsum()
F={'artis':100*(r-1),'hacimkat':V/V.shift(),'TL':C*V,'pd':C*K.reindex(C.columns),'fiyat':C,'devir':V/K.reindex(C.columns),'acilis_bosluk':O/C.shift()-1,'govde':C/O-1,'dip':Lw/C.shift()-1,'dunku_getiri':r.shift()-1,'macd':macd/C,'macd_sig':(macd-sig)/C,'macd_hist_degisim':((macd-sig)-(macd-sig).shift())/C,'mfi':100-100/(1+pos/neg),'obv20':(obv-obv.rolling(20).mean())/V.rolling(20).sum(),'boll':(C-S(20))/C.rolling(20).std(),'vol20':r.rolling(20).std()}
for n in(5,10,20,50,100,200): F[f'EMA{n}']=C/E(n)-1; F[f'SMA{n}']=C/S(n)-1
for n in(5,10,20,60,120,250): F[f'zirve{n}']=C/H.rolling(n).max().shift()-1; F[f'dipten{n}']=C/Lw.rolling(n).min()-1; F[f'getiri{n}']=C/C.shift(n)-1
for n in(5,10,20,50): F[f'hacim_ort{n}']=V/V.rolling(n).mean().shift(); F[f'dun_hacim_ort{n}']=(V/V.rolling(n).mean()).shift()
for n in(7,14,21): F[f'rsi{n}']=rsi(n)
F['EMA5/20']=E(5)/E(20)-1; F['EMA20/50']=E(20)/E(50)-1; F['EMA50/200']=E(50)/E(200)-1; F['SMA50/200']=S(50)/S(200)-1
m=(r>1)&(r<=1.11)&(C>=H*.9995)&(C>H.rolling(3).max().shift())&(C>E(20))&(V>=2.3*V.shift())&(C*V>=5.3e6)&(C*K.reindex(C.columns)>=6e8)&(C.notna().cumsum()>=20)
R=[]
for g,s in L.items():
    if pd.Timestamp(g) not in C.index: continue
    a=m.loc[g]
    for h in a.index[a]: R.append(dict(gun=g,h=h[:-3],y=int(h[:-3] in s.split()),**{n:x.at[pd.Timestamp(g),h] for n,x in F.items()}))
R=pd.DataFrame(R); R.to_pickle(os.environ.get('CIKTI','/tmp/ayirt.pkl'))
def auc(q,f):
    q=q[['y',f]].replace([np.inf,-np.inf],np.nan).dropna(); p,n=q[q.y==1][f].values,q[q.y==0][f].values
    return np.nan if not len(p) or not len(n) else ((p[:,None]>n).mean()+.5*(p[:,None]==n).mean())
A=R[R.gun=='2026-06-15']; B=R[R.gun!='2026-06-15']; print('özellik',len(F),'| keşif',A.y.value_counts().to_dict(),'| diğer günler',B.y.value_counts().to_dict())
T=pd.DataFrame({'kesif':{f:auc(A,f) for f in F},'diger':{f:auc(B,f) for f in F}}); T['guc']=(T.kesif-.5).abs(); print(T.sort_values('guc',ascending=False).head(16).round(2).to_string())
rng=np.random.default_rng(0); mx=[]; 
for _ in range(300): q=A.copy(); q['y']=rng.permutation(q.y.values); mx.append(max(abs(auc(q,f)-.5) for f in F))
print('şansla beklenen en yüksek ayrım (medyan, %95):',np.round(.5+np.quantile(mx,[.5,.95]),2)); top=list(T.sort_values('guc',ascending=False).index[:6]); print(A.sort_values('y')[['h','y','TL','pd','fiyat','devir']+top].round(3).to_string()); print(B[B.y==0][['gun','h']+top].round(3).to_string())
