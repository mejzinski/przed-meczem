"""Spodziewane gole wyczytane z kursów (1X2 + powyżej/poniżej 2,5), po odjęciu marży."""
import numpy as np
from scipy.optimize import least_squares
from model import macierz,rynki,I,J
def odmarz(k): q=1/np.asarray(k,float); return q/q.sum()
def lam_z_kursow(k3,k2,rho=-.05):
    p=np.r_[odmarz(k3),odmarz(k2)[0]]
    def f(x): M=macierz(*np.exp(x),rho); return np.r_[M[I>J].sum(),M[I==J].sum(),M[I<J].sum(),M[I+J>2.5].sum()]-p
    return np.exp(least_squares(f,[.4,.2],bounds=(-3,2)).x)
if __name__=='__main__':
    import pandas as pd
    from backtest import llb,ll3,wynik
    d=pd.read_pickle('rynek.pkl'); d=d[d.h1.notna()].reset_index(drop=True)
    r=pd.DataFrame([rynki(*lam_z_kursow([x[0],x[1],x[2]],[x[3],x[4]]),-.05,.45) for x in d[['AvgH','AvgD','AvgA','Avg>2.5','Avg<2.5']].values])
    y=wynik(d.g1,d.g2);h=wynik(d.h1,d.h2);b=((d.g1>0)&(d.g2>0)).values;s=(d.g1+d.g2);t=d.h1+d.h2
    for n,q in(('model',d),('z kursów',r)):
        print(n,'1X2 %.4f O2.5 %.4f O1.5 %.4f BTTS %.4f 1poł %.4f gol1poł %.4f'%(ll3(q[['1','X','2']],y),llb(q['O2.5'].values,(s>2.5).values),llb(q['O1.5'].values,(s>1.5).values),llb(q.BTTS.values,b),ll3(q[['P1','PX','P2']],h),llb(q['PO0.5'].values,(t>.5).values)))
    print('kalibracja z kursów BTTS',r.BTTS.mean(),b.mean(),'PO0.5',r['PO0.5'].mean(),(t>.5).mean())
