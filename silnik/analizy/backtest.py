import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),".."))
import sys,itertools,time
from multiprocessing import Pool
from dane import *; from model import *
def chod(d,maska,polowa,ridge,krok=7):
    t=d[maska]; out=[]; 
    if len(t)==0: return pd.DataFrame()
    blok=(t.data-t.data.min()).dt.days//krok
    for _,g in t.groupby(blok):
        m=Model(polowa,ridge).fit(d,g.data.min())
        for x in g.itertuples():
            l,mm=m.lam(x.gosp,x.gosc,x.dom); r=rynki(l,mm,m.rho,m.udzial)
            r.update(data=x.data,gosp=x.gosp,gosc=x.gosc,g1=x.g1,g2=x.g2,h1=x.h1,h2=x.h2,l=l,m=mm,dom=x.dom,sezon=x.sezon,turniej=getattr(x,'turniej',''),
                neff=min(m.n_eff.get(x.gosp,0),m.n_eff.get(x.gosc,0))); out.append(r)
    return pd.DataFrame(out)
def wynik(a,b): return np.where(a>b,0,np.where(a==b,1,2))
def ll3(p,y): return -np.log(np.clip(np.asarray(p)[np.arange(len(y)),y],1e-9,1)).mean()
def llb(p,y): p=np.clip(p,1e-9,1-1e-9); return -(y*np.log(p)+(1-y)*np.log(1-p)).mean()
def zad(a):
    z,k,po,ri=a
    d=europa() if z=='EU' else liga(z)
    mk=d.sezon.isin(k) & ((d.turniej=='cl') if z=='EU' else True)
    r=chod(d,mk,po,ri); return a,r
def repr_zad(a):
    od,do,po,ri=a; d=reprezentacje(); d['waga']=np.where(d.turniej=='Friendly',.5,1.)
    mk=(d.data>=od)&(d.data<do)&d.turniej.isin(['FIFA World Cup','FIFA World Cup qualification','UEFA Euro','UEFA Euro qualification','UEFA Nations League','Copa América'])
    return a,chod(d,mk,po,ri,14)
def ocen(r): return ll3(r[['1','X','2']],wynik(r.g1,r.g2)), llb(r['O2.5'].values,(r.g1+r.g2>2.5).values)
if __name__=='__main__':
    t0=time.time(); W=('2021-22','2022-23'); T=('2023-24','2024-25','2025-26','2026-27')
    with Pool() as P:
        G=list(itertools.product([180,365,700],[3.,10.]))
        R=P.map(zad,[(z,W,*g) for z in LIGI for g in G],1); 
        print('strojenie lig'); sc={g:np.mean([ocen(r) for a,r in R if a[2:]==g],0) for g in G}
        for g,v in sc.items(): print(g,v.round(4))
        gl=min(sc,key=lambda g:sc[g].sum())
        GE=[(365,3.),(365,8.),(700,3.),(700,8.)]
        R=P.map(zad,[('EU',W,*g) for g in GE],1); se={a[2:]:ocen(r) for a,r in R}; print('LM',se); ge=min(se,key=lambda g:sum(se[g]))
        GR=[(500,2.),(900,2.),(900,5.),(1500,2.)]
        R=P.map(repr_zad,[('2021-01-01','2023-01-01',*g) for g in GR],1); sr={a[2:]:ocen(r) for a,r in R}; print('Rep',sr); gr=min(sr,key=lambda g:sum(sr[g]))
        print('wybrane',gl,ge,gr,round(time.time()-t0))
        A=P.map_async(zad,[(z,T,*gl) for z in LIGI]+[('EU',T,*ge)],1); B=P.map_async(repr_zad,[('2023-01-01','2027-01-01',*gr)])
        res={LIGI.get(a[0],'Liga Mistrzów'):r for a,r in A.get()}; res['Reprezentacje']=B.get()[0][1]
    pd.concat([r.assign(roz=k) for k,r in res.items()]).to_pickle('test.pkl'); print('czas',round(time.time()-t0))
