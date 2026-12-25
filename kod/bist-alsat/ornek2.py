from aile import *
for s,md in (('MERCN','06-18'),('KBORU','06-24')):
    x=s+'.IS'; print(s,'ilk veri',C[x].first_valid_index().date())
    for y in (2021,2022,2023,2024,2025,2026):
        a=pd.Timestamp(f'{y}-{md}'); i=C.index.searchsorted(a); 
        if not C[x].iloc[i]>0: continue
        c0=C[x].iloc[i]; f=C[x].iloc[i+1:i+91]; print(' ',C.index[i].date(),{n:round(100*(C[x].iloc[i+n]/c0-1)) for n in (5,10,20,40,60,90)},'90 günde zirve %+.0f (%s) dip %+.0f'%(100*(H[x].iloc[i+1:i+91].max()/c0-1),H[x].iloc[i+1:i+91].idxmax().date(),100*(L[x].iloc[i+1:i+91].min()/c0-1)),'piyasa60 %+.0f'%(100*(MI.iloc[i+60]/MI.iloc[i]-1)))
    j=J[x]; print('  sermaye işlemi günleri 2025+',[str(t.date()) for t in j.index[j&(j.index>='2025-01-01')]]); m=C[x].loc['2025-05-01':'2026-12-24'].resample('ME').last(); print('  ay sonu',' '.join(f'{t:%y.%m}:{v:.4g}' for t,v in m.items()))
