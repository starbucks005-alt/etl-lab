import pickle; from base import *; O=pickle.load(open('base.pkl','rb')); d=dict(np.load('dogout.npz')); O['body']=(d['W'],d['T']); O['head']=(d['Wh'],d['Th'])
R=np.random.default_rng(1)
for k in('body','head','box','lid','door','bowl','holder','tray','cover','dinner','cam','lock','shelf','tail'):
    V,F=O[k]; T=V[F]; w=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); a=np.linalg.norm(w,axis=1); n=w/(a[:,None]+1e-12); A=T[:,0];e=T[:,1]-A;f=T[:,2]-A; r=[]
    for i in R.choice(len(F),700,p=a/a.sum()):
        u=R.random(2); u=1-u if u.sum()>1 else u; p=A[i]+u[0]*e[i]+u[1]*f[i]; D=-n[i]; h=np.cross(D,f); q=(e*h).sum(1); ok=abs(q)>1e-9; q=np.where(ok,q,1); s=p-A; uu=(s*h).sum(1)/q; c=np.cross(s,e); v=(c@D)/q; t=(f*c).sum(1)/q; g=ok&(uu>=0)&(v>=0)&(uu+v<=1)&(t>1e-4); 
        if g.any(): r.append((t[g].min(),*p.round(1)))
    r.sort(); x=np.array([q[0] for q in r]); print(k,'under 0.8 mm: %.1f%%'%(100*(x<.8).mean()),'under 1.2: %.1f%%'%(100*(x<1.2).mean()),'thinnest',[tuple(round(float(z),1) for z in q) for q in r[:3]])
