"""İki aday kuralın günlük veriyle sınavı. Bulunduğu dönem 2024-02 sonrası; temiz sınav 2018 - 2024-01.
A: açılış <= dünkü kapanış ise açılışta al, kapanışta sat. B: listedeki hisse o gün +%6..+%9 kapatıyorsa kapanışta al, ertesi açılışta sat. Net: %0,2 maliyet."""
import os,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
D=os.path.dirname(os.path.abspath(__file__)); K=pd.read_csv(D+'/hisseler.csv',index_col=0).lot; d=pd.read_pickle(D+'/../bist-alsat/g.pkl'); O,H,L,C,V=[d[k] for k in('Open','High','Low','Close','Volume')]; C=C.where(C>0); O=O.where((O>0)&(O<=H*1.0001)&(O>=L*.9999))
r=C/C.shift(); m=(r>1)&(r<=1.11)&(C>=H*.9995)&(C>H.rolling(3).max().shift())&(C>C.ewm(span=20,adjust=False).mean())&(V>=2.3*V.shift())&(C*V>=5.3e6)&(C.notna().cumsum()>=20)
g=100*(r-1); bos=100*(O/C.shift()-1); ic=100*(C/O-1)-.2; ge=100*(O.shift(-1)/C-1)-.2; ge=ge.where((ge>-10.5)&(ge<10.5)); gk=100*(C.shift(-1)/C-1)-.2; gk=gk.where(gk.abs()<10.8); ic=ic.where((bos.abs()<10.5)&(ic.abs()<20.5)); M=m.shift(1,fill_value=False); lik=(C*V>=5.3e6)
print('Open=dünkü kapanış oranı (veri sağlığı) yıllık'); print((100*((O-C.shift()).abs()<1e-9).where(O.notna()).mean(axis=1).groupby(O.index.year).mean()).round(0).loc[2018:].to_dict())
def oz(M,X,a,b):
    x=X.where(M).loc[a:b]; G=x.mean(axis=1).dropna(); v=np.sort(x.values[np.isfinite(x.values)]); 
    return [len(v),v.mean(),np.median(v),100*(v>0).mean(),G.mean(),G.mean()/G.std()*len(G)**.5,v[:int(len(v)*.95)].mean()]
P={'2018-20':('2018','2020'),'2021-24/1':('2021','2024-01-31'),'2024/2-26':('2024-02-01','2026')}; R=[]
KR={'A boşluk<=-1':(M&(bos<=-1),ic),'A boşluk<=0':(M&(bos<=0),ic),'A 0-1':(M&(bos>0)&(bos<=1),ic),'A 1-3':(M&(bos>1)&(bos<=3),ic),'A 3-9.5':(M&(bos>3)&(bos<9.5),ic),
 'B +3..6':(M&(g>3)&(g<=6),ge),'B +6..9':(M&(g>6)&(g<9),ge),'B +5..9':(M&(g>5)&(g<9),ge),'B +7..9':(M&(g>7)&(g<9),ge),'B +6..9 ertesi KAPANIŞ':(M&(g>6)&(g<9),gk),'B +6..9 zirveye yakın':(M&(g>6)&(g<9)&(C>=H*.985),ge),
 'B kontrol: listede OLMAYAN +6..9':(~M&lik&(g>6)&(g<9),ge),'B kontrol: tüm hisseler':(lik&(g<9),ge),'LİSTE hacim+zirve, tavan değil, akşam al sabah sat':(m&(g<9),ge),'aynı, +3..9':(m&(g>3)&(g<9),ge),'aynı, +6..9':(m&(g>6)&(g<9),ge)}
for ad,(w,x) in KR.items():
    for p,(a,b) in P.items(): R.append([ad,p,*oz(w,x,a,b)])
print(pd.DataFrame(R,columns=['kural','dönem','n','ort','med','isabet','gün ort','t','en iyi%5siz']).round(2).to_string(index=False))
