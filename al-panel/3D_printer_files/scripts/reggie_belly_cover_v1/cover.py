# Reggie belly battery cover: a riveted copper plate that sits in the printed middle's belly opening, and a flat battery tray that screws behind it
import trimesh,numpy as np,manifold3d as mf,pickle
from scipy import ndimage as nd
MA=mf.Manifold;CS=mf.CrossSection
m=trimesh.load('hatch/mid.ply',process=False);T=m.triangles
S=.5;X=np.arange(76,193.01,S);Z=np.arange(26,161.01,S);h=np.full((len(Z),len(X)),1e9)
k=(T[:,:,1].min(1)<80)&(T[:,:,0].max(1)>76)&(T[:,:,0].min(1)<193)&(T[:,:,2].max(1)>26)&(T[:,:,2].min(1)<161)
e=1e-3
for t in T[k]:
    a=t[:,[0,2]];lo=a.min(0);hi=a.max(0);i0,i1=np.searchsorted(X,[lo[0]-e,hi[0]+e]);j0,j1=np.searchsorted(Z,[lo[1]-e,hi[1]+e])
    if i0==i1 or j0==j1: continue
    v0=a[1]-a[0];v1=a[2]-a[0];d=v0[0]*v1[1]-v1[0]*v0[1]
    if abs(d)<1e-9: continue
    gx,gz=np.meshgrid(X[i0:i1]-a[0,0],Z[j0:j1]-a[0,1]);u=(gx*v1[1]-v1[0]*gz)/d;v=(v0[0]*gz-gx*v0[1])/d
    q=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6);y=t[0,1]+u*(t[1,1]-t[0,1])+v*(t[2,1]-t[0,1])
    b=h[j0:j1,i0:i1];b[q]=np.minimum(b[q],y[q])
GX,GZ=np.meshgrid(X,Z);has=h<78
A=lambda x,z:(lambda p,q:np.stack([p**i*q**j for i in range(5) for j in range(5) if i+j<=4],-1))((x-134.4)/60,(z-92.6)/60)
rx0,rx1,rz0,rz1=88.2,180.6,37.9 if False else 39.0,149.0
def edge(line,ax): return ax[np.where(np.abs(np.diff(line))>1.6)[0]]
print('step edges x @z70',edge(h[np.searchsorted(Z,70)],X),' z @x120',edge(h[:,np.searchsorted(X,120)],Z))
pickle.dump((X,Z,h),open('hatch/h.pkl','wb'))
