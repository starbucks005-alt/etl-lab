# Reggie's tail joint, draft 1: a copper ball that turns inside a riveted copper socket on his rear, and a copper cuff on the tail.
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
IN=solid(.35);OUT=solid(3.35)
# flange outline, seen from behind: a wide oval round the opening
def oval(a,b,c=(134.9,90.),k=2.4):
    t=np.linspace(0,2*np.pi,160,endpoint=False);return np.column_stack([c[0]+a*np.sign(np.cos(t))*abs(np.cos(t))**(2/k),c[1]+b*np.sign(np.sin(t))*abs(np.sin(t))**(2/k)])
FO=CS([oval(50,39)]);flange=(OUT-IN)^MA.extrude(FO,60).translate((0,0,125))
rim=(solid(4.6)-IN)^MA.extrude(FO-FO.offset(-3.2,J),60).translate((0,0,125))      # raised edge
eye=(ball(RO)-ball(RI)).trim_by_plane((0,0,1),151.5).trim_by_plane((0,-1,0),-104.)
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
O2=oval(42.5,31.5);riv=[]
s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.vstack([O2,O2[:1]]),axis=0),axis=1))]
for d in np.linspace(0,s[-1],19)[:-1]:
    i=np.searchsorted(s,d,'right')-1;f=(d-s[i])/(s[i+1]-s[i]);p=O2[i]*(1-f)+O2[(i+1)%160]*f
    try: riv.append(dome(*p))
    except Exception as e: print('no rivet at',p.round(),e)
sock=sock+add(riv)-ball(RI).trim_by_plane((0,0,1),140.)-(rump+(R^low));sock=max(sock.decompose(),key=lambda k:k.volume())
# ---- the part that moves: ball, neck, cuff
TZ=P[2]+38.6;ty=NY-171.;tail=TL.translate((0,ty,TZ))
bl=(ball(RB)-ball(RB-3.4)).trim_by_plane((0,-1,0),-98.3)
a=np.radians(60);bl=bl^MA.extrude(CS([np.array([[0,0],[80*np.sin(a),-80*np.cos(a)],[80,-80],[-80,-80],[-80*np.sin(a),-80*np.cos(a)]])]),100).rotate((90,0,0)).translate((P[0],110,P[2])) if False else bl.trim_by_plane((0,0,1),P[2]+9)
neck=bar(NW,NH,4,P[2]+24,TZ-.01)
for z in(P[2]+31.1,): pass
CL=14.4;ST=.8
def con(z):
    q=max(TL.slice(float(z)).to_polygons(),key=ar);return CS([q]).offset(5,J).offset(-5,J)
zz=np.arange(0,CL,ST);cz=[con(max(z+ST/2,.3)) for z in zz]
use=[]
for i in range(len(cz)): use.append(add_cs) if False else use.append(cz[i])
lay=lambda f:add([MA.extrude(f(i),ST+.01).translate((0,0,TZ+zz[i])) for i in range(len(zz))])
hol=lay(lambda i:cz[i].offset(.4,J).translate((0,ty)))
rib=lambda z:4.7 if (z%4.8)<2.4 else 3.3
shell=lay(lambda i:cz[i].offset(rib(zz[i]),J).translate((0,ty)))
face=MA.extrude(cz[0].offset(4.7,J).translate((0,ty)),3.01).translate((0,0,TZ-3))
ears=[];holes=[];yc=NY
for s_ in(-1,1):
    x=P[0]+s_*29.4;ears.append(MA.extrude(CS.square((13,11.6-2),True).offset(1,J).translate((P[0]+s_*26.6,yc)),9.).translate((0,0,TZ+2.7)));holes+=[MA.cylinder(40,1.7,1.7,32,True).rotate((90,0,0)).translate((x,yc,TZ+7.2))]
    holes.append(MA.cylinder(3,3.1,3.1,40).rotate((90,0,0)).translate((x,yc-4.3,TZ+7.2)))
cuff=shell+add(ears)+face-hol-MA.extrude(cz[0].offset(.4,J).translate((0,ty)),1).translate((0,0,TZ))-add(holes)
gap=box((60,yc,TZ),(210,yc+.6,TZ+40));cuff=cuff-gap
heads=add([MA.cylinder(2.4,2.75,2.4,40).rotate((90,0,0)).translate((P[0]+s_*29.4,yc-4.4,TZ+7.2)) for s_ in(-1,1)])
print('cuff pieces',[round(k.volume()/1000,1) for k in cuff.decompose()],'cuff on tail',round((cuff^tail).volume(),1),'pull off the tail by 6 mm hits',round((cuff.translate((0,0,6))^tail).volume(),1))
cuff=cuff+heads
mv=add([bl,neck,cuff]);print('socket',sock.status(),round(sock.volume()/1000,1),'pieces',len(sock.decompose()),'| moving',mv.status(),round(mv.volume()/1000,1),len(mv.decompose()),'| secs',round(time.time()-t0,1))
for a in(-SW,-8,0,8,SW):
    m=rot(mv,a);t=rot(tail,a);print('turned',a,'| copper on socket %.1f, copper on body %.1f, tail on socket %.1f, tail on body %.1f mm3'%tuple((x^y).volume() for x,y in((m,sock),(m,R),(t,sock),(t,R))),'| gap neck cuff to socket',round(m.min_gap(sock,5),2))
print('socket on body',round((sock^R).volume(),1))
pickle.dump(dict(rear=(V,T,Cr),tail=(Vt+[0,ty,TZ],Tt,Ct),sock=gm(sock),mv=gm(mv),P=P),open('tj.pkl','wb'))
