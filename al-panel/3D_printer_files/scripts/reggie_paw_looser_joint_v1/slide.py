import numpy as np,manifold3d as mf,sys
from an import load
A=np.degrees(np.arctan(.39));MM=mf.Manifold
def man(f,leg):
    V,T,C=load(f)
    if leg: V=V*[1,-1,-1]
    m=MM(mf.Mesh64(V.astype(float),T.astype(np.uint64)));assert m.status()==mf.Error.NoError;return m.rotate((A,0,0))
def big(cs): return max(cs.decompose(),key=lambda c:abs(c.area()))
def fillc(cs):
    ps=[p for p in cs.to_polygons() if np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])>0];return mf.CrossSection([max(ps,key=lambda p:np.ptp(p[:,0])*np.ptp(p[:,1]))])
def hole(cs):
    ps=[p[::-1] for p in cs.to_polygons() if np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])<0];return mf.CrossSection([max(ps,key=lambda p:np.ptp(p[:,0])*np.ptp(p[:,1]))]) if ps else None
def rim(m,lo,hi):   # height of the biggest flat ring
    g=m.to_mesh64();V=np.array(g.vert_properties)[:,:3];T=np.array(g.tri_verts).astype(int);a=V[T[:,1]]-V[T[:,0]];b=V[T[:,2]]-V[T[:,0]];n=np.cross(a,b);L=np.linalg.norm(n,axis=1)/2;k=np.abs(n[:,2])/2>L*.9999;z=V[T].mean(1)[:,2]
    h,e=np.histogram(z[k],bins=np.arange(z.min()-.05,z.max()+.1,.1),weights=L[k]);o=np.argsort(-h)[:6];return [(round(e[i]+.05,2),round(h[i])) for i in o]
if __name__=='__main__':
    for side,l,p in(('left','out4/06_Reggie_front_left_leg_Bl-Oa-Br-Co_v6.3mf','out3/08_Reggie_front_left_paw_Bl-Oa-Br_v3.3mf'),('right','out4/07_Reggie_front_right_leg_Bl-Oa-Br-Co_v6.3mf','out3/09_Reggie_front_right_paw_Bl-Oa-Br_v4.3mf')):
        L=man(l,1);P=man(p,0);bl=L.bounding_box();print('==',side,'leg low z',round(bl[2],2),'flat rings leg',rim(L,0,0),'paw',rim(P,0,0),flush=True)
        t=bl[2]+1.0;c=fillc(L.slice(t));print(' collar outline',np.round(c.bounds(),2),round(c.area()))
        top=P.bounding_box()[5]
        for d in(3,6,9,12,15): 
            h=hole(P.slice(top-d));print('  paw socket',d,'below top',None if h is None else (np.round(h.bounds(),2),round(h.area())))
