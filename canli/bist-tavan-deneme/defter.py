import os, pandas as pd
d=pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)),'emirler.csv')); n=len(d)
if not n: raise SystemExit('Henüz emir yok.')
f=d[d.dolan_adet>0]; k=f.dropna(subset=['satis_fiyati']); kar=k.dolan_adet*(k.satis_fiyati-k.tavan_fiyati)-k.ucret_tl.fillna(0); h=d[d.cozuldu=='H']
print(f'emir {n} · dolan {len(f)} (%{100*len(f)/n:.0f}) · çözülmeyenlerde dolma {int((h.dolan_adet>0).sum())}/{len(h)}')
if len(k): print(f'kapanan {len(k)} · net {kar.sum():+.2f} TL · işlem başı %{100*(kar/(k.dolan_adet*k.tavan_fiyati)).mean():+.2f} · kazanan {int((kar>0).sum())}/{len(k)}')
if len(k) and kar.sum()<=-1000: print('DURDURMA SINIRI AŞILDI')
