from kal import *; from kursy import *
from scipy.optimize import minimize_scalar
def boot(z,n=4000):
    r=np.random.default_rng(1); b=[z[r.integers(0,len(z),len(z))].mean() for _ in range(n)]; return np.percentile(b,[2.5,97.5])
if __name__=='__main__':
    T=('2023-24','2024-25','2025-26','2026-27')
    with Pool() as P: R=P.map(zad,[(z,T,365,10.) for z in LIGI],1)
    o=[]
    for a,r in R:
        p=skal(r,1.08); r=pd.concat([r[['data','sezon','gosp','gosc','g1','g2','h1','h2']],p],axis=1)
        q=kursy(a[0]); o.append(r.merge(q[['sezon','gosp','gosc','AvgH','AvgD','AvgA','MaxH','MaxD','MaxA','AvgCH','AvgCD','AvgCA','Avg>2.5','Avg<2.5','AvgC>2.5','AvgC<2.5','Max>2.5','Max<2.5']],on=['sezon','gosp','gosc']).assign(roz=LIGI[a[0]]))
    d=pd.concat(o).dropna(subset=['AvgH','AvgCH','Avg>2.5','AvgC>2.5']).reset_index(drop=True); d.to_pickle('rynek.pkl')
    y=wynik(d.g1,d.g2); M=d[['1','X','2']].values
    def im(c): q=1/d[c].values; return q/q.sum(1,keepdims=True),(q.sum(1).mean()-1)
    A,ma=im(['AvgH','AvgD','AvgA']); Z,mz=im(['AvgCH','AvgCD','AvgCA'])
    print('mecze',len(d),d.data.max(),'marża %.3f'%ma)
    print('1X2 logloss model %.4f kursy przed %.4f zamkniecie %.4f'%(ll3(M,y),ll3(A,y),ll3(Z,y)),'trafność',(M.argmax(1)==y).mean(),(A.argmax(1)==y).mean())
    def mix(w): q=M**w*A**(1-w); return q/q.sum(1,keepdims=True)
    w=minimize_scalar(lambda w:ll3(mix(w),y),bounds=(-.5,1),method='bounded').x; print('najlepsza waga modelu obok kursów %.2f -> %.4f'%(w,ll3(mix(w),y)))
    yo=(d.g1+d.g2>2.5).astype(int).values; O,mo=im(['Avg>2.5','Avg<2.5']); print('O2.5 model %.4f kursy %.4f marża %.3f'%(llb(d['O2.5'].values,yo),llb(O[:,0],yo),mo))
    for nm,k3,k2 in(('średni kurs',['AvgH','AvgD','AvgA'],['Avg>2.5','Avg<2.5']),('najlepszy kurs',['MaxH','MaxD','MaxA'],['Max>2.5','Max<2.5'])):
        K3=d[k3].values;K2=d[k2].values; W3=np.eye(3)[y]; W2=np.c_[yo,1-yo]; P2=np.c_[d['O2.5'],1-d['O2.5']]
        for t,p,k,wy in(('1X2',M,K3,W3),('gole 2,5',P2,K2,W2)):
            for lo,hi in((0,99),(1.05,99),(1.05,1.25),(1.15,99),(1.25,99)):
                s=(p*k>=lo)&(p*k<hi); z=(k*wy)[s]
                if len(z)>30: b=boot(z)-1; print(nm,t,f'ev {lo}-{hi}',len(z),'traf %.3f zwrot %+.1f%% [%+.1f,%+.1f] z podatkiem %+.1f%%'%(wy[s].mean(),(z.mean()-1)*100,*b*100,(z.mean()*.88-1)*100))
    f=A.argmax(1); z=d[['AvgH','AvgD','AvgA']].values[np.arange(len(d)),f]*(f==y); print('zawsze faworyt bukmachera %+.1f%%'%((z.mean()-1)*100),boot(z)*100-100)
    f=M.argmax(1); z=d[['AvgH','AvgD','AvgA']].values[np.arange(len(d)),f]*(f==y); print('zawsze faworyt modelu %+.1f%%'%((z.mean()-1)*100),boot(z)*100-100)
