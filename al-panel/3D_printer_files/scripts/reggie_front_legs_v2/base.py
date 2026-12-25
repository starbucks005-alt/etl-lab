import numpy as np, manifold3d as mf
from manifold3d import CrossSection as CS, Manifold as MM
RD=mf.JoinType.Round
def load(side):
    d=np.load(f'in/{side}.npz'); V=d['V'].astype(float); F=d['F'].astype(np.uint64)
    if side=='right': V=V*[-1,1,1]+[270,0,0]; F=F[:,::-1].copy()   # worked on as if it were the left leg: outer side is +x
    M=MM(mf.Mesh64(V,F)); return M,V,F.astype(int),d['K']
def ray(V,F,o,d):
    o=np.array(o,float);d=np.array(d,float);a=V[F[:,0]];e1=V[F[:,1]]-a;e2=V[F[:,2]]-a;h=np.cross(d,e2);det=(e1*h).sum(1);ok=np.abs(det)>1e-12;iv=np.where(ok,1/np.where(ok,det,1),0)
    s=o-a;u=(s*h).sum(1)*iv;q=np.cross(s,e1);v=(q@d)*iv;t=(e2*q).sum(1)*iv
    return np.sort(t[ok&(u>=0)&(v>=0)&(u+v<=1)])
