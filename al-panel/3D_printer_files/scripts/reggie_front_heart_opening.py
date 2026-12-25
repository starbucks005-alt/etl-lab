# Reggie's front torso v8: takes the v5 front and the clean v2 chest, removes the old cradle, adds the flat heart panel's
# frame, nut slots, the round board's cradle with a back stop, and small speaker holes low on the chest.
import re,zipfile,os,sys,time
import numpy as np
from reggie_heart_parts import *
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
DEEP=48.8                                             # round board, from the maker's drawing: 58 across, 48.8 deep
BF=Z0-29*np.sin(A)-(T+IT)/np.cos(A)-1.9               # height of the board's clear front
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
OB0=(84,22.5,94);OB1=(184,172,170); g=.02             # swap box, same as v6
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
passage=cyl(X0,Y0,BF-2,175,31.0,128)+cyl(X0,Y0,BF-20,BF,30.5,128)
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
# room for a right angle USB-C plug at the board's port, which faces up
notch=loc(ex(b2(-10,10,20,40.2),-17.5,-T))
# warm air leaves through a row of 3.5 mm holes in the shaded slope above the panel, higher than the board
vd=np.array([0,.743,-.669]); vy=np.cross(vd,[1.,0,0]); vent_=lambda r:loc(un([mf.Manifold.cylinder(13,r,r,24).transform(np.column_stack([[1.,0,0],vy,vd,np.array([x,PH/2+E0+3.6,4.0])-3*vd])) for x in np.arange(-16.5,16.6,5.5)])); vents=vent_(1.75)
# cradle: 58 mm board lies in a trough, clear end at the heart, speaker into the body
yb=Y0-33.4; stopz=BF-DEEP-.4; tz=stopz-11.0
zc=cyl(X0,Y0,40,BF+14,33.4,128)-cyl(X0,Y0,39,BF+20,30.4,128)
def wedge(yz,x0,x1): # polygon in (y,z) extruded in x
    m=mf.Manifold.extrude(CS([yz]),x1-x0); return m.transform(np.array([[0,0,1,x0],[1,0,0,0],[0,1,0,0]],float))
half=wedge([(yb-2,tz-2),(Y0-2,tz-2+Y0-yb),(Y0-2,175),(yb-2,175)],X0-40,X0+40)   # low sides: buttons, switch and USB stay clear
tr=zc^half
pins=box((X0-13,yb-.4,BF-7.5),(X0+13,yb+12,BF-1))            # opening at the header pins
lip=(cyl(X0,Y0,40,stopz,33.4,128)-cyl(X0,Y0,39,stopz+1,24.0,128))^wedge([(yb-2,tz-2),(yb+15,tz+15),(yb+15,stopz),(yb-2,stopz)],X0-19,X0+19)   # catches the rim outside the 46 mm speaker grille
strut=wedge([(yb+2.5,tz+2.5),(yb+2.5,tz+18),(yb-65,tz+18-67.5),(yb-65,tz-65)],X0-2,X0+2)
sb=box((X0-6,5,2),(X0+6,100,130)); scav=comp(sb,(X0,60,70)); strut=strut^scav
slots=[]
for z in (BF-34,BF-19):                                    # two zip ties go over the board
    for a,b in((-40,-20),(20,40)): slots.append(box((X0+a,yb+9,z),(X0+b,yb+13,z+5)))
tr=(tr+lip)-un(slots)-pins
crad=(tr^(cav+shell+back))+strut
# speaker holes, 3.5 mm, low on the chest
gd=np.array([0,-.8,.6]); gx=np.array([1.,0,0]); gy=np.cross(gd,gx); gc=np.array([X0,46.0,77.0]); grille=[]
for i in range(-5,6):
    for j in range(-4,5):
        a,b=7.0*(i+.5*(j%2)),6.06*j
        if a*a+(b*1.25)**2<27**2: grille.append(mf.Manifold.cylinder(45,1.75,1.75,20).transform(np.column_stack([gx,gy,gd,gc+a*gx+b*gy])))
GR=un(grille)-un([tr,strut])
R=(((shell+hs+back+bosses+liner)-cut)+crad)-cut-passage-nuts-seat-GR-pins-notch-vents
ps=R.decompose(); print("status",R.status(),"pieces",[round(p.volume(),2) for p in sorted(ps,key=lambda p:-p.volume())[:8]])
R=max(ps,key=lambda p:p.volume()); print("cm3",R.volume()/1000,"v5 was",M.volume()/1000,"genus",R.genus(),"v5",M.genus(),"v2",S.genus(),"bbox",R.bounding_box())
# checks
print("BF %.1f stopz %.1f tz %.1f holes %d"%(BF,stopz,tz,len(grille)))
board=cyl(X0,Y0,BF-43.7,BF,29.0,128)+cyl(X0,Y0,BF-47.1,BF-43.69,24.0,96,26.0)+cyl(X0,Y0,BF-DEEP,BF-43.7,21.0,96)
path=cyl(X0,Y0,BF-43.7,175,29.0,128)
# pad length: from the sheet's back to the board's front at the pads, less 0.4 mm
yl=POST[1]; zl=-(T+IT); need=(Z0+yl*s_+zl*c_-BF)/c_
padl=need-2.0*np.tan(A)-.4; print("pad length %.2f"%padl)
btn=mf.Manifold.revolve(CS.square((31.0,3)).translate((0,BF-7.5)),128).translate((X0,Y0,0))^box((0,Y0+4,0),(300,300,300))
print("board clash",(board^R).volume(),"slide-in clash",(path^R).volume(),"buttons/USB side",(btn^R).volume(),"pins",(box((X0-11,Y0-34,BF-7),(X0+11,Y0-28,BF-1))^R).volume(),"grille covered",(cyl(X0,Y0,BF-DEEP-8,BF-43.7,23.0,96)^R).volume())
dr=loc(door());ins=loc(insert(padl))
print("door/front",(dr^R).volume(),"insert/front",(ins^R).volume(),"insert/door",(ins^dr).volume(),"insert/board",(ins^board).volume(),"gaps door-front %.2f insert-board %.2f"%(dr.min_gap(R,5),ins.min_gap(board,20)))
print("clear gap sheet to board at heart: tip %.1f middle %.1f top %.1f"%tuple(((Z0+y*s_-(T+IT)*c_)-BF) for y in(-23,0,23)))
nn=np.array([0,.8395,.5433])
def rod(p0,p1,r):
    p0=np.array(p0,float);p1=np.array(p1,float);d=p1-p0;h=np.linalg.norm(d);zv=d/h;xv=np.array([1.,0,0]);yv=np.cross(zv,xv)
    return mf.Manifold.cylinder(h,r,r,96).transform(np.column_stack([xv,yv,zv,p0]))
nk=np.array([126.1,223.6,99.9])
new=un([tr,strut,back-shell,bosses-shell,liner])
for r,dep in((38,70),(40,70),(42,92)): q=rod(nk,nk-nn*dep,r); print("neck space r%d depth %d: board %.1f new plastic %.1f"%(r,dep,(q^board).volume(),(q^new).volume()))
# USB-C: 12 x 7 mm plug head, 16.5 mm tall with its 6.5 mm tip, cable straight out to the front
pz=BF-4.5; py=Y0+29
head=box((X0-6.5,py,pz-4),(X0+6.5,py+10,pz+7)); cable=cyl(X0,py+5,pz,175,2.6,32); up=box((X0-6.5,py,pz-4),(X0+6.5,py+16.6,pz+7)); way=box((X0-6.5,py-7,BF+1),(X0+6.5,py+9.8,155))
print("USB port z %.1f; plug seated clash %.2f, cable %.2f, plug lifted off the port %.2f, plug on its way in %.2f"%(pz,(head^R).volume(),(cable^R).volume(),(up^R).volume(),(way^R).volume()))
nr=[q for q in np.arange(1,45,.5) if (box((X0-6.5,py,pz-3.5),(X0+6.5,py+q,pz+3.5))^R).volume()<.01]; print("free height above the port behind the frame %.1f mm; opening above the board at the front %.1f mm"%(max(nr),max([q for q in np.arange(1,20,.1) if (box((X0-9,py,BF+1),(X0+9,py+q,BF+12))^R).volume()<.01])))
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
ob=cyl(X0,112,130-DEEP,130,29,128); print("v6 board in neck space r42 d92 %.0f"%(rod(nk,nk-nn*92,42)^ob).volume()); nw=~(m5|m2); Cn=(Vp[Tp].mean(1)-[X0,Y0,Z0])@TF[:,:3]   # local coordinates of the triangle centres
NN=np.cross(Vp[Tp][:,1]-Vp[Tp][:,0],Vp[Tp][:,2]-Vp[Tp][:,0]);NN/=np.linalg.norm(NN,axis=1)[:,None]+1e-12; nl=NN@TF[:,:3]
qx=np.maximum(np.abs(Cn[:,0])-(PW/2-PR),0);qy=np.maximum(np.abs(Cn[:,1])-(PH/2-PR),0);dd=np.hypot(qx,qy)-PR   # distance outside the panel's edge
fr=nw&(dd>GAP+.02)&(nl[:,2]>.05)&~((Cn[:,2]<-2)&(dd<RIM))
rim=fr&(dd<GAP+RIM+.45)&(np.abs(Cn[:,2]+.45)<.47); slope=fr&~rim&(Cn[:,2]>-23)
cw=Vp[Tp].mean(1)[slope]; Cm=Mh["C"]                 # the slope carries on the fur colors that were there
Lp[slope]=Cm[np.round((cw[:,1]-hy0)*hs_).astype(int).clip(0,Cm.shape[0]-1),np.round((cw[:,0]-hx0)*hs_).astype(int).clip(0,Cm.shape[1]-1)]
inn=slope.copy(); inn[slope]=np.array([fur(a,b)>c+60 for a,b,c in cw]); Lp[inn]=0
print("tris",len(Tp),"rim",rim.sum(),"slope",slope.sum(),"new",nw.sum())
np.savez(TMP+"front.npz",V=Vp,T=Tp,L=Lp)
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
F=(Vp,Tp,PAL[Lp],0);DM=mm(dr,(150,98,48))[:3]+(1,);IMm=mm(ins,(255,120,110))
SCm=mm(loc(un([cyl(x,y,0,1.9,2.75,40)-ex(b2(-1.9,1.9,-.35,.35)+b2(-.35,.35,-1.9,1.9),.9,3).translate((x,y,0)) for x,y in SCREWS])),(120,84,48))[:3]+(1,)
def rx(a): a=np.radians(a);return np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]])
def ry(a): a=np.radians(a);return np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
AL=[F,DM,IMm,SCm]
render(AL,np.eye(3),"look_front.png"); render(AL,rx(12)@ry(42),"look_three_quarter.png"); render(AL,ry(88),"look_side.png"); render([F],np.eye(3),"look_open.png",4,1); render(AL,rx(-35),"look_low.png",4,1)
if not SAVE:
    hb_=box((-10,-10,-10),(X0,400,400)); sv=np.array([[0,0,-1],[0,1,0],[1,0,0]],float)
    render([mm(R^hb_,(150,150,150)),mm(board^box((-10,-10,-10),(X0-.01,400,400)),(60,160,90)),mm(dr^hb_,(150,98,48)),mm(ins^hb_,(240,120,120))],sv,"section.png",5,1)
    q=R^loc(box((-100,-100,-100),(100,100,-11.1))); render([mm(q,(150,150,150)),mm(board,(60,160,90))],np.eye(3),"nutlevel.png",5,1)
    render([F,mm(board,(60,160,90))],np.diag([-1.,1,-1]),"from_back.png",4,1)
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
    write(TMP+"7_Reggie_body_torso_1_front_heart_door_black_inside_v8.3mf",np.asarray(gq.vert_properties,float)[:,:3],np.asarray(gq.tri_verts,np.int64),Lq[np.asarray(gq.face_id,np.int64)],[("Black","#202022"),("Tan","#B07E4C"),("Brown","#603C28"),("Cream","#EBDDB8")],["4","8","0C","1C"])
