# Reggie's front torso v10, Dr. O's heart hatch, 2026-12-25 (v10: nut slots that run uphill out, each with a stop, and one wide groove for a strap): a small flat on the chest for the metal shield, a way in behind it cut to
# the round board's own outline, and a holder where the board stands on its speaker end with its glowing band behind the heart.
import re,zipfile,os,sys,time
import numpy as np
from reggie_heart_parts import *
import reggie_heart_hatch as HS
LB=HS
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
FL=.9; SL=.5; SH,PL,SCREWS=HS.SH,HS.SHEET4,HS.SCR4
def slab(z0,z1,o0,k,step=.3): # the shield's outline, growing by k for each mm of height
    n=int(round((z1-z0)/step)); return un([ex(off(SH,o0+k*(i+.5)*step),z0+i*step,z0+(i+1)*step+(.01 if i<n-1 else 0)) for i in range(n)])
hs=loc(slab(-24,0,24*SL-.3,-SL))^air                                      # where the fur is lower, the flat slopes down to it
zone=loc(ex(off(SH,17),-30,16)); liner=((S^zone).translate((-1.7*TF[:,2]).tolist()))^cav   # thicker behind the fur next to the flat
cut=loc(slab(0,16.2,.6,FL))                                              # where the fur is higher it is cut back, with a wall kept behind the cut
back=(loc(ex(off(SH,2.6),-7.5,.01)+slab(-3.3,14.4,3.5,FL)))^(cav+shell)
passage=ex(HS.WAY,HS.ZA,40).translate((X0,Y0,Z0))
seat=loc(ex(off(PL,.35),-HS.SHT-.15,1))
# Steel M3 nuts. Each slot runs uphill from the nut to its mouth, so with the dog standing gravity keeps the nut in. The nut sits 1.2 mm
# forward in its own six sided seat, behind a step, and two bumps narrower than any M3 nut stop it from sliding back along the slot.
CE,ST_,HT,WD,HX,GAP_,GLOW_=-7.8,1.2,2.7,5.8,5.85,4.9,4.8        # seat ceiling, step, slot height, slot width, seat across flats, gap between the bumps
FL_=CE-ST_-HT; BOT=FL_-1.7                            # slot floor, bottom of the block round it
def nutway(x,y,e=0.0):                                # the space cut for one nut; e = how much bigger every width prints
    dx,dy=0,1
    ang=np.degrees(np.arctan2(dy,dx)); end=14 if y>0 else 12
    hx=CS([[((HX+e)/np.sqrt(3)*np.cos(a),(HX+e)/np.sqrt(3)*np.sin(a)) for a in np.radians(np.arange(0,360,60))]]); w=(WD+e)/2; g_=(GAP_+e)/2
    pl=lambda c:c.rotate(ang).translate((x,y)); op=hx+b2(0,end,-w,w)
    bp=hx+b2(0,2.05,-w,w)+CS([[(2.0,-w),(2.4,-g_),(2.4,g_),(2.0,w)]])+b2(2.39,2.71,-g_,g_)+CS([[(2.7,-g_),(3.6,-w),(3.6,w),(2.7,g_)]])+b2(3.59,end,-w,w)
    if y<0:                                           # the opening is too close for a step here, so these bumps are at the front of the slot, where the wall is solid
        g_=(GLOW_+e)/2; b3=hx+b2(0,1.8,-w,w)+CS([[(1.75,-w),(2.2,-g_),(2.2,g_),(1.75,w)]])+b2(2.19,end,-g_,g_)
        return ex(pl(b3),CE-1.5,CE+e/2)+ex(pl(op),CE-HT-e/2,CE-1.49),(dx,dy),end
    return ex(pl(bp),FL_-e/2,FL_+1.31)+ex(pl(op),FL_+1.3,CE-ST_+e/2)+ex(pl(hx),CE-ST_-.01,CE+e/2),(dx,dy),end   # the bumps are 1.3 mm tall, on the slot's floor
bosses=[];nuts=[]
for x,y in SCREWS:
    m_,(dx,dy),end=nutway(x,y); ang=np.degrees(np.arctan2(dy,dx))
    cap=lambda r:CS.batch_hull([CS.circle(r,48),CS.circle(r,48).translate((4.5,0))]).rotate(ang).translate((x,y))
    bosses.append(ex(cap(5.6),BOT,0))
    for i in range(10): bosses.append(ex(cap(5.6-(i+1)*.5),BOT-(i+1)*.5,BOT-i*.5+.01))
    nuts+=[m_,cyl(x,y,-1.6-(HS.SHT if y<0 else 0),1,3.75,48),cyl(x,y,-11.4,1,1.7,32)]
bosses=loc(un(bosses))^(cav+shell+hs); nuts=loc(un(nuts))
# the holder: the board stands on its speaker end, held low down all round but the front, with the speaker left open
at=lambda m:m.translate((X0,Y0,Z0)); ZA=LB.ZA; y0,y1=-39.2,-26.2
def tall(cs,a,b): return mf.Manifold.extrude(cs,b-a).transform(np.array([[1,0,0,0],[0,0,1,a],[0,-1,0,ZA]],float))   # outline in (x, -z from the board's axis)
out=CS.batch_hull([CS.circle(32.7,128),CS([[(-3,43.5),(0,43),(3,43.5)]])])
gap_=CS([[(0,0),(-60*np.sin(np.radians(48)),-60*np.cos(np.radians(48))),(60*np.sin(np.radians(48)),-60*np.cos(np.radians(48)))]])
sides=b2(-32.7,-29.5,-62,0)+b2(29.5,32.7,-62,0)
cup=tall(((out-CS.circle(29.5,128))-gap_)+sides,y0,y1)
shelf=(tall(out-gap_,LB.YL-3.4,LB.YL-.1)-LB.yround([(0,LB.YL-3.45),(24.6,LB.YL-3.45),(27.7,LB.YL-.1),(27.7,LB.YL+1),(0,LB.YL+1)]))
SG,SW=-12.0,11.4                                       # one 10 mm hook and loop strap goes round the holder and over the board, in these
grooves=un([bx_ for sx in(-1,1) for bx_ in (LB.bx(min(sx*24,sx*36),max(sx*24,sx*36),y0-1,y0+1.6,ZA+SG-SW/2,ZA+SG+SW/2),LB.bx(min(sx*24,sx*36),max(sx*24,sx*36),y1-1.6,y1+1,ZA+SG-SW/2,ZA+SG+SW/2))])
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
R=(((shell+hs+back+bosses+liner)-cut)+crad)-cut-passage-nuts-seat-GR
ps=R.decompose(); print("status",R.status(),"pieces",[round(p.volume(),2) for p in sorted(ps,key=lambda p:-p.volume())[:8]])
R=max(ps,key=lambda p:p.volume()); print("cm3",R.volume()/1000,"v5 was",M.volume()/1000,"genus",R.genus(),"v5",M.genus(),"v2",S.genus(),"bbox",R.bounding_box())
# checks
print("holes",len(grille))
board=at(LB.board()); UP=HS.UP; up_=board.translate((0,UP,0))
way_in=at(ex(HS.SIL,ZA,60).translate((0,UP,0)))+up_; drop=mf.Manifold.batch_hull([board,up_])
print("board clash",(board^R).volume(),"way in clash",(way_in^R).volume(),"drop clash",(drop^R).volume())
st_=at(LB.bx(-24.6,24.6,-43,y0-.01,ZA+SG-5,ZA+SG+5)^LB.yround([(0,-60),(24.6,-60),(24.6,0),(0,0)])); print("strap under the speaker covers %.0f%% of its opening"%(100*st_.volume()/(43+y0)/(np.pi*24.6**2)))
print("speaker covered mm3 in the first 10 mm",(at(LB.yround([(0,LB.Y(-15)),(23,LB.Y(-15)),(23,LB.Y(-4.5)),(0,LB.Y(-4.5))]))^R).volume())
band=at(LB.yround([(29.05,LB.Y(29.5)),(31,LB.Y(29.5)),(31,LB.Y(37.6)),(29.05,LB.Y(37.6))])); print("plastic against the band",(band^R).volume())
wires=at(LB.bx(-13,13,LB.Y(38),LB.Y(43.7),ZA-45,ZA-29)); print("room for the pin wires behind, clash",(wires^R).volume())
dr=loc(HS.shield()); print('speaker holes behind the shield',sum((g_^dr).volume()>0 for g_ in grille)); ins=loc(HS.sheet())
print("door/front",(dr^R).volume(),"insert/front",(ins^R).volume(),"insert/door",(ins^dr).volume(),"insert/board",(ins^board).volume(),"gaps door-front %.2f insert-board %.2f"%(dr.min_gap(R,5),ins.min_gap(board,40)))
print("sheet to band: tip %.1f middle %.1f top %.1f"%tuple(y*np.tan(A)-HS.SHT/c_-LB.BANDZ for y in(-16,0,16)))
nn=np.array([0,.8395,.5433])
def rod(p0,p1,r):
    p0=np.array(p0,float);p1=np.array(p1,float);d=p1-p0;h=np.linalg.norm(d);zv=d/h;xv=np.array([1.,0,0]);yv=np.cross(zv,xv)
    return mf.Manifold.cylinder(h,r,r,96).transform(np.column_stack([xv,yv,zv,p0]))
nk=np.array([126.1,223.6,99.9])
new=un([tr,strut,back-shell,bosses-shell,liner])
for r,dep in((38,70),(40,70),(42,92)): q=rod(nk,nk-nn*dep,r); print("neck space r%d depth %d: board %.1f new plastic %.1f"%(r,dep,(q^board).volume(),(q^new).volume()))
# USB-C: a straight plug with a 12 x 7 mm body goes straight in from the front with the door off
pl=at(LB.bx(-6.5,6.5,LB.Y(39.2)-3.8,LB.Y(39.2)+3.8,LB.BANDZ+.2,60)); print("straight USB plug: clash %.2f"%(pl^R).volume())
def nut_(x,y,af,th,z0,along=0.0): # a nut with its front face at z0, moved along its slot
    _,(dx,dy),_e=nutway(x,y); h=CS([[(af/np.sqrt(3)*np.cos(a),af/np.sqrt(3)*np.sin(a)) for a in np.radians(np.arange(0,360,60))]]).rotate(np.degrees(np.arctan2(dy,dx))).translate((x+dx*along,y+dy*along))
    return ex(h,z0-th,z0)
for x,y in SCREWS:
    m_,(dx,dy),end=nutway(x,y); F0=FL_ if y>0 else CE-HT; up=np.degrees(np.arcsin(dy*c_)); print("NUT at",x,y,"slot climbs %.1f degrees from the nut to its mouth"%up)
    sc=loc(HS.screw(x,y)); print("   screw clash %.2f"%(sc^R).volume(),"to board %.1f"%sc.min_gap(board,60))
    for e in(-.15,0,.15):
        a_=[]
        for af in(5.32,5.5):
            fit=(WD+e)-af; bump=af-((GAP_ if y>0 else GLOW_)+e); step=ST_+e/2 if y>0 else 0; spin=af*2/np.sqrt(3)-(WD+e)
            a_.append("nut %.2f: room %.2f, bumps too narrow by %.2f, step %.2f, spin stop %.2f"%(af,fit,bump,step,spin))
        print("   print %+.2f:"%e," | ".join(a_))
    seat_=loc(nut_(x,y,5.5,2.4,CE)); back_=loc(nut_(x,y,5.5,2.4,F0+2.45)); print("   biggest nut: in its seat clash %.3f, on the slot floor clash %.3f"%((seat_^R).volume(),(back_^R).volume()))
    for af in(5.32,5.5):
        f=[k for k in np.arange(0,3,.05) if (loc(nut_(x,y,af,2.15,CE-.02,k))^R).volume()>.02][0]; b=[k for k in np.arange(0,3,.05) if (loc(nut_(x,y,af,2.15,F0+2.2,k))^R).volume()>.02][0]
        print("   nut %.2f x 2.15: stopped after %.2f mm in its seat, %.2f mm if it has dropped back"%(af,f,b))
    p_=[(k,(loc(nut_(x,y,5.5,2.4,F0+2.5,k))^R).volume()) for k in np.arange(5.3,26,.5)]
    for sgn in(-1,1):
        bb_=loc(ex(b2(*sorted((x+sgn*2.45,x+sgn*2.88)),y+1.75,y+3.6),F0,CE))^R; q_=loc(ex(b2(*sorted((x+sgn*2.95,x+sgn*4.95)),y+1.75,y+2.8),CE-1.4,CE)); print("   bump side",sgn,"plastic %.2f mm3, wall 2 mm behind it solid %.0f%%"%(bb_.volume(),100*(q_^R).volume()/q_.volume()))
    print("   way in past the bumps, clash",round(max(v for k,v in p_),3))
    ho=loc(m_); near=loc(ex(CS.circle(3.2,48).translate((x,y)),CE+.05,-4.7)-cyl(x,y,-9,0,1.71,48)); print("   plastic in front of the nut %.0f%%"%(100*(near^R).volume()/near.volume()))
    for nm,o_ in(("sides 1.0",1.0),("sides 1.5",1.5),("sides 2.0",2.0),("sides 2.5",2.5)):
        d_=np.array([dx,dy]); q_=np.array([-dy,dx]); w=WD/2
        for sgn in(-1,1):
            sh_=CS([[tuple(np.array([x,y])+d_*a+q_*sgn*b) for a,b in((-1.5,w+.05),(4,w+.05),(4,w+o_),(-1.5,w+o_))]][:1]) if sgn>0 else CS([[tuple(np.array([x,y])+d_*a+q_*sgn*b) for a,b in((-1.5,w+o_),(4,w+o_),(4,w+.05),(-1.5,w+.05))]])
            v=loc(ex(sh_,F0,CE-ST_)); print("   ",nm,"side",sgn,"solid %.0f%%"%(100*(v^R).volume()/max(v.volume(),1e-9)),end="")
    fl=loc(ex(CS.circle(3.0,48).translate((x,y)),F0-1.6,F0-.05)); print("\n    floor 1.6 thick solid %.0f%%"%(100*(fl^R).volume()/fl.volume()))
pv=loc(ex(PL,-HS.SHT-1.15,-HS.SHT-.15)); lv=loc(ex(SH,-1,0)); print('shield rests on mm2 %.0f of %.0f'%((lv^R).volume(),SH.area())); print("sheet bearing mm2 %.0f of %.0f"%((pv^R).volume(),PL.area()))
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
for P in SH.to_polygons():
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
dd=np.ones(len(Cn))                                                     # +1 outside the shield's outline
for Q in off(SH,.3).to_polygons():
    Q=np.array(Q); io=np.zeros(len(Cn),bool)
    for a,b in zip(Q,np.roll(Q,-1,0)):
        if a[1]!=b[1]: io^=((a[1]>Cn[:,1])!=(b[1]>Cn[:,1]))&(Cn[:,0]<(b[0]-a[0])*(Cn[:,1]-a[1])/(b[1]-a[1])+a[0])
    dd=np.where(io,-1,dd)
slope=nw&(dd>0)&(nl[:,2]>.05)&(Cn[:,2]>-23); rim=slope&False
cw=Vp[Tp].mean(1)[slope]; Cm=Mh["C"]                 # the slope carries on the fur colors that were there
Lp[slope]=Cm[np.round((cw[:,1]-hy0)*hs_).astype(int).clip(0,Cm.shape[0]-1),np.round((cw[:,0]-hx0)*hs_).astype(int).clip(0,Cm.shape[1]-1)]
inn=slope.copy(); inn[slope]=np.array([fur(a,b)>c+60 for a,b,c in cw]); Lp[inn]=0
print("tris",len(Tp),"rim",rim.sum(),"slope",slope.sum(),"new",nw.sum())
np.savez(TMP+"front_v10.npz",V=Vp,T=Tp,L=Lp)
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
SCm=mm(loc(un([cyl(x,y,HS.SEAT4,HS.SEAT4+2,2.9,40)-ex(b2(-1.9,1.9,-.35,.35)+b2(-.35,.35,-1.9,1.9),2.6,5).translate((x,y,0)) for x,y in SCREWS])),(120,84,48))[:3]+(1,)
def rx(a): a=np.radians(a);return np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]])
def ry(a): a=np.radians(a);return np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
AL=[F,DM,IMm,SCm]
render(AL,np.eye(3),"look_front_v10.png"); render(AL,rx(12)@ry(42),"look_three_quarter_v10.png"); render(AL,ry(88),"look_side_v10.png"); render([F,BD],np.eye(3),"look_open_v10.png",4,1); render([F,BD],np.diag([-1.,1,-1]),"from_back_v10.png",4,1); render(AL,rx(-35),"look_low_v10.png",4,1)
if True:
    hb_=box((-10,-10,-10),(X0,400,400)); sv=np.array([[0,0,-1],[0,1,0],[1,0,0]],float)
    render([mm(R^hb_,(150,150,150)),mm(board^box((-10,-10,-10),(X0-.01,400,400)),(60,160,90)),mm(dr^hb_,(150,98,48)),mm(ins^hb_,(240,120,120))],sv,"section_v10.png",5,1)
    q=R^loc(box((-100,-100,-100),(100,100,-10.2))); render([mm(q,(150,150,150)),mm(board,(60,160,90))],np.eye(3),"nutlevel_v10.png",5,1)
print("done",round(time.time()-t0))
# closed all around? fill the way in, then see whether inside air still joins outside air
plug=loc(ex(off(SH,.7),-.4,.4))
bx=mf.Manifold.cube([108,124,46],True).transform(np.column_stack([TF[:,:3],np.array([X0,Y0,Z0])+TF[:,:3]@[0,0,-1]]))
for nm,sol in (("panel on",R+plug),("control, panel off",R)):
    ar_=[q for q in (bx-sol).decompose() if q.volume()>5]
    print(nm,"air",[round(q.volume()/1000,1) for q in ar_],{k_:[i for i,q in enumerate(ar_) if (q^mf.Manifold.cube([1,1,1],True).translate((TF[:,:3]@w_+[X0,Y0,Z0]).tolist())).volume()>.3] for k_,w_ in (("outside",[0,0,16]),("inside",[0,38,-24]))})
print("neck opening across %.0f mm2"%(np.pi*36**2))
if SAVE:      # round the points as the file does, keep the one real piece, and drop specks that only touch it along an edge
    Rr=np.round(Vp,3);U,iv=np.unique(Rr,axis=0,return_inverse=True);Tq=iv.reshape(-1)[Tp];kk=(Tq[:,0]!=Tq[:,1])&(Tq[:,1]!=Tq[:,2])&(Tq[:,0]!=Tq[:,2]);Tq=Tq[kk];Lq=Lp[kk]
    mq=max(mf.Manifold(mf.Mesh(vert_properties=U.astype(np.float32),tri_verts=Tq.astype(np.uint32),face_id=np.arange(len(Tq),dtype=np.uint32))).decompose(),key=lambda q:q.volume()); gq=mq.to_mesh()
    write(TMP+"7_Reggie_body_torso_1_front_heart_door_black_inside_v10.3mf",np.asarray(gq.vert_properties,float)[:,:3],np.asarray(gq.tri_verts,np.int64),Lq[np.asarray(gq.face_id,np.int64)],[("Black","#202022"),("Tan","#B07E4C"),("Brown","#603C28"),("Cream","#EBDDB8")],["4","8","0C","1C"])
