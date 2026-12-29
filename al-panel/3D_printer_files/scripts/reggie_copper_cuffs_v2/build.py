"""Reggie's inside rings v7 and copper seam bands v1 (Dr. O, 2026-12-29). Rings go inside where two pieces meet and are not seen; copper bands go round the outside over the seam.
Every joint is worked on standing up: z = 0 is the seam, piece LO is below it, piece HI is above it. All lengths in mm."""
import sys,time;sys.path.insert(0,'.')
exec(open('band/b.py').read().split("P=pickle.load(open('set16")[0])
from scipy.optimize import minimize
GAP=.5; RW=2.8                        # room all round the inside rings, and their thinnest wall
BT=3.2; BG=.6                         # copper thickness, room under the copper
G2=pickle.load(open('band/legs2.pkl','rb'));PL=28.44
rot=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0.]])
Fb=F.transform(rot).translate((0,0,-PL));Rb=R.transform(rot).translate((0,0,-PL))
LR=pickle.load(open('band/legs.pkl','rb'))
ex=lambda c,a,b:MA.extrude(c,b-a).translate((0,0,a))
cyl=lambda r,a,b,n=48,r2=None:MA.cylinder(b-a,r,r if r2 is None else r2,n).translate((0,0,a))
def hole(m,z,near=None,c=1.2):         # the free opening at a height, small breaks in the edge ignored
    P=[CS([p[::-1]]).offset(c,J) for p in m.slice(z).offset(c,J).to_polygons() if ar(p)<-400]
    return max(P,key=lambda q:q.area()) if near is None else max(P,key=lambda q:(q^near).area())
def common(m,zs,near=None):
    s=None
    for z in zs:
        h=hole(m,z,near);s=h if s is None else s^h
    return max(s.decompose(),key=lambda q:q.area())
sm=lambda s,r:s.offset(-r,J).offset(2*r,J).offset(-r,J)
def outer(m,z,near=None,c=1.5):
    P=CS([p for p in m.slice(z).offset(c,J).to_polygons() if ar(p)>0]).offset(-c,J).decompose()
    return max(P,key=lambda q:q.area()) if near is None else max(P,key=lambda q:(q^near).area())
def ring(lo,hi,dl,dh,near=None,up=True):       # stepped ring: dl deep into LO, dh deep into HI
    a=common(lo,np.arange(-dl-.3,-.15,.7),near);b=common(hi,np.arange(.2,dh+.3,.7),near)
    op=lambda s,r:max((s.offset(-r,J).offset(r,J)^s).offset(-.9,J).offset(.9,J).__xor__(s).decompose(),key=lambda q:q.area()).simplify(.02)   # rounds off notches, never grows
    def fur(q,m,zs):                     # every bit of the edge, crumbs too
        for z in zs:
            for p in m.slice(float(z)).simplify(.01).decompose(): q=q-p.offset(GAP-.1,J)
        return q
    a0=0;a=op(fur(a.offset(-GAP,J),lo,np.arange(-dl-.2,0,.35)),5);b=op(fur(b.offset(-GAP,J),hi,np.arange(.05,dh+.3,.35)),5)
    e_=(a^b).offset(-RW,J);bore=op(e_,5)^e_^(a^b).simplify(.05).offset(-RW,J)
    ld_=lambda s,z0,z1,e,end:ex(s,z0,z1)
    # the end that prints second widens slowly from the seam, so it never hangs in the air
    lad=lambda big,sm_,z0,z1,sg:MA.batch_boolean([ex(big^sm_.offset(.15+.2*k,J),*sorted((sg*min(.2*k-.01,z1),sg*min(.2*(k+1),z1)))) for k in range(24)]+[ex(big^sm_.offset(4.9,J),*sorted((sg*4.79,sg*z1)))],mf.OpType.Add)
    r=(ex(a,-dl+.8,0)+lad(b,a,0,dh-.8,1) if up else ex(b,0,dh-.8)+lad(a,b,0,dl-.8,-1))+MA.batch_boolean([ex(a.offset(-.2*(k+1),J),-dl+.6-.2*k,-dl+.8-.2*k+.01) for k in range(4)]+[ex(b.offset(-.2*(k+1),J),dh-.8+.2*k-.01,dh-.6+.2*k) for k in range(4)],mf.OpType.Add)
    return r-ex(bore,-dl-1,dh+1),a,b,bore
def ray(s,c,t):                        # farthest crossing and outward normal
    P=max(s.to_polygons(),key=ar);d=np.array([np.cos(t),np.sin(t)]);n=np.array([-d[1],d[0]]);q=P-c;u=q@n;v=q@d;best=None
    for i in range(len(P)):
        k=(i+1)%len(P)
        if u[i]*u[k]<=0 and u[i]!=u[k]:
            w=v[i]+(v[k]-v[i])*(-u[i])/(u[k]-u[i])
            if best is None or w>best[0]: e=P[k]-P[i];best=(w,np.array([e[1],-e[0]])/np.linalg.norm(e))
    return c+d*best[0],best[1]
def band(lo,hi,wl,wh,gapdeg,screws,rivets,near=None,gapw=3.):
    """copper band from -wl to +wh. It follows the body, is open at gapdeg, and is held by M3 x 10 screws whose round heads look like rivets."""
    hs=np.arange(-wl,wh+.01,.8);O=[]
    for z in np.arange(-wl-1.6,wh+1.61,.8): O.append(outer(lo if z<-.1 else hi,z if abs(z)>.25 else (.3 if z>=0 else -.3),near))
    sl=[]
    for i,z in enumerate(hs):
        s=O[i]+O[i+1]+O[i+2]+(O[i+3] if i+3<len(O) else O[-1])+(O[i+4] if i+4<len(O) else O[-1])
        s=s.offset(7,J).offset(-7,J);s=s.offset(BG,J)
        q=CS.batch_boolean([(lo if y<0 else hi).slice(float(y)) for y in np.arange(z-.85,z+.86,.34) if abs(y)>.02],mf.OpType.Add).offset(.35,J)^s.offset(2.5,J);s=(s+q).offset(2,J).offset(-2,J);sl.append(CS([p for p in s.to_polygons() if ar(p)>0]))
    sl=[sl[i]+(sl[i-1]^sl[i+1]) if 0<i<len(sl)-1 else sl[i]+(sl[1]^sl[2] if i==0 else sl[-2]^sl[-3]) for i in range(len(sl))]      # a nick in one layer alone is a drawing slip
    for i in range(len(sl)-2,-1,-1): sl[i]=(sl[i]+sl[i+1].offset(-.5,J)).simplify(.02)      # no layer hangs out more than its own height, outside or inside
    for i in range(1,len(sl)): sl[i]=(sl[i]+sl[i-1].offset(-.5,J)).simplify(.02)
    sl=[k.simplify(.02) for k in sl]
    # the outside is smooth like metal: dips in the fur are filled with copper from behind
    from shapely.geometry import Polygon,LineString;from scipy.ndimage import gaussian_filter as gf
    bb=sl[len(sl)//2].bounds();c0=np.array([(bb[0]+bb[2])/2,(bb[1]+bb[3])/2]);NA=720;an=np.arange(NA)*2*np.pi/NA;RR=[]
    for k in sl:
        P=max(k.to_polygons(),key=ar)-c0;L_=np.roll(P,-1,0)-P;dn=np.maximum(1,np.ceil(np.linalg.norm(L_,axis=1)/.15)).astype(int);Q=np.vstack([P[i]+L_[i]*(np.arange(n)/n)[:,None] for i,n in enumerate(dn)])
        a=((np.arctan2(Q[:,1],Q[:,0])%(2*np.pi))/(2*np.pi)*NA).astype(int)%NA;q=np.zeros(NA);np.maximum.at(q,a,np.linalg.norm(Q,axis=1));z0=q==0
        q[z0]=np.interp(np.where(z0)[0],np.where(~z0)[0],q[~z0],period=NA);RR.append(q)
    RR=np.array(RR);S_=RR.copy()
    for _ in range(12): S_=gf(np.maximum(S_,RR),(1.5,8),mode=('nearest','wrap'))
    S_=S_+gf(np.maximum(0,RR-S_).max(0),6,mode='wrap')*1.5
    from shapely.geometry.polygon import orient
    cw=lambda q:np.array(orient(Polygon(np.column_stack([q*np.cos(an),q*np.sin(an)])+c0).buffer(BT,quad_segs=32).simplify(.01),1.).exterior.coords)[:-1]
    ot=[CS([cw(q)]) for q in S_]
    print('   copper thicker than planned by up to',round(float((S_-RR).max()),1),'mm, thinner by up to',round(float((RR-S_).max()),2))
    m=[]
    for i in range(len(hs)-1):
        z0,z1=hs[i],hs[i+1];e=min(i,len(hs)-2-i);sz=sl[i]+sl[i+1];o_=ot[i].offset(-.8,mf.JoinType.Miter) if e==0 else ot[i]
        m.append(ex(o_-sz,z0,z1+(.001 if i<len(hs)-2 else 0)))
    b=MA.batch_boolean(m,mf.OpType.Add);bb=sl[len(sl)//2].bounds();c=np.array([(bb[0]+bb[2])/2,(bb[1]+bb[3])/2])
    def fr(t,z):                         # z axis = straight out of the copper, 0 = its outside face
        i=int(np.clip((z+wl)/.8,0,len(sl)-1));p,_=ray(ot[i],c,np.radians(t));p1,_=ray(ot[i],c,np.radians(t-3));p2,_=ray(ot[i],c,np.radians(t+3));e=p2-p1;n=np.array([e[1],-e[0]])/np.linalg.norm(e)
        return np.column_stack([[0,0,1.],np.cross([*n,0],[0,0,1.]),[*n,0],[*p,z]]),p,n
    add=[];cut=[];S=[]
    for t,z in screws: f,p,n=fr(t,z);cut.append((cyl(1.75,-14,12)+cyl(3.4,-.4,12)).transform(f));S.append(f)
    for t,z in rivets: f,p,n=fr(t,z);add.append((cyl(3.,-1,.35,40)+cyl(3.,.35,1.5,40,1.4)).transform(f))
    f,p,n=fr(gapdeg,(wh-wl)/2);cut.append(MA.cube((80,gapw,40)).translate((-40,-gapw/2,-15)).transform(f))
    if add: b=b+MA.batch_boolean(add,mf.OpType.Add)
    return b-MA.batch_boolean(cut,mf.OpType.Add),S
if __name__=='__main__':
    t0=time.time();out={}
    Fs=F.translate((0,0,-166.8));As=A.translate((0,0,-166.8))
    J1=ring(As,Fs,8.2,7.4);J2=ring(R,A,7.4,7.2,None,False);out['J1']=J1[0];out['J2']=J2[0]
    # back legs: LO = leg, HI = body. Front legs the same; turned over first because they print upside down
    joint={}
    for k in('RL','RR'):
        i,r,t=G2['place'][k];joint[k]=(ld(G2['legs'][k]),Rb)
    for k in('FL','FR'):
        m=ld(LR[k]).rotate((180,0,0));a=hole(m,-3);near=CS.square((120,300)).translate((134.4 if k=='FL' else 14.4,-300));b=hole(Fb,3,near)
        f=lambda t:(lambda g:(g-b).area()+(b-g).area())(a.translate((t[0],t[1])))
        ca=lambda s:np.array([(s.bounds()[0]+s.bounds()[2])/2,(s.bounds()[1]+s.bounds()[3])/2]);x0=ca(b)-ca(a);o=minimize(f,x0,method='Nelder-Mead',options=dict(xatol=.01,fatol=.3));print(k,'leg opening against body opening: differs',round(o.fun),'of',round(b.area()),'mm2, shift',o.x.round(2))
        joint[k]=(m.translate((o.x[0],o.x[1],0)),Fb)
    for k,(l,b) in joint.items():
        near=hole(l,-3);q=ring(l,b,7.4,7.4,near);out['ring_'+k]=q[0]
    pickle.dump({k:(gm(a),gm(b)) for k,(a,b) in joint.items()},open('band/joint.pkl','wb'))
    z=4.2
    sc=lambda g,th:[(g-6,z),(g-6,-z),(g+6,z),(g+6,-z)]+[(t,z if i%2 else -z) for i,t in enumerate(th)]
    out['B1'],s1=band(As,Fs,9.6,8.8,270,sc(270,[325,20,60,120,160,215]),[(t,0) for t in(300,345,40,140,195,240)])
    S=pickle.load(open('set16.pkl','rb'));sh=np.array(Fs.bounding_box())[3:]-np.array(ld(S['chest']).bounding_box())[3:];st=ld(S['strap']).translate(sh).trim_by_plane((0,0,-1),-14)
    g=MA.batch_boolean([st.translate((x,y,v)) for y in np.arange(0,9.1,.2) for x,v in((0,-.5),(.5,0),(-.5,0))],mf.OpType.Add);n0=out['B1'].volume();out['B1']=out['B1']-g
    low=st^MA.cube((400,400,9),False).translate((-60,-60,0));print('strap ends near the seam:',[(np.round(q.bounding_box(),0).tolist(),round(float(np.degrees(np.arctan2((q.bounding_box()[1]+q.bounding_box()[4])/2-135,(q.bounding_box()[0]+q.bounding_box()[3])/2-135))))) for q in low.decompose()],'cut',round(n0-out['B1'].volume()))
    out['B2'],s2=band(R,A,9.6,9.6,270,sc(270,[325,20,60,120,160,215]),[(t,0) for t in(300,345,40,90,140,195,240)])
    FRM={'B1':s1,'B2':s2}
    for k in('RL','RR'):
        l,b=joint[k];near=outer(l,-3);g=180 if k=='RL' else 0       # the opening faces the other leg
        out['B_'+k],FRM['B_'+k]=band(l,b,8.8,8.,g,[(g-9,z),(g-9,-z),(g+9,z),(g+9,-z)]+[(g+90,z),(g+180,-z),(g+270,z)],[(g+45,0),(g+135,0),(g+225,0),(g+315,0)],near)
    big=lambda m:max(m.decompose(),key=lambda q:q.volume())
    pickle.dump(FRM,open('band/frames.pkl','wb'))
    tr=lambda m,z=10.4:m.trim_by_plane((0,0,1),-z).trim_by_plane((0,0,-1),-z)
    who={'B1':(As,Fs),'B2':(R,A),'B_RL':joint['RL'],'B_RR':joint['RR']}
    for k,(l,h) in who.items():
        for m in(tr(l),tr(h)):
            for x,y in((.2,0),(-.2,0),(0,.2),(0,-.2)): out[k]=out[k]-m.translate((x,y,0))
    for k in('FL','FR'):                 # a little body fur hangs past the seam here: keep the ring half a mm off it
        for m in(tr(joint[k][0]),tr(joint[k][1])):
            for x,y in((.5,0),(-.5,0),(0,.5),(0,-.5),(.35,.35),(-.35,.35),(.35,-.35),(-.35,-.35)): out['ring_'+k]=out['ring_'+k]-m.translate((x,y,0))
    for k in out: d=out[k].volume();out[k]=big(out[k]);print(k,'crumbs dropped mm3',round(d-out[k].volume(),2))
    for k,m in out.items(): bb=np.array(m.bounding_box());print(k,m.status(),'pieces',len(m.decompose()),'size',(bb[3:]-bb[:3]).round(1),'cm3',round(m.volume()/1000,1))
    pickle.dump({k:gm(m) for k,m in out.items()},open('band/out.pkl','wb'));print(round(time.time()-t0),'s')
