import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): from tavan import *
at=base&(HC[:,7]>=LP*.9995); has=~np.isnan(HC[:,8]); sv=HV[:,8]*LP/1e6; q=at&has; pr=NO/LP-1
print('17:30da tavanda',int(at.sum()),'| 17:30 barı olan',int(q.sum()),'| kapanışta tavanda kalan %.0f%%'%(100*(q&closed).sum()/q.sum()),'| son 30 dk TL medyan mn',round(float(np.nanmedian(sv[q])),1))
rep('hepsi dolsaydı',np.where(q,pr,np.nan)); br=HL[:,8]<LP*.9985; rep('KESİN DOLAN: son 30 dkda çözülen',np.where(q&br,pr,np.nan)); rep('çözülmeyen, işlem var',np.where(q&~br&(sv>0),pr,np.nan)); print('son 30 dk çözülme oranı %.0f%%'%(100*(q&br).sum()/q.sum()))
a=pr[q&br]-.004
for lo,hi in ((0,1),(1,5),(5,20),(20,1e9)):
    m=q&~br&(sv>=lo)&(sv<hi); print(f'  son 30 dk hacmi {lo}-{hi if hi<1e9 else "+"} mn TL: n={m.sum()} net {100*(np.nanmean(pr[m])-.004):+.2f}, günlük hacmin %{100*np.nanmedian(HV[:,8][m]/CV[:,-1][m]):.1f}')
b=pr[q&~br&(sv>0)]-.004
for p in (.05,.1,.2,.3,.5,1): print(f'  çözülmeyenlerin %{100*p:.0f} kadarı dolarsa işlem başı net {100*(np.nansum(a)+p*np.nansum(b))/(len(a)+p*len(b)):+.2f}')
scr=(LP>H3)&(LP>EM)&(CV[:,7]>=2*PV)
for ad,m in (('bizim tarama koşulları',scr),('gün içinde en az bir kez çözülmüş',broke),('hiç çözülmemiş',~broke)):
    x=q&m; A=pr[x&br]-.004; Bb=pr[x&~br&(sv>0)]-.004; w=lambda p:100*(np.nansum(A)+p*np.nansum(Bb))/(len(A)+p*len(Bb)); print(f'{ad}: n={x.sum()} çözülme %{100*len(A)/x.sum():.0f} | dolma %10 {w(.1):+.2f} %20 {w(.2):+.2f} %50 {w(.5):+.2f} hepsi {w(1):+.2f}')
    d1=np.where(x)[0]; r=pr[x]-.004; print('    hepsi dolsa 1./2. yarı',np.round(100*np.nanmean(r[d1<mid]),2),np.round(100*np.nanmean(r[d1>=mid]),2),'en kötü %5',round(100*float(np.nanquantile(r,.05)),1))
