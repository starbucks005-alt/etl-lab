# Reggie's front torso v6: takes the v5 front and the clean v2 chest, removes the old cradle, adds the heart opening.
import re,zipfile,os,sys,time
import numpy as np
from reggie_heart_parts import *
t0=time.time()
D=sys.argv[1]+"/"      # the Reggie_body_pieces_v2 folder
TMP=sys.argv[2]+"/"    # an empty folder for the pictures and the new front
os.makedirs(TMP,exist_ok=True)
def load(p):
    t=zipfile.ZipFile(p).read("3D/3dmodel.model").decode()
    V=np.array(re.findall(r'<vertex x="([-\d.]+)" y="([-\d.]+)" z="([-\d.]+)"',t),float)
    r=re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"[^>]*paint_color="(\w+)"',t)
    return V,np.array([[int(a),int(b),int(c)] for a,b,c,_ in r]),np.array([['4','8','0C','1C'].index(c) for *_,c in r])
V5,T5,L5=load(D+"7_Reggie_body_torso_1_front_board_cradle_landing_button_black_inside_v5.3mf")
V2,T2,L2=load(D+"archive/Reggie_body_torso_1_front_v2.3mf")
print("bounds",V5.min(0),V5.max(0),V2.min(0),V2.max(0))
X0,Y0,Z0=134.07,112.0,147.0; A=np.radians(8.0); BF=130.0      # door centre, tilt, height of the board's front
B0=(84,22.5,94);B1=(184,172,170)
# interior of the clean chest prints black: find it by flood fill inside the box
_,w=np.unique(np.round(V2,3),axis=0,return_inverse=True); W=w.reshape(-1)[T2]
C=V2[T2].mean(1); sel=np.where(((C>np.array(B0)-6)&(C<np.array(B1)+6)&(C[:,[1]]>22.5)).all(1))[0]
par={}
def fd(a):
    while par.setdefault(a,a)!=a: par[a]=par[par[a]];a=par[a]
    return a
for a,b,c in W[sel].tolist():
    r=fd(a);par[fd(b)]=r;par[fd(c)]=r
rt=np.array([fd(a) for a in W[sel][:,0].tolist()])
u,n=np.unique(rt,return_counts=True)
for q in u[np.argsort(-n)][:4]: print("patch",(rt==q).sum(),"top z",C[sel][rt==q][:,2].max().round(2),"low z",C[sel][rt==q][:,2].min().round(2))
ext=u[np.argmax([C[sel][rt==q][:,2].max() if (rt==q).sum()>500 else -1 for q in u])]
L2=L2.copy(); big=[q for q,k in zip(u,n) if k>500 and q!=ext]; L2[sel[np.isin(rt,big)]]=0
a5,a2=1_000_000,5_000_000
mk=lambda V,T,a:mf.Manifold(mf.Mesh(vert_properties=V.astype(np.float32),tri_verts=T.astype(np.uint32),face_id=np.arange(len(T),dtype=np.uint32)+a))
M=mk(V5,T5,a5);S=mk(V2,T2,a2);print("load",M.status(),S.status(),M.volume(),S.volume(),round(time.time()-t0))
box=lambda a,b:mf.Manifold.cube([float(q-p) for p,q in zip(a,b)]).translate([float(v) for v in a])
g=.02
SB=S^box([v-g for v in B0],[v+g for v in B1]); shell=(M-box(B0,B1))+SB
dif=(S^box(B0,B1)).volume(); print("chest shell cm3",dif/1000,"was with cradle",(M^box(B0,B1)).volume()/1000)
# inside space of the chest
def comp(bx,pt):
    r=[p for p in (bx-S).decompose() if (p^box([v-1 for v in pt],[v+1 for v in pt])).volume()>.5]
    assert len(r)==1,len(r); return r[0]
hb=box((72,40,60),(196,176,175)); cav=comp(hb,(X0,112,100)); air=comp(hb,(X0,112,172)); print("cav",cav.volume()/1000,"air",air.volume()/1000)
c_,s_=np.cos(A),np.sin(A)
TF=np.array([[1,0,0,X0],[0,c_,-s_,Y0],[0,s_,c_,Z0]]); loc=lambda m:m.transform(TF)
WALL=2.6
# housing: a bevelled socket that grows out of the fur
hs=None;st=.2
top=.0
for i in range(0,130):
    w0=top-(i+1)*st; o=WALL+GAP-1.0+min((i+.5)*st,1.0)+max(0,(i+.5)*st-1.0)*.45
    q=ex(off(DOOR,o),w0-.001,w0+st); hs=q if hs is None else hs+q
hs=loc(hs)^air
ledge=loc(ex(off(DOOR,GAP+WALL),-T-6.4,-T))-air          # shelf the door sits on
lb=ledge
# pocket for the door, flaring upward where the fur is higher than the door
pk=ex(off(DOOR,GAP),-T,0.0)
for i in range(60): pk=pk+ex(off(DOOR,GAP+(i+.5)*st*.6),i*st-.001,(i+1)*st)
pk=loc(pk)
passage=cyl(X0,Y0,BF-2,175,31.0,128)
win=loc(ex(off(INS,-LED+1.2),-T-12,-T+1))
pil=None
for x,y in SCREWS:
    q=loc(cyl(x,y,-T-9,-T+.5,1.25,24)); pil=q if pil is None else pil+q
# cradle: lower trough, 45 degree ends so it grows from its own strut
zc=cyl(X0,Y0,60,BF+11.5,33.4,128)-cyl(X0,Y0,59,BF+20,30.4,128)
tz=78.0; yb=Y0-33.4
def wedge(yz,x0,x1): # polygon in (y,z) extruded in x
    m=mf.Manifold.extrude(CS([yz]),x1-x0); return m.transform(np.array([[0,0,1,x0],[1,0,0,0],[0,1,0,0]],float))
half=wedge([(yb-2,tz-2),(Y0+6,tz-2+Y0+8-yb),(Y0+6,175),(yb-2,175)],X0-40,X0+40)
tr=zc^half
bk=BF-43.7-.4
lip=(cyl(X0,Y0,60,bk,31,128))^wedge([(yb-2,tz-2),(yb+7.5,tz+7.5),(yb+7.5,bk),(yb-2,bk)],X0-9,X0+9)
strut=wedge([(yb+2.5,tz+2.5),(yb+2.5,tz+18),(yb-65,tz+18-67.5),(yb-65,tz-65)],X0-2,X0+2)
sb=box((X0-6,5,2),(X0+6,100,130)); scav=comp(sb,(X0,60,80)); strut=strut^scav
slots=None
for sx in(-1,1):
    q=box((X0-40,yb+9,112),(X0-20,yb+13,117)) if sx<0 else box((X0+20,yb+9,112),(X0+40,yb+13,117)); slots=q if slots is None else slots+q
tr=(tr+lip)-slots
crad=(tr^ (cav+shell))+strut
R=(shell+hs+ledge+crad)-pk-passage-win-pil
ps=R.decompose(); print("status",R.status(),"pieces",[round(p.volume(),2) for p in sorted(ps,key=lambda p:-p.volume())[:8]])
R=max(ps,key=lambda p:p.volume()); print("cm3",R.volume()/1000,"was",M.volume()/1000,"genus",R.genus(),"bbox",R.bounding_box())
# checks
print("strut cm3",strut.volume()/1000,"cradle",tr.volume()/1000,"housing",hs.volume()/1000,"ledge",ledge.volume()/1000)
board=cyl(X0,Y0,BF-43.7,BF,29.0,128); path=cyl(X0,Y0,BF-43.7,175,29.0,128)
print("board clash",(board^R).volume(),"board slide-in clash",(path^R).volume())
dr=loc(door());ins=loc(insert())
print("door clash with front",(dr^R).volume(),"insert/door",(ins^dr).volume(),"door/board",(dr^board).volume(),"gap door-front",dr.min_gap(R,5),"post-board gap",dr.min_gap(board,10))
nn=np.array([0,.8395,.5433]); 
def rod(p0,p1,r):
    p0=np.array(p0,float);p1=np.array(p1,float);d=p1-p0;h=np.linalg.norm(d);zv=d/h;xv=np.array([1.,0,0]);yv=np.cross(zv,xv)
    return mf.Manifold.cylinder(h,r,r,96).transform(np.column_stack([xv,yv,zv,p0]))
nk=np.array([126.1,223.6,99.9])
for r,dep in((38,70),(40,70),(42,92)): q=rod(nk,nk-nn*dep,r); print("neck space r%d depth %d: board %.1f cradle+strut %.1f mm3"%(r,dep,(q^board).volume(),(q^(tr+strut+ledge)).volume()))
for x,y in SCREWS:
    q=loc(cyl(x,y,-T-6.6,-T,3.0,32)); hole=loc(cyl(x,y,-T-9,-T,1.25,24)); print("screw",x,y,"solid round pilot %.0f%%"%(100*(q^R).volume()/(q-hole).volume()))
# painted output
G=R.to_mesh();Vp=np.asarray(G.vert_properties,float)[:,:3];Tp=np.asarray(G.tri_verts,np.int64);I=np.asarray(G.face_id,np.int64)
Lp=np.zeros(len(Tp),int)
m=(I>=a5)&(I<a5+len(T5));Lp[m]=L5[I[m]-a5]; m=(I>=a2)&(I<a2+len(T2));Lp[m]=L2[I[m]-a2]
print("tris",len(Tp),"from v5",((I>=a5)&(I<a5+len(T5))).sum(),"from clean chest",m.sum(),"new",(~(((I>=a5)&(I<a5+len(T5)))|m)).sum())
np.savez(TMP+"front.npz",V=Vp,T=Tp,L=Lp)
# pictures: simple shaded z-buffer
from PIL import Image
def render(meshes,view,fn,S=4,box=None):
    P=[];K=[]
    for v,t,c in meshes: P.append((v@view.T)[t]);K.append(c)
    P=np.concatenate(P);K=np.concatenate(K); lo=P.reshape(-1,3).min(0) if box is None else np.array(box[0]);hi=P.reshape(-1,3).max(0) if box is None else np.array(box[1])
    w,h=[int((hi-lo)[i]*S)+2 for i in(0,1)]; Z=np.full((h,w),-1e9);IM=np.full((h,w,3),255,np.uint8)
    N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    li=np.array([-.4,.5,.77]);sh=.35+.65*np.clip(N@li,0,1)
    Q=P.copy();Q[...,0]=(Q[...,0]-lo[0])*S;Q[...,1]=(hi[1]-Q[...,1])*S
    for k in np.where(N[:,2]>0)[0]:
        a,b,c=Q[k];x0,x1=int(max(0,min(a[0],b[0],c[0]))),int(min(w-1,max(a[0],b[0],c[0])+1));y0,y1=int(max(0,min(a[1],b[1],c[1]))),int(min(h-1,max(a[1],b[1],c[1])+1))
        if x1<x0 or y1<y0: continue
        d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-9: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));u=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/d;v=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d
        z=u*a[2]+v*b[2]+(1-u-v)*c[2];q=(u>=-.01)&(v>=-.01)&(u+v<=1.01)&(z>Z[y0:y1+1,x0:x1+1])
        Z[y0:y1+1,x0:x1+1][q]=z[q];IM[y0:y1+1,x0:x1+1][q]=K[k]*sh[k]
    Image.fromarray(IM).save(TMP+fn)
PAL=np.array([[60,60,64],[176,126,76],[96,60,40],[235,221,184]],float)
def mm(m,c): g=m.to_mesh();t=np.asarray(g.tri_verts,np.int64);return np.asarray(g.vert_properties,float)[:,:3],t,np.tile(np.array(c,float),(len(t),1))
F=(Vp,Tp,PAL[Lp]);DM=mm(dr,(150,155,165));IMm=mm(ins,(250,235,235))
E3=np.eye(3)
def rx(a): a=np.radians(a);return np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]])
def ry(a): a=np.radians(a);return np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
render([F,DM,IMm],E3,"front_on.png",4)
render([F],E3,"front_open.png",4)
render([F,DM,IMm],rx(15)@ry(40),"front_turn.png",4)
half=R^box((-10,-10,-10),(X0,400,400)); hm=mm(half,(150,150,150)); bdm=mm(board^box((-10,-10,-10),(X0-.01,400,400)),(60,160,90)); dh=mm(dr^box((-10,-10,-10),(X0,400,400)),(90,110,200)); ih=mm(ins^box((-10,-10,-10),(X0,400,400)),(240,120,120))
sv=np.array([[0,0,1],[0,1,0],[-1,0,0]],float)*np.array([[1],[1],[1]]); sv=np.array([[0,0,-1],[0,1,0],[1,0,0]],float)
render([hm,bdm,dh,ih],sv,"section.png",5)
print("done",round(time.time()-t0))
write(TMP+"7_Reggie_body_torso_1_front_heart_door_black_inside_v6.3mf",Vp,Tp,Lp,[("Black","#202022"),("Tan","#B07E4C"),("Brown","#603C28"),("Cream","#EBDDB8")],["4","8","0C","1C"])
