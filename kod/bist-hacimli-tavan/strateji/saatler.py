import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): from son30 import *
full=~np.isnan(HC[:,8]); print('emir saati (o anda tavanda olan hisseye tavandan emir) -> ertesi açılış satış, net')
for j,t in ((3,'13:30'),(5,'15:30'),(6,'16:30'),(7,'17:30')):
    x=base&full&(HC[:,j]>=LP*.9995); lw=np.nanmin(HL[:,j+1:],axis=1); B=x&(lw<LP*.9985); N=x&~B; A=pr[B]-.004; Q=pr[N]-.004; Q=Q[~np.isnan(Q)]; A=A[~np.isnan(A)]; w=lambda p:100*(A.sum()+p*Q.sum())/(len(A)+p*len(Q)); print(f'  {t} n={x.sum()} çözülme %{100*len(A)/x.sum():.0f} kesin dolan {100*A.mean():+.2f} çözülmeyen {100*Q.mean():+.2f} | dolma %5 {w(.05):+.2f} %10 {w(.1):+.2f} %20 {w(.2):+.2f} %50 {w(.5):+.2f}')
print('--- portföy: en fazla 5 pozisyon, her biri sermayenin %20si, kesin dolanlar öncelikli dolar, diğerleri p olasılıkla'); x=q&(sv>=1); rng=np.random.default_rng(0); hd=[i for i in range(len(days)) if full[i].sum()>50]; print('17:30 verisi olan gün',len(hd),D[hd[0]].date(),D[hd[-1]].date(),'günde aday',round(x[hd].sum()/len(hd),1))
for slip in (0,.01):
  for p in (0,.05,.1,.2,.4):
    out=[]
    for s in range(200):
        eq=1;pk=1;dd=0;n=0
        for i in hd:
            ii=np.where(x[i]&~np.isnan(pr[i]))[0]; b=br[i][ii]; fill=ii[b|(rng.random(len(ii))<p)]
            if len(fill)==0: continue
            fill=rng.permutation(fill); fill=np.concatenate([[k for k in fill if br[i][k]],[k for k in fill if not br[i][k]]]).astype(int)[:5]; n+=len(fill); eq*=1+.2*(pr[i][fill]-.004-slip).sum(); pk=max(pk,eq); dd=min(dd,eq/pk-1)
        out.append((eq-1,dd,n))
    a=np.array(out); print(f'  ek kayma %{100*slip:.0f}, dolma %{100*p:.0f}: toplam getiri medyan {100*np.median(a[:,0]):+.0f}% [%5 {100*np.quantile(a[:,0],.05):+.0f}] en büyük düşüş {100*np.median(a[:,1]):.0f}% işlem {np.median(a[:,2]):.0f}')
xu=pd.read_pickle('d.pkl')['Close']; f=np.where(x,pr-.004,np.nan); ym=pd.Series(np.nanmean(f,axis=1),D).dropna(); print('çeyreklik işlem ort % (hepsi dolsa):',(100*ym.groupby(ym.index.to_period('Q')).mean()).round(2).to_dict())
