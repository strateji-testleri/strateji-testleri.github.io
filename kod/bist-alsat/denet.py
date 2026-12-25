from portfoy import *
res,q,tr=sim(S0,seed=0,ret=True,hold=60,ex='ema',stop=0); print('simülasyon 2026 aylık',(100*q.loc['2026-06':].resample('ME').last().pct_change()).round(1).to_dict()); z=q/q.cummax()-1; print('sim en düşük',z.idxmin().date(),round(100*z.min(),1))
m=MI.loc['2026-06':].resample('ME').last(); print('likit eşit aylık',(100*m.pct_change()).round(0).tolist(),'| BIST100',(100*xu.loc['2026-06':].resample('ME').last().pct_change()).round(0).tolist())
R=r.where(LQ); print('likit evrende -%9 altı gün sayısı, ay',(R<=-.09).sum(axis=1).resample('ME').sum().loc['2025-06':].to_dict())
x=R.loc['2018':].stack(); print('günlük getiri < -%10,5 payı yıl',(x<-.105).groupby(x.index.get_level_values(0).year).sum().to_dict()); print('> %10,5',(x>.105).groupby(x.index.get_level_values(0).year).sum().to_dict()); print('sim işlemlerinin en kötüleri',np.round(100*np.sort(tr)[:12]),'en iyileri',np.round(100*np.sort(tr)[-12:]))
