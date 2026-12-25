import contextlib,io
with contextlib.redirect_stdout(io.StringIO()): from birlesik import *
R7=pd.read_pickle('R7.pkl')
for k,n in (('YIL','7 dev (yıllık liste)'),('SAB','7 dev (bugünün listesi)')): S[n]=g(R7[k])*f; S['%50 BIST SR + %50 '+n]=mix({'BIST SR':.5,n:.5})
for k in ('ABD hisse EA','7 dev (yıllık liste)','7 dev (bugünün listesi)','%50 BIST SR + %50 ABD hisse EA','%50 BIST SR + %50 7 dev (yıllık liste)','%50 BIST SR + %50 7 dev (bugünün listesi)'): print(f'{k:44s} TL',np.round(st(S[k]),1),'23-26',np.round(st(S[k].loc['2023':]),1),'dolar',np.round(st(S[k]/f),2))
