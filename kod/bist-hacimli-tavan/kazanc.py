"""Tarama listesinden kazanç: alış zamanı x tutma x hisse türü. Seçim 2018-22, sınav 2023-26. Getiriler aynı günlerde likit-200 ortalamasına göre fazla ve ham; maliyet toplam %0,4."""
import os,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
D=os.path.dirname(os.path.abspath(__file__)); K=pd.read_csv(D+'/hisseler.csv',index_col=0).lot
d=pd.read_pickle(D+'/../bist-alsat/g.pkl'); O,H,L,C,V=[d[k] for k in('Open','High','Low','Close','Volume')]; C=C.where(C>0)
r=C/C.shift(); k=r.where((r<.795)|(r>1.205),1.).fillna(1.)[::-1].cumprod()[::-1].shift(-1).fillna(1.); O,H,L,C,V=O*k,H*k,L*k,C*k,V/k; r=C/C.shift(); E=lambda n:C.ewm(span=n,adjust=False).mean()
m=(r>1)&(r<=1.11)&(C>=H*.9995)&(C>H.rolling(3).max().shift())&(C>E(20))&(V>=2.3*V.shift())&(C*V>=5.3e6)&(C.notna().cumsum()>=20)
TL=(C*V).rolling(20).median(); sira=TL.rank(axis=1,ascending=False); LQ=sira<=200; MI=(1+(r-1).where(LQ).mean(axis=1).fillna(0)).cumprod(); up=(MI>MI.ewm(span=50).mean()).values; mi=MI.values
o,h,l,c=[x.values for x in(O,H,L,C)]; e20=E(20).values; z60=H.rolling(60).max().shift().values; mom=(C.shift(5)/C.shift(130)-1).rank(axis=1,pct=True).values; sr=sira.values; rr=r.values; e50=E(50).values
I=C.index; yl=I.year.values; n=len(I); R=[]
for i,j in np.argwhere(m.values):
    if yl[i]<2018 or i+2>=n: continue
    s=c[i,j]; b=dict(i=i,yil=yl[i],tavan=rr[i,j]>=1.09,likit=sr[i,j]<=100,orta=sr[i,j]<=200,filtre=up[i],zirve=s>z60[i,j],guclu=mom[i,j]>.7,ust50=s>e50[i,j])
    al={}
    al['sabah açılış']=(i+1,o[i+1,j]) if o[i+1,j]<s*1.095 else None
    al['aynı gün kapanış']=(i,s) if rr[i,j]<1.09 else None                     # tavanda alınamaz
    al['ertesi kapanış']=(i+1,c[i+1,j]) if c[i+1,j]/s<1.095 else None
    for ad,ind in(('%3 aşağı emir, 5 gün',.03),('%6 aşağı emir, 5 gün',.06)):
        al[ad]=None
        for t in range(i+1,min(i+6,n)):
            if l[t,j]<=s*(1-ind): al[ad]=(t,min(o[t,j],s*(1-ind))); break
    if i+3<n and c[i+3,j]>s: al['3 gün sonra hâlâ üstündeyse']=(i+3,c[i+3,j])
    for ad,q in al.items():
        if not q or not q[1]>0: continue
        t,p=q
        for g in(1,3,5,10,20,40):
            if t+g<n and c[t+g,j]>0: R.append({**b,'alis':ad,'tut':g,'g':100*(c[t+g,j]/p-1)-.4,'f':100*(c[t+g,j]/p-mi[t+g]/mi[t])-.4})
        x=np.nan
        for u in range(t+1,min(t+61,n)):
            if c[u,j]>0 and c[u,j]<e20[u,j]: x=u; break
        else: x=min(t+60,n-1)
        if c[x,j]>0 and x>t: R.append({**b,'alis':ad,'tut':'EMA20','g':100*(c[x,j]/p-1)-.4,'f':100*(c[x,j]/p-mi[x]/mi[t])-.4})
R=pd.DataFrame(R); tur={'hepsi':R.yil>0,'likit100':R.likit,'likit200':R.orta,'filtre açık':R.filtre,'filtre kapalı':~R.filtre,'60g zirve':R.zirve,'güçlü 6ay':R.guclu,'tavan değil':~R.tavan,'likit200+filtre':R.orta&R.filtre,'likit200+zirve+filtre':R.orta&R.zirve&R.filtre,'likit200+güçlü+filtre':R.orta&R.guclu&R.filtre,'likit200+güçlü+zirve+filtre':R.orta&R.guclu&R.zirve&R.filtre}
def oz(q):
    a=q.groupby('i')[['g','f']].mean(); hf=a.groupby(a.index//5).mean(); return pd.Series(dict(n=len(q),ort=q.g.mean(),med=q.g.median(),art=100*(q.g>0).mean(),fazla=q.f.mean(),t=hf.f.mean()/hf.f.std()*len(hf)**.5 if len(hf)>5 else np.nan))
X=[]
for ad,w in tur.items():
    for (al,tu),q in R[w].groupby(['alis','tut']):
        a,b=oz(q[q.yil<=2022]),oz(q[q.yil>=2023]); X.append({'tür':ad,'alış':al,'tut':tu,**{k+'_e':v for k,v in a.items()},**{k+'_s':v for k,v in b.items()}})
X=pd.DataFrame(X); X.to_pickle(os.environ.get('CIK','/tmp/kaz.pkl')); print('deneme sayısı',len(X)); Y=X[(X.n_e>=150)]; pd.set_option('display.width',260)
S=['tür','alış','tut','n_e','ort_e','fazla_e','t_e','n_s','ort_s','med_s','art_s','fazla_s','t_s']; print('\n2018-22 t sırasına göre ilk 20'); print(Y.sort_values('t_e',ascending=False)[S].head(20).round(2).to_string(index=False))
print('\nHEPSİ türünde özet'); print(X[(X['tür']=='hepsi')][S].round(2).to_string(index=False)); print('\n2018-22 ile 2023-26 fazla sıralama uyumu',round(Y.fazla_e.corr(Y.fazla_s,method='spearman'),2))
