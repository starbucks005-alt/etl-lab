import numpy as np,sys; sys.path.insert(0,'.'); from manifold3d import CrossSection as CS
def area(p): return np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])/2
def wall(ps,step=.5):   # thickness going inward from the outer outline: straight in, first exit; 0 where the outline is not closed round
    ps=[np.asarray(p,float) for p in ps]; o=max(ps,key=area); A=np.vstack(ps); B=np.vstack([np.roll(p,-1,0) for p in ps]); out=[]
    e=np.roll(o,-1,0)-o; l=np.linalg.norm(e,axis=1)
    for a,d,n in zip(o,e,l):
        if n<1e-6: continue
        d=d/n; nn=np.array([-d[1],d[0]])
        for t in np.arange(step/2 if n>step/2 else n/2,n,step):
            c=a+d*t+nn*1e-4; ab=B-A; w=A-c; den=nn[0]*ab[:,1]-nn[1]*ab[:,0]; 
            with np.errstate(all='ignore'): s=(w[:,0]*ab[:,1]-w[:,1]*ab[:,0])/den; u=(w[:,0]*nn[1]-w[:,1]*nn[0])/den
            s=s[(np.abs(den)>1e-12)&(u>=0)&(u<=1)&(s>0)]; 
            if len(s): out.append(s.min())
    return np.array(out),sum(area(p)>0.3 for p in ps),sum(area(p)<-300 for p in ps)
def wall_out(ps,step=.5):   # the same, but from the inside face outward
    ps=[np.asarray(p,float) for p in ps]; h=min(ps,key=area); A=np.vstack(ps); B=np.vstack([np.roll(p,-1,0) for p in ps]); ab=B-A; out=[]; e=np.roll(h,-1,0)-h; l=np.linalg.norm(e,axis=1)
    for a,d,n in zip(h,e,l):
        if n<1e-6: continue
        d=d/n; nn=np.array([-d[1],d[0]])
        for t in np.arange(step/2 if n>step/2 else n/2,n,step):
            w=A-(a+d*t+nn*1e-4); den=nn[0]*ab[:,1]-nn[1]*ab[:,0]; den=np.where(np.abs(den)<1e-12,np.nan,den); s=(w[:,0]*ab[:,1]-w[:,1]*ab[:,0])/den; u=(w[:,0]*nn[1]-w[:,1]*nn[0])/den; s=s[(u>=0)&(u<=1)&(s>0)]
            if len(s): out.append(s.min())
    return np.array(out)
if __name__=='__main__':
    import os,pickle; from build import *
    for s in('left','right'):
        M,V,F,K=load(s)
        for d in(.05,.3,.6,1,2,3,4,5,6,7,8,9,10,12,15,20,30):
            w,n,h=wall(M.slice(160.05-d).to_polygons()); print('front',s,'%.1f mm down'%d,'least %.2f median %.2f'%(w.min(),np.median(w)),'under 1 mm: %d%%'%(100*(w<1).mean()),'separate bits',n,'closed ring' if h else 'OPEN')
    S=pickle.load(open('body_2.pkl','rb'))
    for k in S:
        if 'rear' in k:
            t=max(z for z,_ in S[k])+.3
            for z,ps in S[k]: w,n,h=wall(ps); print(k,'%.1f mm down'%(t-z),'least %.2f median %.2f'%(w.min(),np.median(w)),'under 1 mm: %d%%'%(100*(w<1).mean()),'bits',n,'closed' if h else 'OPEN')
