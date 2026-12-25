"""İki taraf arası eşitleme sıklığı: aylık / yılda bir / yalnız sapma eşiği aşılınca / hiç."""
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()): from birlesik import *
r=pd.DataFrame({k:S[k].pct_change().fillna(0) for k in ('BIST SR','ABD hisse EA')})
def m(kural):
    v=np.array([.5,.5]); o=[]; p=r.index[0]; n=0
    for d,x in zip(r.index,r.values):
        w=v[0]/v.sum(); ay=d.month!=p.month
        if (kural=='ay' and ay) or (kural=='yil' and d.year!=p.year) or (isinstance(kural,float) and ay and abs(w-.5)>kural): v=np.full(2,v.sum()/2); n+=1
        p=d; v=v*(1+x); o.append(v.sum())
    return pd.Series(o,r.index),n
for k in ('ay',.05,.10,'yil','yok'): e,n=m(k); print(k,'TL',np.round(st(e),2),'dolar',np.round(st(e/f),2),'eşitleme sayısı',n)
