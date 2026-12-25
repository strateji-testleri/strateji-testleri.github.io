from aile import *
mfv=((2*C-H-L)/(H-L).replace(0,np.nan)).fillna(0)*V; cmf=lambda n:mfv.rolling(n).sum()/V.rolling(n).sum(); obv=(np.sign(r.fillna(0))*V.fillna(0)).cumsum(); up_=V.where(r>0,0).rolling(40).sum()/V.where(r<0,0).rolling(40).sum()
FX={'fiyat':C,'gün%':100*r,'g20':100*(C/C.shift(20)-1),'g60':100*(C/C.shift(60)-1),'g120':100*(C/C.shift(120)-1),'1y zirveye':100*(C/H.rolling(250,min_periods=100).max()-1),'60g zirveye':100*(C/hh(60)-1),'EMA20':100*(C/E20-1),'EMA50':100*(C/E50-1),'EMA200':100*(C/E200-1),'60g bant':100*(H.rolling(60).max()/L.rolling(60).min()-1).shift(),'20g bant':100*(H.rolling(20).max()/L.rolling(20).min()-1).shift(),'hacim/20':V/V.rolling(20).mean().shift(),'hac20/hac100':V.rolling(20).mean()/V.rolling(100).mean(),'CMF20':cmf(20),'CMF60':cmf(60),'yukarı/aşağı hacim40':up_,'RSI14':rsi(14),'TL20 mn':lq/1e6,'tarama':scan.astype(float)}
def show(s,a,b): print(s); print(pd.DataFrame({k:x[s+'.IS'] for k,x in FX.items()}).loc[a:b].round(2).T.to_string())
show('MERCN','2025-06-11','2025-06-25'); show('KBORU','2025-06-17','2025-07-01')
for s,a,b in (('MERCN','2025-03-24','2025-06-18'),('KBORU','2025-03-24','2025-06-24')):
    x=s+'.IS'; w=pd.DataFrame({'c':C[x],'v':V[x]/1e6}).loc[a:b].resample('W-FRI').agg({'c':'last','v':'sum'}); print(s,'haftalık fiyat/hacim(mn lot):',' '.join(f'{c_:.2f}/{v_:.1f}' for c_,v_ in w.values))
R_={k:x for k,x in FX.items() if k not in('fiyat','tarama')}
print('likit evrende yüzdelik sıra (0-100)'); print(pd.DataFrame({f'{s} {a}':{k:round(100*x.where(LQ|(C.columns==s+'.IS')).loc[a].rank(pct=True)[s+'.IS']) for k,x in R_.items()} for s,a in (('MERCN','2025-06-17'),('MERCN','2025-06-18'),('KBORU','2025-06-23'),('KBORU','2025-06-24'))}).to_string())
