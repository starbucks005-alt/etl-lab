# Fills the empty pockets in the joining edge of one of Reggie's body pieces. Dr. O found the gaps on the printed rear, 2026-12-26.
# In the first 8 mm the fur skin and the liner behind it do not meet, so the wall holds pockets behind skins thinner than one printed line.
# Use: py reggie_fill_edge.py <old .3mf> <new .3mf> <ring .3mf> <picture .png>
import re,sys,os,zipfile
import numpy as np, manifold3d as mf
CS=mf.CrossSection; J=mf.JoinType.Round
OLD,NEW,RING,PIC=sys.argv[1:5]
TOP=8.0; ST=.2
assert not os.path.exists(NEW),"the new file is already there"
def load(p):
    t=zipfile.ZipFile(p).read('3D/3dmodel.model').decode()
    V=np.array(re.findall(r'<vertex x="([-\d.e]+)" y="([-\d.e]+)" z="([-\d.e]+)"',t),float)
    r=re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"[^>]*paint_color="(\w+)"',t)
    return t,V,np.array([[int(a),int(b),int(c)] for a,b,c,_ in r]),np.array([['4','8','0C','1C'].index(c) for *_,c in r])
mk=lambda V,T:mf.Manifold(mf.Mesh(vert_properties=V.astype(np.float32),tri_verts=T.astype(np.uint32),face_id=np.arange(len(T),dtype=np.uint32)))
sg=lambda q:.5*(np.dot(q[:,0],np.roll(q[:,1],-1))-np.dot(q[:,1],np.roll(q[:,0],-1)))
def solid(c): return CS.batch_boolean([CS([q]) for q in c.to_polygons() if sg(q)>0],mf.OpType.Add)   # every hole filled
def room_of(s):                                  # the open middle, without the pockets that run off it
    cl=s.offset(.35,J).offset(-.35,J); r=solid(cl)-cl
    r=[c for c in r.decompose() if c.area()>5000]; assert len(r)==1,len(r)
    return r[0]
def parts(s):
    cl=s.offset(.35,J).offset(-.35,J); full=solid(cl); r=room_of(s); r=r.offset(-3,J).offset(3,J)^r
    return full,r
t,V,T,L=load(OLD); M=mk(V,T); print("old",M.status(),"cm3 %.2f"%(M.volume()/1000),"pieces",len(M.decompose()))
slabs=[]; z=0.
while z<TOP-1e-6:
    s=M.slice(z+ST/2); full,r=parts(s); keep=full-r
    p=(keep-s); p=CS.batch_boolean([c for c in p.decompose() if c.area()>.01] or [CS()],mf.OpType.Add)
    if p.area()>0: slabs.append(mf.Manifold.extrude(p.offset(.2,J)^keep,ST+.02).translate((0,0,z)))
    z+=ST
R=M+mf.Manifold.batch_boolean(slabs,mf.OpType.Add); ps=sorted(R.decompose(),key=lambda q:-q.volume()); print("new",R.status(),"pieces",[round(q.volume(),2) for q in ps[:6]])
R=ps[0]; print("cm3 %.2f"%(R.volume()/1000),"added cm3 %.2f"%((R-M).volume()/1000),"taken away mm3 %.2f"%((M-R).volume()),"box",[round(v,2) for v in R.bounding_box()],"was",[round(v,2) for v in M.bounding_box()])
D=R-M; print("changed heights",[round(v,2) for v in (D.bounding_box()[2],D.bounding_box()[5])])
def look(m,h):
    s=m.slice(float(h)); full,r=parts(s); w=full-r
    thin=lambda k:round(sum(c.area() for c in (s-s.offset(-k/2,J).offset(k/2+.02,J)).decompose() if c.area()>.3),1)
    o=s.offset(-.21,J).offset(.21,J); f=solid(o)-o; closed=any(c.area()>5000 for c in f.decompose())
    return round((w-s).area(),1),thin(.42),thin(.84),closed
for h in (.05,.13,.3,.5,1.07,2.03,3.11,4.05,5.01,6.07,7.03,7.6,7.95,8.05,9,12): print("height",h,"pocket mm2, under 1 line, under 2 lines, wall closed | old",look(M,h),"| new",look(R,h))
# the ring that goes in this socket
_,Vr,Tr,_=load(RING); Q=mk(Vr,Tr); hr=Q.bounding_box()[5]
best=None
for up in (0,1):
    q=Q if not up else Q.rotate((180,0,0)).translate((0,0,hr))
    for mx in (0,1):
        k=q if not mx else q.rotate((0,0,180))
        a=k.slice(3.).bounds(); b=room_of(M.slice(3.)).bounds()
        k=k.translate(((b[0]+b[2]-a[0]-a[2])/2,(b[1]+b[3]-a[1]-a[3])/2,.02)); k=k^mf.Manifold.cube((400,400,7.)).translate((-60,-60,0))
        c=(k^M).volume();
        if best is None or c<best[0]: best=(c,(k^R).volume(),k,(up,mx))
print("ring in its socket, best way round",best[3],"overlap mm3: old %.2f new %.2f"%best[:2])
# colors: every old triangle keeps its color; a new one on the outside takes the nearest old color, inside is black
G=R.to_mesh();Vp=np.asarray(G.vert_properties,float)[:,:3];Tp=np.asarray(G.tri_verts,np.int64)
# which triangles are old: same plane id and same source mesh
ri=np.asarray(G.run_index);ro=np.asarray(G.run_original_id);src=np.zeros(len(Tp),int)
for a,b,o in zip(ri[:-1],ri[1:],ro): src[a//3:b//3]=o
I=np.asarray(G.face_id,np.int64); mine=src==M.original_id() if M.original_id()>=0 else src==np.bincount(src-src.min()).argmax()+src.min()
Lp=np.zeros(len(Tp),int); Lp[mine]=L[I[mine]]
P=Vp[Tp];C=P.mean(1);N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
OC=V[T].mean(1);ON=np.cross(V[T][:,1]-V[T][:,0],V[T][:,2]-V[T][:,0]);ON/=np.linalg.norm(ON,axis=1)[:,None]+1e-12
ctr=(V.min(0)+V.max(0))/2; near=(OC[:,2]<TOP+2)&(((OC-ctr)*ON)[:,:2].sum(1)>0)&(np.abs(ON[:,2])<.9); nc,nl=OC[near],L[near]
out=np.where(~mine&(((C-ctr)*N)[:,:2].sum(1)>0))[0]
for i in range(0,len(out),200):
    d=((C[out[i:i+200],None]-nc[None])**2).sum(2); Lp[out[i:i+200]]=nl[d.argmin(1)]
print("triangles",len(Tp),"was",len(T),"old kept",mine.sum(),"new",(~mine).sum(),"colors now",np.bincount(Lp,minlength=4),"were",np.bincount(L,minlength=4))
def area(V,T,L): a=np.linalg.norm(np.cross(V[T][:,1]-V[T][:,0],V[T][:,2]-V[T][:,0]),axis=1)/2; return [round(a[L==k].sum()/100,1) for k in range(4)]
print("color areas cm2 now",area(Vp,Tp,Lp),"were",area(V,T,L))
code=['4','8','0C','1C']; i=t.find('<vertices>'); j=t.find('</triangles>')
body='<vertices>'+''.join('<vertex x="%.5f" y="%.5f" z="%.5f"/>'%tuple(v) for v in Vp)+'</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d" pid="1" p1="%d" paint_color="%s"/>'%(a,b,c,k,code[k]) for (a,b,c),k in zip(Tp.tolist(),Lp.tolist()))
with zipfile.ZipFile(OLD) as zi, zipfile.ZipFile(NEW,'x',zipfile.ZIP_DEFLATED) as zo:
    for n in zi.namelist(): zo.writestr(n,t[:i]+body+t[j:] if n=='3D/3dmodel.model' else zi.read(n))
_,V2,T2,L2=load(NEW); K=mk(V2,T2); print("read back",K.status(),"cm3 %.2f"%(K.volume()/1000),len(T2),"holes in the skin:",0 if str(K.status()).endswith('NoError') else '?')
from PIL import Image,ImageDraw
im=Image.new('RGB',(1520,750),'white')
def draw(cs,x0,y0,S,ox):
    a=Image.new('L',(750,750),0);d=ImageDraw.Draw(a)
    for q in sorted(cs.to_polygons(),key=lambda q:-abs(sg(q))): d.polygon([((x-x0)*S,(y-y0)*S) for x,y in q],fill=255 if sg(q)>0 else 0)
    im.paste((40,40,40),(ox,0),a)
x0,y0=(200,62) if '7_' in os.path.basename(OLD) else (60,74)
h=.2 if '7_' in os.path.basename(OLD) else 5
draw(M.slice(h),x0,y0,30,0);draw(K.slice(h),x0,y0,30,770);im.save(PIC)
