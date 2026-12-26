import zipfile,re,numpy as np,scipy.sparse as sp,scipy.sparse.csgraph as gr,sys
f_=sys.argv[1]
t=zipfile.ZipFile(f_).read('3D/3dmodel.model').decode()
v=np.array(re.findall(r'<vertex x="([-\d.]+)" y="([-\d.]+)" z="([-\d.]+)"',t),float);f=np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',t),int)
_,ix=np.unique(v,axis=0,return_inverse=True);g=ix.ravel()[f];N=ix.max()+1
k,l=gr.connected_components(sp.coo_matrix((np.ones(2*len(g)),(np.r_[g[:,0],g[:,1]],np.r_[g[:,1],g[:,2]])),(N,N)),False)
c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);w=np.bincount(l[g[:,0]],np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]]))/6,k)
print(f_);print(' solids',(w>0).sum(),'sealed pockets mm3',np.round(-w[w<0],3))
A=np.linalg.norm(c,axis=1)/2;nz=c[:,2]/(2*A+1e-12);z=v[f][:,:,2].mean(1);o=(nz<-.75)&(z>.3)
h=np.round(z[o]*2)/2
for q in np.unique(h):
    a=A[o][h==q].sum()
    if a>25:
        m=v[f[o][h==q]].reshape(-1,3);r=np.hypot(m[:,0]-135,m[:,1]-135);print('  faces down at height %.1f mm: %.0f mm2, x %.0f..%.0f y %.0f..%.0f'%(q,a,m[:,0].min(),m[:,0].max(),m[:,1].min(),m[:,1].max()))
