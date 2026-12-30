from backtest import *
d=pd.read_pickle('test.pkl'); rng=np.random.default_rng(1)
d['y']=wynik(d.g1,d.g2); s=d.g1+d.g2
ev={'O1.5':s>1.5,'O2.5':s>2.5,'O3.5':s>3.5,'BTTS':(d.g1>0)&(d.g2>0),'PO0.5':(d.h1+d.h2)>.5,'PO1.5':(d.h1+d.h2)>1.5}
for k,v in ev.items(): d['y_'+k]=v.astype(int)
hist={'Premier League':'en.1','La Liga':'es.1','Serie A':'it.1','Bundesliga':'de.1'}
print('roz n | 1X2 ll model/baza | trafność faworyt, gospodarz zawsze | O2.5 model/baza | BTTS | 1poł 1X2 model/baza')
for k,r in d.groupby('roz',sort=False):
    if k in hist: b=liga(hist[k]); b=b[b.sezon<'2023-24']
    elif k=='Liga Mistrzów': b=puchary(); b=b[(b.turniej=='cl')&(b.sezon<'2023-24')]
    else: b=reprezentacje(); b=b[(b.data<'2023')&(b.turniej!='Friendly')]
    by=wynik(b.g1,b.g2); f=np.bincount(by,minlength=3)/len(by); bs=b.g1+b.g2; n=len(r)
    base=ll3(np.tile(f,(n,1)),r.y.values); p=r[['1','X','2']].values
    o=(llb(r['O2.5'],r['y_O2.5']),llb(np.full(n,(bs>2.5).mean()),r['y_O2.5']))
    q=((b.g1>0)&(b.g2>0)).mean(); bt=(llb(r.BTTS,r.y_BTTS),llb(np.full(n,q),r.y_BTTS))
    t=r[r.h1.notna()]; hb=b[b.h1.notna()]
    h=(np.nan,)*2
    if len(t)>50: hy=wynik(t.h1,t.h2); hf=np.bincount(wynik(hb.h1,hb.h2),minlength=3)/len(hb); h=(ll3(t[['P1','PX','P2']],hy),ll3(np.tile(hf,(len(t),1)),hy))
    print(k,n,'| %.4f/%.4f | %.3f %.3f | %.4f/%.4f | %.4f/%.4f | %.4f/%.4f'%(ll3(p,r.y.values),base,(p.argmax(1)==r.y).mean(),(r.y==0).mean(),*o,*bt,*h), 'neff_min',round(r.neff.min(),1))
print('\nkalibracja 1X2 (wszystko) i O2.5')
P=np.r_[d['1'],d['X'],d['2']]; Y=np.r_[d.y==0,d.y==1,d.y==2]
for nm,P,Y in (('1X2',P,Y),('O2.5',d['O2.5'].values,d['y_O2.5'].values),('BTTS',d.BTTS.values,d.y_BTTS.values)):
    print(nm,[(f'{a:.1f}',int(m.sum()),round(P[m].mean(),3),round(Y[m].mean(),3)) for a in np.arange(0,1,.1) for m in [(P>=a)&(P<a+.1)] if m.sum()>30])
# bezpośrednie starcia: czy poprzednie odchylenia od modelu coś przewidują?
xs,ys=[],[]
c=d[d.roz.isin(hist)].sort_values('data'); mem={}
for r in c.itertuples():
    k=tuple(sorted((r.gosp,r.gosc))); sg=1 if r.gosp==k[0] else -1; e=sg*((r.g1-r.g2)-(r.l-r.m))
    if k in mem and len(mem[k])>=2: xs.append(np.mean(mem[k])); ys.append(e)
    mem.setdefault(k,[]).append(e)
from scipy.stats import linregress
q=linregress(xs,ys); print('\nH2H n',len(xs),'nachylenie %.3f se %.3f p %.2f r2 %.4f'%(q.slope,q.stderr,q.pvalue,q.rvalue**2))
L=d[d.roz.isin(hist)]; print('ligi razem',len(L),ocen(L))
