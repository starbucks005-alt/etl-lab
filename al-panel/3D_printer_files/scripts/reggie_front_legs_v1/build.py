"""Reggie's front legs v1: the leg and the foot are two pieces, with metal look parts set into the leg. Dr. O's design, 2026-12-25.
Every length is in mm. Both legs are worked on as if they were the left one (outer side = +x), and the right one is mirrored back."""
from base import *
from scipy.spatial import cKDTree
A=np.degrees(np.arctan(.39)); sa,ca=np.sin(np.radians(A)),np.cos(np.radians(A)); H0=129*sa+60*ca   # the joint follows the crease at his ankle
WF,WS,GAP,DS=3.6,4.0,.25,14.0       # foot wall round the socket, tongue wall, gap round the tongue, tongue length
# reader (GM861, maker's manual V1.2.4): 28 face, M25 thread, 15 tall. The nut's size is NOT known: change NUT_R when it is in hand.
RD_HOLE,NUT_R,RD_WALL,RD_SINK,BZ_R=12.8,15.8,4.2,2.0,17.8; RD_Z=45.5
SCREW,HEAD=1.7,3.3                  # M3 x 12 screws
up=lambda m:m.rotate((A,0,0)); dn=lambda m:m.rotate((-A,0,0)); dn_i=up   # up: leg to joint axes, dn: back
ex=lambda c,a,b:MM.extrude(c,b-a).translate((0,0,a))
off=lambda c,d:c.offset(d,RD,2.0,48) if d else c
cyl=lambda r,a,b,n=64,r2=None:MM.cylinder(b-a,r,r if r2 is None else r2,n).translate((0,0,a))
def fill(m,h):
    ps=[p for p in m.slice(h).to_polygons() if np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])>0]
    return CS(ps) if ps else CS()
def core(m,a,b,step,inset):         # the leg as if it were solid, set in from the fur by `inset`
    hs=np.arange(a,b+1e-9,step); c=[off(fill(m,h),-inset) for h in hs]
    return MM.batch_boolean([ex(c[i]^c[i+1],hs[i],hs[i+1]+.001) for i in range(len(hs)-1)],mf.OpType.Add)
def frame(o,z,x):                   # a 3x4 matrix that stands local z along z, local x near x
    z=np.array(z,float);z/=np.linalg.norm(z);x=np.array(x,float);x=x-z*(x@z);x/=np.linalg.norm(x)
    return np.column_stack([x,np.cross(z,x),z,o])
def hexa(af,a,b): return cyl(af/2/np.cos(np.pi/6),a,b,6)
def metal_arm(L,r1,r2,w):           # local: x along the arm, z out of the leg, 0 = its flat back. One piece, printed on its back.
    o=CS.circle(r1,96)+CS.circle(r2,96).translate((L,0))
    bar=CS.square((L,w)).translate((0,-w/2)); sil=off(off(o+bar,2.5),-2.5)
    def cham(c,h,e=.8): return MM.batch_boolean([ex(c,0,h-e)]+[ex(off(c,-(k+1)*e/4),h-e+k*e/4-.01,h-e+(k+1)*e/4) for k in range(4)],mf.OpType.Add)
    m=cham(sil,3.3)
    for x,r in((0,r1),(L,r2)):
        d=CS.circle(r,96).translate((x,0)); m=m+cham(d,4.6)
        m=m-(cyl(r-2.6,3.7,9,96)-cyl(r-4.4,0,9,96)).translate((x,0,0))      # a groove, so the disc reads as a bearing
        m=m-cyl(HEAD,2.6,9).translate((x,0,0))-cyl(SCREW,-1,9,32).translate((x,0,0))
    m=m-ex(off(CS.square((L-r1-r2-14,1.6)).translate((r1+7,-.8)),1.0),2.4,9)
    for x in(r1+3.2,L-r2-3.2): m=m-(cyl(1.9,2.6,9,32)-cyl(1.3,0,9,32)).translate((x,0,0))
    return m,sil
def knuckle(R,L,D):                 # half round metal knuckle, local: x across the leg, z out, 0 = flat back
    c=(CS.circle(R,96).translate((0,D-R))^CS.square((2*R,D)).translate((-R,0)))+CS.square((2*R,max(D-R,.01))).translate((-R,0))
    m=MM.extrude(c,L).translate((0,0,-L/2)).rotate((90,0,90))
    g=(CS.circle(R+3,96)-CS.circle(R-1.0,96)).translate((0,D-R))^CS.square((2*R+6,D+9)).translate((-R-3,max(D-R,0)))
    for x in np.arange(-L/2+2.2,L/2-2,3.0):
        if abs(x)<4.4: continue
        m=m-MM.extrude(g,1.2).translate((0,0,-.6)).rotate((90,0,90)).translate((x,0,0))
    u=min(D-2.4,5.4); return m-cyl(HEAD,u,D+5)-cyl(SCREW,-1,D+5,32),u
def backing(sil,t,clr):             # solid behind a seat, tapered so it prints without support
    return MM.batch_boolean([ex(off(sil,clr+2.6-max(0,(k+1)*.8-1.6)),-(k+1)*.8,-k*.8+.01) for k in range(int(np.ceil(t/.8)))],mf.OpType.Add)
def boss(u,first):                  # screw boss behind a seat: `u` = metal under the screw head; returns solid, cut
    g=max(8.9-u,3.0); solid=cyl(6.2,-g-2.7,0,48)+cyl(6.2+3,-3,0,48,6.2+3)
    return solid,cyl(SCREW,-30,1,32)+hexa(5.6,-g-14,-g)
def make(side,reader):
    M,V,F,K=load(side); T=up(M); o={}; info={}
    C=core(M,56,151,1.0,1.1)
    P=ex(CS.square((400,400)).translate((0,-100)),H0,H0+300); top=dn(P)
    S=None
    for h in np.arange(H0-DS-.8,H0+.01,.8): s=fill(T,h); S=s if S is None else S^s
    S=off(off(off(S,-WF),-3),3); B=off(S,-GAP-WS); info['socket']=S.bounds(); info['bore']=B.bounds()
    hs=np.arange(H0-26,H0+16.01,.5); fl={i:off(fill(T,h),-1.1) for i,h in enumerate(hs)}
    lay=[];leg=[]
    for i in range(len(hs)-1):
        a,b=hs[i],hs[i+1]; c=fl[i]^fl[i+1]; m=(a+b)/2-H0
        if m<0: d=-m-DS-.6; lay.append(ex(c-off(S,max(0,d*.9)),a,b+.001))
        else: leg.append(ex(c-off(B,max(0,(m-2)*.9)),a,b+.001))
    foot=(M-top)+(dn(MM.batch_boolean(lay,mf.OpType.Add))-top)
    leg=(M^top)+(dn(MM.batch_boolean(leg,mf.OpType.Add))^top)
    tongue=ex(off(S,-GAP)-B,H0-DS,H0+2)
    # joint screws: one at the back of the ankle, one on the side that faces the other leg
    fc=None; tc=None; ba=None; x0,y0,x1,y1=S.bounds(); cx,cy=(x0+x1)/2,(y0+y1)/2; h=H0-7.2
    tri=S.to_polygons()[0]
    for d in((0,1),(-1,0)):
        d=np.array(d,float); e=np.array([-d[1],d[0]]); q=tri-[cx,cy]; s=q@e; v=q@d; n=len(q); rs=max(v[i]+(v[(i+1)%n]-v[i])*(-s[i])/(s[(i+1)%n]-s[i]) for i in range(n) if s[i]*s[(i+1)%n]<=0 and s[i]!=s[(i+1)%n])
        fr=frame([cx+d[0]*rs,cy+d[1]*rs,h],[d[0],d[1],0],[0,0,1]); tr=lambda m:m.transform(fr)
        c=tr(cyl(SCREW+.1,-20,20,32)+cyl(HEAD,1.4,20)); fc=c if fc is None else fc+c
        o.setdefault('fj',[]).append(fr); b=tr(cyl(5.6,-7.1,-GAP-1,48)); n_=tr(hexa(5.6,-20,-4.5)); ba=b if ba is None else ba+b; tc=n_+c if tc is None else tc+n_+c
        info.setdefault('joint_wall',[]).append(round(float(rs),1))
    tongue=(tongue+(ba^ex(off(S,-GAP),H0-DS,H0+2)))-tc-ex(CS.square((99,99),True).translate((cx,cy)),H0-DS-9,H0-DS)
    foot=foot+ex(M.slice(.9),0,.95)-dn(fc)                    # his sole is bumpy: fill it flat so it sits on the printer and the floor
    # the reader looks forward and up from the front of the ankle, square to his instep
    yz=[(float((ray(V,F,(133,0,z),(0,1,0)))[0]),z) for z in np.arange(36,56,2.)]; k=np.polyfit([z for _,z in yz],[y for y,_ in yz],1)
    nrm=np.array([0,-1,k[0]]);nrm/=np.linalg.norm(nrm); pc=np.array([133,np.polyval(k,RD_Z),RD_Z]); info['tilt']=float(np.degrees(np.arcsin(nrm[2])))
    fr=frame(pc-nrm*RD_SINK,nrm,[1,0,0]); R=lambda m:m.transform(fr); o['fr']=fr
    if reader:                       # the reader is already in the foot when the leg slides in, so its whole path is left open
        k1=R(cyl(NUT_R+.6,-21,-11,64)); k2=R(cyl(BZ_R+.5,-11.4,14,64)); nn=np.array([0,sa,ca])
        for k_ in(k1,k2): tongue=tongue-dn_i(MM.batch_hull([k_,k_.translate(tuple(-nn*45))]))
        leg=leg-k2-k1
    if reader:
        inner=core(M,2,62,1.0,2.2)
        bar=R(cyl(BZ_R,-11,0,128)); foot=foot+(bar-top)
        col=[]                          # stands the lower edge of the reader's collar on the floor of the paw, so nothing prints in mid-air
        for q in np.arange(190,350,10.):
            w=[np.array([r_*np.cos(np.radians(t_)),r_*np.sin(np.radians(t_)),z_]) for r_ in(NUT_R-1.5,BZ_R) for t_ in(q,q+10.2) for z_ in(-11,-.5)]
            w=np.array(w)@fr[:,:3].T+fr[:,3]; col.append(MM.hull_points(np.vstack([w,w-[0,0,45]])))
        foot=foot+(MM.batch_boolean(col,mf.OpType.Add)^inner)
        foot=foot-(R(cyl(NUT_R,-20,-RD_WALL,96))^(inner+bar))-R(cyl(RD_HOLE,-30,30,96)); foot=foot-(R(cyl(BZ_R+.3,0,30,128)))
        bz=cyl(BZ_R,0,2.6,128)+cyl(BZ_R,2.6,3.4,128,BZ_R-.8); bz=bz-cyl(14.3,1.2,9,128)-cyl(RD_HOLE,-1,9,96); o['bezel']=bz
        o['test_ring']=cyl(BZ_R,0,RD_WALL,128)-cyl(RD_HOLE,-1,9,96)
        rdr=cyl(14,0,2.4,96)+cyl(12.5,-12.6,0.01,96); o['reader_dummy']=(rdr.translate((0,0,1.2)))
    leg=leg+dn(tongue)
    # side arm: shoulder disc, slim arm, knee disc, in one piece
    def outx(y,z): return 200-float(ray(V,F,(200,y,z),(-1,0,0))[0])
    a=np.array([outx(160,135)-3.3,160,135]); b=np.array([outx(155,84)-3.3,155,84]); L=float(np.linalg.norm(b-a)); d=(b-a)/L
    zz=np.array([1,0,0])-d*d[0]; fa=frame(a,zz,d); Q=lambda m:m.transform(fa)
    arm,sil=metal_arm(L,13.0,11.5,9.0); o['arm']=arm; o['fa']=fa; info['arm']=(round(L,1),)
    add=backing(sil,4.0,GAP); cut=ex(off(sil,GAP),0,30)
    for x in(0,L): s_,c_=boss(2.6,0); add=add+s_.translate((x,0,0)); cut=cut+c_.translate((x,0,0))
    add=Q(add);cut=Q(cut)
    for nm,R_,L_,z,D,pr in(('knee',8.0,30.0,85.0,9.0,1.5),('ankle',5.2,18.0,68.5,6.8,1.3)):
        yf=min(float(ray(V,F,(x,0,z),(0,1,0))[0]) for x in np.arange(127,138,1.)); fk=frame([132,yf-pr+D,z],[0,-1,0],[1,0,0]); o['f_'+nm]=fk
        kn,u=knuckle(R_,L_,D); o[nm]=kn; sq=CS.square((L_,2*R_),True); s_,c_=boss(u,0)
        add=add+(backing(sq,4.0,GAP)+s_).transform(fk); cut=cut+(ex(off(sq,GAP),0,40)+c_).transform(fk)
    leg=(leg+(add^(C^top))-cut)-dn(tc)
    def tidy(m):                    # keep the one real piece: no loose crumbs, no sealed bubbles
        import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
        g=m.to_mesh64(); W=np.array(g.vert_properties)[:,:3]; G=np.array(g.tri_verts).astype(int); n=len(W); e=np.vstack([G[:,:2],G[:,1:]])
        _,l=cc(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False); t=l[G[:,0]]; a,b,c=W[G[:,0]],W[G[:,1]],W[G[:,2]]; v=np.bincount(t,(a*np.cross(b,c)).sum(1)/6)
        info.setdefault('bits',[]).append([round(float(x),2) for x in np.delete(v,v.argmax())][:8]); G=G[t==v.argmax()]; u,q=np.unique(G,return_inverse=True)
        return MM(mf.Mesh64(W[u],q.reshape(-1,3).astype(np.uint64)))
    o['leg']=tidy(leg);o['foot']=tidy(foot); o['src']=(V,F,K); o['M']=M; info['leg']=o['leg'].volume()/1000;info['foot']=o['foot'].volume()/1000; o['info']=info
    return o
def colors(o,m,base=1):
    V,F,K=o['src']; g=m.to_mesh64(); W=np.array(g.vert_properties)[:,:3]; G=np.array(g.tri_verts).astype(int)
    _,i=cKDTree(V[F].mean(1)).query(W[G].mean(1)); return W,G,K[i]
