"""Dr. O's Meshy foods as four-color print files: solid, flat on the bottom, colors painted on.
python3 food.py NAME SIZE_MM PITCH_MM OUT.3mf   (reads NAME.pos .idx .uv .webp made by dq.mjs)"""
import numpy as np,sys,zipfile
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from skimage import measure
from skimage.color import rgb2lab
# colors: name, print color, and the picture colors that become it. up: which way was up in the model. cut: slice off the bottom, part of the height
P=dict(
 Pizza=('y',.05,[('Tan','#D9A05B',['#d9994f','#e8b878','#c98a45']),('Yellow','#F6CF45',['#f5dd7a','#f3e6a0','#f0cf50']),('Red','#C9252B',['#c4202a','#a81c22','#d8433c']),('Green','#3F8A35',['#4a8a3a','#2f6a2a'])]),
 Burger=('y',.09,[('Gold','#EDB23C',['#e8a24a','#f0c890','#f4c020','#f8e0a0','#d88a30','#f0e8e0']),('Brown','#5A3018',['#5a2c20','#3a1a14','#7a4030']),('Red','#C9252B',['#c01c24','#e04038']),('Green','#4F9A3C',['#7ab84a','#5a9a3a','#a0d070'])]),
 Biscuit=('y',.10,[('Gold','#E0A23C',['#e0982c','#d08020','#f0b850','#e8b060']),('Cream','#F7E6C4',['#f0e4d0','#d8ccb8','#b0a090','#f4e0b8'])]),
 Waffle=('z',.04,[('Gold','#E0A23C',['#e8b050'])]),
 Chicken=('y',.17,[('Orange brown','#B8601F',['#d06818','#a04810','#e08830']),('Cream','#F7E6C4',['#e0d0c0','#c8b8a8','#f0e8e0'])]),
 Cake=('y',.02,[('Cream','#F7E6C4',['#f8f0dc','#f0e8d4','#ffffff']),('Tan','#D9A05B',['#d0a870','#c09058','#b88850']),('Brown','#7A4A28',['#a06840','#804c2c','#905838'])]),
 Dog_biscuit=('y',.05,[('Tan','#D9A05B',['#d0a060'])]),
 Hot_dog=('y',.14,[('Tan','#D9A05B',['#e0a050','#f0d0a0','#d08838','#f4e0c0']),('Red','#B5301F',['#b03020','#801810','#c84830']),('Yellow','#F6C420',['#f4c820','#e8b010'])]),
 Steak=('y',.05,[('Brown red','#8A3F30',['#a05848','#804038','#703028','#5a2820']),('Cream','#EBCFA8',['#e0b8a0','#d8b098','#f0d8c0'])]))
def load(n):
    V=np.fromfile(n+'.pos','<f4').reshape(-1,3).astype(float);T=np.fromfile(n+'.idx','<u4').reshape(-1,3).astype(int);U=np.fromfile(n+'.uv','<f4').reshape(-1,2).astype(float)
    if P[n][0]=='y': V=V[:,[0,2,1]]*[1,-1,1]
    return V,T,U,np.asarray(Image.open(n+'.webp').convert('RGB')).astype(float)/255
def sample(V,T,U,I,step):                                   # points all over the surface, with their picture color
    a,b,c=(V[T[:,k]] for k in range(3)); ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2; q=np.maximum(1,np.ceil(ar/(step*step)*2.6).astype(int)); i=np.repeat(np.arange(len(T)),q)
    r=np.random.default_rng(1).random((len(i),2)); s=np.sqrt(r[:,0]); w=np.c_[1-s,s*(1-r[:,1]),s*r[:,1]]; pt=(V[T[i]]*w[:,:,None]).sum(1); uv=(U[T[i]]*w[:,:,None]).sum(1)%1
    return pt,I[np.minimum((uv[:,1]*I.shape[0]).astype(int),I.shape[0]-1),np.minimum((uv[:,0]*I.shape[1]).astype(int),I.shape[1]-1)]
def build(n,size,h):
    V,T,U,I=load(n); V-=V.min(0); V*=size/(V.max(0)[:2]).max(); pt,col=sample(V,T,U,I,h*.45); pad=4; dim=np.ceil(V.max(0)/h).astype(int)+2*pad+1
    g=np.zeros(dim,bool); k=np.round(pt/h).astype(int)+pad; g[tuple(k.T)]=True
    ball=lambda r:(np.sum(np.mgrid[-r:r+1,-r:r+1,-r:r+1]**2,0)<=r*r+.5)
    f=nd.binary_erosion(nd.binary_fill_holes(nd.binary_dilation(g,ball(2))),ball(2))|g      # seal pinholes, fill, then trim back
    # signed distance: exact near the surface, so the shape stays smooth
    G=np.argwhere(nd.binary_dilation(f,iterations=3)); X=(G-pad)*h; t=cKDTree(pt); d,_=t.query(X,workers=-1); e=nd.binary_erosion(f,iterations=1); s=np.full(dim,-3*h); deep=nd.distance_transform_edt(f)*h; inside=f[tuple(G.T)]; core=e[tuple(G.T)]
    out=nd.distance_transform_edt(~f)*h
    val=np.where(core,np.maximum(d,.25*h),np.where(inside,.30*h,-np.maximum(d,.3*h))); s[tuple(G.T)]=val; s=np.where(f&(deep>2.5*h),deep,s); s=nd.gaussian_filter(s,.8)
    zc=P[n][1]*V[:,2].max(); z=(np.arange(dim[2])-pad)*h; s=np.minimum(s,(z-zc)[None,None,:])           # flat bottom
    lab,m=nd.label(s>0); 
    if m>1: cnt=np.bincount(lab.ravel())[1:]; keep=cnt.argmax()+1; s=np.where((lab>0)&(lab!=keep),-h*.5,s)
    v,tr,_,_=measure.marching_cubes(s,0,method='lewiner'); v=(v-pad)*h; v[:,2]-=zc; tr=tr[:,::-1]
    A=v[tr]; vol=np.einsum('ij,ij->',A[:,0],np.cross(A[:,1],A[:,2]))/6
    if vol<0: tr=tr[:,::-1]; vol=-vol
    # color: each triangle takes the nearest picked color of the picture just there, then tidied so there are no specks
    names=P[n][2]; ref=[(i,rgb2lab(np.array([[int(x[j:j+2],16)/255 for j in(1,3,5)]])[None])[0,0]) for i,c in enumerate(names) for x in c[2]]; R=np.array([r for _,r in ref]); ri=np.array([i for i,_ in ref])
    cen=v[tr].mean(1); q=cen+[0,0,zc]; _,j=t.query(q,k=6,workers=-1); L=rgb2lab(col[j].mean(1)[None])[0]; W=np.array([.55,1,1]); lb=ri[np.argmin((((L[:,None]-R[None])*W)**2).sum(2),1)]
    ct=cKDTree(cen); rad=max(.8,2.6*h); nb=ct.query(cen,k=48,distance_upper_bound=rad,workers=-1)[1]; ok=nb<len(cen); nb=np.where(ok,nb,0)
    for _ in range(4):
        vt=np.stack([((lb[nb]==c)&ok).sum(1) for c in range(len(names))],1); vt[np.arange(len(lb)),lb]+=1; lb=vt.argmax(1)
    import trimesh; M=trimesh.Trimesh(v,tr,process=False); ad=M.face_adjacency; same=lb[ad[:,0]]==lb[ad[:,1]]; import scipy.sparse as sp; N=len(tr)
    for _ in range(2):
        same=lb[ad[:,0]]==lb[ad[:,1]]; nc,cc=sp.csgraph.connected_components(sp.coo_matrix((np.ones(same.sum()),ad[same].T),(N,N)),directed=False); area=np.bincount(cc,M.area_faces); small=area[cc]<(120 if n=='Biscuit' else 22)*(size/100)**2
        if small.any() and (~small).any(): kt=cKDTree(cen[~small]); lb[small]=lb[~small][kt.query(cen[small])[1]]
    return M,lb,names
def write(p,M,lb,names):
    v=M.vertices.copy(); v[:,:2]+=135-(v[:,:2].min(0)+v[:,:2].max(0))/2; code=['4','8','0C','1C']
    x=['<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources><basematerials id="1">'+''.join(f'<base name="{a}" displaycolor="{b}FF"/>' for a,b,_ in names)+'</basematerials><object id="2" type="model" pid="1" pindex="0"><mesh><vertices>']
    x+=[f'<vertex x="{a:.3f}" y="{b:.3f}" z="{c:.3f}"/>' for a,b,c in v]; x.append('</vertices><triangles>'); x+=[f'<triangle v1="{a}" v2="{b}" v3="{c}" pid="1" p1="{l}" paint_color="{code[l]}"/>' for (a,b,c),l in zip(M.faces,lb)]
    x.append('</triangles></mesh></object></resources><build><item objectid="2"/></build></model>')
    with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model',''.join(x))
if __name__=='__main__':
    n,size,h,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; M,lb,names=build(n,size,h); write(out,M,lb,names)
    nz=M.face_normals[:,2]; cz=M.triangles_center[:,2]; flat=M.area_faces[(cz<.05)&(nz<-.9)].sum(); ov=M.area_faces[(nz<-.77)&(cz>.3)].sum()
    print(f"{n} {size:g}: solid {M.is_watertight} pieces {len(M.split(only_watertight=False))} size {np.round(M.extents,1).tolist()} mm, {len(M.faces)} faces, flat {flat:.0f} mm2, steep under {ov:.0f} mm2, colors",{names[i][0]:f'{M.area_faces[lb==i].sum()/M.area*100:.0f}%' for i in range(len(names))})
    np.savez(out.replace('.3mf','.npz'),v=M.vertices,f=M.faces,l=lb,c=[c[1] for c in names])
