"""Reggie's copper bands and leg cuffs v2 (Dr. O, 2026-12-29): wide enough that every screw goes in past the glued inside ring. One piece per run: python3 band/wide.py B1"""
import sys;key=sys.argv[1];t00=__import__('time').time()
exec(open('band/build.py').read().split("if __name__=='__main__':")[0])
OLD={k:ld(p) for k,p in pickle.load(open('band/out.pkl','rb')).items()};JT={k:(ld(a),ld(b)) for k,(a,b) in pickle.load(open('band/joint.pkl','rb')).items()}
z=11.6;H=15.2
S=pickle.load(open('set16.pkl','rb'));sh=np.array(F.bounding_box())[3:]-np.array(ld(S['chest']).bounding_box())[3:]
sweep=lambda m,V:MA.batch_boolean([m.translate(v) for v in V],mf.OpType.Add)
AR=lambda e:[(e*np.cos(a),e*np.sin(a),0) for a in np.arange(0,2*np.pi,np.pi/6)]
class Clip:                                       # follow the plain shape only: whatever stands out past it is notched round instead
    def __init__(s,m,ref,sg): s.m,s.ref,s.sg=m,ref,sg
    def slice(s,y): q=s.m.slice(y);return q^s.ref.offset(.8,J) if y*s.sg>7.5 else q
def notches(m,ref,sg,reach=9.):
    bb=(ref if key!='B1' else ref^CS.square((230,400)).translate((20,-153))).bounds();c=np.array([(bb[0]+bb[2])/2,(bb[1]+bb[3])/2]);o=[];mx=ref.offset(14,J) if key!='B1' else CS.square((230,147)).translate((20,0))
    for y in np.arange(7.5,H+1.6,.4)*sg:
        for q in ((m.slice(float(y))^mx)-ref.offset(.8,J)).decompose():
            if q.area()>5:
                k=np.vstack(q.to_polygons()).mean(0)-c;k/=np.linalg.norm(k);w=CS.batch_boolean([q.offset(.8,J).translate((float(k[0]*t),float(k[1]*t))) for t in np.arange(0,reach,.3)],mf.OpType.Add).simplify(.02);o.append(ex(w,y-.62,y+.62))
    return MA.batch_boolean(o,mf.OpType.Add) if o else None
if key in('B1','B2'):
    lo,hi=(A.translate((0,0,-166.8)),F.translate((0,0,-166.8))) if key=='B1' else (R,A)
    up=[322,20,62,118,160,218] if key=='B2' else [322,14,40,140,166,218];dn=[322,20,62,118,160,218]
    cut_=lambda m:m.trim_by_plane((0,0,1),-18).trim_by_plane((0,0,-1),-18)
    lo,hi=cut_(lo),cut_(hi)          # only the part near the seam, or slicing the whole body takes minutes
    scr=[(264,z),(276,z),(264,-z),(276,-z)]+[(t,z) for t in up[::2 if key=='B2' else 1]]+[(t,-z) for t in(dn[1::2] if key=='B2' else dn[::2])]
    if key=='B1': scr=[(264,z),(276,z),(231,-z),(309,-z),(309,z),(35,z),(145,z),(231,z),(345,-z),(60,-z),(120,-z),(195,-z)]
    if key=='B2': scr=[(264,z),(276,z),(264,-z),(276,-z),(330,z),(35,z),(145,z),(210,z),(345,-z),(60,-z),(120,-z),(195,-z)]
    riv=[(t,0) for t in(300,345,30,60,90,120,150,195,240)]
    if key=='B1': riv=[(t,0) for t in(300,345,30,150,195,240)]
    hc=hi
    if key=='B1':
        ref=outer(hi,7.4);ref=(ref.offset(-6,J).offset(6,J)^ref)+CS.square((230,140)).translate((20,147));o0=outer;hc=Clip(hi,ref,1)
        def outer(q,zz,n=None,c=1.5):
            q_=q.m if isinstance(q,Clip) else q;w=o0(q_,zz,n,c);return w^ref.offset(.8,J) if zz>7.5 else w
    b,fr_=band(lo,hc,H,H,270,scr,riv)
    if key=='B1':
        st=ld(S['strap']).translate(sh).translate((0,0,-166.8)).trim_by_plane((0,0,-1),-22)
        Zs=np.arange(-.6,H+1.2,.4);L_=[st.slice(float(q)).simplify(.03) for q in Zs];o=[]
        for i in range(len(Zs)-1):               # room for the neck strap: half a mm round it, and open behind it so nothing thin is left
            c_=CS.batch_boolean(L_[max(i-1,0):i+3],mf.OpType.Add).offset(.5,J)
            if c_.area()>.5: o.append(ex(CS.batch_boolean([c_.translate((0,float(y))) for y in np.arange(0,9.1,.2)],mf.OpType.Add),Zs[i],Zs[i+1]+.001))
        b=b-MA.batch_boolean(o,mf.OpType.Add)
elif key[0]=='R':
    lo,hi=JT[key];g=180 if key=='RL' else 0;near=outer(lo,-3)
    b,fr_=band(lo,hi,H,H,g,[(g-10,z),(g-10,-z),(g+10,z),(g+10,-z),(g+75,-z),(g+110,z),(g+165,-z),(g+195,z),(g+250,-z),(g+285,z)],[(g+t,0) for t in(40,85,135,180,225,275,320)],near)
else:
    lo,hi=JT[key];near=outer(lo,-3);o0=outer;L=key=='FL';m=(lambda t:t) if L else (lambda t:180-t)
    ref=o0(lo,-7.5,near);ref=(ref.offset(-6,J).offset(6,J)^ref)
    def outer(q,zz,n=None,c=1.5):                 # the elbow disc and barrel are not part of the shape the copper follows
        s=o0(q.m if isinstance(q,Clip) else q,zz,n,c)
        if zz<-7.5: s=s^ref.offset(.8,J)
        return s
    sl0=type(lo).slice
    arm=ld(S['armL' if L else 'armR']).translate(sh).transform(np.linalg.inv(np.vstack([[1,0,0,0],[0,0,1,PL],[0,-1,0,0.],[0,0,0,1]]))[:3])
    ab=arm.trim_by_plane((0,0,-1),-H).bounding_box();nb=ref.bounds();ga=float(np.degrees(np.arctan2((ab[1]+ab[4])/2-(nb[1]+nb[3])/2,(ab[0]+ab[3])/2-(nb[0]+nb[2])/2)));print('opening faces the arm at',round(ga)%360)
    b,fr_=band(Clip(lo,ref,-1),hi,H,H,ga,[(m(t),z) for t in(35,115,200,290)]+[(m(t),-z) for t in(45,115,205)],[(m(t),0) for t in(60,105,150,195,240,285)],near,18.)
    ob=notches(lo,ref,-1);b=b-ob if ob is not None else b
    b=b-sweep(arm,AR(1.)+AR(.7)+[(0,0,-1.)]+[(x,y,-.7) for x,y,_ in AR(.7)])
if key=='B1':
    ob=notches(hi.trim_by_plane((0,-1,0),-230),ref,1);b=b-ob if ob is not None else b
if key=='B1': b=b-MA.cube((103.4,70,20)).translate((82.6,-10,-11.5-20))      # step round the top of the battery cover (file 17)
tr=lambda m,q=17.:m.trim_by_plane((0,0,1),-q).trim_by_plane((0,0,-1),-q)
for m_ in(tr(lo),tr(hi)): b=b-sweep(m_,[(.25,0,0),(-.25,0,0),(0,.25,0),(0,-.25,0)])
D=sorted(b.decompose(),key=lambda q:-q.volume());print(key,'pieces',[round(q.volume(),1) for q in D][:5]);b=D[0]
g_=OLD[{'B1':'J1','B2':'J2'}.get(key,'ring_'+key)]
for f in fr_:
    i=np.linalg.inv(np.vstack([f,[0,0,0,1]]))[:3];q=b.transform(i)^(cyl(3.3,-2.2,-1.,40)-cyl(1.8,-3,0,40));lp=(lo if f[2,3]<0 else hi).transform(i)^cyl(.6,-20,6,16)
    w=sorted([(-p.bounding_box()[5],-p.bounding_box()[2]) for p in lp.decompose() if p.volume()>.1]);rg=(g_.transform(i)^cyl(1.6,-25,0,16)).volume()
    print('   screw at',round(float(f[2,3]),1),'angle',round(float(np.degrees(np.arctan2(f[1,2],f[0,2])))%360),'copper under head %',round(q.volume()/(np.pi*(3.3**2-1.8**2)*1.2)*100),'wall from,to under face',[(round(x,1),round(y,1)) for x,y in w[:2]],'touches inside ring',round(rg,1))
bb=np.array(b.bounding_box());print(key,b.status(),'size',(bb[3:]-bb[:3]).round(1),'cm3',round(b.volume()/1000,1),'overlap leg/body',round((b^lo).volume(),2),round((b^hi).volume(),2),round(time.time()-t00),'s')
pickle.dump((gm(b),fr_),open('band/w_%s.pkl'%key,'wb'))
