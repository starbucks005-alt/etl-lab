# STOPPED by Dr. O, 2026-12-25. Unfinished and not checked. Do not print anything made from this file.
# Reggie's front torso v9: as v8 for the frame, nuts, vents and speaker holes, with the round board standing on its speaker
# end in a new holder, so the clear band its lights shine through faces the heart. The way in is now 62 x 52 mm.
import re,zipfile,os,sys,time
import numpy as np
from reggie_heart_parts import *
import reggie_light_box as LB
import reggie_heart_shield as HS
t0=time.time()
D=sys.argv[1]+"/"      # the Reggie_body_pieces_v2 folder
TMP=sys.argv[2]+"/"    # a folder for the pictures and the new front
SAVE=len(sys.argv)>3 and sys.argv[3]=="save"
os.makedirs(TMP,exist_ok=True)
def load(p):
    t=zipfile.ZipFile(p).read("3D/3dmodel.model").decode()
    V=np.array(re.findall(r'<vertex x="([-\d.]+)" y="([-\d.]+)" z="([-\d.]+)"',t),float)
    r=re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"[^>]*paint_color="(\w+)"',t)
    return V,np.array([[int(a),int(b),int(c)] for a,b,c,_ in r]),np.array([['4','8','0C','1C'].index(c) for *_,c in r])
V5,T5,L5=load(D+"7_Reggie_body_torso_1_front_board_cradle_landing_button_black_inside_v5.3mf")
V2,T2,L2=load(D+"archive/Reggie_body_torso_1_front_v2.3mf")
X0,Y0,Z0=134.07,113.0,138.4; A=np.radians(12.0)      # panel centre and tilt, fitted to the chest
B0=(80,20.5,60);B1=(188,176,170)
# interior of the clean chest prints black: find it by flood fill inside the box
_,w=np.unique(np.round(V2,3),axis=0,return_inverse=True); W=w.reshape(-1)[T2]
C=V2[T2].mean(1); sel=np.where(((C>np.array(B0)-6)&(C<np.array(B1)+6)&(C[:,[1]]>20.5)).all(1))[0]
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
b2=lambda x0,x1,y0,y1:CS.square((x1-x0,y1-y0)).translate((x0,y0))
OB0=(84,22.5,76);OB1=(184,172,170); g=.02             # swap box, same as v6
SB=S^box([v-g for v in OB0],[v+g for v in OB1]); shell=(M-box(OB0,OB1))+SB
def comp(bx,pt):
    r=[p for p in (bx-S).decompose() if (p^box([v-1 for v in pt],[v+1 for v in pt])).volume()>.5]
    assert len(r)==1,len(r); return r[0]
hb=box((66,36,60),(202,182,175)); cav=comp(hb,(X0,112,100)); air=comp(hb,(X0,112,172)); print("cav",cav.volume()/1000,"air",air.volume()/1000)
c_,s_=np.cos(A),np.sin(A)
TF=np.array([[1,0,0,X0],[0,c_,-s_,Y0],[0,s_,c_,Z0]]); loc=lambda m:m.transform(TF)
un=lambda l:mf.Manifold.batch_boolean(l,mf.OpType.Add)
RIM=3.0; SL=.5; RR=1.5;  FL=.9      # flat rim round the panel, then a slope of about 60 degrees down to the fur
frus=lambda o0,z0,o1,z1:mf.Manifold.batch_hull([ex(off(DOOR,o0),z0,z0+.01),ex(off(DOOR,o1),z1-.01,z1)])
E0=GAP+RIM
TH=np.pi/2-np.arctan(SL); tn=RR*np.tan(TH/2); arc=[(E0-tn+RR*np.sin(q),-RR+RR*np.cos(q)) for q in np.linspace(0,TH,9)]   # the frame's front edge is rounded, 1.5 mm
hsl=un([frus(arc[i+1][0],arc[i+1][1],arc[i][0],arc[i][1]) for i in range(8)]+[frus(E0+24*SL,-24,arc[-1][0],arc[-1][1])])
hs=loc(hsl.refine_to_length(1.3))^air
zone=loc(frus(E0+30,-34,E0+16,14)); liner=((S^zone).translate((-1.7*TF[:,2]).tolist()))^(cav-loc(cyl(0,0,-60,20,34,96)))   # thicker behind the fur next to the frame
# where the fur stands higher than the panel it is cut back at the same kind of slope, with a wall kept behind the cut
cut=loc(ex(off(DOOR,GAP),-T,.01)+frus(E0,0,E0+16*FL,16).refine_to_length(1.3))
back=loc(ex(off(DOOR,GAP+2.6),-T-6.5,-T+.01)+frus(E0+2.4,-3.2,E0+2.4+16*FL,12.8))^(cav+shell)
# room for the shield (door v4): the fur is cut back round it too, with a wall kept behind the cut
def slab(z0,z1,o,step=.4): # the shield's outline, wider as it rises
    return un([ex(off(HS.SH,o+FL*(z+step)),z,z+step+.01) for z in np.arange(z0,z1,step)])
cut=cut+loc(slab(0,14.4,.6)+ex(off(HS.SH,.6)-off(DOOR,E0-.5),-.3,.01)); back=back+(loc(slab(-3.3,12.7,.6+2.9))^(cav+shell))
passage=ex(rr(2*LB.OPX,2*LB.OPY,2.5),LB.BANDZ-2,40).translate((X0,Y0,Z0))+LB.tab_pockets().translate((X0,Y0,Z0))
seat=loc(ex(off(PLATE,.35),-T-IT-.15,-T+1))
# steel M3 nuts slide in from the opening and stop under each corner screw; a ring on each screw keeps it in the panel
NUT=(-9.8,-12.5); bosses=[];nuts=[]
for x,y in SCREWS:
    n_=np.hypot(x,y);ux,uy=-x/n_,-y/n_; ang=np.degrees(np.arctan2(uy,ux)); L=n_-31.0
    cap=lambda r:CS.batch_hull([CS.circle(r,48),CS.circle(r,48).translate((L+3,0))]).rotate(ang).translate((x,y))
    bosses.append(ex(cap(5.6),-14.4,-T))
    for i in range(10): bosses.append(ex(cap(5.6-(i+1)*.5),-14.4-(i+1)*.5,-14.4-i*.5+.01))
    hx=CS([[(3.29*np.cos(a),3.29*np.sin(a)) for a in np.radians(np.arange(0,360,60))]])
    sl=(hx+b2(0,3.2,-2.85,2.85)+b2(3.1,4.2,-2.68,2.68)+b2(4.1,L+14,-2.85,2.85)).rotate(ang).translate((x,y))
    nuts+=[ex(sl,NUT[1],NUT[0]),cyl(x,y,-T-IT-1.6,-T+1,3.75,48),cyl(x,y,-13.4,-T+1,1.7,32)]
bosses=loc(un(bosses))^(cav+shell+hs); nuts=loc(un(nuts))
# warm air leaves through a row of 3.5 mm holes in the shaded slope above the panel, higher than the board
vd=np.array([0,.743,-.669]); vy=np.cross(vd,[1.,0,0]); vent_=lambda r:loc(un([mf.Manifold.cylinder(13,r,r,24).transform(np.column_stack([[1.,0,0],vy,vd,np.array([x,PH/2+E0+3.6,4.0])-3*vd])) for x in np.arange(-16.5,16.6,5.5)])); vents=vent_(1.75)
# the holder: the board stands on its speaker end, held low down all round but the front, with the speaker left open
at=lambda m:m.translate((X0,Y0,Z0)); ZA=LB.ZA; y0,y1=-39.2,-26.2
def tall(cs,a,b): return mf.Manifold.extrude(cs,b-a).transform(np.array([[1,0,0,0],[0,0,1,a],[0,-1,0,ZA]],float))   # outline in (x, -z from the board's axis)
out=CS.batch_hull([CS.circle(32.7,128),CS([[(-3,43.5),(0,43),(3,43.5)]])])
gap_=CS([[(0,0),(-60*np.sin(np.radians(48)),-60*np.cos(np.radians(48))),(60*np.sin(np.radians(48)),-60*np.cos(np.radians(48)))]])
sides=b2(-32.7,-29.5,-62,0)+b2(29.5,32.7,-62,0)
cup=tall(((out-CS.circle(29.5,128))-gap_)+sides,y0,y1)
shelf=(tall(out-gap_,LB.YL-3.4,LB.YL-.1)-LB.yround([(0,LB.YL-3.45),(24.6,LB.YL-3.45),(27.7,LB.YL-.1),(27.7,LB.YL+1),(0,LB.YL+1)]))
grooves=un([bx_ for zc in(-3,-14) for sx in(-1,1) for bx_ in (LB.bx(sx*31-4,sx*31+4,y0-1,y0+1.2,ZA+zc-2.7,ZA+zc+2.7),LB.bx(sx*31-4,sx*31+4,y1-1.2,y1+1,ZA+zc-2.7,ZA+zc+2.7))])
def wedge(yz,x0,x1): # polygon in (y,z) extruded in x
    m=mf.Manifold.extrude(CS([yz]),x1-x0); return m.transform(np.array([[0,0,1,x0],[1,0,0,0],[0,1,0,0]],float))
lo_=-Z0
keel=wedge([(-72,lo_),(y1,lo_),(y1,ZA-31),(y0,ZA-31),(-101,ZA-37),(-101,-108),(-72,-108)],-2,2)   # stands on the plate, so nothing starts in the air
kb=box((X0-6,5,0),(X0+6,100,130)); scav=comp(kb,(X0,60,40)); keel=at(keel)^scav
hold=(at(cup+shelf-grooves)^(cav+shell+back))
tr=hold; strut=keel; crad=hold+keel
# speaker holes, 3.5 mm, low on the chest
gd=np.array([0,-.8,.6]); gx=np.array([1.,0,0]); gy=np.cross(gd,gx); gc=np.array([X0,46.0,77.0]); grille=[]
for i in range(-5,6):
    for j in range(-4,5):
        a,b=7.0*(i+.5*(j%2)),6.06*j
        if a*a+(b*1.25)**2<27**2: grille.append(mf.Manifold.cylinder(45,1.75,1.75,20).transform(np.column_stack([gx,gy,gd,gc+a*gx+b*gy])))
GR=un(grille)-un([tr,strut])
R=(((shell+hs+back+bosses+liner)-cut)+crad)-cut-passage-nuts-seat-GR-vents
ps=R.decompose(); print("status",R.status(),"pieces",[round(p.volume(),2) for p in sorted(ps,key=lambda p:-p.volume())[:8]])
R=max(ps,key=lambda p:p.volume()); print("cm3",R.volume()/1000,"v5 was",M.volume()/1000,"genus",R.genus(),"v5",M.genus(),"v2",S.genus(),"bbox",R.bounding_box())
# checks
print("holes",len(grille))
board=at(LB.board()); UP=15.2; up_=board.translate((0,UP,0))
sil=CS([[(-29,LB.Y(1)),(-26.8,LB.Y(0)),(-20,LB.Y(-5.1)),(20,LB.Y(-5.1)),(26.8,LB.Y(0)),(29,LB.Y(1)),(29,LB.Y(43.7)),(-29,LB.Y(43.7))]])+b2(-30.5,0,LB.Y(37.6),LB.Y(41.6))
way_in=at(ex(sil,ZA,60).translate((0,UP,0)))+up_; drop=mf.Manifold.batch_hull([board,up_])
print("board clash",(board^R).volume(),"way in clash",(way_in^R).volume(),"drop clash",(drop^R).volume())
print("speaker covered mm3 in the first 10 mm",(at(LB.yround([(0,LB.Y(-15)),(23,LB.Y(-15)),(23,LB.Y(-4.5)),(0,LB.Y(-4.5))]))^R).volume())
band=at(LB.yround([(29.05,LB.Y(29.5)),(31,LB.Y(29.5)),(31,LB.Y(37.6)),(29.05,LB.Y(37.6))])); print("plastic against the band",(band^R).volume())
wires=at(LB.bx(-13,13,LB.Y(38),LB.Y(43.7),ZA-45,ZA-29)); print("room for the pin wires behind, clash",(wires^R).volume())
padl=PADL
lb=at(LB.light_box()); print("light box: chest",(lb^R).volume(),"board",(lb^board).volume(),"gap to board %.2f"%lb.min_gap(board,10),"gap to chest %.2f"%lb.min_gap(R,5),"way in",(at(ex(LB.light_box().project(),LB.BANDZ+.7,40))^R).volume())
dr=loc(door()); sd4=loc(HS.shield()); print('shield/front',(sd4^R).volume(),'gap %.2f'%sd4.min_gap(R,5),'speaker holes behind it',sum((g_^sd4).volume()>0 for g_ in grille),'vents covered',(vents^sd4).volume());ins=loc(insert(1.9))
print("door/front",(dr^R).volume(),"insert/front",(ins^R).volume(),"insert/door",(ins^dr).volume(),"insert/board",(ins^board).volume(),"light box",(ins^lb).volume(),"gaps door-front %.2f insert-board %.2f"%(dr.min_gap(R,5),ins.min_gap(board,40)))
print("sheet to band: tip %.1f middle %.1f top %.1f"%tuple(y*np.tan(A)-(T+IT)/c_-LB.BANDZ for y in(-23,0,23)))
nn=np.array([0,.8395,.5433])
def rod(p0,p1,r):
    p0=np.array(p0,float);p1=np.array(p1,float);d=p1-p0;h=np.linalg.norm(d);zv=d/h;xv=np.array([1.,0,0]);yv=np.cross(zv,xv)
    return mf.Manifold.cylinder(h,r,r,96).transform(np.column_stack([xv,yv,zv,p0]))
nk=np.array([126.1,223.6,99.9])
new=un([tr,strut,back-shell,bosses-shell,liner])
for r,dep in((38,70),(40,70),(42,92)): q=rod(nk,nk-nn*dep,r); print("neck space r%d depth %d: board %.1f new plastic %.1f"%(r,dep,(q^board).volume(),(q^new).volume()))
# USB-C: a straight plug with a 12 x 7 mm body goes straight in from the front with the door off
pl=at(LB.bx(-6.5,6.5,LB.Y(39.2)-3.8,LB.Y(39.2)+3.8,LB.BANDZ+.2,60)); print("straight USB plug: chest %.2f light box %.2f"%((pl^R).volume(),(pl^lb).volume()))
for x,y in SCREWS:
    sc=loc(cyl(x,y,-12,0,1.5,32)); q=loc(cyl(x,y,-14.4,-13.4,1.5,32)); sh=loc(cyl(x,y,-9.7,-7.7,3.2,48)-cyl(x,y,-10,-7,1.71,48)); sd=loc(cyl(x,y,-12.4,-9.9,5.4,48)-ex(CS.batch_hull([CS.circle(3.5,48).translate((x,y)),CS.circle(3.5,48).translate((x*.5,y*.5))]),-13,-9))
    print("screw",x,y,"clash %.2f"%(sc^R).volume(),"to board %.1f"%sc.min_gap(board,60),"plastic over tip %.0f%%"%(100*(q^R).volume()/q.volume()),"above nut %.0f%%"%(100*(sh^R).volume()/sh.volume()),"round nut %.0f%%"%(100*(sd^R).volume()/sd.volume()))
pv=loc(ex(PLATE,-T-IT-1.15,-T-IT-.15)); print("sheet bearing mm2 %.0f of %.0f"%((pv^R).volume(),PLATE.area()))
# how far the frame stands out from the fur, or sits below it, measured along the panel's own direction
def height(V,T,L,fn,X0=50,X1=220,Y0=20,Y1=215,S=2):   # the chest's height and fur color, seen from the front, every half mm
    P=V[T];W,H=(X1-X0)*S+1,(Y1-Y0)*S+1;Z=np.full((H,W),-1.);C=np.zeros((H,W),np.int8)
    for i in np.where((P[...,0].max(1)>X0)&(P[...,0].min(1)<X1)&(P[...,1].max(1)>Y0)&(P[...,1].min(1)<Y1)&(P[...,2].max(1)>40))[0]:
        a,b,c=P[i]; ax,ay=(a[0]-X0)*S,(a[1]-Y0)*S;bx,by=(b[0]-X0)*S,(b[1]-Y0)*S;cx,cy=(c[0]-X0)*S,(c[1]-Y0)*S
        d=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
        if d<=1e-6: continue
        x0,x1=int(max(0,np.ceil(min(ax,bx,cx)))),int(min(W-1,max(ax,bx,cx)));y0,y1=int(max(0,np.ceil(min(ay,by,cy)))),int(min(H-1,max(ay,by,cy)))
        if x1<x0 or y1<y0: continue
        XX,YY=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));u=((by-cy)*(XX-cx)+(cx-bx)*(YY-cy))/d;v=((cy-ay)*(XX-cx)+(ax-cx)*(YY-cy))/d
        z=u*a[2]+v*b[2]+(1-u-v)*c[2];q=(u>=-1e-3)&(v>=-1e-3)&(u+v<=1.001)&(z>Z[y0:y1+1,x0:x1+1])
        Z[y0:y1+1,x0:x1+1][q]=z[q];C[y0:y1+1,x0:x1+1][q]=L[i]
    np.savez(fn,Z=Z,C=C,X0=X0,Y0=Y0,S=S)
if not os.path.exists(TMP+"height.npz"): height(V2,T2,L2,TMP+"height.npz")
Mh=np.load(TMP+"height.npz"); Zm=Mh["Z"]; hx0,hy0,hs_=int(Mh["X0"]),int(Mh["Y0"]),int(Mh["S"])
fur=lambda x,y:Zm[int(round((y-hy0)*hs_)),int(round((x-hx0)*hs_))]
o=[]
for P in off(DOOR,GAP+RIM).to_polygons():
    P=np.array(P);
    for a,b in zip(P,np.roll(P,-1,0)):
        for t in np.linspace(0,1,max(1,int(np.hypot(*(b-a))/2)),endpoint=False):
            q=a+(b-a)*t; yy=Y0+q[1]*c_; o.append((((Z0+q[1]*s_)-fur(X0+q[0],yy))*c_,q[0],q[1]))
o=np.array(o); print("frame stands out: worst %.1f at %s, deepest below fur %.1f at %s, mean %.1f"%(o[:,0].max(),o[o[:,0].argmax(),1:].round(),-o[:,0].min(),o[o[:,0].argmin(),1:].round(),o[:,0].mean()))
# painted output
G=R.to_mesh();Vp=np.asarray(G.vert_properties,float)[:,:3];Tp=np.asarray(G.tri_verts,np.int64);I=np.asarray(G.face_id,np.int64)
Lp=np.zeros(len(Tp),int)
m5=(I>=a5)&(I<a5+len(T5));Lp[m5]=L5[I[m5]-a5]; m2=(I>=a2)&(I<a2+len(T2));Lp[m2]=L2[I[m2]-a2]
nw=~(m5|m2); Cn=(Vp[Tp].mean(1)-[X0,Y0,Z0])@TF[:,:3]   # local coordinates of the triangle centres
NN=np.cross(Vp[Tp][:,1]-Vp[Tp][:,0],Vp[Tp][:,2]-Vp[Tp][:,0]);NN/=np.linalg.norm(NN,axis=1)[:,None]+1e-12; nl=NN@TF[:,:3]
qx=np.maximum(np.abs(Cn[:,0])-(PW/2-PR),0);qy=np.maximum(np.abs(Cn[:,1])-(PH/2-PR),0);dd=np.hypot(qx,qy)-PR   # distance outside the panel's edge
fr=nw&(dd>GAP+.02)&(nl[:,2]>.05)&~((Cn[:,2]<-2)&(dd<RIM))
rim=fr&(dd<GAP+RIM+.45)&(np.abs(Cn[:,2]+.45)<.47); slope=fr&~rim&(Cn[:,2]>-23)
cw=Vp[Tp].mean(1)[slope]; Cm=Mh["C"]                 # the slope carries on the fur colors that were there
Lp[slope]=Cm[np.round((cw[:,1]-hy0)*hs_).astype(int).clip(0,Cm.shape[0]-1),np.round((cw[:,0]-hx0)*hs_).astype(int).clip(0,Cm.shape[1]-1)]
inn=slope.copy(); inn[slope]=np.array([fur(a,b)>c+60 for a,b,c in cw]); Lp[inn]=0
print("tris",len(Tp),"rim",rim.sum(),"slope",slope.sum(),"new",nw.sum())
np.savez(TMP+"front_v9.npz",V=Vp,T=Tp,L=Lp)
from PIL import Image
PAL=np.array([[44,44,48],[176,126,76],[96,60,40],[235,221,184]],float)
def mm(m,c): g=m.to_mesh();t=np.asarray(g.tri_verts,np.int64);return np.asarray(g.vert_properties,float)[:,:3],t,np.tile(np.array(c,float),(len(t),1)),0
def render(meshes,view,fn,S=4,ss=2,shiny=()):
    S=S*ss;P=[];K=[];G_=[]
    for v,t,c,sp in meshes: P.append((v@view.T)[t]);K.append(c);G_.append(np.full(len(t),sp))
    P=np.concatenate(P);K=np.concatenate(K);G_=np.concatenate(G_); lo=P.reshape(-1,3).min(0)-3;hi=P.reshape(-1,3).max(0)+3
    w,h=[int((hi-lo)[i]*S)+2 for i in(0,1)]; Z=np.full((h,w),-1e9);IM=np.full((h,w,3),244.)
    N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    li=np.array([-.45,.5,.74]);li/=np.linalg.norm(li);hv=li+[0,0,1];hv/=np.linalg.norm(hv)
    sh=.38+.62*np.clip(N@li,0,1); spc=G_*np.clip(N@hv,0,1)**14*120
    col=np.clip(K*sh[:,None]+spc[:,None]*[1,.86,.62],0,255)
    Q=P.copy();Q[...,0]=(Q[...,0]-lo[0])*S;Q[...,1]=(hi[1]-Q[...,1])*S
    for k in np.where(N[:,2]>0)[0]:
        a,b,c=Q[k];x0,x1=int(max(0,min(a[0],b[0],c[0]))),int(min(w-1,max(a[0],b[0],c[0])+1));y0,y1=int(max(0,min(a[1],b[1],c[1]))),int(min(h-1,max(a[1],b[1],c[1])+1))
        if x1<x0 or y1<y0: continue
        d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-9: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));u=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/d;v=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d
        z=u*a[2]+v*b[2]+(1-u-v)*c[2];q=(u>=-.001)&(v>=-.001)&(u+v<=1.001)&(z>Z[y0:y1+1,x0:x1+1])
        Z[y0:y1+1,x0:x1+1][q]=z[q];IM[y0:y1+1,x0:x1+1][q]=col[k]
    I_=Image.fromarray(IM.astype(np.uint8)); I_.resize((w//ss,h//ss),Image.LANCZOS).save(TMP+fn)
F=(Vp,Tp,PAL[Lp],0);BD=mm(board,(60,64,72)); DM=mm(dr,(150,98,48))[:3]+(1,);IMm=mm(ins,(255,120,110))
SCm=mm(loc(un([cyl(x,y,0,1.9,2.75,40)-ex(b2(-1.9,1.9,-.35,.35)+b2(-.35,.35,-1.9,1.9),.9,3).translate((x,y,0)) for x,y in SCREWS])),(120,84,48))[:3]+(1,)
def rx(a): a=np.radians(a);return np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]])
def ry(a): a=np.radians(a);return np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
AL=[F,DM,IMm,SCm]
render(AL,np.eye(3),"look_front_v9.png"); render(AL,rx(12)@ry(42),"look_three_quarter_v9.png"); render(AL,ry(88),"look_side_v9.png"); AS=[F,mm(sd4,(150,98,48))[:3]+(1,),IMm,SCm]; render(AS,np.eye(3),"look_shield_front_v9.png"); render(AS,rx(12)@ry(42),"look_shield_three_quarter_v9.png"); render([F,BD],np.eye(3),"look_open_v9.png",4,1); render([F,BD,mm(lb,(245,245,240))],np.eye(3),"look_open_box_v9.png",4,1); render([F,BD],np.diag([-1.,1,-1]),"from_back_v9.png",4,1); render(AL,rx(-35),"look_low_v9.png",4,1)
if True:
    hb_=box((-10,-10,-10),(X0,400,400)); sv=np.array([[0,0,-1],[0,1,0],[1,0,0]],float)
    render([mm(R^hb_,(150,150,150)),mm(board^box((-10,-10,-10),(X0-.01,400,400)),(60,160,90)),mm(lb^hb_,(235,235,230)),mm(dr^hb_,(150,98,48)),mm(ins^hb_,(240,120,120))],sv,"section_v9.png",5,1)
    q=R^loc(box((-100,-100,-100),(100,100,-11.1))); render([mm(q,(150,150,150)),mm(board,(60,160,90))],np.eye(3),"nutlevel_v9.png",5,1)
print("done",round(time.time()-t0))
# closed all around? fill the panel's opening and the vents, then see whether inside air still joins outside air
plug=loc(ex(off(DOOR,.36),-6.2,0))+vent_(1.9)
bx=mf.Manifold.cube([108,124,46],True).transform(np.column_stack([TF[:,:3],np.array([X0,Y0,Z0])+TF[:,:3]@[0,0,-1]]))
for nm,sol in (("panel on",R+plug),("control, panel off",R)):
    ar_=[q for q in (bx-sol).decompose() if q.volume()>5]
    print(nm,"air",[round(q.volume()/1000,1) for q in ar_],{k_:[i for i,q in enumerate(ar_) if (q^mf.Manifold.cube([1,1,1],True).translate((TF[:,:3]@w_+[X0,Y0,Z0]).tolist())).volume()>.3] for k_,w_ in (("outside",[0,0,16]),("inside",[0,38,-24]))})
print("neck opening across %.0f mm2"%(np.pi*36**2),"vents mm2 %.0f"%(7*np.pi*1.75**2))
if SAVE:      # round the points as the file does, keep the one real piece, and drop specks that only touch it along an edge
    Rr=np.round(Vp,3);U,iv=np.unique(Rr,axis=0,return_inverse=True);Tq=iv.reshape(-1)[Tp];kk=(Tq[:,0]!=Tq[:,1])&(Tq[:,1]!=Tq[:,2])&(Tq[:,0]!=Tq[:,2]);Tq=Tq[kk];Lq=Lp[kk]
    mq=max(mf.Manifold(mf.Mesh(vert_properties=U.astype(np.float32),tri_verts=Tq.astype(np.uint32),face_id=np.arange(len(Tq),dtype=np.uint32))).decompose(),key=lambda q:q.volume()); gq=mq.to_mesh()
    write(TMP+"7_Reggie_body_torso_1_front_heart_door_black_inside_v9.3mf",np.asarray(gq.vert_properties,float)[:,:3],np.asarray(gq.tri_verts,np.int64),Lq[np.asarray(gq.face_id,np.int64)],[("Black","#202022"),("Tan","#B07E4C"),("Brown","#603C28"),("Cream","#EBDDB8")],["4","8","0C","1C"])
