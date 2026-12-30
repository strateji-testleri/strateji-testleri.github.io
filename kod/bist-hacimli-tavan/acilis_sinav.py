"""acilis.py'de bulunan 'açılış boşluğu <= %1 ise al, +%3 satış emri, yoksa gün sonu' kuralının 2018 - 2024-01 günlük veriyle sınavı."""
import os,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
D=os.path.dirname(os.path.abspath(__file__)); d=pd.read_pickle(D+'/../bist-alsat/g.pkl'); O,H,L,C,V=[d[k] for k in('Open','High','Low','Close','Volume')]; C=C.where(C>0); O=O.where((O>0)&(O<=H*1.0001)&(O>=L*.9999)); r=C/C.shift()
m=(r>=1.09)&(r<=1.11)&(C>=H*.9995)&(C>H.rolling(3).max().shift())&(C>C.ewm(span=20,adjust=False).mean())&(V>=2.3*V.shift())&(C*V>=5.3e6)&(C.notna().cumsum()>=20); M=m.shift(1,fill_value=False); b=100*(O/C.shift()-1); M&=(b.abs()<9.5)&(r.sub(1).abs()<.115)
R=[]
for p,(x,y) in {'2018-20':('2018','2020'),'2021-24/1':('2021','2024-01-31'),'2024/2-26':('2024-02-01','2026')}.items():
    for ad,w in(('<=+1',b<=1),('+1..3',(b>1)&(b<=3)),('>3',b>3)):
        z=[p,ad]
        for tp in(.02,.03,.05,9):
            g=(100*(C/O-1)).where(H<O*(1+tp),100*tp)-.2; g=g.where(M&w).loc[x:y]; v=g.values[np.isfinite(g.values)]; G=g.mean(axis=1).dropna(); z+=[f'{v.mean():+.2f} (kâr %{100*(v>0).mean():.0f}, t {G.mean()/G.std()*len(G)**.5:+.1f})']
        R.append(z[:2]+[len(v)]+z[2:])
print(pd.DataFrame(R,columns=['dönem','boşluk','n','+%2','+%3','+%5','gün sonu']).to_string(index=False))
