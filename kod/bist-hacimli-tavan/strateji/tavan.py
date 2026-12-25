from strat import *
cg=g(c); LM=PC*1.093; touch=(HH>=LM[:,None,:]); ft=np.where(touch.any(axis=1),touch.argmax(axis=1),99); dayhi=np.nanmax(HH,axis=1); base=(TL>=5e6)&~bad&(dayhi/PC-1<=.105)&(ft<99)
LP=dayhi                                   # tavan fiyatı = günün en yükseği
later=np.full(PC.shape,np.nan); 
for j in range(9):
    m=ft==j
    if j<8: later=np.where(m,np.nanmin(np.where(np.isnan(HL[:,j+1:]),np.inf,HL[:,j+1:]),axis=1),later)
broke=later<LP*.997; closed=cg>=LP*.9995; H3ok=(LP>H3)&(cg>0)
print('tavana değen',int(base.sum()),'| tavanda kapanan %.0f%%'%(100*(closed&base).sum()/base.sum()),'| sonradan çözülen %.0f%%'%(100*(broke&base).sum()/base.sum()))
RT=NO/LP-1
rep('hepsi alınsaydı (hayali)',np.where(base,RT,np.nan)); rep('KESİN DOLAN: değdikten sonra çözülen',np.where(base&broke,RT,np.nan)); rep('   bunlardan yine tavanda kapanan',np.where(base&broke&closed,RT,np.nan)); rep('   bunlardan tavanı tutamayan',np.where(base&broke&~closed,RT,np.nan)); rep('hiç çözülmeyen (dolmayabilir)',np.where(base&~broke&closed,RT,np.nan))
f=base&broke; print('kesin dolanlarda tutma oranı %.0f%%'%(100*(f&closed).sum()/f.sum()))
for p in (.0,.1,.25,.5,1): 
    a=RT[f]-.004; b=RT[base&~broke&closed]-.004; w=(a.sum()+p*b.sum())/(len(a)+p*len(b)); print(f'  çözülmeyenlerin %{100*p:.0f} kadarı dolarsa işlem başı net {100*w:+.2f}')
for ad,m in (('3g zirve+EMA20+hacim 1.5x',(LP>H3)&(LP>EM)&(CV[:,-1]>=1.5*PV)),('ilk 2 saatte değen',ft<=1),('11:30-15:30 değen',(ft>=2)&(ft<=5)),('15:30 sonrası değen',(ft>=6))): rep('kesin dolan | '+ad,np.where(f&m,RT,np.nan))
# son saatte hâlâ açık tavan: 17:30 barında tavana değip kapanışta tavan
rep('tavan bozulup 17:30 öncesi geri tavana dönen, 17:30 altı alınan',np.where(base&broke&(HC[:,7]<LP*.997)&(HC[:,7]>LP*.975),NO/entry(7)-1,np.nan))
print('--- elinde tutan için: tavanda kapanan hisseyi ne zaman satmalı (kapanışa göre brüt)'); q=(closed&base)
for ad,x in (('ertesi açılış',NO),('ertesi kapanış',NC),('2. gün kapanış',g(c,2)),('5. gün kapanış',g(c,5))): z=(x/cg-1)[q]; z=z[~np.isnan(z)]; print(f'{ad:16s} ort {100*z.mean():+.2f} medyan {100*np.median(z):+.2f} artıda %{100*(z>0).mean():.0f}')
