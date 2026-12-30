"""'Bekle-gör': taramadan N gün sonra kapanış hâlâ tarama kapanışının üstündeyse al, EMA20 altı kapanışta sat. Portföy: 10 eşit pay, tavanda alınamaz, tabanda satılamaz, tek yön maliyet %0,2, nakit faizsiz. Sinyal fazlaysa rastgele seçim (20 tohum)."""
import os,sys,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
D=os.path.dirname(os.path.abspath(__file__)); d=pd.read_pickle(D+'/../bist-alsat/g.pkl'); O,H,L,C,V=[d[k] for k in('Open','High','Low','Close','Volume')]; C=C.where(C>0)
r=C/C.shift(); k=r.where((r<.795)|(r>1.205),1.).fillna(1.)[::-1].cumprod()[::-1].shift(-1).fillna(1.); H,C,V=H*k,C*k,V/k; r=C/C.shift(); E=lambda n:C.ewm(span=n,adjust=False).mean()
taban=(r>1)&(r<=1.11)&(C>H.rolling(3).max().shift())&(C>E(20))&(C*V>=5.3e6)&(C.notna().cumsum()>=20)
m=taban&(C>=H*.9995)&(V>=2.3*V.shift()); TL=(C*V).rolling(20).median(); LQ=TL.rank(axis=1,ascending=False)<=200
MI=(1+(r-1).where(LQ).mean(axis=1).fillna(0)).cumprod(); up=(MI>MI.ewm(span=50).mean()).values; c=C.ffill().values; rr=r.values; I=C.index; son=len(I)
def sinyal(M,N):
    if N==0: return (M.shift(1,fill_value=False)&(r<1.09)).values      # beklemeden: ertesi kapanışta koşulsuz al
    return (M.shift(N,fill_value=False)&(C>C.shift(N))&(r<1.09)&(C>E(20))).values
def port(S,filtre,a,b,tohum,yuva=10,ema=20):
    e=E(ema).values; g=np.random.default_rng(tohum); nak=1.; P={}; eg=[]; T=[]
    for t in range(a,b):
        for j in list(P):
            if c[t,j]<e[t,j] and rr[t,j]>.905: x=P.pop(j); nak+=x[0]*c[t,j]*.998; T.append(c[t,j]*.998/(x[1]*1.002)-1)
        top=nak+sum(x[0]*c[t,j] for j,x in P.items())
        if up[t] or not filtre:
            ad=[j for j in np.flatnonzero(S[t]) if j not in P]; g.shuffle(ad)
            for j in ad[:yuva-len(P)]:
                p=min(nak,top/yuva)
                if p<top/yuva*.5: break
                P[j]=(p/(c[t,j]*1.002),c[t,j]); nak-=p
        eg.append(nak+sum(x[0]*c[t,j] for j,x in P.items()))
    q=np.array(eg); y=(b-a)/250; return [100*(q[-1]**(1/y)-1),100*(q/np.maximum.accumulate(q)-1).min(),len(T),100*np.mean(T),100*np.median(T),100*np.mean(np.array(T)>0),100*(np.mean(sorted(T)[:int(len(T)*.95)]))]
A=I.searchsorted(pd.Timestamp('2018-01-02')); B=I.searchsorted(pd.Timestamp('2023-01-01')); don={'2018-22':(A,B),'2023-26':(B,son)}
if __name__=='__main__':
    print('veri sonu',I[-1].date()); 
    for ad,(a,b) in don.items(): print(ad,'likit-200 ortalaması yıllık %+.0f'%(100*((MI.iloc[b-1]/MI.iloc[a])**(250/(b-a))-1)))
    is_=[('3 gün',m,3,20,10),('2 gün',m,2,20,10),('5 gün',m,5,20,10),('8 gün',m,8,20,10),('beklemeden',m,0,20,10),('3 gün, çıkış EMA50',m,3,50,10),('3 gün, 5 hisse',m,3,20,5),('3 gün, 20 hisse',m,3,20,20),('3 gün, likit200',m&LQ,3,20,10),('KONTROL: hacim/zirve şartsız',taban&~m,3,20,10)]
    R=[]
    for ad,M,N,em,yv in is_:
        S=sinyal(M,N)
        for f in(False,True):
            for dn,(a,b) in don.items(): z=np.array([port(S,f,a,b,s,yv,em) for s in range(6)]); R.append([ad,'filtreli' if f else 'filtresiz',dn,*z.mean(0),z[:,0].min(),z[:,0].max()])
    print(pd.DataFrame(R,columns=['kural','filtre','dönem','yıllık%','düşüş%','işlem','ort','medyan','isabet','en iyi %5 hariç ort','en kötü tohum','en iyi tohum']).round(1).to_string(index=False))
