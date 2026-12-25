"""Would a 3.2 mm bore for a 3 mm LED reach each eye from the servo socket? Reports the least wall round it."""
from dog import *; import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc; from manifold3d import Manifold
h=make()['head']; H=M_(*arr(h)); s=np.load('skin.npz'); 
O=pickle.load(open('base.pkl','rb')) if 0 else None
# picture ray for the eye on the +x side
import pickle; from pic import scene
S=scene(); f=np.array((1,-.5,.34),float); f/=np.linalg.norm(f); r=np.cross((0,0,1),f); r/=np.linalg.norm(r); u=np.cross(f,r); R=np.stack([r,u,f]); A=np.vstack([p[0] for p in S])@R.T; lo,hi=A.min(0),A.max(0); c=(lo+hi)/2; k=min(2000/(hi-lo)[0],1700/(hi-lo)[1])*.94
def un(px,py): q=np.array([(px-1000)/k+c[0],(850-py)/k+c[1],0]); o=q@R; t=H.ray_cast(tuple(o+f*400),tuple(o-f*400)); return np.array(t[0].position)
e1=un(720,289); print('eye +x',e1.round(1))
# head's own middle plane: turn of about 14 degrees; mirror by the best match of the skin
V=arr(h)[0]; V=V[V[:,2]>135]; from scipy.spatial import cKDTree; T=cKDTree(V); best=None
for a in range(-30,31,2):
    n=np.array([np.cos(np.radians(a)),np.sin(np.radians(a)),0])
    for o in np.arange(-12,12.1,1.5):
        W=V[::9]; m=W-2*((W@n-o)[:,None])*n; d=np.median(T.query(m)[0]); 
        if best is None or d<best[0]: best=(d,a,o,n)
d,a,o,n=best; e2=T.data[T.query(e1-2*(e1@n-o)*n)[1]]; print('mirror fit',round(d,2),'mm at',a,'deg; eye -x',e2.round(1))
c0=np.array([4.1,-49.1,126]); N=FN[:,2]; 
for nm,e in(('+x',e1),('-x',e2)):
    res=[]
    for hh in(16,20,24):
        p=c0+N*hh; v=e-p; L=np.linalg.norm(v); v/=L; 
        def cyl_(R,a,b):
            z=v; x=np.cross(z,(0,0,1)); x/=np.linalg.norm(x); y=np.cross(z,x); q=p+v*a; return Manifold.cylinder(b-a,R,R,32).transform(np.c_[np.stack([x,y,z],1),q])
        w=0
        for R_ in np.arange(1.6,5,.2):
            if (cyl_(R_,1,L-7)-H).volume()>.05: break
            w=R_-1.6
        res.append((hh,round(L,1),round(float(w),1)))
    print('eye',nm,'(start height, length, wall round a 3.2 mm bore)',res)
