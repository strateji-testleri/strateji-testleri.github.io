"""Kullanım: python3 tek.py HISSE YYYY-AA-GG FIYAT  -> kontrol, sonuç; kesin_tarihli.csv'ye ekler."""
import sys, contextlib, io, os; os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','bist-alsat')); sys.path.insert(0,'.')
with contextlib.redirect_stdout(io.StringIO()): from aile import *
s,a,e0=sys.argv[1],sys.argv[2],float(sys.argv[3]); x=s+'.IS'; raw=pd.read_pickle('g.pkl'); i=C.index.get_loc(a); q=[raw[k][x].iloc[i] for k in ('Open','High','Low','Close')]
import yfinance as yf; sp=yf.Ticker(x).splits; kat=float(sp[sp.index.tz_localize(None)>pd.Timestamp(a)+pd.Timedelta(days=1)].prod()) if len(sp) else 1.
if kat!=1: print('sonradan bölünme katsayısı %.3f'%kat, sp.tail(3).to_dict())
e1=e0; kat=kat if not q[2]<=e0<=q[1] else 1.; q=[v*kat for v in q]; uy=q[2]<=e0<=q[1]; f=C[x].iloc[i]/q[3]; p=e0*f
print(s,a,'açılış %.2f yüksek %.2f düşük %.2f kapanış %.2f'%tuple(q),'UYUYOR' if uy else 'UYMUYOR','| hacim/20g %.1f'%(V[x].iloc[i]/V[x].iloc[i-20:i].mean()),'hac20/100 %.1f'%(V[x].iloc[i-19:i+1].mean()/V[x].iloc[i-99:i+1].mean()),'EMA20 %+.0f EMA50 %+.0f'%(100*(C[x].iloc[i]/E20[x].iloc[i]-1),100*(C[x].iloc[i]/E50[x].iloc[i]-1)),'piyasa kuralı','AÇIK' if up.iloc[i] else 'KAPALI')
print({n:(round(100*(C[x].iloc[i+n]/p-1),1),round(100*(MI.iloc[i+n]/MI.iloc[i]-1),1)) for n in (5,20,40,60,90) if i+n<len(C)}); m=H[x].iloc[i+1:]; print('zirve %+.0f %s'%(100*(m.max()/p-1),m.idxmax().date()),'son %+.0f'%(100*(C[x].iloc[-1]/p-1)))
for e,n in ((E20,'EMA20'),(E50,'EMA50')):
    b=(C[x]<e[x]).iloc[i+1:]; j=b.idxmax() if b.any() else None; print(n,j.date() if j is not None else 'sürüyor','%+.1f'%(100*(C[x][j]/p-1.004)) if j is not None else '')
g='../veri-sinyal/kesin_tarihli.csv'
if a+','+s not in open(g).read(): open(g,'a').write(f"{a},{s},{e0},kullanıcı bildirdi; gün aralığı {q[2]:.2f}-{q[1]:.2f}{'' if uy else ' UYMUYOR'}\n")
