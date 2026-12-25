import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): from tavan import *
u=pd.read_pickle('u.pkl').set_index('symbol'); mc=c.mul((u.marketCap/c.iloc[-1].reindex(u.index)/1e9).reindex(cols),axis=1); MC=g(mc); full=~np.isnan(HC[:,8])
emf=g(c.ewm(span=20,adjust=False).mean(),-1); al_=2/21; cg=g(c); vd=g(v); pv=g(v,-1); tl=g(c*v); em20=g(c.ewm(span=20,adjust=False).mean())
final=(cg>=g(h)*.9995)&(cg>PC)&(cg/PC-1<=.11)&(cg>H3)&(vd>=2.3*pv)&(cg>em20)&(tl>=5.3e6)&(MC>=.6)&~bad
P=HC[:,7]; day_h=np.nanmax(HH[:,:8],axis=1); cv=np.nansum(HV[:,:8],axis=1); frac=np.nanmedian(np.where(full,cv/np.where(vd>0,vd,np.nan),np.nan)); print('17:30a kadar görülen hacim payı (ilk saat eksik) %.2f'%frac)
def scan(near,vk): return (P>=day_h*near)&(P>PC*1.0)&(P/PC-1<=.11)&(P>H3)&(cv/frac>=vk*pv)&(P>emf*(1-al_)+P*al_)&(cv*P/frac>=5.3e6)&(MC>=.6)&~bad
e=entry(7); G=P/PC-1; L=G>=.093
print('kapanış listesi günde',round((final&full).sum()/full.any(axis=1).sum(),1))
for near,vk in ((.9995,2.3),(.99,2.3),(.98,2.3),(.9995,2.0)):
    s=scan(near,vk)&full; f=final&full; print(f'\n17:30 tarama zirveye {near} hacim {vk}: günde {s.sum()/full.any(axis=1).sum():.1f} | kapanış listesini yakalama %{100*(s&f).sum()/f.sum():.0f} | çıkanın kapanışta da listede olması %{100*(s&f).sum()/s.sum():.0f}')
    rep('  hepsi, 17:30 fiyatından al -> ertesi açılış',np.where(s,NO/e-1,np.nan)); rep('  tavanda olmayanlar (alınabilir)',np.where(s&~L,NO/e-1,np.nan)); rep('  tavanda olanlar (dolarsa)',np.where(s&L,NO/e-1,np.nan))
s=scan(.9995,2.3)&full
for a,b in ((0,.03),(.03,.06),(.06,.093)): rep(f'  tavan altı, artış %{100*a:.0f}-{100*b:.0f}',np.where(s&(G>=a)&(G<b),NO/e-1,np.nan))
print('çıkanların tavanda olma oranı %.0f%%'%(100*(s&L).sum()/s.sum()))
