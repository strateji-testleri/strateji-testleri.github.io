"""ic_kural.py sonuçlarının özeti: gün ortalamaları üzerinden t; örnek zamana göre ikiye bölünür."""
import os,sys,numpy as np,pandas as pd; ON=os.environ['ONBELLEK']; R=pd.read_pickle(f'{ON}/R_{sys.argv[1]}.pkl'); R['al']=R['al'].str.replace("'",''); R['sat']=R['sat'].str.replace("'",''); g=np.sort(R.gun.unique()); orta=g[int(len(g)*.6)]
def oz(q):
    G=q.groupby('gun').g.mean(); x=np.sort(q.g.values); return pd.Series({'n':len(q),'ort':q.g.mean(),'med':q.g.median(),'isabet':100*(q.g>0).mean(),'gün ort':G.mean(),'t':G.mean()/G.std()*len(G)**.5,'en iyi%5siz':x[:int(len(x)*.95)].mean(),'ilk':q.g[q.gun<orta].mean(),'son':q.g[q.gun>=orta].mean()})
Z=R.groupby(['al','sat','tut']).apply(oz).reset_index(); Z.to_pickle(f'{ON}/Z_{sys.argv[1]}.pkl'); pd.set_option('display.width',250); print('birleşim',len(Z),'| artıda olan',(Z.ort>0).sum(),'| iki yarıda da artı',((Z.ilk>0)&(Z.son>0)).sum(),'| bölme',str(orta)[:10])
for t in('gün','taşı'): print('\n',t,'ilk 14'); print(Z[(Z.tut==t)&(Z.n>=40)].sort_values('t',ascending=False).head(14).round(2).to_string(index=False))
print('\nhiç kural yok'); print(Z[(Z['al']=='açılış')&(Z.sat=='süre sonu')].round(2).to_string(index=False)); print('\ngiriş kuralına göre (gün sonu çıkış)'); print(Z[(Z.sat=='süre sonu')&(Z.tut=='gün')].sort_values('ort',ascending=False).round(2).to_string(index=False))
