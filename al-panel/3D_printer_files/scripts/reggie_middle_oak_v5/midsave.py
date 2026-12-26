import pickle,re,zipfile,glob,sys,numpy as np,manifold3d as mf
v,f,cc,_,_=pickle.load(open('mid3.pkl','rb'));u=np.round(v,4);p1={'4':0,'8':1,'0C':2}
x='<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources><basematerials id="1">'+''.join(f'<base name="{a}" displaycolor="{b}"/>' for a,b in zip(('Black','Oak','Brown'),('#202022FF','#B07E4CFF','#603C28FF')))+'</basematerials><object id="2" type="model" pid="1" pindex="0"><mesh><vertices>'+''.join('<vertex x="%.4f" y="%.4f" z="%.4f"/>'%tuple(p) for p in u)+'</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d" pid="1" p1="%d" paint_color="%s"/>'%(*t,p1[c],c) for t,c in zip(f,cc))+'</triangles></mesh></object></resources><build><item objectid="2"/></build></model>'
fn='send/15_Reggie_middle_most_oak_v5.3mf';src=zipfile.ZipFile('out/2_Reggie_neck_piece_v1.3mf')
with zipfile.ZipFile(fn,'w',zipfile.ZIP_DEFLATED) as z:
    for n in('[Content_Types].xml','_rels/.rels'): z.writestr(n,src.read(n))
    z.writestr('3D/3dmodel.model',x)
t=zipfile.ZipFile(fn).read('3D/3dmodel.model').decode()
V=np.array(re.findall(r'<vertex x="([-\d.]+)" y="([-\d.]+)" z="([-\d.]+)"',t),float);T=np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',t),int);C=re.findall(r'paint_color="(\w+)"',t)
m=mf.Manifold(mf.Mesh(vert_properties=V.astype(np.float32),tri_verts=T.astype(np.uint32)));A=np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1)/2;C=np.array(C);i=T.astype(np.int64);e=np.sort(np.vstack([i[:,[0,1]],i[:,[1,2]],i[:,[2,0]]]),1);_,n=np.unique(e,axis=0,return_counts=True)
print(m.status(),'cm3',round(m.volume()/1000,1),'pieces',len(m.decompose()),'size',np.ptp(V,axis=0).round(1),'edges not shared by two faces',int((n!=2).sum()),'zero faces',int((A==0).sum()),'colors',{c:round(100*A[C==c].sum()/A.sum()) for c in np.unique(C)});import os;print(os.path.getsize(fn)//1024,'KB')
