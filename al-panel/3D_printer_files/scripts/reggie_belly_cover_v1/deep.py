import pickle,numpy as np,trimesh,manifold3d as mf
from scipy.spatial import cKDTree
D=pickle.load(open('hatch/set.pkl','rb'))
def back(k): v,f=D[k];return trimesh.Trimesh(v[:,[0,2,1]],f[:,::-1],process=False)
c,t=back('cover'),back('trayP');print('volumes cm3',round(c.volume/1000,1),round(t.volume/1000,1),c.is_watertight,t.is_watertight)
M=lambda m:mf.Manifold(mf.Mesh(m.vertices.astype(np.float32),m.faces.astype(np.uint32)))
mid=trimesh.load('hatch/mid.ply',process=True)
P=trimesh.sample.sample_surface(mid,1500000,seed=3)[0];P=P[(P[:,1]<75)&(P[:,2]>25)&(P[:,2]<162)]
def inside(m,P):
    k=np.zeros(len(P),bool);A=m.triangles[:,:,[0,2]];Y=m.triangles[:,:,1];b0,b1=A.min(1),A.max(1);cnt=np.zeros(len(P),int)
    order=np.argsort(P[:,0]);Q=P[order]
    for a,y,l,h in zip(A,Y,b0,b1):
        i,j=np.searchsorted(Q[:,0],[l[0],h[0]])
        if i==j: continue
        q=Q[i:j];w=q[:,[0,2]]-a[0];v0,v1=a[1]-a[0],a[2]-a[0];d=v0[0]*v1[1]-v1[0]*v0[1]
        if abs(d)<1e-12: continue
        u=(w[:,0]*v1[1]-v1[0]*w[:,1])/d;v=(v0[0]*w[:,1]-w[:,0]*v0[1])/d;r=(u>=0)&(v>=0)&(u+v<1)&(y[0]+u*(y[1]-y[0])+v*(y[2]-y[0])>q[:,1]);cnt[order[i:j][r]]+=1
    return cnt%2==1
import sys
f=c

print(len(c.faces));P=P[::3];k=inside(f,P);q=P[k];S=trimesh.sample.sample_surface(c,1500000,seed=1)[0];d=cKDTree(S).query(q)[0]
print('deepest touch mm',d.max().round(2),'over .15',(d>.15).sum());b=q[d>.12]
u=abs(b[:,0]-134.4);w=abs(b[:,2]-94.6);print('corner',((u>36)&(w>45)).sum(),'side',((u>36)&(w<=45)).sum(),'end',((u<=36)).sum());print(np.c_[b,d[d>.12]][::max(1,len(b)//14)].round(2))
