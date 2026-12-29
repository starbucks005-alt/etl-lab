# Looser ankle joint: opens the paw's socket 0.3 mm all round (gap 0.25 -> 0.55). The fur outside, the holes and the colors stay.
import sys,re,zipfile;from slide import *;from scipy.spatial import cKDTree
J={'left':('out4/06_Reggie_front_left_leg_Bl-Oa-Br-Co_v6.3mf','out3/08_Reggie_front_left_paw_Bl-Oa-Br_v3.3mf',(-4.545,229.76,261.39),108.0,'08_Reggie_front_left_paw_Bl-Oa-Br_v4.3mf'),
'right':('out4/07_Reggie_front_right_leg_Bl-Oa-Br-Co_v6.3mf','out3/09_Reggie_front_right_paw_Bl-Oa-Br_v4.3mf',(4.16,229.37,261.23),107.98,'09_Reggie_front_right_paw_Bl-Oa-Br_v5.3mf')}
G=.3
def ov(L,P,ds): return [(d,round((L.translate((0,0,d))^P).volume(),2)) for d in ds]
s=sys.argv[1];l,p,t,H,out=J[s];L=man(l,1).translate(t);P=man(p,0);D=(0,.5,1,2,4,7,10,13,15)
print(s,'as drawn: overlap mm3 at each height while sliding on',ov(L,P,D))
near=L.trim_by_plane((0,0,-1),-(H+16))
for g in(.15,.2,.24): print('  sideways push',g,'overlap',[round((near.translate((a*g,b*g,.05))^P).volume(),2) for a,b in((1,0),(-1,0),(0,1),(0,-1))])
S=hole(P.slice(H-3));S=S if S is not None else hole(P.slice(H-2));assert S is not None
cut=mf.Manifold.extrude(S.offset(G,mf.JoinType.Round,2.0,48),16.2).translate((0,0,H-14.6-.0))
cut=cut.trim_by_plane((0,0,-1),-(H+.06))
rng=[(np.cos(a)*G,np.sin(a)*G) for a in np.linspace(0,2*np.pi,12,endpoint=False)]
lip=near.trim_by_plane((0,0,1),H+.05);lc=mf.Manifold.batch_boolean([lip.translate((x,y,z)) for x,y in rng+[(0,0)] for z in(0,-.2)],mf.OpType.Add).trim_by_plane((0,0,1),H+.05)
# the floor under each screw head: raise it as much as the socket opened, so 1.4 mm stays
tri=S.to_polygons()[0];x0,y0,x1,y1=S.bounds();cx,cy=(x0+x1)/2,(y0+y1)/2;FR=[];pads=[]
for dd_ in((0,1),(-1 if s=='left' else 1,0)):
    d_=np.array(dd_,float);e_=np.array([-d_[1],d_[0]]);q=tri-[cx,cy];u=q@e_;v_=q@d_;n=len(q);rs=max(v_[i]+(v_[(i+1)%n]-v_[i])*(-u[i])/(u[(i+1)%n]-u[i]) for i in range(n) if u[i]*u[(i+1)%n]<=0 and u[i]!=u[(i+1)%n])
    zf=np.array([*d_,0]);xf=np.array([0,0,1.]);f_=np.column_stack([xf,np.cross(zf,xf),zf,[cx+d_[0]*rs,cy+d_[1]*rs,H-7.2]]);FR.append(f_)
    pads.append((mf.Manifold.cylinder(G+.1,3.5,3.5,64)-mf.Manifold.cylinder(9,1.8,1.8,48,True)).translate((0,0,1.3)).transform(f_))
def floor(m):
    out=[]
    for f_ in FR:
        c=[]
        for a_ in np.linspace(0,6.28,12,endpoint=False):
            pr=mf.Manifold.cylinder(6,.05,.05,8).translate((2.5*np.cos(a_),2.5*np.sin(a_),-.5)).transform(f_);c.append((pr^m).volume()/(mf.Manifold.cylinder(1,.05,.05,8).volume()))
        c.sort();out.append((round(c[0],2),round(c[-1],2)))
    return out
print('  plastic under the screw heads, mm: was',floor(P),'opened only',floor(P-cut),end=' ')
P1=P+pads[0]+pads[1];Q=P1-cut-lc;print('now',floor(Q));Q=max(Q.decompose(),key=lambda q:q.volume());Q=Q.simplify(.004)
print('  new: overlap',ov(L,Q,D),'pushed 0.5 sideways',[round((near.translate((a*.5,b*.5,.05))^Q).volume(),2) for a,b in((1,0),(-1,0),(0,1),(0,-1))],'removed cm3',round((P.volume()-Q.volume())/1000,2))
# thinnest wall between socket and fur, over the joint
from shapely.geometry import Polygon,LineString;w=[]
from shapely.geometry import Point
import shapely
F=shapely.Polygon(S.offset(G,mf.JoinType.Round,2.0,48).to_polygons()[0]);o0=[]
for d in np.arange(1,14,.5):
    # skin outline with the screw holes closed over
    k=shapely.unary_union([shapely.Polygon(q) for q in Q.slice(H-d).to_polygons() if len(q)>3 and abs(shapely.Polygon(q).area)>5]).buffer(3.4).buffer(-3.4);k=max(getattr(k,'geoms',[k]),key=lambda q:q.area);sk=LineString(k.exterior.coords);w.append((round(min(sk.distance(Point(x)) for x in F.exterior.coords[::3]),2),d))
print('  wall outside the socket, thinnest mm',sorted(w)[:4],'| one piece, sound',Q.status(),'holes through',Q.genus(),'was',P.genus())
R=Q.rotate((-A,0,0));g=mf.Manifold(mf.Mesh64(*(lambda V,T:(lambda U,i:(U,i.reshape(-1)[T].astype(np.uint64)))(*np.unique(np.round(V,4),axis=0,return_inverse=True)))(np.array(R.to_mesh64().vert_properties)[:,:3],np.array(R.to_mesh64().tri_verts).astype(int)))).simplify(.001).to_mesh64();V=np.array(g.vert_properties)[:,:3];T=np.array(g.tri_verts).astype(int)
V0,T0,C0=load(p);area=lambda V,T:np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1)/2
import trimesh;m0=trimesh.Trimesh(V0,T0,process=False);c=V[T].mean(1);_,dd,ti=trimesh.proximity.closest_point(m0,c);C=C0[ti].copy();C[dd>.02]='8'
print('  color cm2 old',{k:round(area(V0,T0)[C0==k].sum()/100,1) for k in('4','8','0C')},'new',{k:round(area(V,T)[C==k].sum()/100,1) for k in('4','8','0C')},'size',np.ptp(V,0).round(1),'low z',V[:,2].min().round(3))
z=zipfile.ZipFile(p);x=z.read('3D/3dmodel.model').decode();PI={'4':0,'8':1,'0C':2}
vs=''.join('<vertex x="%.5f" y="%.5f" z="%.5f"/>'%tuple(q) for q in V);ts=''.join('<triangle v1="%d" v2="%d" v3="%d" pid="1" p1="%d" paint_color="%s"/>'%(*q,PI[k],k) for q,k in zip(T.tolist(),C))
x=x[:x.index('<vertices>')+10]+vs+'</vertices><triangles>'+ts+x[x.index('</triangles>'):]
with zipfile.ZipFile('out5/'+out,'w',zipfile.ZIP_DEFLATED) as f:
    for n in z.namelist(): f.writestr(n,x if n.endswith('3dmodel.model') else z.read(n))
a,b,c_=load('out5/'+out);print('  file read back',len(b)==len(T),'pieces',mf.Manifold(mf.Mesh64(a.astype(float),b.astype(np.uint64))).status(),len(mf.Manifold(mf.Mesh64(a.astype(float),b.astype(np.uint64))).decompose()),'closed',trimesh.Trimesh(a,b).is_watertight)
