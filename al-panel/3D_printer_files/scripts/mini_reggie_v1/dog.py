"""Mini Reggie, 203 mm tall, from Dr. O's own model Reggie_robot_v1: cut at the top of his collar, with a servo pocket, a wire way down one back leg and paw screws.
All ideas and decisions are Dr. O's. Lengths in mm. x across, y nose to tail (nose is minus), z up, soles at 0."""
import numpy as np, manifold3d as mf, os
from scipy.spatial import cKDTree
M=mf.Manifold; CS=mf.CrossSection; HERE=os.path.dirname(os.path.abspath(__file__)); M_=lambda V,F:M(mf.Mesh64(V,np.asarray(F).astype(np.uint64)))
def load(n):
    d=np.load(os.path.join(HERE,n+'.npz')); return d['V'],d['F'],d['K']
def arr(m):
    g=m.to_mesh64(); V=np.array(g.vert_properties)[:,:3]; T=np.array(g.tri_verts).astype(int); f=np.array(g.merge_from_vert).astype(int)
    if len(f): k=np.arange(len(V)); k[f]=np.array(g.merge_to_vert).astype(int); T=k[T]; u,q=np.unique(T,return_inverse=True); V,T=V[u],q.reshape(-1,3)
    return V,T
def U(L): return M.batch_boolean(list(L),mf.OpType.Add)
def box(x0,x1,y0,y1,z0,z1): return M.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def cyl(r,z0,z1,n=48,r2=None): return M.cylinder(z1-z0,r,r if r2 is None else r2,n).translate((0,0,z0))
def fr(o,a,b,k): return np.column_stack([a,b,k,o])
# ---- the neck cut and the servo ----
n=np.array([.112,-.657,.745]); n/=np.linalg.norm(n); ex=np.array([1.,0,0])-n*n[0]; ex/=np.linalg.norm(ex); e2=np.cross(n,ex)   # square to his collar
YS=9.5; c0=np.array([4.1,-58.6+YS,126.0]); o=c0+4.0*n-1.5*ex-3.0*e2; FN=fr(o,e2,np.cross(n,e2),n)          # shaft on the local z axis, servo runs toward his back
CL=.4; CT=-7.8; CB=CT-22.7; TB=CB+15.9; TT=2.5; TC=5.5; GAP=.5
HUB_R=7.5; HUB_H=13.0; STOP_R=16.0; TURN=30
def servo():
    s=box(-5.9,16.9,-6.1,6.1,CB,CT)+box(TC-16.1,TC+16.1,-6.1,6.1,TB,TB+TT)+cyl(5.9,CT,CT+4)+cyl(2.4,CT+4,CT+7)
    for t in(-14,14): s=s-cyl(1.0,TB-1,TB+4,16).translate((TC+t,0,0))
    return s
def horn(): return cyl(3.5,CT+4,CT+10.6)+box(-6.8,6.8,-1.3,1.3,CT+7.9,CT+9.7)+box(-1.3,1.3,-6.8,6.8,CT+7.9,CT+9.7)
def pocket():
    p=box(-5.9-CL,16.9+CL,-6.1-CL,6.1+CL,CB-6,CT+2)+box(TC-16.1-CL,TC+16.1+CL,-6.1-CL,6.1+CL,TB,3)
    p=p+box(-9.3,20.3,-3.2,3.2,CB-6,TB-8)                                  # room for the lead at either end
    p=p+cyl(9.7,CT+.4,3,64)                                                # room for the horn and the hub to turn
    for t in(-14,14): p=p+cyl(.8,TB-8,TB+1,16).translate((TC+t,0,0))        # the servo's own two screws
    return p
def hub():
    """Clips into his head, screwed to the servo horn. Same shape as the hub in Dr. O's Bedtime Buddy."""
    h=cyl(HUB_R,0,HUB_H,64)+box(-1.25,1.25,0,HUB_R+1.5,0,HUB_H)
    b=cyl(HUB_R,0,.5,64,HUB_R+.45)+cyl(HUB_R+.45,.5,1.0,64)+cyl(HUB_R+.45,1.0,1.5,64,HUB_R); h=h+b.translate((0,0,5.0))
    h=h-cyl(3.8,-1,3.0)-box(-7.0,7.0,-1.6,1.6,-1,2.2)-box(-1.6,1.6,-7.0,7.0,-1,2.2)-cyl(2.4,-2,20)
    h=h-box(5.2,20,-1.9,1.9,8.0,12.0)                                      # flat bottomed slot for the lock screw
    return h
HUB_Z=CT+7.8                                                                # as in Bedtime Buddy: hub base 3.8 over the horn's low side, 4.0 over the case
def socket():
    s=cyl(HUB_R+.3,-9,HUB_Z+HUB_H+.5,64)+box(-1.55,1.55,0,HUB_R+1.9,-9,HUB_Z+HUB_H+.5); return s+cyl(HUB_R+.55,HUB_Z+4.7,HUB_Z+6.8,64)
# ---- the wire way ----
WR=4.1
def way(): return np.load(os.path.join(HERE,'wire.npy'))                 # the widest way through the leg, found by way_search.py
def sweep(P,r=WR,seg=20):
    s=M.sphere(r,seg); return U(M.batch_hull([s.translate(tuple(a)),s.translate(tuple(b))]) for a,b in zip(P[:-1],P[1:]))
def normals(V,F):
    N=np.zeros_like(V); w=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
    for j in range(3): np.add.at(N,F[:,j],w)
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-9)
RAISE=.3
def soft(V,S,r=1.6,k_=40):
    "outward directions averaged with the skin around, so moved skin does not fold over itself"
    k=cKDTree(V); w,j=k.query(V,k=k_); g=np.exp(-(w/r)**2)[:,:,None]*(np.einsum('ijk,ik->ij',S[j],S)>0)[:,:,None]; I=(S[j]*g).sum(1); return I/(np.linalg.norm(I,axis=1,keepdims=True)+1e-9)
def skin():
    p=os.path.join(HERE,'skin_light.npz')
    if not os.path.exists(p): V,T,L=paint(colored(*raised()).simplify(.04)); np.savez_compressed(p,V=V,F=T,L=L)
    d=np.load(p); return d['V'],d['F'],d['L']
def raised():
    """The colored skin with every copper piece raised a little more, so straps and rivets stay crisp in print."""
    d=np.load(os.path.join(HERE,'skin.npz')); V,F,L=d['V'],d['F'],d['L']; N=soft(V,normals(V,F),1.6,60); c=F[L==3]; u=np.unique(c); m=np.full(len(V),-1); m[u]=len(V)+np.arange(len(u)); W=np.vstack([V,V[u]+N[u]*RAISE])
    E=set(); [E.update(((a,b),(b,c_),(c_,a))) for a,b,c_ in c.tolist()]; B=np.array([(a,b) for a,b in E if (b,a) not in E]); Q=np.vstack([np.c_[B[:,0],B[:,1],m[B[:,1]]],np.c_[B[:,0],m[B[:,1]],m[B[:,0]]]])
    G=np.vstack([F[L!=3],m[c],Q]); K=np.r_[L[L!=3],np.full(len(c)+len(Q),3)]; used=np.unique(G); r=np.zeros(len(W),int); r[used]=np.arange(len(used)); return W[used],r[G],K
FEET=[(-26,-57.5+YS,10.0),(29,-52.0+YS,10.0),(-24.5,49.2+YS,7.5),(29,53+YS,7.5)]
LS=HUB_Z+10.0; NAPE=60
def lockscrew(cut=True):
    t=np.array([[0,0,1.,0],[0,1,0,0],[-1,0,0,0]])                         # local z to +x
    if cut: s=cyl(1.3,7,17,24)+cyl(1.7,16.9,21.7,24)+cyl(3.3,21.6,NAPE,32)
    else: s=cyl(1.25,5.6,21.6,24)+cyl(2.8,21.6,24.6,32)-cyl(1.25,22.8,25,6)
    return s.transform(t).translate((0,0,LS))
def colored(V,F,K):
    """The skin as a solid whose corners carry their color number plus one, so colors live through every cut."""
    n_=len(F)*3; c=F.reshape(-1); first=np.full(len(V),-1); u,ix=np.unique(c,return_index=True); first[u]=ix; a=np.arange(n_); mv=a!=first[c]
    return M(mf.Mesh64(np.c_[V[c],np.repeat(K+1.,3)],a.reshape(-1,3).astype(np.uint64),merge_from_vert=a[mv].astype(np.uint64),merge_to_vert=first[c][mv].astype(np.uint64)))
def tag(B):
    """The name tag hangs free on a thin ring in the model, too thin to print. It is laid on his chest, and the ring gets a web behind it."""
    out=lambda z0,z1,y=-66.7,x0=0,x1=10:box(x0,x1,-90,y,z0,z1); hu=lambda p,s:M.batch_hull([p.translate((0,s,0)),p.translate((0,s+4,0))])
    t=max((B^out(89,103.4)).decompose(),key=lambda q:q.volume()); r=max((B^out(107.2,113.2,-68.8,3.8,7)).decompose(),key=lambda q:q.volume())
    return hu(t,6.6)+M.batch_hull([r,r.translate((0,5,0))]),out(88,107.2)
def make(tol=0):
    V,F,K=skin(); m=colored(V,F,K)
    if tol: V,F,K=paint(m.simplify(tol)); m=colored(V,F,K)
    B=m.status(); assert B==mf.Error.NoError,B
    inv=np.c_[FN[:,:3].T,-FN[:,:3].T@FN[:,3]]; half=M.cube((300,300,300)).translate((-150,-150,-300)).transform(FN)
    cut=pocket().transform(FN)+sweep(way())
    for x,y,h in FEET: cut=cut+(cyl(1.25,-1,h,20)+cyl(1.7,-1,.6,20)).translate((x,y,0))
    tg,off=tag(M_(V,F)); body=(((m-off)^half)+tg)-cut; peg=cyl(2.0,-3,3.0,24).translate((0,STOP_R,0)).transform(FN); body=body+peg; body=max(body.decompose(),key=lambda m:m.volume())
    slot=U([M.batch_hull([cyl(2.5,-3,3.8,20).translate((STOP_R*np.sin(a),STOP_R*np.cos(a),0)) for a in(p,q)]) for p,q in zip(np.radians(np.linspace(-TURN,TURN,13)[:-1]),np.radians(np.linspace(-TURN,TURN,13)[1:]))])
    head=(m-half)-(socket()+slot+lockscrew()).translate((0,0,-GAP)).transform(FN); head=max(head.decompose(),key=lambda m:m.volume())
    return dict(body=body,head=head,hub=hub(),src=(V,F,K),tag=M_(*arr(tg)))
HEADUP=GAP*n
def paint(m):
    """The color of every triangle: skin keeps its own, the tag is copper, cut faces are black."""
    g=m.to_mesh64(); P=np.array(g.vert_properties); T=np.array(g.tri_verts).astype(int); p=P[:,3][T]; L=np.where(p.min(1)>.5,np.round(np.median(p,1)).astype(int)-1,0); V=P[:,:3]
    mg=np.arange(len(V)); mg[np.array(g.merge_from_vert).astype(int)]=np.array(g.merge_to_vert).astype(int); T=mg[T]; u,i=np.unique(T,return_inverse=True); V,T=V[u],i.reshape(-1,3)
    c=V[T].mean(1); L[(p.max(1)<.5)&(abs(c[:,0]-5)<6)&(c[:,1]<-55)&(c[:,2]<113.3)&(c[:,2]>87.9)]=3; return V,T,L
def cutter(V,F,N,out=0.,deep=.9):
    """A solid that covers one patch of skin, from the skin itself to a little inside. Corners shared by two patches are split first."""
    E={}; par=list(range(3*len(F)))
    def fd(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for i,f in enumerate(F.tolist()):
        for j in range(3): E[(f[j],f[(j+1)%3])]=(3*i+j,3*i+(j+1)%3)
    B=[]
    for (a,b),(ca,cb) in E.items():
        q=E.get((b,a))
        if q is None: B.append((ca,cb))
        else: par[fd(ca)]=fd(q[1]); par[fd(cb)]=fd(q[0])
    r=np.array([fd(i) for i in range(len(par))]); u,inv=np.unique(r,return_inverse=True); k=F.reshape(-1)[u]; P,No,Ni=V[k],N[0][k],N[1][k]; G=inv.reshape(-1,3); m=len(P)
    Q=[G,G[:,::-1]+m]+[np.array([[inv[b],inv[a],inv[a]+m],[inv[b],inv[a]+m,inv[b]+m]]) for a,b in B]; return M_(np.vstack([P+No*out,P-Ni*deep]),np.vstack(Q))
def big(m,v):
    """Drops loose crumbs smaller than v mm3, without copying the whole mesh for each one."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    V,T=arr(m); n_=len(V); e=np.vstack([T[:,[0,1]],T[:,[1,2]]]); _,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n_,n_)),False); q=l[T[:,0]]
    vol=np.bincount(q,np.einsum('ij,ij->i',V[T[:,0]],np.cross(V[T[:,1]],V[T[:,2]]))/6,l.max()+1); return M_(V,T[(abs(vol)>v)[q]])
def split(d,name,deep=.9):
    """Cuts one print into its colors. The four together fill it exactly."""
    V,F,K=d['src']; m=d[name].set_properties(0,lambda a,b:[]) if False else M_(*arr(d[name])); out={}; used=[]; c=(V-FN[:,3])@FN[:,2]; near=c[F]; near=near.min(1)<1.5 if name=='body' else near.max(1)>-1.5
    S=normals(V,F); I=soft(V,S)
    say=lambda *a:print(*a,flush=True) if os.environ.get('SAY') else None; C=None
    for q,n_ in((3,'copper'),(1,'tan'),(2,'brown')):
        s=cutter(V,F[(K==q)&near],(S,I),0.,deep); s=s+d['tag'] if name=='body' and q==3 else s; a=s if C is None else s-C; x=a^m; say(n_,s.num_tri(),a.num_tri(),x.num_tri()); out[n_]=big(x,.3).simplify(.01); C=s if C is None else C+s; say('  kept',out[n_].num_tri(),'all',C.num_tri())
    x=m-C; say('black',x.num_tri()); out['black']=big(x,.3).simplify(.01); return out
