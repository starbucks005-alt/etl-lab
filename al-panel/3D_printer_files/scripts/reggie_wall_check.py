# Dr. O's rule, 2026-12-26: no thin walls and no gaps in any new file. This finds the thin walls in a print file, and thickens the lip of joining ring J1.
# py reggie_wall_check.py list <file.3mf> [thinnest wall in mm]
# py reggie_wall_check.py ring <old ring .3mf> <new ring .3mf> <the body piece its lip goes into .3mf>
import re,sys,os,zipfile
import numpy as np, manifold3d as mf
CS=mf.CrossSection;J=mf.JoinType.Round;ADD=mf.OpType.Add
def load(p):
    t=zipfile.ZipFile(p).read('3D/3dmodel.model').decode()
    V=np.array(re.findall(r'<vertex x="([-\d.e]+)" y="([-\d.e]+)" z="([-\d.e]+)"',t),float)
    T=np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',t),int)
    return t,V,T,mf.Manifold(mf.Mesh(vert_properties=V.astype(np.float32),tri_verts=T.astype(np.uint32)))
sg=lambda q:.5*(np.dot(q[:,0],np.roll(q[:,1],-1))-np.dot(q[:,1],np.roll(q[:,0],-1)))
thin=lambda s,w:s-s.offset(-w/2,J).offset(w/2+.03,J)
def solid(c): return CS.batch_boolean([CS([q]) for q in c.to_polygons() if sg(q)>0],ADD)
def room(s):
    r=[c for c in (solid(s)-s).decompose() if c.area()>5000]; return r[0] if r else CS()
def spots(M,w,step=.4):
    H=M.bounding_box()[5];P=[]
    for h in np.arange(.1,H,step):
        for c in thin(M.slice(float(h)),w).decompose():
            if c.area()>.15: P.append((*c.bounds(),h,c.area()))
    P=np.array(P).reshape(-1,6);par=list(range(len(P)))
    def fd(a):
        while par[a]!=a: par[a]=par[par[a]];a=par[a]
        return a
    for i in range(len(P)):                      # pieces that touch in neighbouring layers are one spot
        k=np.where((np.abs(P[:,4]-P[i,4])<step*1.5)&(P[:,0]<P[i,2]+.3)&(P[:,2]>P[i,0]-.3)&(P[:,1]<P[i,3]+.3)&(P[:,3]>P[i,1]-.3))[0]
        for j in k: par[fd(j)]=fd(i)
    r=np.array([fd(i) for i in range(len(P))],int);out=[]
    for q in np.unique(r):
        m=P[r==q];out.append((round(m[:,5].sum()*step,1),'x %.0f to %.0f'%(m[:,0].min(),m[:,2].max()),'y %.0f to %.0f'%(m[:,1].min(),m[:,3].max()),'z %.1f to %.1f'%(m[:,4].min(),m[:,4].max())))
    return sorted(out,reverse=True)
if sys.argv[1]=='list':
    _,V,T,M=load(sys.argv[2]);w=float(sys.argv[3]) if len(sys.argv)>3 else .84
    print(M.status(),'box',V.min(0).round(1),V.max(0).round(1));S=spots(M,w);print('spots under %.2f mm:'%w,len(S),'total mm3',round(sum(s[0] for s in S),1))
    for s in S[:30]: print('  ',s)
else:
    OLD,NEW,BODY=sys.argv[2:5];assert not os.path.exists(NEW)
    t,V,T,M=load(OLD);H=M.bounding_box()[5];ST=.2;WALL=1.8;Z=np.arange(6.0,H-1e-6,ST);add=[];up=CS()
    for z in Z[::-1]:                            # from the top down, so nothing new starts in the air
        s=M.slice(float(min(z+ST/2,H-.01)));r=room(s)
        a=thin(s,WALL).offset(1.0,J)^r
        up=(a+up.offset(-ST,J))^r; add.append((z,up))
    slabs=[mf.Manifold.extrude(a.offset(.05,J)^(solid(M.slice(float(min(z+ST/2,H-.01))))),float(min(ST+.02,H-z))).translate((0,0,float(z))) for z,a in add if a.area()>.02]
    R=M+mf.Manifold.batch_boolean(slabs,ADD);R=max(R.decompose(),key=lambda q:q.volume())
    print(R.status(),'cm3 %.2f was %.2f'%(R.volume()/1000,M.volume()/1000),'box',[round(v,2) for v in R.bounding_box()],'was',[round(v,2) for v in M.bounding_box()],'new plastic heights',[round(v,1) for v in ((R-M).bounding_box()[2],(R-M).bounding_box()[5])])
    for w in (.84,1.2): print('under %.2f mm: mm3 before'%w,round(sum(s[0] for s in spots(M,w)),1),'after',round(sum(s[0] for s in spots(R,w)),1),spots(R,w)[:4])
    worst=0
    for z in np.arange(6,H-.3,.2): worst=max(worst,((R.slice(float(z+.2))-M.slice(float(z+.2)))-R.slice(float(z)).offset(.35,J)).area())
    print('new plastic hanging in the air, mm2:',round(worst,2))
    _,_,_,B=load(BODY);hb=B.bounding_box()[5];lip=lambda m:m.trim_by_plane((0,0,1),8.0)
    for name,b in (('top edge',B.rotate((180,0,0)).translate((0,0,hb))),('bottom edge',B)):   # the piece's edge, laid on z = 0
        rb=room(b.slice(3.)); 
        if rb.area()==0: rb=room(b.slice(1.2))
        for mx in (0,1):
            f=lambda m:(lip(m).rotate((180,0,180*mx)).translate((0,0,H)))
            k=f(M);a=k.slice(3.).bounds();q=rb.bounds() if rb.area()>0 else a
            d=((q[0]+q[2]-a[0]-a[2])/2,(q[1]+q[3]-a[1]-a[3])/2,0.02);print('   in the',name,'turned' if mx else 'straight','size of room',[round(q[2]-q[0],1),round(q[3]-q[1],1)],'ring',[round(a[2]-a[0],1),round(a[3]-a[1],1)],'touching mm3: old %.1f new %.1f'%((k.translate(d)^b).volume(),(f(R).translate(d)^b).volume()))
    G=R.to_mesh();Vp=np.asarray(G.vert_properties,float)[:,:3];Tp=np.asarray(G.tri_verts,np.int64);i=t.find('<vertices>');j=t.find('</triangles>')
    cols=set(re.findall(r'paint_color="(\w+)"',t));print('colors in the old ring',cols);assert cols=={'4'}
    body='<vertices>'+''.join('<vertex x="%.5f" y="%.5f" z="%.5f"/>'%tuple(v) for v in Vp)+'</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d" pid="1" p1="0" paint_color="4"/>'%tuple(c) for c in Tp.tolist())
    with zipfile.ZipFile(OLD) as zi, zipfile.ZipFile(NEW,'x',zipfile.ZIP_DEFLATED) as zo:
        for n in zi.namelist(): zo.writestr(n,t[:i]+body+t[j:] if n=='3D/3dmodel.model' else zi.read(n))
    K=load(NEW)[3];print('read back',K.status(),'cm3 %.2f'%(K.volume()/1000))
