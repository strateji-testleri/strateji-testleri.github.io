"""İkinci kırılım gününde hacim şartı işe yarıyor mu? Eşikler önceden seçildi."""
from portfoy import *
a20=V.rolling(20).mean().shift(); S=pd.DataFrame(S0,C.index,C.columns); PQ={'hacim şartı yok (şimdiki)':S,'hacim >= 20g ort':S&(V>=a20),'hacim >= 1,5x 20g ort':S&(V>=1.5*a20),'hacim >= dün':S&(V>=V.shift()),'hacim < 20g ort (sakin)':S&(V<a20),'ilk taramada hacim şartsız':None}
s2=(C>=H*.9995)&(r>0)&(C>hh(3))&(C>E20); PQ['ilk taramada hacim şartsız']=(s2.shift(3).rolling(13).max()>0)&(C>H.shift().rolling(15).max())&(r<.09)&LQ
def q(a): k,x=a; f=lambda i,j:np.median([sim(x.values,i0=i,i1=j,seed=s,hold=60,ex='ema',stop=0,N=20) for s in range(4)],axis=0); return k,f(i18,i23),f(i23,T)
if __name__=='__main__':
    print('20 parça: yıllık, düşüş, işlem/yıl, işlem net, kazanan, sharpe')
    with Pool(4) as p:
        for k,a,b in p.map(q,PQ.items()): print(f'{k:30s} 18-22',np.round(a,1),' 23-26',np.round(b,1))
