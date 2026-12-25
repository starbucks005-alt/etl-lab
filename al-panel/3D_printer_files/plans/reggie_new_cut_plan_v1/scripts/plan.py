"""New Reggie (Reggie_robot_v1, 640 mm tall, straightened): the cut plan. For planning and pictures only, from a 2 mm grid of the model. Not print files. Dr. O's design.
mm; forward = -y, up = z, his left = +x."""
import numpy as np, manifold3d as mf, pickle
from mesh import *
from scipy.ndimage import distance_transform_edt as edt,label
MM=mf.Manifold; WALL=4.0; FL=11.0; FT=5.0
def man(v,f): return MM(mf.Mesh64(v,f[:,::-1].astype(np.uint64) if vol(v,f)<0 else f.astype(np.uint64)))
def vol(v,f): a=v[f]; return np.einsum('ij,ij->i',a[:,0],np.cross(a[:,1],a[:,2])).sum()
def arr(m): g=m.to_mesh64(); return np.array(g.vert_properties)[:,:3],np.array(g.tri_verts).astype(int)
def big(m): return max(m.decompose(),key=lambda q:q.volume())
def half(n,o): n=np.array([0,*n],float); n/=np.linalg.norm(n); return n,o     # keeps n.p > o
def above(m,p): return m.trim_by_plane(tuple(p[0]),p[1])
def below(m,p): return m.trim_by_plane(tuple(-p[0]),-p[1])
def thru(a,b,front=True):          # plane through two (y,z) points; the side nearer the nose is "above"
    a,b=np.array(a,float),np.array(b,float); d=b-a; n=np.array([-d[1],d[0]]); n/=np.linalg.norm(n); n=-n if n[0]>0 else n; return np.array([0,*n]),float(n@a)
# leg outlines in (y,z), traced on the model's own shoulder and hip grooves
LEG=dict(front_left=(46,[(-74,180),(-72,240),(-74,270),(-82,290),(-95,307),(-112,316),(-128,318),(-145,314),(-160,300),(-171,280),(-174,262),(-172,245),(-166,225),(-178,205),(-215,60),(-215,-9),(-60,-9),(-60,150),(-75,160)]),
 front_right=(-58,[(-87,185),(-88,270),(-93,290),(-105,305),(-120,313),(-135,317),(-150,318),(-165,314),(-180,302),(-190,285),(-194,262),(-192,248),(-184,225),(-190,205),(-215,60),(-215,-9),(-60,-9),(-60,150),(-80,165)]),
 rear_left=(37,[(105,262),(110,272),(118,285),(130,300),(145,312),(160,318),(177,320),(195,317),(210,309),(222,298),(232,284),(238,270),(241,262),(262,255),(262,-9),(100,-9),(108,205)]),
 rear_right=(-43,[(103,265),(110,272),(122,287),(135,302),(150,313),(165,319),(175,320),(190,317),(207,308),(220,296),(232,280),(240,262),(262,255),(262,-9),(100,-9),(108,205)]))
def legbox(k):
    x,p=LEG[k]; p=np.array(p,float); p=p if np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])>0 else p[::-1]; c=mf.CrossSection([p]); m=MM.extrude(c,220)     # local: x=y, y=z, z=x
    T=np.array([[0,0,1,x if x>0 else x-220],[1,0,0,0],[0,1,0,0]],float); return m.transform(T)
COL_LO=half((-.669,.743),392.); COL_HI=half((-.669,.743),416.); BAND_F=thru((-28,408),(-47,168)); BAND_R=thru((100,396),(73,203)); TAIL=thru((228,378),(252,332)); ANK_F,ANK_R=76.,54.
def smooth_field(D,iso): 
    v,f,_,_=marching_cubes(np.pad(D,2).astype(np.float32),iso); return v*H+LO-1.5*H,f
def build():
    G=A.copy(); l,k=label(G); s=np.bincount(l.ravel()); s[0]=0; G=l==s.argmax()
    v,f=mesh(G); M=big(man(v,f)); R={}
    tagb=MM.cube([26,26,72]).translate((-14,-248,286)); R['name tag']=big(M^tagb) if (M^tagb).volume()>50 else None
    legs={k:legbox(k) for k in LEG}; legs['front_right']-=MM.cube([30,60,70]).translate((-86,-225,268));  T=M-MM.batch_boolean(list(legs.values()),mf.OpType.Add)
    for k,b in legs.items():
        L=big(M^b); a=ANK_F if 'front' in k else ANK_R; R[k+' leg']=big(L.trim_by_plane((0,0,1),a)); R[k+' foot']=big(L.trim_by_plane((0,0,-1),-a))
    T=big(T); R['_trunk']=T
    # the hollow: 4 mm in from every outside face, including the flat faces the legs bolt to
    i=np.stack(np.meshgrid(*[LO[a]+(np.arange(A.shape[a])+.5)*H for a in range(3)],indexing='ij'),-1).astype(np.float32); from skimage.draw import polygon2mask
    B=G.copy()
    for k,(x,p) in LEG.items():
        q=polygon2mask(A.shape[1:],(np.array(p)-LO[1:])/H-.5); B&=~(((i[...,0]>x) if x>0 else (i[...,0]<x))&q[None])
    D=edt(B)*H-H/2; cav=lambda d:man(*smooth_field(D,d+.013)); C1=cav(WALL); C2=cav(WALL+FL); R['_cavity']=C1; R['_D']=D
    slab=lambda p,t:above(below(MM.cube([400,900,900],True).translate((0,0,300)),(p[0],p[1]+t)),(p[0],p[1]-t))
    fl=[(C1-C2)^slab(p,FT) for p in(COL_LO,BAND_F,BAND_R)]
    S=T-C1+MM.batch_boolean(fl,mf.OpType.Add)
    cut=lambda hi,lo:big(above(below(S,hi) if hi else S,lo) if lo else below(S,hi))
    R['head']=cut(None,COL_HI); R['collar ring']=cut(COL_HI,COL_LO); R['front body']=cut(COL_LO,BAND_F); R['middle body']=cut(BAND_F,BAND_R); r=cut(BAND_R,None); R['rear body']=big(above(r,TAIL)); R['tail']=big(below(below(S,BAND_R),TAIL))
    return R
if __name__=='__main__':
    R=build(); out={k:(arr(m) if m is not None and hasattr(m,'to_mesh64') else m) for k,m in R.items()}; pickle.dump(out,open('pieces.pkl','wb'))
    for k,m in R.items():
        if hasattr(m,'volume'): print(k,'cm3',round(m.volume()/1000,1),[round(x) for x in m.bounding_box()],m.status())
