"""V2'nin ayarlarını rastgele ±%30 oynat (200 deneme): sonuç ayara mı bağlı? Ayrıca skorun yerine rastgele seçim."""
import numpy as np, pandas as pd, arastirma as A
rng=np.random.default_rng(0); S=A.S; P=('2014-01-01','2026-12-24'); o=dict(sc=A.sc_o,e20=A.e20,okb=A.okb,oka=A.oka,bull=A.bull)
def run(**k):
    r=A.bt(A.weights(**k))[0]; return A.st(r,*P)+A.st(r,*A.TR)[:1]+A.st(r,*A.TE)[:1]
b=run(); q=A.st(A.R.QQQ,*P); out=[]
j=lambda x:max(2,int(round(x*rng.uniform(.7,1.3))))
for _ in range(200):
    a1,a2,a3=j(20),j(60),j(120); w=np.array([.4,.4,.2])*rng.uniform(.5,1.5,3); w/=w.sum()
    A.sc_o=(w[0]*A.m(a1)+w[1]*A.m(a2)+w[2]*A.m(a3))/(A.v20+.05); A.e20=A.ema(j(20)); e5=A.ema(j(50)); s5=S.rolling(j(50)).mean()
    A.okb=(S>e5).values; A.oka=((S>A.e20)&(S>s5)&(A.m(a1)>.03*rng.uniform(.5,1.5))).values; A.bull=(A.C.SPY>A.C.SPY.rolling(j(200)).mean()).values
    out.append(run(tv=.55*rng.uniform(.7,1.3)))
A.e20,A.okb,A.oka,A.bull=o['e20'],o['okb'],o['oka'],o['bull']
D=pd.DataFrame(out,columns=['yil','dd','sh','tr','te']); f=lambda c:' / '.join(f"{x:.3f}" for x in D[c].quantile([.05,.5,.95]))
print('V2',[round(x,3) for x in b],'QQQ',[round(x,3) for x in q])
for c in D: print(c,'%5/medyan/%95',f(c),'V2 yüzdelik',round((D[c]<b[list(D).index(c)]).mean(),2))
print("QQQ'yu geçen ayar payı",(D.yil>q[0]).mean(),'| Sharpe geçen',(D.sh>q[2]).mean(),"| dd<-35%",(D.dd<-.35).mean())
# seçim becerisi: skor yerine rastgele ama yavaş değişen sıralama (aynı filtreler, aynı risk ayarı)
R=[]
for _ in range(200):
    z=pd.DataFrame(rng.normal(size=S.shape),S.index,S.columns).ewm(span=20).mean(); A.sc_o=z; R.append(run())
R=pd.DataFrame(R,columns=D.columns); A.sc_o=o['sc']; print('rastgele seçim yıllık %5/med/%95',R.yil.quantile([.05,.5,.95]).round(3).tolist(),'V2 yüzdelik',(R.yil<b[0]).mean(),'| te med',round(R.te.median(),3),'V2 yüzdelik',(R.te<b[4]).mean(),'| tr V2 yüzdelik',(R.tr<b[3]).mean(),'| dd med',round(R.dd.median(),3))
