"""Akşam al, sabah sat: tarama 17:30'a kadar bilinen veriyle (saatlik mum) yapılır, alış o günün son fiyatı, satış ertesi açılış."""
import os,sys,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore'); ON=os.environ['ONBELLEK']; X=pd.read_pickle(ON+'/60m.pkl'); BT=pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../brut_takas.csv')); R=[]
for t,z in X.items():
    if len(z)<300: continue
    gn=z.index.normalize().tz_localize(None).values; o,h,l,c,v=[z[w].values.astype(float) for w in('Open','High','Low','Close','Volume')]; sa=(z.index.hour*60+z.index.minute).values
    b=np.r_[0,np.flatnonzero(gn[1:]!=gn[:-1])+1]; e=np.r_[b[1:],len(gn)]; n=len(b); er=sa<16*60+31      # 16:30 mumu 17:30'da kapanır
    dO=o[b]; dC=c[e-1]; dH=np.maximum.reduceat(h,b); dV=np.add.reduceat(v,b); vE=np.add.reduceat(v*er,b); hE=np.maximum.reduceat(np.where(er,h,0),b); cE=np.array([c[x:y][er[x:y]][-1] if er[x:y].any() else np.nan for x,y in zip(b,e)]); tl=np.add.reduceat(v*er*c,b); ed=pd.Series(dC).ewm(span=20,adjust=False).mean().values
    for i in range(25,n-1):
        p=dC[i-1]; g=cE[i]/p-1
        if not(0<g<.09) or cE[i]<hE[i]*.985 or cE[i]<=dH[i-3:i].max() or tl[i]<5.3e6 or vE[i]<1.5*dV[i-1] or cE[i]<=ed[i-1]: continue
        if (abs(dC[i-3:i+1]/dC[i-4:i]-1)>.115).any() or abs(dO[i+1]/dC[i]-1)>.105: continue
        R.append(dict(gun=pd.Timestamp(gn[b[i]]),t=t,g=100*g,kap=100*(dC[i]/p-1),yer=cE[i]/hE[i],hk=vE[i]/dV[i-1],tl=tl[i]/1e6,x30=100*(dO[i+1]/cE[i]-1),xk=100*(dO[i+1]/dC[i]-1),xk1=100*(c[b[i+1]]/dC[i]-1),xgun=100*(dC[i+1]/dC[i]-1)))
R=pd.DataFrame(R); R.to_pickle(ON+'/aksam.pkl'); bol=pd.Timestamp('2025-08-01'); pd.set_option('display.width',220)
def oz(x,k,mal):
    y=x[k]-mal; G=y.groupby(x.gun).mean(); a=np.sort(y.values); return dict(n=len(x),ort=y.mean(),med=y.median(),isabet=100*(y>0).mean(),t=G.mean()/G.std()*len(G)**.5,eniyi5siz=a[:int(len(a)*.95)].mean(),ilk=y[x.gun<bol].mean(),son=y[x.gun>=bol].mean())
W={'zirvede (>=%99,5), hacim 2,3 kat':R[(R.yer>=.995)&(R.hk>=2.3)],'+3..9':R[(R.yer>=.995)&(R.hk>=2.3)&(R.g>=3)],'+6..9':R[(R.yer>=.995)&(R.hk>=2.3)&(R.g>=6)],'zirveye %1,5, hacim 2,3':R[R.hk>=2.3],'zirvede, hacim 1,5':R[R.yer>=.995],'zirvede, hacim 4 kat':R[(R.yer>=.995)&(R.hk>=4)],'zirvede, 2,3 kat, 50mn+ TL':R[(R.yer>=.995)&(R.hk>=2.3)&(R.tl>=50)]}
for ad,k in(('KAPANIŞTA al, ertesi AÇILIŞTA sat','xk'),("17:30'da al, ertesi açılışta sat",'x30'),('kapanışta al, ertesi ilk saat sonunda sat','xk1'),('kapanışta al, ertesi kapanışta sat','xgun')):
    print('\n'+ad+' (maliyet %0,2)'); print(pd.DataFrame({w:oz(x,k,.2) for w,x in W.items()}).T.round(2).to_string())
