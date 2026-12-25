import sys,contextlib,io,os; sys.path.insert(0,'../bist-alsat'); h=os.getcwd(); os.chdir('../bist-alsat')
with contextlib.redirect_stdout(io.StringIO()): from aile import *
os.chdir(h); from sey import prep,sim,show,st
xu=pd.read_pickle('../bist-alsat/xu.pkl'); P=prep(O,H,L,C,LQ); R={}
print('=== BIST likit 200, TL (nakit faizsiz)')
for sy in ('EA','SR'):
    for rk in (.005,.01):
        z=[sim(P,sy,'2018-01-02','2026-12-24',risk=rk,cost=.004,lim=.095,seed=s,mx=.1) for s in range(3)]; k=int(np.argsort([q[0].iloc[-1] for q in z])[1]); R[sy,rk]=z[k][0]; e=z[k][0]; a,b=e.loc[:'2022-12-31'],e.loc['2023-01-01':]; print(f"{sy} risk %{100*rk:.1f}: tüm",np.round(st(e),2),'18-22',np.round(st(a),2),'23-26',np.round(st(b),2),f'{len(z[k][1])/9:.0f} işlem/yıl kaz %{100*(z[k][1]>0).mean():.0f} yatırılan %{100*z[k][2]:.0f}')
for n,e in (('BIST100',xu),('likit eşit',MI)): e=e.loc['2018-01-02':'2026-12-24'].dropna(); print(n,'tüm',np.round(st(e),2),'18-22',np.round(st(e.loc[:'2022']),2),'23-26',np.round(st(e.loc['2023':]),2))
pd.to_pickle(R,'Rb.pkl')
