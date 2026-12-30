from backtest import *
from scipy.optimize import minimize_scalar
def skal(r,c):
    o=[]
    for x in r.itertuples():
        s=(x.l*x.m)**.5; q=(x.l/x.m)**(c/2); o.append(rynki(s*q,s/q,-.05,.45))
    return pd.DataFrame(o)
if __name__=='__main__':
    te=pd.read_pickle('test.pkl'); W=('2021-22','2022-23')
    va={'liga':pd.concat([zad((z,W,365,10.))[1] for z in LIGI]),'lm':zad(('EU',W,365,8.))[1],'rep':repr_zad(('2021-01-01','2023-01-01',1500,2.))[1]}
    T={'liga':te[te.roz.isin(LIGI.values())],'lm':te[te.roz=='Liga Mistrzów'],'rep':te[te.roz=='Reprezentacje']}
    allp=[];ally=[]
    for k in va:
        v=va[k]; f=lambda c:ll3(skal(v,c)[['1','X','2']],wynik(v.g1,v.g2)); c=minimize_scalar(f,bounds=(.8,1.6),method='bounded',options=dict(xatol=.02)).x
        t=T[k]; y=wynik(t.g1,t.g2); p=skal(t,c); a=ll3(skal(t,1)[['1','X','2']],y); print(k,'c=%.2f przed %.4f po %.4f'%(c,a,ll3(p[['1','X','2']],y)))
        allp.append(p[['1','X','2']].values); ally.append(np.eye(3)[y])
        if k=='liga':
            q=p.assign(data=t.data.values,gosp=t.gosp.values,gosc=t.gosc.values,g=[f'{a}:{b}' for a,b in zip(t.g1,t.g2)],roz=t.roz.values)
            print(q[q.data>='2026-09-19'][['data','gosp','gosc','1','X','2','O2.5','BTTS','g']].round(2).to_string())
    P=np.concatenate(allp).ravel();Y=np.concatenate(ally).ravel()
    print([(f'{a:.1f}',int(m.sum()),round(P[m].mean(),3),round(Y[m].mean(),3)) for a in np.arange(0,1,.1) for m in [(P>=a)&(P<a+.1)]])
