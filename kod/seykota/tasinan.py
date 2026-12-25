"""Sanal defterin başlangıç portföyü: testteki sistemin 24 Aralık 2026 kapanışında taşıdığı pozisyonlar (ağırlık, en çok %10)."""
import sys,contextlib,io,os,json,re,inspect; sys.path.insert(0,'../bist-alsat'); h=os.getcwd(); os.chdir('../bist-alsat')
with contextlib.redirect_stdout(io.StringIO()): from aile import *
os.chdir(h); import sey
src=inspect.getsource(sey.sim).replace('return pd.Series(eq,ix[i0:i1])','return q*last/(m+x),pd.Series(eq,ix[i0:i1])'); ns=dict(vars(sey)); exec(src,ns); sim=ns['sim']; B='2026-12-25'
w=sim(sey.prep(O,H,L,C,LQ),'SR','2018-01-02',B,risk=.005,cost=.004,lim=.095,seed=0,mx=.1)[0]; b={c[:-3]:round(float(min(x,.1)),4) for c,x in zip(C.columns,w) if x>.001}
E=pd.read_pickle('etf.pkl'); D=pd.read_pickle('abd.pkl').reindex(E.index); w=sim(sey.prep(*[D[k] for k in('Open','High','Low','Close')]),'EA','2008-01-02',B,risk=.01,cash=E['Close']['BIL'].pct_change().fillna(0).values,mx=.1,seed=0)[0]; a={c:round(float(min(x,.1)),4) for c,x in zip(D['Close'].columns,w) if x>.001}
os.makedirs('../../canli/seykota',exist_ok=True); json.dump({'BIST':b,'ABD':a},open('../../canli/seykota/baslangic.json','w'),indent=1)
print('son bar',C.index[-1].date(),E.index[-1].date()); [print(n,len(x),'toplam %.2f'%sum(x.values()),x) for n,x in (('BIST',b),('ABD',a))]
