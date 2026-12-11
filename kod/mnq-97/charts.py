import pickle, numpy as np, pandas as pd, matplotlib, os
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from bt import *
BG='#111216'; INK='#ededed'; MUT='#8a8a8a'; GRID='#2a2b30'; GRN='#3dbf8f'; RED='#e5534b'; GOLD='#f2b84b'; GRY='#5a5b62'
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':INK,'xtick.color':MUT,'ytick.color':MUT,'font.size':13})
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','img')+'/'
def frame(title,sub):
    fig=plt.figure(figsize=(16,9),dpi=100,facecolor=BG)
    fig.text(.05,.915,title,fontsize=30,weight='bold'); fig.text(.05,.873,sub,fontsize=16,color=MUT)
    fig.text(.05,.03,'Yatırım tavsiyesi değildir',fontsize=12,color=MUT)
    fig.text(.95,.03,'@tolgaa_demirtas · Strateji Testleri',fontsize=15,color=MUT,ha='right'); return fig
out=pickle.load(open('out.pkl','rb'))
d=pd.read_pickle('nq1m.pkl').dropna(); s=signals(d,minrun=1)
pe=run(d,s,worst=True); op=run(d,s,worst=False)
r_op=np.median(out[('1m','rand2',False)][:,0]); r_pe=np.median(out[('1m','rand2',True)][:,0])
be=(op.risk.mean()+COMM)/(op.risk.mean()+5)
rk=pickle.load(open('renko2.pkl','rb')); RK_OP=(rk[('close',True,False)].pts>0).mean(); RK_PE=(rk[('close',True,True)].pts>0).mean()
# chart 1
fig=frame('%97 kazanma oranı neden yetmiyor','MNQ · NY sabah seansı · 5 puan hedef, ~33 puan stop · 13 Kasım – 10 Aralık 2026 · maliyet dahil')
ax=fig.add_axes([.33,.12,.6,.68],facecolor=BG)
rows=[('Videodaki sonuç','37 işlem · 4 gün · maliyetsiz',36/37,GOLD),
      ('1 dk mum (iyimser)','123 işlem · 19 gün',(op.pts>0).mean(),RED),
      ('1 dk mum (kötümser)','aynı dakikada önce stop',(pe.pts>0).mean(),RED),
      ('Renko 64/16 (iyimser)','videodaki grafik · 221 işlem',RK_OP,RED),
      ('Renko 64/16 (kötümser)','dakika içi sıra bilinmiyor',RK_PE,RED),
      ('Rastgele giriş (iyimser)','aynı stop/hedef · 500 simülasyon',r_op,GRY),
      ('Rastgele giriş (kötümser)','yön ve zaman tamamen rastgele',r_pe,GRY)]
n=len(rows)
for i,(lab,sub,v,c) in enumerate(rows):
    y=n-1-i; ax.barh(y,v*100,height=.58,color=c)
    ax.text(v*100+(1.4 if abs(v*100-be*100)<1.5 else .6),y,f"%{v*100:.0f}".replace('.',','),va='center',fontsize=17,weight='bold')
    tf=matplotlib.transforms.blended_transform_factory(fig.transFigure,ax.transData)
    ax.text(.315,y+.13,lab,ha='right',va='center',fontsize=16,transform=tf); ax.text(.315,y-.2,sub,ha='right',va='center',fontsize=12,color=MUT,transform=tf)
ax.axvline(be*100,color=INK,ls='--',lw=1.6); ax.text(be*100,n-.45,f'  başabaş ~%{be*100:.0f}\n  (altı zarar)',fontsize=14,va='bottom',color=INK)
ax.set_xlim(50,104); ax.set_ylim(-.6,n+.4)
for sp in ax.spines.values(): sp.set_visible(False)
ax.set_yticks([]); ax.set_xticks([])
fig.savefig(OUT+'16_mnq_kazanma.png',facecolor=BG); plt.close(fig)
# chart 2: cumulative points
fig=frame('Küçük kazanç, büyük kayıp','Aynı 123 işlem · kümülatif sonuç, 5 MNQ kontrat ($) · maliyet dahil')
ax=fig.add_axes([.08,.14,.8,.66],facecolor=BG)
for t,c,lab in [(op,GOLD,'İyimser: aynı dakikada önce hedef'),(pe,RED,'Kötümser: aynı dakikada önce stop')]:
    cum=(t.pts*PT*5).cumsum().values; x=np.arange(1,len(cum)+1)
    ax.plot(x,cum,color=c,lw=2.4,label=lab); ax.text(x[-1]+1.5,cum[-1],f"{'+' if cum[-1]>0 else '−'}{abs(cum[-1]):,.0f} $".replace(',','.'),color=c,fontsize=18,weight='bold',va='center')
ax.axhline(0,color=MUT,lw=1,ls=':')
ax.grid(color=GRID,lw=.8); [sp.set_color(GRID) for sp in ax.spines.values()]
ax.set_xlabel('İşlem sırası',color=MUT); ax.legend(loc='lower left',frameon=False,fontsize=15,labelcolor=INK)
fig.text(.08,.825,f"Ortalama kazanç +{op.pts[op.pts>0].mean():.1f} puan  ·  ortalama kayıp −{abs(op.pts[op.pts<0].mean()):.0f} puan  ·  bir kayıp ≈ 7 kazancı siliyor".replace('.',','),fontsize=15,color=INK)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v,_:f'{v:,.0f} $'.replace(',','.')))
fig.savefig(OUT+'17_mnq_kumulatif.png',facecolor=BG); plt.close(fig)
print(be, (op.pts>0).mean(), (pe.pts>0).mean(), r_op, r_pe)
