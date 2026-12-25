import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): from t1740 import *
v1=vd-np.nan_to_num(HV[:,8])        # 17:30a kadarki gerçek hacim (günlük - son bar)
s=(P>=day_h*.9995)&(P>PC)&(P/PC-1<=.11)&(P>H3)&(v1>=2.3*pv)&(P>emf*(1-al_)+P*al_)&(v1*P>=5.3e6)&(MC>=.6)&~bad&full; f=final&full
print('canlıya yakın hacimle: günde %.1f, kapanış listesini yakalama %%%.0f, kapanışta da listede %%%.0f, tavanda %%%.0f'%(s.sum()/full.any(axis=1).sum(),100*(s&f).sum()/f.sum(),100*(s&f).sum()/s.sum(),100*(s&L).sum()/s.sum())); rep('hepsi',np.where(s,NO/e-1,np.nan)); rep('tavan altı',np.where(s&~L,NO/e-1,np.nan)); rep('tavanda',np.where(s&L,NO/e-1,np.nan))
