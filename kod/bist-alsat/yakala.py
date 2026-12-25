import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): from sessiz import *
for s in ('MERCN','KBORU'):
    x=s+'.IS'
    for ad,S,e in (('ikinci kırılım',tar,E50),('sessiz güç',E0,E50)):
        for t in S.index[S[x]&(S.index>='2025-05-01')&(S.index<='2025-10-31')]:
            i=C.index.get_loc(t); b=(C[x].iloc[i+1:i+61]<e[x].iloc[i+1:i+61]).values; j=i+1+(b.argmax() if b.any() else 59); print(s,ad,t.date(),'alış %.2f -> %s satış %.2f = %+.0f%%'%(O[x].iloc[i+1],C.index[j].date(),C[x].iloc[j],100*(C[x].iloc[j]/O[x].iloc[i+1]-1)))
