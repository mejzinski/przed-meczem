"""Model Poissona siły ataku/obrony z wygaszaniem starych meczów i poprawką Dixona-Colesa."""
import numpy as np, scipy.sparse as sp
from scipy.stats import poisson
MAX=11
class Model:
    def __init__(s,polowa=365,ridge=8.,wymiary=None): s.polowa,s.ridge=polowa,ridge; s.beta=None
    def fit(s,d,dzis,nowe=None):
        d=d[d.data<dzis]; wiek=(dzis-d.data).dt.days.values; ok=wiek<s.polowa*5; d=d[ok]; wiek=wiek[ok]
        w=np.exp(-np.log(2)*wiek/s.polowa)*(d.waga.values if 'waga' in d else 1)
        T=sorted(set(d.gosp)|set(d.gosc)); s.idx={t:i for i,t in enumerate(T)}; k=len(T); n=len(d)
        a=d.gosp.map(s.idx).values; b=d.gosc.map(s.idx).values
        r=np.arange(n); one=np.ones(n)
        # kolumny: stała, własne boisko, atak(k), obrona(k)
        X=sp.vstack([sp.csr_matrix((np.r_[one,d.dom.values,one,-one],(np.r_[r,r,r,r],np.r_[0*r,0*r+1,2+a,2+k+b])),(n,2+2*k)),
                     sp.csr_matrix((np.r_[one,one,-one],(np.r_[r,r,r],np.r_[0*r,2+b,2+k+a])),(n,2+2*k))]).tocsr()
        y=np.r_[d.g1.values,d.g2.values].astype(float); W=np.r_[w,w]
        P=np.r_[1e-6,1e-6,np.full(2*k,s.ridge)]; be=np.zeros(2+2*k); be[0]=np.log(max(.5,np.average(y,weights=W)))
        for _ in range(12):
            mu=np.exp(np.clip(X@be,-5,3)); g=X.T@(W*(y-mu))-P*be
            H=(X.T@X.multiply((W*mu)[:,None])).toarray()+np.diag(P); st=np.linalg.solve(H,g); be+=st
            if abs(st).max()<1e-5: break
        s.k=k; s.beta=be; mu=np.exp(X@be); l,m=mu[:n],mu[n:]; g1,g2=d.g1.values,d.g2.values
        best=None
        for rho in np.arange(-.2,.11,.01):
            t=np.ones(n); z=(g1==0)&(g2==0); t[z]=1-l[z]*m[z]*rho; z=(g1==0)&(g2==1); t[z]=1+l[z]*rho
            z=(g1==1)&(g2==0); t[z]=1+m[z]*rho; z=(g1==1)&(g2==1); t[z]=1-rho
            L=(w*np.log(np.clip(t,1e-6,None))).sum()
            if best is None or L>best[0]: best=(L,rho)
        s.rho=best[1]
        h=d.h1.notna().values; s.udzial=(w[h]*(d.h1+d.h2).values[h]).sum()/max(1e-9,(w[h]*(g1+g2)[h]).sum()) if h.sum()>50 else .45
        s.n_eff={t:0. for t in T}
        for t,x in zip(np.r_[d.gosp.values,d.gosc.values],W): s.n_eff[t]+=x
        return s
    def lam(s,A,B,dom=1):
        g=lambda t,o:s.beta[2+o*s.k+s.idx[t]] if t in s.idx else -.12
        return (np.exp(s.beta[0]+s.beta[1]*dom+g(A,0)-g(B,1)),np.exp(s.beta[0]+g(B,0)-g(A,1)))
def macierz(l,m,rho):
    M=np.outer(poisson.pmf(range(MAX),l),poisson.pmf(range(MAX),m))
    M[0,0]*=1-l*m*rho; M[0,1]*=1+l*rho; M[1,0]*=1+m*rho; M[1,1]*=1-rho
    return M/M.sum()
I,J=np.indices((MAX,MAX))
def rynki(l,m,rho,u):
    M=macierz(l,m,rho); H=macierz(l*u,m*u,rho if abs(rho)<.1 else 0)
    f=lambda Q:(Q[I>J].sum(),Q[I==J].sum(),Q[I<J].sum())
    r=dict(zip(('1','X','2'),f(M))); r.update(zip(('P1','PX','P2'),f(H)))
    for x in(1.5,2.5,3.5): r[f'O{x}']=M[I+J>x].sum()
    r['BTTS']=M[(I>0)&(J>0)].sum(); r['PO0.5']=1-H[0,0]; r['PO1.5']=H[I+J>1.5].sum(); return r
