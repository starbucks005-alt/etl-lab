import re,zipfile,glob,numpy as np,manifold3d as mf
f=glob.glob('/root/.claude/uploads/9e4bb2d2*/acf1427c*.3mf')[0]
t=zipfile.ZipFile(f).read('3D/3dmodel.model').decode()
V=np.array(re.findall(r'<vertex x="([-\d.e]+)" y="([-\d.e]+)" z="([-\d.e]+)"',t),float)
r=re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"[^>]*paint_color="(\w+)"',t);T=np.array([[int(a),int(b),int(c)] for a,b,c,_ in r]);L=np.array([['4','8','0C','1C'].index(c) for *_,c in r])
nk=np.array([134.31,219.21,107.56]);n=np.array([-.014,.8441,.536]);n/=np.linalg.norm(n);x=np.array([1.,0,0]);x=x-n*(x@n);x/=np.linalg.norm(x);y=np.cross(n,x);F=np.column_stack([x,y,n])
W=(V-nk)@F
OID=mf.Manifold.reserve_ids(1)
M=mf.Manifold(mf.Mesh(vert_properties=W.astype(np.float32),tri_verts=T.astype(np.uint32),run_index=np.array([0,3*len(T)],np.uint32),run_original_id=np.array([OID],np.uint32),face_id=np.arange(len(T),dtype=np.uint32)));print(M.status(),OID)
OLD=(np.array([126.1,223.6,99.9])-nk)@F
