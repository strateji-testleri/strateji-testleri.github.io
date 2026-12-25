"""Kuralın verdiği hisseler: gerçekte listede olan (1) / olmayan (0) ayrımı. Kapanış tarihleriyle."""
import pandas as pd, numpy as np
L={'2026-12-24':'GENIL ISSEN LKMNH ONCSM ULUUN','2026-12-21':'EGEPO ORZAX OZYSR SMRTG VEYAS','2026-12-17':'ATATP ENJSA PKART PENGD','2026-12-15':'ANGEN HATSN YKSLN BANVT GOZDE NETGL RTALB','2026-12-14':'BEYAZ BTCIM EKOS IZENR KAYSE MERKO PCILT','2026-12-11':'DYOBY PAMEL','2026-12-09':'DOCO TURGG','2026-12-08':'','2026-12-07':'','2026-12-04':'INVES KTLEV PAMEL VERUS','2026-12-03':'KNFRT KRTEK POLHO ZERGY','2026-11-30':'BIENY BINHO MOPAS','2026-11-27':'KTLEV OTTO','2026-11-26':'HEKTS','2026-11-25':'AKENR KATMR','2026-11-24':'','2026-11-23':'IHLGM MCARD','2026-11-20':'','2026-12-18':'','2026-12-22':'','2026-12-23':'','2026-08-26':'TSGYO TGSAS','2026-08-13':'YAYLA AYDEM BOBET'}
d=pd.read_pickle('kod/bist-alsat/g.pkl'); C,H,Lo,V=[d[k] for k in('Close','High','Low','Volume')]; ix=C.index[C.notna().sum(axis=1)>400]; C,H,Lo,V=[x.loc[ix] for x in(C,H,Lo,V)]; lot=pd.read_csv('kod/bist-hacimli-tavan/hisseler.csv').set_index('symbol').lot.reindex(C.columns); hp=C.copy()
r=C/C.shift(); k=r.where((r<.885)|(r>1.115),1.).fillna(1.)[::-1].cumprod()[::-1].shift(-1).fillna(1.); C,H,Lo,V=C*k,H*k,Lo*k,V/k; e=lambda n:C.ewm(span=n,adjust=False,min_periods=n).mean(); dd=C.diff(); rs=100-100/(1+dd.clip(lower=0).ewm(alpha=1/14,adjust=False).mean()/(-dd.clip(upper=0)).ewm(alpha=1/14,adjust=False).mean()); E=C.ewm(span=20,adjust=False).mean(); a=C/C.shift()-1
K=(a>0)&(a<=.11)&(C>=H*.9995)&(C>H.rolling(3).max().shift())&(C>E)&(V>=2.3*V.shift())&(C*V>=5.3e6)&(hp*lot>=6e8); mac=C.ewm(span=12,adjust=False).mean()-C.ewm(span=26,adjust=False).mean()
F={'fiyat':hp,'art%':100*a,'hac/dün':V/V.shift(),'hac/20':V/V.rolling(20).mean().shift(),'hac/5':V/V.rolling(5).mean().shift(),'TLmn':C*V/1e6,'lot mn':V/1e6,'pd mr':hp*lot/1e9,'E5':100*(C/e(5)-1),'E20':100*(C/e(20)-1),'E50':100*(C/e(50)-1),'E100':100*(C/e(100)-1),'E200':100*(C/e(200)-1),'RSI':rs,'RSI dün':rs.shift(),'dün%':100*a.shift(),'g5':100*(C/C.shift(5)-1),'zirve20':100*(C/H.rolling(20).max().shift()-1),'zirve60':100*(C/H.rolling(60).max().shift()-1),'macd%':100*mac/C,'macd-sin%':100*(mac-mac.ewm(span=9,adjust=False).mean())/C,'dönüş%':100*V/lot,'bar':C.notna().cumsum()}
R=[]
for g,s in L.items():
    g=pd.Timestamp(g); s=s.split()
    for x in K.columns[K.loc[g]]: R.append([g.date(),x[:-3],int(x[:-3] in s)]+[F[f].loc[g,x] for f in F])
R=pd.DataFrame(R,columns=['gun','hisse','var']+list(F))
if __name__=='__main__':
    print('kuralın verdiği',len(R),'listede olan',R['var'].sum()); pd.set_option('display.width',260); print(R[R['var']==0].round(1).drop(columns=['art%','E5','RSI dün','dün%']).to_string(index=False)); Z=[]
    for f in F:
        q=R[['var',f]].dropna(); p,n=q[q['var']==1][f],q[q['var']==0][f]; auc=np.mean([(x>n).mean()+.5*(x==n).mean() for x in p]); best=max(((((p>=t).sum()+(n<t).sum())if y else((p<=t).sum()+(n>t).sum()),t,'>=' if y else '<=') for t in q[f] for y in(0,1))); Z.append((f,auc,p.min(),p.median(),p.max(),n.min(),n.median(),n.max(),best[0],best[2]+' %.2f'%best[1],((n<p.min())|(n>p.max())).sum()))
    print(pd.DataFrame(Z,columns='özellik auc var_min var_med var_max yok_min yok_med yok_max doğru eşik dışında_kalan_fazla'.split()).round(2).to_string(index=False)); print('toplam',len(R),'fazla',(R['var']==0).sum())
