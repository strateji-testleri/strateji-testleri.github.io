"""aksam.py'nin ana kuralı (zirvede, 2,3 kat, +%3..9): yıllar, maliyet ve portföy."""
import os,numpy as np,pandas as pd; ON=os.environ['ONBELLEK']; R=pd.read_pickle(ON+'/aksam.pkl'); q=R[(R.yer>=.995)&(R.hk>=2.3)&(R.g>=3)]
print('gün',q.gun.nunique(),q.gun.min().date(),q.gun.max().date(),'günde ort',round(len(q)/q.gun.nunique(),1)); Y=q.gun.dt.year.astype(str).where(q.gun<'2026-10-01','2026 son 3 ay')
print('dönem: n, kapanış->açılış net, 17:30->açılış net, isabet'); print(pd.DataFrame({y:[len(x),x.xk.mean()-.2,x.x30.mean()-.2,100*(x.xk>.2).mean()] for y,x in q.groupby(Y)}).T.round(2).to_string(header=False))
print('en kötü',q.xk.min().round(1),'| -%3 altı',(q.xk<-3).sum(),'| aynı günler sabah açılıştan akşama (grubun yaptığı)',round((((1+q.xgun/100)/(1+q.xk/100)-1)*100-.2).mean(),2))
for mal in(.1,.2,.4,.6):
    o=[]
    for yv in(3,5):
        e=1.;L=[]
        for g,x in q.sort_values('tl',ascending=False).groupby('gun'): x=x.head(yv); e*=1+(x.xk-mal).sum()/100/yv; L.append(e)
        L=np.array(L); yil=(q.gun.max()-q.gun.min()).days/365; o.append(f'{yv} pay: yıllık %{100*(e**(1/yil)-1):.0f} düşüş %{100*(L/np.maximum.accumulate(L)-1).min():.0f}')
    print('maliyet',mal,'işlem ort %.2f'%(q.xk.mean()-mal),*o)
