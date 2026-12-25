import pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
o,h,l,c,v,F,cond,jump=pd.read_pickle('adj.pkl'); raw=pd.read_pickle('d.pkl')['Close'][c.columns]; k=(c/raw)
S=pd.read_pickle('saat.pkl'); cols=[x for x in c.columns if x in S['Close'].columns]; days=[d for d in c.index if pd.Timestamp('2025-01-20')<=d<=pd.Timestamp('2026-12-24')]
o,h,l,c,v,k=[x[cols] for x in (o,h,l,c,v,k)]; jump=jump[cols]; tm=['09:30','10:30','11:30','12:30','13:30','14:30','15:30','16:30','17:30']; hh=S.index.strftime('%H:%M'); dd=S.index.tz_localize(None).normalize()
def cube(f):
    x=S[f][cols]; out=np.full((len(days),9,len(cols)),np.nan,'float64')
    for j,t in enumerate(tm):
        y=x[hh==t]; y.index=dd[hh==t]; out[:,j]=y[~y.index.duplicated()].reindex(days).values
    return out
K=k.loc[days].values[:,None,:]; HO,HH,HL,HC=[cube(f)*K for f in ('Open','High','Low','Close')]; HV=np.nan_to_num(cube('Volume'))/K; HV[:,0]=0
al=c.index; ix=[al.get_loc(d) for d in days]; g=lambda x,s=0:x.shift(-s).values[ix]
PC=g(c,-1); H3=g(h.rolling(3).max().shift()); EM=g(c.ewm(span=20,adjust=False).mean().shift()); NO,NC,NH,NL=g(o,1),g(c,1),g(h,1),g(l,1); TL=g((c*v).rolling(20).mean().shift())
bad=(jump.rolling(4).max().shift(-2).fillna(1)>0).values[ix]; CV=np.cumsum(HV,axis=1); PV=np.vstack([np.full((1,len(cols)),np.nan),CV[:-1,-1]]); DH=np.fmax.accumulate(HH,axis=1); D=np.array(days); mid=len(days)//2
ON=(NO/g(c)-1); base_on=np.nanmean(np.where(bad|(TL<5e6),np.nan,ON),axis=1)
def rep(ad,R,w=None,cost=.004):
    m=~np.isnan(R); r=R[m]; di=np.where(m)[0]; 
    if len(r)<40: print(f'{ad:44s} n={len(r)} az'); return
    s=r-cost; dm=pd.Series(s).groupby(di).mean(); a,b=s[di<mid],s[di>=mid]; print(f'{ad:44s} n={len(r):5d} net ort {100*s.mean():+.2f} medyan {100*np.median(s):+.2f} kaz %{100*(s>0).mean():.0f} | 1.yarı {100*a.mean():+.2f} 2.yarı {100*b.mean():+.2f} | t {dm.mean()/dm.std()*len(dm)**.5:+.1f} | en iyi %1 hariç {100*np.sort(s)[:int(len(s)*.99)].mean():+.2f} | en kötü %5 {100*np.quantile(s,.05):+.1f}')
def entry(j): e=HO[:,j+1].copy() if j<8 else np.nan; return np.where(np.isnan(e),HC[:,j],e)
def trig(j,vk,lo,hi,near):
    P=HC[:,j]; G=P/PC-1; return (P>H3)&(P>EM)&(CV[:,j]>=vk*PV)&(G>=lo)&(G<=hi)&(P>=near*DH[:,j])&(TL>=5e6)&~bad
if __name__=='__main__':
    print('gün',len(days),'ortak gece getirisi (tüm hisseler) %+.2f'%(100*np.nanmean(base_on)))
    d=(g(c)>=g(h)*.9995)&(g(c)>H3)&(g(v)>=2.3*g(v,-1))&(g(c)>g(c.ewm(span=20,adjust=False).mean()))&(g(c)>PC)&(TL>=2e6)&~bad; gn=g(c)/PC-1
    print('--- referans: kapanıştan al, açılışta sat'); rep('tavanda kapanan (alınamaz)',np.where(d&(gn>=.093),ON,np.nan)); rep('tavan altında zirveden kapanan',np.where(d&(gn<.093),ON,np.nan))
    print('--- A gün içi ilk kırılım, sonraki barın açılışından al')
    for vk in (1,1.5,2.3):
        for hi in (.06,.085):
            R={x:np.full(PC.shape,np.nan) for x in ('açılış','ertesi kapanış','aynı gün kapanış')}; done=np.zeros(PC.shape,bool); f=0
            for j in range(1,8):
                t=trig(j,vk,0,1,.98)&~done; done|=t; e=entry(j); ok=t&(HC[:,j]/PC-1<=hi)&(e/PC-1<=.092); 
                for x,y in (('açılış',NO),('ertesi kapanış',NC),('aynı gün kapanış',g(c))): R[x]=np.where(ok,y/e-1,R[x])
            for x in R: rep(f'A hacim {vk}x, alışta en çok +%{100*hi:.0f}, çıkış {x}',R[x])
    print('--- B 17:30, henüz tavanda değil')
    for lo,hi in ((.02,.05),(.05,.085),(.02,.085)):
        for vk in (1.5,2.3): e=entry(7); t=trig(7,vk,lo,hi,.985)&(e/PC-1<=.092); rep(f'B %{100*lo:.0f}-{100*hi:.0f} hacim {vk}x -> ertesi açılış',np.where(t,NO/e-1,np.nan)); 
    e=entry(7); t=trig(7,2.3,.05,.085,.985)&(e/PC-1<=.092); print('B alınanların tavanda kapanma oranı %.0f%%'%(100*np.nanmean(gc_>=.093) if (gc_:=gn[t]).size else 0))
    print('--- C sabah listesi (kapanış taraması), ertesi gün'); Cc=g(c); gap=NO/Cc-1; lim=gap<.095
    rep('C0 açılıştan al, kapanışta sat',np.where(d&lim,NC/NO-1,np.nan))
    for q in (0,-.02,-.04): lv=Cc*(1+q); en=np.minimum(NO,lv); f=d&(NL<=lv); rep(f'C1 dünkü kapanış %{100*q:+.0f} emri, kapanışta sat',np.where(f,NC/en-1,np.nan)); rep(f'   aynı emir, 1 gün sonra açılışta sat',np.where(f,g(o,2)/en-1,np.nan))
    n1=np.vstack([HH[1:,0],np.full((1,len(cols)),np.nan)]); rest=np.vstack([np.nanmax(HH[1:,1:],axis=1),np.full((1,len(cols)),np.nan)]); f=d&(rest>n1)&(n1/Cc-1<.09); rep('C2 ilk saat zirvesi kırılınca al, kapanışta sat',np.where(f,NC/(n1*1.002)-1,np.nan)); rep('   aynı, 1 gün sonra açılışta sat',np.where(f,g(o,2)/(n1*1.002)-1,np.nan))
    for a,b in ((-.2,0),(0,.02),(.02,.05),(.05,.095)): rep(f'C3 açılış boşluğu %{100*max(a,-.1):.0f}..{100*b:.0f}: açılıştan kapanışa',np.where(d&(gap>=a)&(gap<b),NC/NO-1,np.nan))
