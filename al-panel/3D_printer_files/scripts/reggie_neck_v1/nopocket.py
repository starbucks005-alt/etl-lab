# removes sealed inside pockets from a finished print file, touching nothing on the outside
import zipfile,re,sys,numpy as np,scipy.sparse as sp,scipy.sparse.csgraph as gr,manifold3d as mf
src,dst=sys.argv[1:3];Z=zipfile.ZipFile(src);t=Z.read('3D/3dmodel.model').decode()
v=np.array(re.findall(r'<vertex x="([-\d.]+)" y="([-\d.]+)" z="([-\d.]+)"',t),float)
L=re.findall(r'<triangle [^>]*/>',t);f=np.array([re.search(r'v1="(\d+)" v2="(\d+)" v3="(\d+)"',q).groups() for q in L],int)
_,ix=np.unique(v,axis=0,return_inverse=True);g=ix.ravel()[f];N=ix.max()+1
k,l=gr.connected_components(sp.coo_matrix((np.ones(2*len(g)),(np.r_[g[:,0],g[:,1]],np.r_[g[:,1],g[:,2]])),(N,N)),False)
w=np.bincount(l[g[:,0]],np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]]))/6,k)
keep=w[l[g[:,0]]]>0;print('removed',(~keep).sum(),'faces of',len(f))
a=t.index('<triangles>')+11;b=t.index('</triangles>');t=t[:a]+''.join(q for q,o in zip(L,keep) if o)+t[b:]
with zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as o:
    for n in Z.namelist(): o.writestr(n,t if n.endswith('3dmodel.model') else Z.read(n))
m=mf.Manifold(mf.Mesh(vert_properties=v.astype(np.float32),tri_verts=f[keep].astype(np.uint32)));print(m.status(),'cm3',round(m.volume()/1000,1))
