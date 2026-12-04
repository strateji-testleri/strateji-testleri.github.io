import pickle, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt, matplotlib.dates as mdates
import bt
BG='#111216'; INK='#ededed'; MUT='#8a8a8a'; GRID='#2a2b30'; GRN='#3dbf8f'; RED='#e5534b'; GOLD='#f2b84b'
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':INK,'axes.labelcolor':INK,'xtick.color':MUT,'ytick.color':MUT,'font.size':13})
import os; OUT=os.path.join(os.path.dirname(__file__),'..','..','img')+'/'
def frame(title,sub):
    fig=plt.figure(figsize=(16,9),dpi=100,facecolor=BG)
    fig.text(.05,.915,title,fontsize=30,weight='bold'); fig.text(.05,.873,sub,fontsize=16,color=MUT)
    fig.text(.05,.03,'Yatırım tavsiyesi değildir',fontsize=12,color=MUT)
    fig.text(.95,.03,'@tolgaa_demirtas · Strateji Testleri',fontsize=15,color=MUT,ha='right')
    return fig
def trf(x): return ('+' if x>0 else '−' if x<0 else '')+'%'+f'{abs(x):,.0f}'.replace(',','.')
res=pickle.load(open('res.pkl','rb'))
# 1: piyasalar CAGR
fig=frame('Aynı kural, dört piyasa','8/13/21/55 EMA dizilimi · yıllık getiri ve en büyük düşüş · maliyet dahil')
ax=fig.add_axes([.27,.14,.66,.66],facecolor=BG)
rows=[('ABD · Nasdaq-100 günlük','ABD','2016–2026, 99 hisse'),('BIST 30 günlük (TL)','BIST','2016–2026, 29 hisse'),('Kripto günlük','Kripto 1G','2018–2026, 46 coin'),('Kripto 4 saatlik','Kripto 4S','2025–2026, 46 coin')]
for i,(lab,k,sub) in enumerate(rows):
    r=res[(k,'A')][0]; s=r['port'][1]*100; b=r['bh'][1]*100; y=len(rows)-1-i
    for yy,v,c,dd in [(y+.17,s,GRN if (s>b and s>0) else RED,r['port'][2]),(y-.17,b,'#5a5b62',r['bh'][2])]:
        ax.barh(yy,v,height=.3,color=c)
        ax.text(max(v,0)+1.2,yy,f"{trf(v)}/yıl  ·  düşüş {trf(dd*100)}",va='center',ha='left',fontsize=13,color=INK,weight='bold' if c!='#5a5b62' else 'normal')
    tf=matplotlib.transforms.blended_transform_factory(fig.transFigure,ax.transData)
    ax.text(.255,y+.12,lab,ha='right',va='center',fontsize=16,transform=tf)
    ax.text(.255,y-.16,sub,ha='right',va='center',fontsize=12,color=MUT,transform=tf)
ax.axvline(0,color=MUT,lw=1); ax.set_xlim(-75,75); ax.set_ylim(-.6,len(rows)-.4)
for s in ax.spines.values(): s.set_visible(False)
ax.set_yticks([]); ax.set_xticks([])
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=GRN,label='Strateji: kârda ve al-tuttan iyi'),Patch(color=RED,label='Strateji: zararda ya da geride'),Patch(color='#5a5b62',label='Aynı hisse/coinlerde al-tut')],loc='lower right',bbox_to_anchor=(1,1.0),ncol=3,frameon=False,fontsize=13,labelcolor=INK)
fig.savefig(OUT+'13_ema_piyasalar.png',facecolor=BG); plt.close(fig)
# 2: BTC equity
data=pickle.load(open('data.pkl','rb')); d=data['Kripto']['BTC-USD']
s,b,tr,_=bt.run(d,'A')
es=(1+s).cumprod()*100; eb=(1+b).cumprod()*100
fig=frame('Bitcoin: düşüşlerin çoğundan kaçtı','Günlük grafik · 100 $ başlangıç · log ölçek · maliyet dahil')
ax=fig.add_axes([.08,.14,.8,.66],facecolor=BG)
inpos=(s!=0)
ax.fill_between(es.index,1,1e6,where=inpos.values,color=GRN,alpha=.08,lw=0,step='mid')
ax.plot(eb.index,eb,color=INK,ls='--',lw=1.6,label='BTC al-tut'); ax.plot(es.index,es,color=GRN,lw=2.4,label='8/13/21/55 EMA stratejisi')
ax.set_yscale('log'); ax.set_ylim(min(es.min(),eb.min())*.8,max(es.max(),eb.max())*1.4)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v,_:f'{v:,.0f} $'.replace(',','.')))
for ser,c in [(es,GRN),(eb,INK)]: ax.text(ser.index[-1]+pd.Timedelta(days=30),ser.iloc[-1],trf(ser.iloc[-1]-100),color=c,fontsize=20,weight='bold',va='center')
ax.grid(color=GRID,lw=.8); [sp.set_color(GRID) for sp in ax.spines.values()]
ax.legend(loc='upper left',frameon=False,fontsize=15)
ax.text(.01,.80,'Yeşil alan: pozisyondayken',transform=ax.transAxes,color=MUT,fontsize=13)
fig.savefig(OUT+'14_ema_btc.png',facecolor=BG); plt.close(fig)

# 3: alternatif filtreler
import pickle as pk
K=data['Kripto']; orig=bt.ind
def mk(kind):
    def f(d):
        c=d.Close; e=lambda p:c.ewm(span=p,adjust=False).mean()
        tr=pd.concat([d.High-d.Low,(d.High-c.shift()).abs(),(d.Low-c.shift()).abs()],axis=1).max(axis=1)
        atr=tr.ewm(alpha=1/14,adjust=False).mean().values
        if kind=='p55': s=c>e(55); return s.values,(~s).values,atr
        if kind=='x2155': s=e(21)>e(55); return s.values,(~s).values,atr
        if kind=='sma200': s=c>c.rolling(200).mean(); return s.values,(~s).values,atr
        ps=[int(x) for x in kind.split('/')]; es=[e(p).values for p in ps]
        return es[-1]<np.minimum.reduce(es[:-1]), es[-1]>np.maximum.reduce(es[:-1]), atr
    return f
rows=[('8/13/21/55 EMA dizilimi (tweet)','8/13/21/55'),('Tek kesişim: 21 EMA > 55 EMA','x2155'),('Fiyat 55 EMA üstünde','p55'),('5/10/20/50 EMA dizilimi','5/10/20/50'),('8/13/21/34 EMA dizilimi','8/13/21/34'),('10/20/30/100 EMA dizilimi','10/20/30/100'),('Fiyat 200 günlük SMA üstünde','sma200')]
vals=[]
for lab,k in rows:
    bt.ind=mk(k); r=bt.universe(K,'A',365)[0]; vals.append((lab,r['port'][0]*100,r['port'][2]*100)); bh=r['bh']
bt.ind=orig
vals.append(('Al-tut (aynı 46 coin)',bh[0]*100,bh[2]*100))
print(vals)
fig=frame('4 EMA şart değil: tek kesişim aynı işi yapıyor','Kripto günlük · 46 coin · 2018–2026 · eşit ağırlıklı portföy toplam getirisi · maliyet dahil')
ax=fig.add_axes([.34,.14,.56,.66],facecolor=BG)
n=len(vals)
for i,(lab,v,dd) in enumerate(vals):
    y=n-1-i; c=GRN if i==0 else ('#5a5b62' if i==n-1 else '#6f8f84')
    ax.barh(y,v,height=.6,color=c)
    ax.text(v+40,y,f"{trf(v)}   düşüş {trf(dd)}",va='center',fontsize=14,weight='bold' if i==0 else 'normal')
    tf=matplotlib.transforms.blended_transform_factory(fig.transFigure,ax.transData)
    ax.text(.325,y,lab,ha='right',va='center',fontsize=15,transform=tf,weight='bold' if i==0 else 'normal')
ax.set_xlim(0,max(v for _,v,_ in vals)*1.45); ax.set_ylim(-.6,n-.4)
for sp in ax.spines.values(): sp.set_visible(False)
ax.set_xticks([]); ax.set_yticks([])
fig.savefig(OUT+'15_ema_alternatif.png',facecolor=BG); plt.close(fig)
