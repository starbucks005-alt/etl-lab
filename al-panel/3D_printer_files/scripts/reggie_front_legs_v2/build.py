"""Reggie's front legs, second version: the metal joint sits at the top of the leg, one body with it, on a closed band. The foot is a separate piece. Dr. O's design, 2026-12-25.
Every length is in mm. Both legs are worked on as if they were the left one (outer side = +x), and the right one is mirrored back."""
from base import *
from scipy.spatial import cKDTree
A=np.degrees(np.arctan(.39)); sa,ca=np.sin(np.radians(A)),np.cos(np.radians(A)); H0=129*sa+60*ca   # the joint follows the crease at his ankle
WF,WS,GAP,DS=3.6,4.0,.25,14.0       # foot wall round the socket, tongue wall, gap round the tongue, tongue length
# reader (GM861, maker's manual V1.2.4): 28 face, M25 thread, 15 tall. The nut's size is NOT known: change NUT_R when it is in hand.
RD_HOLE,NUT_R,RD_WALL,RD_SINK,BZ_R=12.8,15.8,4.2,2.0,17.8; RD_Z=45.5
TIE_X,TIE_Z=133,21                 # strap post in the reader foot
SCREW,HEAD=1.7,3.3                  # M3 x 10 screws, two in each foot
NUT_AF,NUT_H=5.5,4.0                # M3 nylon insert lock nut
BAND,DR=3.0,11.5                    # fur color wall outside the joining ring at the very edge; size of the elbow disc
BW,SL=3.25,7.6                      # wall the nut pulls against (from the socket face), how far the nut slides sideways from its window
BURY=4.2                            # how far the metal goes on into the leg behind its seat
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
def head(z):                        # a screw head for show: part of the solid, nothing to come off
    d=cyl(HEAD-.35,z-1,z+.9,48)+cyl(HEAD-.35,z+.9,z+1.5,48,HEAD-1.1); return d-hexa(2.5,z+.7,z+9)
def metal_disc(r,top,bu):           # round elbow disc with a short stub of the side arm, which goes on up the body. local: x up, z out, 0 = the fur line
    def cham(c,h,e=.8): return MM.batch_boolean([ex(c,-bu,h-e)]+[ex(off(c,-(k+1)*e/4),h-e+k*e/4-.01,h-e+(k+1)*e/4) for k in range(4)],mf.OpType.Add)
    d=CS.circle(r,128); arm=CS.square((top+3,10.)).translate((0,-5)); sil=off(off(d+arm,3),-3)
    m=cham(sil,2.6)+cham(d,3.9)
    m=m-(cyl(r-2.4,3.0,9,128)-cyl(r-4.0,0,9,128))-cyl(HEAD+.9,2.7,9)+head(2.7)
    for a in range(6): m=m-(cyl(1.0,3.3,9,20)).translate(((HEAD+r-3.2)/2*np.cos(a*np.pi/3+.5),(HEAD+r-3.2)/2*np.sin(a*np.pi/3+.5),0))
    return m,sil
def barrel(R,L,D,bu):               # ribbed barrel, local: x across the leg, y up, z out, 0 = its seat
    def bar(r,l): c=(CS.circle(r,128).translate((0,D-R))^CS.square((99,99)).translate((-49,-bu)))+CS.square((2*r,D-R+bu)).translate((-r,-bu)); return MM.extrude(c,l).translate((0,0,-l/2)).rotate((90,0,90))
    m=bar(R-1.3,L)+MM.batch_boolean([bar(R-1.3-.2*(k+1),L+(k+1)*.4) for k in range(4)],mf.OpType.Add)
    def rib(x,w,r): return bar(r,w).translate((x,0,0))+bar(r-.35,w+.7).translate((x,0,0))
    for x,w,r in((-L*.30,L*.24,R),(L*.30,L*.24,R),(0,L*.18,R-.3),(-L/2+.9,1.8,R-.5),(L/2-.9,1.8,R-.5)): m=m+rib(x,w,r)
    return m
def backing(sil,bu):                # solid behind a seat, tapered so it prints without support
    return MM.batch_boolean([ex(off(sil,3.8-max(0,(k+1)*.8-bu)),-(k+1)*.8,-k*.8+.01) for k in range(int(np.ceil((bu+3.6)/.8)))],mf.OpType.Add)
def loop(o_,out,h=20.,w=7.):         # a post inside the wall: a small strap goes behind it and round the wire. local z = away from the wall
    b=lambda x,y0,y1,z0,z1:MM.cube([x,y1-y0,z1-z0]).translate((-x/2,y0,z0))
    m=MM.batch_hull([b(w,-h/2+7,h/2-7,-1,6.6),b(w,-h/2-1.5,h/2+1.5,-3,-.5)])-b(w+9,-5.6,5.6,.2,3.6)   # slot 11 high, 3.4 deep
    return m.transform(frame(o_,out,np.cross([0,0,1.],out)))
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
        c=tr(cyl(SCREW+.1,-9.5,20,32)+cyl(HEAD,1.4,20)); fc=c if fc is None else fc+c
        # local: x = up the leg, y = round the ankle, z = out. The nut goes in through a window in the collar's outer face, then slides
        # sideways behind a wall to the screw. The foot covers the window, so with the foot on the nut has no way out.
        q=lambda x0,x1,y0,y1,z0,z1:MM.cube([x1-x0,y1-y0,z1-z0]).translate((x0,y0,z0))
        hy=NUT_AF/np.sqrt(3)+.15; hx=NUT_AF/2+.15; sg=1.0; zi=-BW-NUT_H-.3
        o.setdefault('fj',[]).append(fr)
        b=tr(MM.batch_hull([q(-DS+7.2,5.4,-6.5,SL+hy+2.2,-10.6,-2),q(5.4,16,-6.5,SL+hy+2.2,-2.6,-2)]))
        slot=q(-hx,hx,-hy,SL+hy,zi,-BW)+q(-hx,hx,SL-hy,SL+hy,zi,6)
        slot=slot-MM.batch_hull([q(-hx,hx,hy+.15,hy+.95,zi-1,zi+.45),q(-hx,hx,hy-.05,hy+1.9,zi-1,zi)])         # a low bump the nut clicks over
        n_=tr(slot); ba=b if ba is None else ba+b; tc=n_+c if tc is None else tc+n_+c
        info.setdefault('joint_wall',[]).append(round(float(rs),1))
    tongue=(tongue+(ba^ex(off(S,-GAP),H0-DS,H0+18)))-tc-ex(CS.square((99,99),True).translate((cx,cy)),H0-DS-9,H0-DS)
    foot=foot+ex(M.slice(.9),0,.95)-dn(fc)                    # his sole is bumpy: fill it flat so it sits on the printer and the floor
    # the reader looks forward and up from the front of the ankle, square to his instep
    yz=[(float((ray(V,F,(133,0,z),(0,1,0)))[0]),z) for z in np.arange(36,56,2.)]; k=np.polyfit([z for _,z in yz],[y for y,_ in yz],1)
    nrm=np.array([0,-1,k[0]]);nrm/=np.linalg.norm(nrm); pc=np.array([133,np.polyval(k,RD_Z),RD_Z]); info['tilt']=float(np.degrees(np.arcsin(nrm[2])))
    fr=frame(pc-nrm*RD_SINK,nrm,[1,0,0]); R=lambda m:m.transform(fr); o['fr']=fr
    if reader:                       # the reader is already in the foot when the leg slides in, so its whole path is left open
        k1=R(cyl(NUT_R+.6,-21,-11,64)); k2=R(cyl(BZ_R+.5,-11.4,14,64)); nn=np.array([0,sa,ca])
        for k_ in(k1,k2): tongue=tongue-dn_i(MM.batch_hull([k_,k_.translate(tuple(-nn*45))]))
        leg=leg-k2-k1; o['room']=k1+k2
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
    # THE TOP. Dr. O: the very top of the leg is its weakest spot, and the robot parts are there to strengthen it.
    rg=np.load('in/ring.npz'); cs=lambda k:CS([rg[side+'_'+k]]); RC=off(cs('core1')+cs('core6'),.3); FL=off(cs('flange'),.25); zt,zl,zf=160.05,152.05,159.15; o['ring']=(RC,FL)
    room=ex(FL,zf,zt+20)+ex(RC,zl,zf+.01)                    # what the joining ring takes up, with its clearance
    F3=off(FL,BAND); lay=[ex(F3,150,zt)]
    for z in np.arange(136,150,.5): u=(150-z)/14; lay.append(ex(off(F3,-(150-z)*.12)^off(fill(M,z+.25),1.7*(1-u)),z,z+.501))
    collar=MM.batch_boolean(lay,mf.OpType.Add)
    inn=[ex(off(RC,-1.2+(zl-z-.5)*.45),z,z+.501) for z in np.arange(zl-12,zl,.5)]
    inn=MM.batch_boolean(inn,mf.OpType.Add); liner=collar-ex(CS.square((400,400),True).translate((130,160)),0,zl-12)-inn-room
    solid=ex(off(RC,3.2),zl-1.5,zf)+ex(F3,zf-.01,zt)          # the fur color band alone: no metal may come into it
    # elbow disc on the outer side
    zc=145.0; yc=151.0; h_=1.5; px=[200-float(ray(V,F,(200,yc+d,zc),(-1,0,0))[0]) for d in(-9,0,9)]; pz=[200-float(ray(V,F,(200,yc,zc+d),(-1,0,0))[0]) for d in(-9,0,5)]; n_=np.array([1.,-(px[2]-px[0])/18,-(pz[2]-pz[0])/14]); info['tilt_disc']=round(float(np.degrees(np.arcsin(-n_[2]/np.linalg.norm(n_)))),1); fa=frame([px[1],yc,zc],n_,[0,0,1]); Q=lambda m:m.transform(fa); o['fa']=fa
    disc,sil=metal_disc(DR,zt-zc,BURY); met=Q(disc)
    # barrel across the front, in a dark recess
    zb=141.8; xs=np.arange(112,152,1.); ys=[float(ray(V,F,(x,0,zb),(0,1,0))[0]) for x in xs]; w=[abs(ys[i]-ys[-1-i]) for i in range(5)]; xb=float(np.mean([x for x,y in zip(xs,ys) if y<min(ys)+1.2])); yf=min(ys); R_,L_,D_=7.5,31.,8.5; fk=frame([xb,yf-1.3+D_,zb],[0,-1,0],[1,0,0]); o['fk']=fk; info['barrel']=(round(xb,1),round(yf,1))
    bx=lambda x,y0,y1,z0,z1:MM.cube([2*x,y1-y0,z1-z0]).translate((-x,y0,z0))
    rec=MM.batch_hull([bx(L_/2+1.6,-R_-1.2,R_+1.0,D_-R_-1.0,D_-R_),bx(L_/2+1.6+13,-R_-1.2-13,R_+1.0,D_-R_+13,D_-R_+14)]).transform(fk); o['rec']=rec
    bar_=barrel(R_,L_,D_,1.6).transform(fk); met=met+bar_
    add=(Q(backing(sil,BURY))+(backing(CS.square((L_+3.2,2*R_+2.4),True),1.6)+ex(off(CS.square((L_+3.2,2*R_+2.4),True),3.4),-.1,8)).transform(fk)); cut=rec
    def wall(c,d_): t=ray(V,F,c,d_); t=t[t>0]; return np.array(c,float)+np.array(d_,float)*t[0]
    pt=wall((132,155,122),(-1,0,0)); o['tie_leg']=pt; add=add+loop(pt,[1,0,0])
    if reader:
        pt=wall((TIE_X,125,TIE_Z),(0,1,0)); o['tie_foot']=pt; foot=foot+(loop(pt,[0,-1,0])^core(M,2,62,1.0,1.5))
    if reader: add=add-o['room']; met=met-o['room']
    met=(met-solid-room)^ex(CS.square((900,900),True),0,zt); lump=met.decompose(); lump.sort(key=lambda q:-q.volume()); info['metal_bits']=[round(q.volume(),1) for q in lump]; met=lump[0]+lump[1]
    met=met.as_original(); mid=met.original_id()
    fur=(((leg+(add^(core(M,56,152,1.0,1.1)^top))+liner)-cut)+((collar^solid)-inn)-room)-dn(tc)-met
    hs=np.arange(130.07,152.04,.5); cl=[off(off((fur+met).slice(h),.9),-.9) for h in hs]          # close slits and little notches under 1.8 mm wide near the metal
    fur=fur+(MM.batch_boolean([ex(cl[i]^cl[i+1],hs[i],hs[i+1]+.001) for i in range(len(hs)-1)],mf.OpType.Add)-met-room-rec-Q(ex(off(sil,2),-.5,14))-dn(tc))
    leg=fur+met; o['metal']=met
    def tidy(m):                    # keep the one real piece: no loose crumbs, no sealed bubbles
        import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
        g=m.to_mesh64(); ri=np.array(g.run_index)//3; ids=np.array(g.run_original_id); fl=np.zeros(len(g.tri_verts),bool)
        for a_,b_,r_ in zip(ri[:-1],ri[1:],ids): fl[a_:b_]=r_==mid
        W=np.array(g.vert_properties)[:,:3]; G=np.array(g.tri_verts).astype(int); n=len(W); e=np.vstack([G[:,:2],G[:,1:]])
        _,l=cc(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False); t=l[G[:,0]]; a,b,c=W[G[:,0]],W[G[:,1]],W[G[:,2]]; v=np.bincount(t,(a*np.cross(b,c)).sum(1)/6)
        info.setdefault('bits',[]).append([round(float(x),2) for x in np.delete(v,v.argmax())][:8]); G=G[t==v.argmax()]; u,q=np.unique(G,return_inverse=True)
        o.setdefault('mesh',[]).append((W[u],q.reshape(-1,3),fl[t==v.argmax()])); return MM(mf.Mesh64(W[u],q.reshape(-1,3).astype(np.uint64)))
    o['leg']=tidy(leg);o['foot']=tidy(foot);o['fur']=tidy(fur); o['src']=(V,F,K); o['M']=M; info['leg']=o['leg'].volume()/1000;info['foot']=o['foot'].volume()/1000; o['info']=info
    return o
def colors(o,k):                    # k 0 = leg, 1 = foot. Color of each face: 0 black, 1 tan, 2 brown, 3 metal
    V,F,K=o['src']; W,G,fl=o['mesh'][k]; c=W[G].mean(1); _,i=cKDTree(V[F].mean(1)).query(c); L=K[i].copy()
    if k==0:
        f=o['fk']; q=(c-f[:,3])@f[:,:3]+[0,0,2]; L[(np.abs(q[:,0])<17.8+np.maximum(q[:,2]-2,0)*1.02)&(q[:,1]<9)&(q[:,2]>1.6)&(q[:,1]>-10.2-np.maximum(q[:,2]-2,0)*1.02)]=0     # the recess is dark
        L[(c[:,2]>134+2*np.sin(c[:,1]*.9))&(c[:,1]<143)&(c[:,0]>f[0,3]+14)]=0                                  # dark from the barrel round to the disc
        L[c[:,2]>150.4]=0                                                                                     # and so is the band above it
    return W,G,np.where(fl,3,L)
