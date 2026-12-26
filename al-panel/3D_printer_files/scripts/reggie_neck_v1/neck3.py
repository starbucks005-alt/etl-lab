# Reggie front in two prints: neck piece (quarter-turn socket) and chest (matching ring with lugs)
from base3 import *
import pickle,time
J=mf.JoinType.Round; H=-38.; TURN=32.
CS=mf.CrossSection; MA=mf.Manifold
def cyl(r,z0,z1,r2=None): return MA.cylinder(z1-z0,r,r if r2 is None else r2,180).translate((0,0,z0))
def sector(a0,a1,R=90):
    a=np.radians(np.linspace(a0,a1,max(3,int(abs(a1-a0)/2)+2)));return CS([np.vstack([[0,0],np.column_stack([R*np.cos(a),R*np.sin(a)])])])
def arc(ri,ro,a0,a1,z0,z1): return MA.extrude((CS.circle(ro,180)-CS.circle(ri,180))^sector(a0,a1),z1-z0).translate((0,0,z0))
def outline(z,extra=0):
    c=M.slice(float(z))
    if extra: c=c+CS.circle(extra,180).translate((OLD[0],OLD[1]))
    q=c.offset(5,J).offset(-5,J).to_polygons()
    sg=lambda q:.5*(np.dot(q[:,0],np.roll(q[:,1],-1))-np.dot(q[:,1],np.roll(q[:,0],-1)))
    return CS([max(q,key=sg)])
_c={}
def raw(z,extra):
    k=(round(z,3),extra)
    if k not in _c: _c[k]=outline(z,extra)
    return _c[k]
def good(z,extra):   # where the fur is broken by a hole, borrow the outlines just above and below
    a=raw(z,extra).area();near=[raw(z+d,extra).area() for d in(-6,-4,-2,2,4,6) if H-6<z+d<-.02]
    if a>.93*np.median(near): return raw(z,extra)
    print('   outline broken at',round(z,2),'area',round(a),'usual',round(np.median(near)))
    pick=[]
    for s_ in(-1,1):
        for d in np.arange(.5,9,.5):
            q=z+s_*d
            if q<-.02 and raw(q,extra).area()>.93*np.median(near): pick.append(raw(q,extra));break
    r=pick[0]
    for p in pick[1:]: r=r^p
    return r
def fill(z0,z1,step=.5,inset=.9,extra=0):   # solid inside the fur, a little under its surface
    out=[]
    for z in np.arange(z0,z1-1e-6,step):
        a=good(z+.02,extra)^good(z+step-.02,extra);out.append(MA.extrude(a.offset(-inset,J).simplify(.03),step+.02).translate((0,0,z)))
    return MA.batch_boolean(out,mf.OpType.Add)
LUG=[(30,13),(150,13),(255,13)]; BUMP=90.
BX,BZ=OLD[0]+4.1,-34.5
# ---- neck piece
t0=time.time()
top=M.trim_by_plane((0,0,1),H)
band=cyl(56.5,-14,0)
S=fill(H,-9)+(fill(-40,-28,inset=.25)^MA.cylinder(40,5.5,5.5,60).rotate((-90,0,0)).translate((BX,55,BZ)))+fill(-9,0,extra=56.)
cav=cyl(55.5,H-1,-26)+cyl(55.5,-26,-15.5,45)+cyl(45,-16,-9)+cyl(52,-10,4)
neck=(top+S+band).trim_by_plane((0,0,1),H).trim_by_plane((0,0,-1),0)-cav
cut=[]
for a,w in LUG:
    cut.append(arc(50,58.5,a-w-1.5-TURN,a+w+.6,-31,-26))            # groove the lug turns in
    cut.append(arc(50,58.5,a-w-1.5-TURN,a+w+1.5-TURN,H-1,-26))        # way in for the lug
cut.append(arc(50,57.5,BUMP-3.6,BUMP+8,H-1,-31.4))                   # notch the catch clicks into
cut.append(arc(50,57.5,BUMP-TURN-9,BUMP-TURN+8,H-1,-31.4))           # way in for the catch
hole=MA.cylinder(60,1.7,1.7,40).rotate((-90,0,0)).translate((0,50,-34.5));cut.append(hole)   # 3 mm key goes in here to let go
for a in(25,155,215,335):
    p=(48.5*np.cos(np.radians(a)),48.5*np.sin(np.radians(a)));cut.append(cyl(1.7,-40,0).translate((*p,0)));cut.append(MA.cylinder(26,3.3,3.3,6).translate((*p,-40)));cut.append(MA.cube((9,5.7,26)).translate((-9,-2.85,-40)).rotate((0,0,a)).translate((*p,0)))
neck=neck-MA.batch_boolean(cut,mf.OpType.Add)

sg=lambda q:.5*(np.dot(q[:,0],np.roll(q[:,1],-1))-np.dot(q[:,1],np.roll(q[:,0],-1)))
d=sorted(neck.decompose(),key=lambda k:-k.volume());print('loose bits dropped',[round(k.volume(),2) for k in d[1:6]]);neck=d[0]
for ps in range(2):
    add=[]
    for z in np.arange(H,-.2,.4):
        s_=neck.slice(float(z+.2));q_=s_-s_.offset(-.45,J).offset(.48,J)
        for c_ in q_.decompose():
            bb=c_.bounds();mr=np.hypot((bb[0]+bb[2])/2,(bb[1]+bb[3])/2)
            if c_.area()>.2 and mr>61: add.append(MA.extrude(c_.offset(.5,J)-CS.circle(56,90),.42).translate((0,0,z)))
    print('thickened spots',len(add));neck=(neck+MA.batch_boolean(add,mf.OpType.Add)).trim_by_plane((0,0,1),H).trim_by_plane((0,0,-1),0) if add else neck
neck=max(neck.decompose(),key=lambda k:k.volume())
import scipy.sparse as sp,scipy.sparse.csgraph as gr
def voids(m):
    g_=m.to_mesh();v=np.asarray(g_.vert_properties,float)[:,:3];_,ix=np.unique(v,axis=0,return_inverse=True);f=ix.ravel()[np.asarray(g_.tri_verts,int)];N_=ix.max()+1;u=np.zeros((N_,3));u[ix.ravel()]=v
    k,l=gr.connected_components(sp.coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(N_,N_)),False);w=np.bincount(l[f[:,0]],np.einsum('ij,ij->i',u[f[:,0]],np.cross(u[f[:,1]],u[f[:,2]]))/6,k)
    return [(w[i],u[l==i].min(0),u[l==i].max(0)) for i in range(k) if w[i]<0]
fill_solid=(fill(H,0,inset=.3,extra=56.)-cav)-MA.batch_boolean(cut,mf.OpType.Add);vo=voids(neck);print('sealed pockets',len(vo),'biggest mm3',[round(-a[0],2) for a in sorted(vo,key=lambda a:a[0])[:4]])
for w_,a_,b_ in vo: neck+=MA.cube(tuple(b_-a_+.1)).translate(tuple(a_-.05))^fill_solid
print('sealed pockets left',len(voids(neck)))
ar=[(float(z),neck.slice(float(z)).area()) for z in np.arange(H+.05,-.05,.1)]
jump=[(round(z,2),round(a),round(b)) for (z,a),(_,b) in zip(ar,ar[1:]) if abs(a-b)>400]
print('sudden changes in solid area, layer to layer:',jump)
def cavities(m):   # sealed or slit shaped hollows: look at the solid cut up the middle
    n_=0
    for an in range(0,180,10):
        s_=m.rotate((0,0,an)).rotate((90,0,0)).slice(0.);n_=max(n_,max([len([1 for w in c_.to_polygons() if sg(w)<-.05]) for c_ in s_.decompose()]+[0]))
    return n_
print('hollows inside the solid, any of 18 upright cuts:',cavities(neck))
# ---- the plates (bearing: 71 mm square, holes 59 mm apart, 9 mm thick; servo: MG996R)
def hexa(af,z0,z1,p,rot=0): return MA.cylinder(z1-z0,af/3**.5,af/3**.5,6).rotate((0,0,rot)).translate((p[0],p[1],z0))
def hole(r,p,z0=-90,z1=40): return cyl(r,z0,z1).translate((p[0],p[1],0))
SUS=[(a*29.5,b*29.5) for a in(1,-1) for b in(1,-1)];M3=[(48.5*np.cos(np.radians(a)),48.5*np.sin(np.radians(a))) for a in(25,155,215,335)]
WIDE,NARROW=(8,30),(8,-30)
deck=cyl(51.5,-10,-6)+cyl(44.4,-13,-6)
post=lambda p,w:MA.cube((w,11,29),True).translate((p[0],p[1],-27.1))
deck+=post(WIDE,20)+post(NARROW,13)
c=[cyl(8,-90,0)]+[hole(2.1,p) for p in SUS]+[hexa(8.4,-14,-10.2,p) for p in SUS]+[hole(1.75,p) for p in M3]+[hole(2.1,p) for p in(WIDE,NARROW)]+[cyl(4.3,-9.4,0).translate((p[0],p[1],0)) for p in(WIDE,NARROW)]
c+=[hole(6,(-41.0,0)).trim_by_plane((0,0,1),-14)]      # screwdriver way to the bearing's top screws
c+=[MA.cube((16,6,30),True).translate((-22,a*0+yy,-9)) for a,yy in((0,0),)]
deck=deck-MA.batch_boolean(c,mf.OpType.Add)
pl=MA.cube((66,30,6),True).translate((11.6,0,0))+MA.cube((26,74,6),True).translate((8,0,0));pl=pl.translate((0,0,-43.9))      # top at -38.4
soc=[MA.cube((w+.6,11.6,2),True).translate((p[0],p[1],-40.9)) for p,w in((WIDE,20),(NARROW,13))]
pc=[MA.cube((42.0,20.9,20),True).translate((10.85,0,-44))]+[hole(2.1,p) for p in(WIDE,NARROW)]+[hole(2.2,(a,b)) for a in(-13.1,36.4) for b in(5,-5)]
plate=pl-MA.batch_boolean(soc+pc,mf.OpType.Add)
disc=cyl(50.2,3,9.4)-cyl(18,8,12)*1 if False else cyl(50.2,3,9.4)
D=(CS.circle(4.25,96)^CS([np.array([[-9,-9],[3.45,-9],[3.45,9],[-9,9]])]))
disc=disc-MA.extrude(D,20).translate((0,0,0))-MA.batch_boolean([hole(2.1,p) for p in SUS]+[hexa(8.4,5.2,12,p) for p in SUS],mf.OpType.Add)
sus1=MA.cube((71,71,1.5),True).translate((0,0,-5.25));sus2=MA.cube((71,71,1.5),True).translate((0,0,2.25));sus=(sus1+sus2+cyl(28,-6,3))-cyl(20,-7,4)
servo=MA.cube((40.7,19.7,39)).translate((-9.5,-9.85,-68.9))+MA.cube((54.3,19.7,2.5)).translate((-15.5,-9.85,-40.9))+cyl(10.5,-29.9,-21.9)
spin=cyl(20,-21.9,-14.9)+cyl(4,-14.9,23.1)
ring=cyl(66,-43,H)+cyl(55,-43,-26.5)-cyl(51,-60,-20)
for a,w in LUG: ring+=arc(54,58,a-w,a+w,-30.8,-26.5)
ring=ring-(arc(49,56,BUMP-3,BUMP+42,-37.7,-36.5)+arc(49,56,BUMP-3,BUMP+42,-32.2,-31)+arc(49,56,BUMP-4.2,BUMP-3,-37.7,-31)+arc(49,52.6,BUMP-3,BUMP+38,-37.7,-31))
b=[(54,BUMP-2.6),(57,BUMP-2.2),(57,BUMP+1),(54.6,BUMP+11),(54,BUMP+11)]
b=np.array([(r*np.cos(np.radians(a)),r*np.sin(np.radians(a))) for r,a in b]);ring+=MA.extrude(CS([b]),4.0).translate((0,0,-36.4))
P=dict(neck=neck,testring=ring,deck=deck,plate=plate,disc=disc,bearing=sus,servo=servo,spinner=spin)
for a in P:
    g=P[a];print(a,g.status(),'cm3 %.0f'%(g.volume()/1000),'pieces',len([k for k in g.decompose() if k.volume()>.5]),'box',[round(v,1) for v in g.bounding_box()])
K=list(P)
print('touching, mm3:',{a+'/'+b:round((P[a]^P[b]).volume(),1) for i,a in enumerate(K) for b in K[i+1:] if (P[a]^P[b]).volume()>.3})
# corners of the bearing's turning plate inside the rim, and the servo unit coming out through the bottom
print('bearing top turned 45 against neck',round((sus2.rotate((0,0,45))^neck).volume(),1),' unit below shelf passes r45 hole:',[round(max(np.hypot(*q.T).max() for q in g.project().to_polygons()),1) for g in(plate,servo)])
# thin spots, whole neck
worst=[]
for z in np.arange(H+.2,-.1,.6):
    s=neck.slice(float(z));t=s-s.offset(-.42,J).offset(.45,J);k=sum(c.area() for c in t.decompose() if c.area()>.25);worst.append((round(k,1),round(float(z),1)))
print('thin bits by height (mm2), worst:',sorted(worst)[::-1][:8])
e=[]
for z in(-37,-33,-29,-24,-18,-11,-5,-1):
    s=neck.slice(float(z))
    for k in np.arange(1,14,.5):
        q=s.offset(-k/2,J)
        if len([1 for w in q.to_polygons() if sg(w)<-5000])==0: e.append((z,float(k)));break
print('narrowest wall by height',e)

print('twist: overlap at',[(d,round((neck^ring.rotate((0,0,-d))).volume(),1)) for d in(0,8,16,24,32)],'lift at 32:',[(u,round((neck.translate((0,0,u))^ring.rotate((0,0,-32))).volume(),2)) for u in(1,3,6,12)],'pull while locked',round((neck.translate((0,0,1))^ring).volume(),1))
s=neck.slice(-6.6);q=s-s.offset(-.42,J).offset(.45,J);print('thin at -6.6:',[(round(c.area(),1),[round(v) for v in c.bounds()]) for c in sorted(q.decompose(),key=lambda c:-c.area())[:5]])
import zipfile
PC=['4','8','0C','1C']
def save(m,fn,flip=False,colour=False):
    g=m.to_mesh();v=np.asarray(g.vert_properties,float)[:,:3];f=np.asarray(g.tri_verts,int);pc=np.zeros(len(f),int)
    if colour:
        ri=np.asarray(g.run_index)//3;ro=np.asarray(g.run_original_id);fi=np.asarray(g.face_id);
        for i,o in enumerate(ro):
            if o==OID: pc[ri[i]:ri[i+1]]=L[fi[ri[i]:ri[i+1]]]
        print('colour share',[round(float((pc==k).mean()),2) for k in range(4)])
    if flip: v=v*[1,-1,-1]
    v=v-[*((v.min(0)+v.max(0))/2)[:2],v[:,2].min()]+[135,135,0]
    nm=['Black','Tan','Brown','Cream'];hx=['#202022FF','#B07E4CFF','#603C28FF','#EBDDB8FF']
    x='<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources><basematerials id="1">'+''.join(f'<base name="{a}" displaycolor="{b}"/>' for a,b in zip(nm,hx))+'</basematerials><object id="2" type="model" pid="1" pindex="0"><mesh><vertices>'+''.join('<vertex x="%.4f" y="%.4f" z="%.4f"/>'%tuple(p) for p in v)+'</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d" pid="1" p1="%d" paint_color="%s"/>'%(*t_,k,PC[k]) if colour else '<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(t_) for t_,k in zip(f,pc))+'</triangles></mesh></object></resources><build><item objectid="2"/></build></model>'
    src=zipfile.ZipFile(__import__('glob').glob('/root/.claude/uploads/9e4bb2d2*/acf1427c*.3mf')[0])
    with zipfile.ZipFile(fn,'w',zipfile.ZIP_DEFLATED) as z:
        for n_ in('[Content_Types].xml','_rels/.rels'): z.writestr(n_,src.read(n_))
        z.writestr('3D/3dmodel.model',x)
    vv=np.array(re.findall(r'<vertex x="([-\d.]+)" y="([-\d.]+)" z="([-\d.]+)"',x),float);k=mf.Manifold(mf.Mesh(vert_properties=vv.astype(np.float32),tri_verts=f.astype(np.uint32)));print(fn,k.status(),'read back cm3 %.1f'%(k.volume()/1000),'size',(vv.max(0)-vv.min(0)).round(1))
import os;os.makedirs('out',exist_ok=True)
save(neck,'out/10_Reggie_neck_piece_v1.3mf',colour=True);tst=(neck^cyl(62.5,H,-23));rr=ring^cyl(62.5,-50,0);print('test halves twist',[round((tst^rr.rotate((0,0,-d))).volume(),1) for d in(0,16,32)]);save(tst.translate((-64,0,-H))+rr.translate((64,0,43)),'out/11_PRINT_FIRST_Reggie_neck_lock_test_v1.3mf');save(deck,'out/12_Reggie_neck_bearing_plate_v1.3mf',flip=True);save(plate,'out/13_Reggie_neck_servo_plate_v1.3mf')
pickle.dump({k:(np.asarray(m.to_mesh().vert_properties)[:,:3],np.asarray(m.to_mesh().tri_verts)) for k,m in P.items()},open('neckset.pkl','wb'))
allp=tst.translate((-64,0,-H))+rr.translate((64,0,43))+deck.rotate((180,0,0)).translate((-64,118,-6))+plate.translate((50-11.6,104,46.9))
d=allp.decompose();print([(round(k.volume(),2),[round(v,1) for v in k.bounding_box()]) for k in d]);d=[k for k in d if k.volume()>1000];print('bodies',len(d),'box',[round(v,1) for v in allp.bounding_box()],'lowest of each',[round(k.bounding_box()[2],2) for k in d])
save(allp,'out/1_START_FIRST_Reggie_neck_test_and_servo_plates_v1.3mf')
os.replace('out/10_Reggie_neck_piece_v1.3mf','out/2_Reggie_neck_piece_v1.3mf')
