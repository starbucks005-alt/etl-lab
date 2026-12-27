import pickle,numpy as np,trimesh
from PIL import Image
D=pickle.load(open('hatch/set.pkl','rb'));import manifold3d as mf
def back(k): v,f=D[k];return trimesh.Trimesh(v[:,[0,2,1]],f[:,::-1],process=False)
c,tp=back('cover'),back('trayP');v,f=D['tray'];t=trimesh.Trimesh(v*[-1,1,1],f[:,::-1],process=False)
M=lambda m:mf.Manifold(mf.Mesh(m.vertices.astype(np.float32),m.faces.astype(np.uint32)))
best=None
for a in np.arange(-14,14.1,1):
    r=trimesh.transformations.rotation_matrix(np.radians(a),[1,0,0]);y=(c.vertices@r[:3,:3].T);base=y[y[:,2]<y[:,2].min()+3];off=abs((c.center_mass@r[:3,:3].T)[1]-base[:,1].mean())
    if best is None or off<best[0]: best=(off,a)
print('stand it at',best)
r=trimesh.transformations.rotation_matrix(np.radians(best[1]),[1,0,0]);b=c.copy();b.apply_transform(r);z=b.bounds[0][2]
k=M(b).trim_by_plane((0,0,1),float(z+1.6));q=k.to_mesh();b=trimesh.Trimesh(q.vert_properties[:,:3],q.tri_verts,process=False);b.apply_translation(-np.r_[b.bounds.mean(0)[:2],b.bounds[0][2]])
n=b.face_normals;A=b.area_faces;bot=(b.triangles_center[:,2]<.05);print('flat on the plate mm2',A[bot&(n[:,2]<-.9)].sum().round(1),'steep underside mm2',A[(n[:,2]<-.75)&~bot].sum().round(1),'pieces',len(k.decompose()));q_=(n[:,2]<-.75)&~bot;H_=np.histogram(b.triangles_center[q_][:,2],bins=np.arange(0,125,8),weights=A[q_])[0].round(0);print('steep by height',H_)
b.apply_translation([0,-35,0]);t.apply_translation([0,55,-t.bounds[0][2]]);
for m in(b,t): m.apply_translation([135,130,0]); m.merge_vertices()
s=trimesh.Scene();s.add_geometry(b,geom_name='cover_stands_on_its_edge');s.add_geometry(t,geom_name='battery_tray_flat');o='named/17_Reggie_battery_cover_and_tray_Co_v1.3mf';s.export(o)
w=trimesh.load(o);print('saved',{k:(g.extents.round(1).tolist(),g.is_watertight) for k,g in w.geometry.items()},'box',w.bounds.round(1).tolist())
mid=trimesh.load('hatch/mid.ply',process=False)
def rend(L,R,W,H,ppm,ce):
    P=[];N=[];C=[]
    for m,col,cnt in L:
        p,fi=trimesh.sample.sample_surface(m,cnt,seed=2);P.append(p);N.append(m.face_normals[fi]);C.append(np.tile(col,(cnt,1)))
    P,N,C=map(np.vstack,(P,N,C));n=N@R.T;q=(P-ce)@R.T;i=(H/2-q[:,1]*ppm).astype(int);j=(W/2+q[:,0]*ppm).astype(int);k=(i>=0)&(i<H)&(j>=0)&(j<W)&(n[:,2]>0);i,j,z,n,C=i[k],j[k],q[k,2],n[k],C[k];o=np.argsort(z);im=np.full((H,W,3),245,np.uint8);L_=np.array([-.45,.55,.7]);L_/=np.linalg.norm(L_);im[i[o],j[o]]=(C*(.35+.65*np.clip(n@L_,0,1))[:,None])[o];return im
rot=lambda ax,a:trimesh.transformations.rotation_matrix(np.radians(a),ax)[:3,:3]
cu,gr,bk=(205,120,75),(150,150,155),(62,62,68)
V=rot([1,0,0],-90)
A1=rend([(mid,bk,9000000),(c,cu,3000000)],rot([1,0,0],12)@rot([0,1,0],28)@V,1000,900,4.3,np.array([135,120,83]))
B1=rend([(c,cu,4000000),(tp,gr,2500000)],rot([1,0,0],25)@rot([0,1,0],30)@rot([0,1,0],180)@V,1000,900,6.2,(c.bounds.mean(0)+tp.bounds.mean(0))/2)
Image.fromarray(np.hstack([A1,B1])).save('named/reggie_battery_cover_v1.png')
