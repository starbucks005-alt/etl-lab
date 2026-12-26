# Reggie chest v13: v12 plus a seat for a copper shoulder strap (held down by the neck) and mounts for the two shoulder arms
import sys,pickle,time,numpy as np,manifold3d as mf
sys.path.insert(0,'/home/user/etl-lab/al-panel/3D_printer_files/scripts')
import reggie_heart_hatch as HS
from base3 import nk,F
t0=time.time();J=mf.JoinType.Round;CS=mf.CrossSection;MA=mf.Manifold;H=-38.
ld=lambda p:MA(mf.Mesh(vert_properties=np.asarray(p[0]).astype(np.float32),tri_verts=np.asarray(p[1]).astype(np.uint32)))
gm=lambda m:(np.asarray(m.to_mesh().vert_properties)[:,:3],np.asarray(m.to_mesh().tri_verts))
Q=pickle.load(open('chest.pkl','rb'));C=ld(Q['chest']);RG=ld(Q['ring']);N=ld(pickle.load(open('neckset.pkl','rb'))['neck']);SW=ld(Q['switch'])
to=np.column_stack([F.T,-(F.T@nk)]);bk=np.column_stack([F,nk])
A=np.radians(12.);c_,s_=np.cos(A),np.sin(A);TF=np.array([[1,0,0,134.07],[0,c_,-s_,113.],[0,s_,c_,138.4]])
S=HS.shield().transform(TF).transform(to)
ar=lambda q:.5*(np.dot(q[:,0],np.roll(q[:,1],-1))-np.dot(q[:,1],np.roll(q[:,0],-1)))
def skin(z,r=12):
    q=C.slice(float(z)).offset(r,J).offset(-r,J).to_polygons();return CS([max(q,key=ar)])
cyl=lambda r,a,b:MA.cylinder(b-a,r,r,180).translate((0,0,a))
# ---- strap
ZT,ZB,TH=-38.3,-49.0,2.8;ST=.4
o=[]
zs=np.arange(ZB,ZT-1e-6,ST)
sk={round(z,2):skin(min(z+ST/2,H-.1)) for z in zs}
for z in zs:
    k=min(z-ZB,ZT-ST-z);e=TH-max(0,.8-k)*.7;o.append(MA.extrude(sk[round(z,2)].offset(e,J).simplify(.03),ST+.01).translate((0,0,z)))
outer=MA.batch_boolean(o,mf.OpType.Add).trim_by_plane((0,0,-1),-ZT)
lipz=-40.1
swp=outer-MA.batch_boolean([MA.extrude(sk[round(z,2)].offset(-.05,J),ST+.01).translate((0,0,z)) for z in zs],mf.OpType.Add)
top=sk[round(zs[-1],2)]
lip=MA.extrude(top.offset(.5,J)-CS.circle(68.6,180),ZT-lipz).translate((0,0,lipz))
strap=swp+lip
# open at the front: end just outside the shield
co=np.array([43.3,29.4]);cr=(np.array([co[0],co[1],0.])@TF[:,:3].T+TF[:,3]-nk)@F
al=np.degrees(np.arctan2(cr[1],cr[0]));print('shield corner in the neck frame',cr.round(1),'angle',round(al,1))
aL,aR=al,np.degrees(np.arctan2(((np.array([-co[0],co[1],0.])@TF[:,:3].T+TF[:,3]-nk)@F)[1],((np.array([-co[0],co[1],0.])@TF[:,:3].T+TF[:,3]-nk)@F)[0]))
JA=17.;an=np.radians(np.linspace(aR-JA,aL+JA,40));wedge=MA.extrude(CS([np.vstack([[0,0],np.column_stack([170*np.cos(an),170*np.sin(an)])])]),40).translate((0,0,-70))
strap=strap-wedge
strap=max(strap.decompose(),key=lambda k:k.volume())
seat=MA.extrude(top.offset(9,J)-CS.circle(68.3,180),6).translate((0,0,lipz-.15))-wedge
key=[MA.cube((5,30,3)).translate((-2.5,66,lipz-3)).rotate((0,0,a)) for a in(0,)]
strap=strap+(MA.cube((8,30,2.2)).translate((-4,69.5,lipz-2.0))^MA.extrude(top.offset(-1.5,J),20).translate((0,0,-55)))
seat=seat+MA.cube((8.6,30,2.6)).translate((-4.3,69.2,lipz-2.3))
chest=C-seat-MA.batch_boolean([MA.extrude(sk[round(z,2)].offset(9,J)-sk[round(z,2)].offset(-.0,J),ST+.01).translate((0,0,z)) for z in zs],mf.OpType.Add).__sub__(wedge)
# rivets
hm=[]
for a in np.linspace(aL+JA+5,aR-JA+355,18):
    q=sk[round(zs[len(zs)//2],2)].offset(TH,J).to_polygons()[0];d=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]);n2=np.array([-d[1],d[0]]);w=np.roll(q,-1,0);x,y=q@n2,w@n2;k=(x*y<=0)&(x!=y);t=x[k]/(x[k]-y[k]);r=((q[k]+(w[k]-q[k])*t[:,None])@d).max()
    dome=MA.sphere(2.9,40).scale((1,1,.55)).translate((0,0,-.3)).rotate((0,90,0)).rotate((0,0,a)).translate((*(d*r),-43.9));hm.append(dome)
print('rivets',len(hm));strap=strap+MA.batch_boolean(hm,mf.OpType.Add)^(cyl(200,ZB,ZT))

# ---- the two ends: a band that curves down and meets the shield's corner, level with its face
zm=(ZB+ZT)/2;W2=(ZT-ZB)/2;nz=lambda v:v/np.linalg.norm(v)
def rout(a):
    q=sk[round(zs[len(zs)//2],2)].offset(TH,J).to_polygons()[0];d=np.array([np.cos(a),np.sin(a)]);n2=np.array([-d[1],d[0]]);w=np.roll(q,-1,0);x,y=q@n2,w@n2;k=(x*y<=0)&(x!=y);t=x[k]/(x[k]-y[k]);return d,((q[k]+(w[k]-q[k])*t[:,None])@d).max()
L2N=F.T@TF[:,:3];o2n=F.T@(TF[:,3]-nk)
def station(p,t,n,dep):
    b=nz(np.cross(n,t));n=nz(np.cross(t,b));P=[]
    for e in(-.3,.3):
        for u,h in((-W2,-dep),(W2,-dep),(-W2,-.8),(W2,-.8),(-W2+.56,0),(W2-.56,0)): P.append(p+t*e+b*u+n*h)
    return np.array(P)
tabs=[];SHc=HS.ex(HS.off(HS.SH,.45),-14,14).transform(TF).transform(to)
for s in(1,-1):
    aj=np.radians(aL+JA+1.2 if s>0 else aR-JA-1.2);d,r=rout(aj);PJ=np.array([*(d*r),zm]);TJ=s*np.array([-d[1],d[0],0.]);NJ=np.array([*d,0.])
    P0=L2N@np.array([s*39.,23.2,2.95])+o2n;T0=L2N@np.array([s*np.cos(.62),np.sin(.62),0.]);N0=L2N@np.array([0,0,1.]);Ln=np.linalg.norm(PJ-P0);st=[];K=26
    for t in np.linspace(0,1,K):
        h=(2*t**3-3*t**2+1,t**3-2*t**2+t,-2*t**3+3*t**2,t**3-t**2);g=(6*t*t-6*t,3*t*t-4*t+1,-6*t*t+6*t,3*t*t-2*t)
        p=h[0]*P0+h[1]*Ln*T0+h[2]*PJ+h[3]*Ln*TJ;v=nz(g[0]*P0+g[1]*Ln*T0+g[2]*PJ+g[3]*Ln*TJ);w=t*t*(3-2*t);st.append((p,v,nz((1-w)*N0+w*NJ)))
    raw=MA.batch_boolean([MA.hull_points(np.vstack([station(*st[i],7.),station(*st[i+1],7.)])) for i in range(K-1)],mf.OpType.Add)
    riv=[]
    for i in(9,19):
        p,v,n=st[i];x=nz(np.cross(v,n));riv.append(MA.sphere(2.9,40).scale((1,1,.55)).translate((0,0,-.3)).transform(np.column_stack([v,np.cross(n,v),n,p])))
    if s>0: print('path left side, shield coordinates',[tuple(((p-o2n)@L2N).round(1)) for p,_,_ in st[::5]])
    tabs.append((raw,MA.batch_boolean(riv,mf.OpType.Add)))
for raw,rv in tabs:
    # fur higher than 2.4 mm under the face is cut away, so the band is never thinner than that
    chest=chest-raw.translate((0,0,0))^raw if False else chest
    pass
for (raw,rv),s in zip(tabs,(1,-1)):
    aj=0;T_=[]
    n=nz(L2N@np.array([s*.35,0,1.]));chest=chest-(raw-raw.translate(tuple(-2.6*n)))
    t=(raw+rv)-chest-SHc-N;t=max(t.decompose(),key=lambda k:k.volume());print('end piece cm3 %.2f'%(t.volume()/1000));strap=strap+t
chest=max(chest.decompose(),key=lambda k:k.volume())
strap=max((strap-chest).decompose(),key=lambda k:k.volume())
def undercut(m): return [(u,round((m.translate((0,0,u))^chest).volume(),1),) for u in(.5,1,2,3,4,6,8,10)]
print('lift before',undercut(strap));v0=strap.volume()
strap=strap-MA.batch_boolean([chest.trim_by_plane((0,0,-1),36.).trim_by_plane((0,0,1),-75.).translate((0,0,-u)) for u in(.3,.6,1,1.5,2,3,4,5,6,7,8,9)],mf.OpType.Add);strap=max(strap.decompose(),key=lambda k:k.volume())
print('eased off mm3',round(v0-strap.volume()),'lift after',undercut(strap))
thin=[]
for z in np.arange(-64,-38.4,.6):
    q=strap.slice(float(z))
    for r in(.6,.8,1.0):
        l=q-q.offset(-r,J).offset(r+.02,J);a=[abs(area_) for area_ in [k.area() for k in l.decompose()] if area_>.6]
        if a: thin.append((2*r,round(float(z),1),len(a),round(max(a),1)))
for r in(1.2,1.6,2.0): print('narrower than',r,'mm: layers',sum(t[0]==r for t in thin),'worst',max([t for t in thin if t[0]==r],key=lambda t:t[3],default=None))
O=(strap.translate((0,0,2))^chest)
for k in sorted(O.decompose(),key=lambda k:-k.volume())[:6]:
    b=np.array(k.bounding_box());c=(b[:3]+b[3:])/2;print('  touches at angle',round(np.degrees(np.arctan2(c[1],c[0]))),'z',c[2].round(1),'size',(b[3:]-b[:3]).round(1),'mm3',round(k.volume(),1))
print('strap',strap.status(),'cm3 %.1f'%(strap.volume()/1000),'pieces',[round(k.volume(),1) for k in strap.decompose()][:5],'box',np.round(strap.bounding_box(),1))
for nm,m in(('neck',N),('chest',chest),('shield',S),('ring',RG),('switch',SW)): print('strap touches',nm,round((strap^m).volume(),1))
print('chest pieces',[round(k.volume(),1) for k in chest.decompose()][:5],'removed cm3',round((C.volume()-chest.volume())/1000,1),'time',round(time.time()-t0,1))
print('strap goes on from the neck side, touch at lift',[(u,round((strap.translate((0,0,u))^chest).volume(),1)) for u in(1,3,6,10)])
pickle.dump(dict(strap=gm(strap),chest=gm(chest),shield=gm(S)),open('p13b.pkl','wb'))
