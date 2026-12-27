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
f=c.simplify_quadric_decimation(face_count=60000) if len(c.faces)>90000 else c
for n,m in(('cover',f),('tray',t)):
    k=inside(m,P);print(n,'middle points inside it',k.sum(),'of',len(P), P[k].min(0).round(1) if k.any() else '',P[k].max(0).round(1) if k.any() else '')
# tray and pack straight in through the opening
print('tray box x',t.bounds[:,0].round(1),'z',t.bounds[:,2].round(1),'opening x 94.5 to 174.3, z 45.6 to 143.4')
# thickness from ball test
import scipy.ndimage as nd
g=c.voxelized(.35).fill().matrix;g=np.pad(g,8);e=nd.distance_transform_edt(g)*.35
for d in(1.0,1.5,2.0):
    core=e>=d/2;op=nd.distance_transform_edt(~core)*.35<d/2+.2;l=g&~op;lab,n=nd.label(l);z=nd.sum(l,lab,range(1,n+1)) if n else [0];w=np.argsort(z)[::-1][:3]+1;cm=nd.center_of_mass(l,lab,w) if n else [];print('at',[np.round(c.voxelized(.35).translation+(np.array(q)-8)*.35 if 0 else c.bounds[0]+(np.array(q)-8)*.35,0).tolist() for q in cm]);print('thinner than',d,'mm: largest patch mm3',round(float(max(z))*.35**3,2),'total',round(float(np.sum(z))*.35**3,1))
