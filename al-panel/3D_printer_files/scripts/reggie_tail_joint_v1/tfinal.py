# Reggie's tail joint, version 1: a copper ball that turns inside a riveted copper socket on his rear, and a copper cuff on the tail.
# Frame: the rear body's print position. x across, y down toward the belly, z backward. The turning axis runs along y.
from tbase import *
import time,pickle
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter
from skimage.draw import polygon2mask
from skimage.measure import marching_cubes
t0=time.time();SW=15.;P=np.array([134.9,97.,140.8]);RB,RI,RO=29.,29.8,33.
add=lambda l:MA.batch_boolean(l,mf.OpType.Add);ball=lambda r:MA.sphere(r,128).translate(P)
V,T,Cr=load3(FR);R=mk(V,T);Vt,Tt,Ct=load3(FT);TL=mk(Vt,Tt)
ar=lambda q:.5*(np.dot(q[:,0],np.roll(q[:,1],-1))-np.dot(q[:,1],np.roll(q[:,0],-1)))
box=lambda a,b:MA.cube([float(q-p) for p,q in zip(a,b)]).translate([float(v) for v in a])
rump=R^box((60,30,100),(212,140,175))
# ---- rump with its opening closed over
h=.6;lo=np.array([72,40,116.]);n=np.array([210,150,115]);g=np.zeros(n,bool)
pts=np.array(gm(R^box((90,55,149.5),(180,124,170)))[0]);hull=MA.hull_points(pts)
for k in range(n[2]):
    z=lo[2]+(k+.5)*h
    for src in(rump,hull):
        for q in src.slice(float(z)).to_polygons():
            if ar(q)>0: g[:,:,k]|=polygon2mask(n[:2],(q-lo[:2])/h-.5)
sd=np.where(g,-(edt(~~g)-.5),edt(~g)-.5)*h
sd=gaussian_filter(sd,1.6)
def solid(level):
    A=(level-sd);A[[0,-1]]=-1;A[:,[0,-1]]=-1;A[:,:,[0,-1]]=-1
    v,f,_,_=marching_cubes(A,0);v=v*h+lo+h/2;m=mk(v,f);return m if m.volume()>0 else mk(v,f[:,::-1])
IN=solid(.35)
# flange outline, seen from behind: a wide oval round the opening
def oval(a,b,c=(134.9,90.),k=2.4):
    t=np.linspace(0,2*np.pi,160,endpoint=False);return np.column_stack([c[0]+a*np.sign(np.cos(t))*abs(np.cos(t))**(2/k),c[1]+b*np.sign(np.sin(t))*abs(np.sin(t))**(2/k)])
FO=CS([oval(50,39)]);
from shapely.geometry import Polygon,Point
import shapely
po=Polygon(FO.to_polygons()[0]);X_,Y_=np.meshgrid(lo[0]+(np.arange(n[0])+.5)*h,lo[1]+(np.arange(n[1])+.5)*h,indexing='ij')
dd=shapely.distance(po.exterior,shapely.points(X_,Y_));dd=np.where(shapely.contains_xy(po,X_,Y_),dd,0)
u_=np.clip((7.5-dd)/4.5,0,1);LV=3.95+1.25*u_*u_*(3-2*u_)
OUT=solid(LV[:,:,None])
flange=(OUT-IN)^MA.extrude(FO,60).translate((0,0,125))
rim=MA()      # raised edge
eye=(ball(RO)-ball(RI)).trim_by_plane((0,0,1),151.5).trim_by_plane((0,-1,0),-111.)
low=box((60,104,120),(212,150,180))
sock=((flange+rim)-ball(RI)+(eye-IN)+(eye^IN.trim_by_plane((0,0,1),151.5)))
sock=sock-(rump+(R^low))
# ---- window for the neck, swept through the swing
NW,NH,NY=13.,10.5,86.
rr=lambda w,hh,r:CS.square((2*w-2*r,2*hh-2*r),True).offset(r,J,2.,48)
rot=lambda m,a:m.translate(-P).rotate((0,float(a),0)).translate(P)
def bar(w,hh,r,z0,z1): return MA.extrude(rr(w,hh,r),z1-z0).translate((P[0],NY,z0))
NL=NH+.8;win=add([MA.batch_hull([rot(bar(NW+.8,NL,4.5,P[2]+16,P[2]+60),a) for a in(b,b+3)]) for b in np.arange(-SW,SW-1,3)])
wrim=add([MA.batch_hull([rot(bar(NW+3.6,NL+2.6,6,P[2]+16,P[2]+60),a) for a in(b,b+3)]) for b in np.arange(-SW,SW-1,3)])
sock=sock+((ball(RO+1.3)-ball(RI))^wrim).trim_by_plane((0,0,1),152.);sock=sock-win-ball(RI).trim_by_plane((0,0,1),140.)
sock=max(sock.decompose(),key=lambda k:k.volume())
# rivets and screw places
def surf(x,y,m):
    b=(m^box((x-.2,y-.2,125),(x+.2,y+.2,185))).bounding_box();return b[5]
def dome(x,y,r=3.,hh=1.9):
    e=1.2;z=surf(x,y,OUT);nx=-(surf(x+e,y,OUT)-surf(x-e,y,OUT))/(2*e);ny=-(surf(x,y+e,OUT)-surf(x,y-e,OUT))/(2*e);nn=np.array([nx,ny,1.]);nn/=np.linalg.norm(nn);u=np.cross([0,1.,0],nn);u/=np.linalg.norm(u);w=np.cross(nn,u)
    return MA.sphere(r,40).scale((1,1,hh/r)).transform(np.column_stack([u,w,nn,[x,y,z]]))
SCR=(1,8,11,16);RP=[];O2=oval(42.5,31.5);riv=[];O2=np.roll(O2,0,axis=0)
s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([O2,O2[:1]]),axis=0),axis=1))]
for d in np.linspace(0,s[-1],19)[:-1]:
    i=np.searchsorted(s,d,'right')-1;f=(d-s[i])/(s[i+1]-s[i]);p=O2[i]*(1-f)+O2[(i+1)%160]*f
    RP.append(p if len(RP) not in(1,8) else np.array([134.9+(39.6 if len(RP)==1 else -39.6),80.5]))
    if len(RP)-1 in SCR: continue
    if min(np.hypot(p[0]-134.9-a_*39.6,p[1]-80.5) for a_ in(-1,1))<8.5: continue
    try: riv.append(dome(*p))
    except Exception as e: print('no rivet at',p.round(),e)
sock=sock+add(riv)-ball(RI).trim_by_plane((0,0,1),140.)-(rump+(R^low));sock=max(sock.decompose(),key=lambda k:k.volume())
# ---- inside parts of the plate: a floor that carries the weight, a guide the ball turns round, a bridge for the pin above
sec=lambda r0,r1,y0,y1,z0:(MA.cylinder(y1-y0,r1,r1,128)-MA.cylinder(y1-y0+2,r0,r0,128).translate((0,0,-1))).rotate((90,0,0)).translate((P[0],y1,P[2])).trim_by_plane((0,0,1),P[2]+z0) if r0>0 else MA.cylinder(y1-y0,r1,r1,128).rotate((90,0,0)).translate((P[0],y1,P[2])).trim_by_plane((0,0,1),P[2]+z0)
ez=ball(RO).trim_by_plane((0,0,1),151.5)
floor=sec(0,32.6,98.7,100.75,9.2)+(sec(0,32.6,100.7,103.6,13.2))
guide=sec(13.,25.1,94.2,98.65,10.2)
bridge=box((P[0]-10,66.2,P[2]-5),(P[0]+10,70.,P[2]+22))^(ball(RO)+box((90,40,120),(180,75,153)))
slot=MA.batch_hull([MA.cylinder(12,3.25,3.25,48).rotate((90,0,0)).translate((P[0],74,z)) for z in(P[2],P[2]-20)])
tabs=add([box((x0,95.2,P[2]+1.),(x1,98.1,P[2]+14)) for x0,x1 in((114.2,117.6),(140.9,144.6))])+box((114.2,95.2,P[2]+9.2),(118.6,98.8,P[2]+16.4))+box((140.,95.2,P[2]+9.2),(146,98.8,P[2]+13))
near=add([rump.translate(tuple(np.array(d)*.35)) for d in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1),(0,0,0))])
near=near^box((90,50,115),(180,130,175))
KS=[(P[0]+a_,P[2]+17.) for a_ in(-13.,13.)]
kh=add([MA.cylinder(20,1.7,1.7,32).rotate((90,0,0)).translate((x,110,z)) for x,z in KS]);knut=add([MA.cylinder(6,5.8/3**.5,5.8/3**.5,6).rotate((90,0,0)).translate((x,96.8,z)) for x,z in KS]);khead=add([MA.cylinder(6,3.2,3.2,40).rotate((90,0,0)).translate((x,107.8,z)) for x,z in KS])
keep=((guide+tabs)^MA.cylinder(12,25.1,25.1,128).rotate((90,0,0)).translate((P[0],100,P[2])))^box((90,90,120),(180,98.65,200));keep=keep-near-kh-knut
ins=(floor+bridge-slot)-near-kh-khead-win.trim_by_plane((0,-1,0),-97.)
ins=ins-(ball(RI)-ball(25.4)).trim_by_plane((0,-1,0),-98.55).trim_by_plane((0,1,0),70.05)
sock=sock+ins
def nrm(x,y,e=2.):
    nx=-(surf(x+e,y,OUT)-surf(x-e,y,OUT))/(2*e);ny=-(surf(x,y+e,OUT)-surf(x,y-e,OUT))/(2*e);nn=np.array([nx,ny,1.]);nn/=np.linalg.norm(nn);u=np.cross([0,1.,0],nn);u/=np.linalg.norm(u);return np.column_stack([u,np.cross(nn,u),nn,[x,y,surf(x,y,OUT)]])
FR4=[nrm(*RP[k]) for k in SCR]
for M in FR4: sock=sock+MA.cylinder(4.4,5.2,4.7,64).translate((0,0,-3.2)).transform(M)
sock=sock-(rump+(R^low))
drill=add([MA.cylinder(40,1.7,1.7,32,True).transform(M) for M in FR4])
sock=sock-drill-add([MA.cylinder(10,3.2,3.2,48).translate((0,0,-.2)).transform(M) for M in FR4])
INN=[]
for M,k in zip(FR4,SCR):
    w=(R^MA.cylinder(30,.5,.5,12).translate((0,0,-30)).transform(M)).transform(np.column_stack([M[:,:3].T,-(M[:,:3].T@M[:,3])]));L_=sorted(w.decompose(),key=lambda k:-k.bounding_box()[5]);b=L_[0].bounding_box() if L_ else None;INN.append(b[2])
    print('screw',k,'at',RP[k].round(1),'body wall from',None if b is None else (round(b[5],1),round(b[2],1)))
sock=max(sock.decompose(),key=lambda k:k.volume())
lowR=R^box((95,103.2,120),(175,135,175))
sock=sock-(add([lowR.translate((0,0,-float(d))) for d in np.arange(0,12,.5)])^box((95,103.6,120),(175,135,175)))
sock=max(sock.decompose(),key=lambda k:k.volume())
# ---- the part that moves: ball, neck, cuff
FT_=4.6;TZ=P[2]+40.2;ty=NY-171.;tail=TL.translate((0,ty,TZ))
bl=(ball(RB)-ball(RB-3.4)).trim_by_plane((0,-1,0),-98.3)
a=np.radians(60);bl=bl^MA.extrude(CS([np.array([[0,0],[80*np.sin(a),-80*np.cos(a)],[80,-80],[-80,-80],[-80*np.sin(a),-80*np.cos(a)]])]),100).rotate((90,0,0)).translate((P[0],110,P[2])) if False else bl.trim_by_plane((0,0,1),P[2]+9)
neck=bar(NW,NH,4,P[2]+24,TZ-FT_+2.)-ball(25.6)
bl=bl.trim_by_plane((0,1,0),70.6)
arm=(MA.cylinder(4.4,7.5,7.5,64).rotate((90,0,0)).translate((P[0],75,P[2]))+box((P[0]-7.5,70.6,P[2]),(P[0]+7.5,75,P[2]+24)))^ball(RB-.5)
pin=MA.cylinder(5.,3.,3.,64).rotate((90,0,0)).translate((P[0],71,P[2]))
fork=box((P[0]-8,82.5,P[2]+9.4),(P[0]+8,90.6,P[2]+27.5))^ball(RB-.5)
taper=MA.extrude(CS([np.array([[-4.4,5],[4.4,5],[3.1,9.6],[2.6,19.6],[-2.6,19.6],[-3.1,9.6]])[::-1]]) if False else CS([np.array([[-4.4,5],[4.4,5],[3.1,9.6],[2.6,19.6],[-2.6,19.6],[-3.1,9.6]])]),30).transform(np.array([[1,0,0,P[0]],[0,0,1,70.],[0,1,0,P[2]]],float))
taper=taper if taper.volume()>0 else taper
fork=fork-(taper^box((100,75.2,100),(170,120,200)))
nk_=[(-7.2,81.2),(7.2,81.2),(0.,93.1)]
nuts=[]
for x,y in nk_:
    zc=TZ-FT_-5.05;nuts.append(MA.cylinder(26,1.7,1.7,32).translate((P[0]+x,y,TZ-FT_-9.4)))
    y0,y1=(70.,y) if y<NY else (y,100.)
    nuts.append(box((P[0]+x-2.9,y0,zc-2.05),(P[0]+x+2.9,y1,zc+2.05))+MA.cylinder(4.1,5.8/3**.5,5.8/3**.5,6).rotate((0,0,0)).translate((P[0]+x,y,zc-2.05)))
neck=neck-add(nuts)
for z in(P[2]+31.1,): pass
CL=14.4;ST=.8
def con(z):
    q=max(TL.slice(float(z)).to_polygons(),key=ar);return CS([q]).offset(5,J).offset(-5,J)
zz=np.arange(0,CL,ST);cz=[con(max(z+ST/2,.3)) for z in zz]
use=[]
for i in range(len(cz)): use.append(add_cs) if False else use.append(cz[i])
lay=lambda f:add([MA.extrude(f(i),ST+.01).translate((0,0,TZ+zz[i])) for i in range(len(zz))])
hol=lay(lambda i:cz[i].offset(.3,J).translate((0,ty)))
rib=lambda z:4.7 if (z%4.8)<2.4 else 3.3
shell=lay(lambda i:cz[i].offset(rib(zz[i]),J).translate((0,ty)))
face=MA.extrude(cz[0].offset(4.7,J).translate((0,ty)),FT_+.01).translate((0,0,TZ-FT_))
ears=[];holes=[];yc=NY
for s_ in(-1,1):
    x=P[0]+s_*29.4;ears.append(MA.extrude(CS.square((15,12.6-2),True).offset(1,J).translate((P[0]+s_*26.6,yc)),9.).translate((0,0,TZ+2.7)));holes+=[MA.cylinder(40,1.7,1.7,32,True).rotate((90,0,0)).translate((x,yc,TZ+7.2))]
    holes.append(MA.cylinder(3,3.1,3.1,40).rotate((90,0,0)).translate((x,yc-4.3,TZ+7.2)))
cuff=shell+add(ears)+face-hol-MA.extrude(cz[0].offset(.4,J).translate((0,ty)),1).translate((0,0,TZ))-add(holes)
lo_=box((60,yc,TZ),(210,yc+60,TZ+40));up=cuff-lo_;dn=(cuff^box((60,yc+.6,TZ+.3),(210,yc+60,TZ+40)))
pocket=bar(NW+.2,NH+.2,4.2,TZ-FT_-1,TZ-FT_+2.1);heads=add([MA.cylinder(8,1.7,1.7,32).translate((P[0]+x,y,TZ-6)) for x,y in nk_])
nut3=add([MA.cylinder(9,5.8/3**.5,5.8/3**.5,6).rotate((-90,0,0)).translate((P[0]+s_*29.4,yc+3.8,TZ+7.2)) for s_ in(-1,1)])
up=up-pocket-heads;dn=dn-nut3
big=lambda m:max(m.decompose(),key=lambda k:k.volume())
A=big(add([bl,arm,pin,fork,neck])-add([MA.cylinder(26,1.7,1.7,32).translate((P[0]+x,y,TZ-13.2)) for x,y in nk_])-add(nuts));up,dn=big(up),big(dn)
hold=(MA.cylinder(5.2,6.4,6.4,64)-MA.cylinder(8,1.7,1.7,32).translate((0,0,-1))-MA.cylinder(3,5.8/3**.5,5.8/3**.5,6).translate((0,0,2.4)))
hs=[]
for M,i_ in zip(FR4,INN):
    for ex in np.arange(.1,4,.2):
        k=hold.transform(np.array([[1,0,0,0],[0,-1,0,0],[0,0,-1,i_-ex]],float)).transform(M)
        if (k^R).volume()<.01: break
    hs.append(k);print('nut holder rests',round(ex,1),'mm from the wall at the screw')
print('nut holders against body wall',[round((k^R).volume(),1) for k in hs],'against copper when swung',[round((k^add([sock,keep,rot(A,-SW),rot(A,SW)])).volume(),1) for k in hs])
keep=big(keep);print('keeper',round(keep.volume()/1000,1),'on plate/ball/servo',[round((keep^k).volume(),2) for k in(sock,A,rot(A,SW),rot(A,-SW))])
bolt=add([MA.cylinder(16,1.5,1.5,24).translate((0,0,-16.2)).transform(M) for M in FR4])
print('16 mm screws against ball when swung',[round((bolt^rot(A,x)).volume(),1) for x in(-SW,0,SW)],'against servo/keeper',round((bolt^keep).volume(),1),'against shelf and body beyond the hole',round((bolt^(R-drill)).volume(),1))
mv=add([A,up,dn]);print('plate',round(sock.volume()/1000,1),len(sock.decompose()),'ball',round(A.volume()/1000,1),len(A.decompose()),'clamp',round(up.volume()/1000,1),round(dn.volume()/1000,1),'secs',round(time.time()-t0,1))
print('between parts: ball/clamp %.2f, halves %.2f, clamp/tail %.2f %.2f'%((A^up).volume(),(up^dn).volume(),(up^tail).volume(),(dn^tail).volume()),'pull off',round(((up+dn).translate((0,0,6))^tail).volume()))
servo=box((117.8,94.2,P[2]-6.05),(140.2,117,P[2]+6.05))+box((113.1,98.4,P[2]-6.05),(144.9,100.95,P[2]+6.05))+MA.cylinder(6,5.9,5.9,48).rotate((90,0,0)).translate((134.4,95,P[2]))+MA.cylinder(12,2.4,2.4,48).rotate((90,0,0)).translate((134.4,96,P[2]))
horn=MA.extrude(CS([np.array([[-3,0],[3,0],[2.15,17.5],[-2.15,17.5]])]),2).transform(np.array([[1,0,0,134.4],[0,0,1,86.5],[0,1,0,P[2]]],float));horn=horn if horn.volume()>0 else MA()
Y=lambda q:q.rotate((90,0,0))     # +z of the part points to -y
hx=lambda t_:MA.cylinder(t_,5.5/3**.5,5.5/3**.5,6)
hw={}
hw['guide M3x10']=add([Y(MA.cylinder(10,1.5,1.5,24)+MA.cylinder(3,2.75,2.75,32).translate((0,0,-3))).translate((x,101.8,z))+Y(hx(4)).translate((x,96.8,z)) for x,z in KS])
hw['ball M3x12']=add([(MA.cylinder(12,1.5,1.5,24).translate((0,0,-12))+MA.cylinder(3,2.75,2.75,32)).translate((P[0]+x,y,TZ))+hx(4).translate((P[0]+x,y,TZ-FT_-7.05)) for x,y in nk_])
hw['clamp M3x12']=add([(MA.cylinder(12,1.5,1.5,24)+MA.cylinder(3,2.75,2.75,32).translate((0,0,-3))).rotate((-90,0,0)).translate((P[0]+s_*29.4,yc-4.3,TZ+7.2))+hx(4).rotate((-90,0,0)).translate((P[0]+s_*29.4,yc+3.8,TZ+7.2)) for s_ in(-1,1)])
hw['plate M3x16']=add([(MA.cylinder(16,1.5,1.5,24).translate((0,0,-16.2))+MA.cylinder(3,2.75,2.75,32).translate((0,0,-.2))).transform(M) for M in FR4])
V_=lambda x,y:round((x^y).volume(),1)
print('HW guide  vs plate,guide,servo,body',[V_(hw['guide M3x10'],k) for k in(sock,keep,servo,R)],'ball at each turn',[V_(hw['guide M3x10'],rot(A,x)) for x in(-SW,-8,0,8,SW)])
print('HW ball   vs ball,clamp,tail',[V_(hw['ball M3x12'],k) for k in(A,up,dn,tail)],'plate, body, horn when turned',[V_(rot(hw['ball M3x12'],x),k) for x in(-SW,0,SW) for k in(sock,R)])
print('HW clamp  vs clamp,tail',[V_(hw['clamp M3x12'],k) for k in(up,dn,tail)],'plate when turned',[V_(rot(hw['clamp M3x12'],x),sock) for x in(-SW,0,SW)])
print('HW plate  vs plate,ball,holders',[V_(hw['plate M3x16'],k) for k in(sock,A,add(hs))])
print('horn vs ball turned relative',[(d,V_(horn,rot(A,d))) for d in(-1,0,1)])
print('servo on keeper %.2f'%(servo^keep).volume());print('servo on plate %.1f, servo on ball %.1f, horn on ball straight %.1f, horn vol %.0f'%((servo^sock).volume(),(servo^A).volume(),(horn^A).volume(),horn.volume()))
print('slides in from behind, plate and ball touching body or servo:',[(d,round((sock.translate((0,0,d))^(R+servo)).volume(),1),round((A.translate((0,0,d))^(R+servo+horn)).volume(),1)) for d in(.5,2,5,10,16,24,34,46)])
print('ball goes into plate from the front:',[(u,d,round((A.translate((0,u,-d))^sock).volume(),1)) for u,d in((0,0),(0,1),(0,3),(0,8),(0,15),(0,25),(0,45))],'keeper after it:',[(d,round((keep.translate((0,0,-d))^(sock+A)).volume(),1)) for d in(1,4,10,20,40)],'whole set sliding into the body:',[(d,round((keep.translate((0,0,d))^(R+servo)).volume(),1)) for d in(1,3,8,14,25,40)])
for a in(-SW,-8,0,8,SW):
    m=rot(mv,a);t=rot(tail,a);print('turned',a,'| copper on socket %.1f, copper on body %.1f, tail on socket %.1f, tail on body %.1f mm3'%tuple((x^y).volume() for x,y in((m,sock),(m,R),(t,sock),(t,R))),'| gap neck cuff to socket',round(m.min_gap(sock,5),2))
print('socket on body',round((sock^R).volume(),1))
pickle.dump(dict(rear=(V,T,Cr),tail=(Vt+[0,ty,TZ],Tt,Ct),sock=gm(sock),mv=gm(mv),ball=gm(A),up=gm(up),dn=gm(dn),hold=gm(hold),keep=gm(keep),hs=gm(add(hs)),P=P),open('tf.pkl','wb'))
