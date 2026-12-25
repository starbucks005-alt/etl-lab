"""Rough strength check of a leg and foot together: 1 mm cubes, solid PLA, leg held at the top ring, foot carried only by the tongue (the shoulder is left out, which is the harsher case)."""
from build import *; import scipy.sparse as sp, sys, time
from scipy.sparse.linalg import cg, LinearOperator
from skimage.draw import polygon2mask
def vox(m,b,n,h):
    g=np.zeros(n,bool)
    for k in range(n[2]):
        c=m.slice(b[2]+(k+.5)*h)
        for p in c.to_polygons(): g[:,:,k]^=polygon2mask(n[:2],(p-b[:2])/h-.5)
    return g
def ke(E,nu):
    D=E/((1+nu)*(1-2*nu))*np.block([[np.full((3,3),nu)+np.eye(3)*(1-2*nu),np.zeros((3,3))],[np.zeros((3,3)),np.eye(3)*(1-2*nu)/2]])
    c=np.array([(0,0,0),(1,0,0),(1,1,0),(0,1,0),(0,0,1),(1,0,1),(1,1,1),(0,1,1)])*2-1.
    def Bm(q):
        dN=np.array([[c[i][a]*np.prod([(1+c[i][b]*q[b]) for b in range(3) if b!=a])/8 for i in range(8)] for a in range(3)])*2; B=np.zeros((6,24))
        B[0,0::3]=dN[0];B[1,1::3]=dN[1];B[2,2::3]=dN[2];B[3,0::3]=dN[1];B[3,1::3]=dN[0];B[4,1::3]=dN[2];B[4,2::3]=dN[1];B[5,0::3]=dN[2];B[5,2::3]=dN[0]; return B
    K=np.zeros((24,24)); g=1/np.sqrt(3)
    for x in(-g,g):
        for y in(-g,g):
            for z in(-g,g): B=Bm((x,y,z)); K+=B.T@D@B/8
    return K,D@Bm((0,0,0)),c
def run(side,h=1.0,E=2300.):
    o=make(side,side=='left'); leg,foot=o['leg'],o['foot']; b=np.array([100,72,-.5]); n=(70,127,162)
    a=vox(leg,b,n,h); f=vox(foot,b,n,h); X=np.stack(np.meshgrid(*[b[i]+(np.arange(n[i])+.5)*h for i in range(3)],indexing='ij'),-1)
    d=H0-(X[...,1]*sa+X[...,2]*ca)
    glue=~(a|f)&(d>1.2)&(d<DS-.5)                      # fills the 0.25 mm gap round the tongue where a cube touches both
    na=np.zeros(n,bool);nf=na.copy()
    for ax in(0,1):
        for s in(-1,1): na|=np.roll(a,s,ax); nf|=np.roll(f,s,ax)
    g=(a|f|(glue&na&nf))&~((np.abs(d)<.8)&f&~a)        # leave the shoulder open
    from scipy.ndimage import label
    l,k=label(g); g=l==np.bincount(l[l>0]).argmax()
    e=np.argwhere(g); nn=np.array(n)+1; K,S,c=ke(E,.35); off_=((c+1)/2).astype(int)
    id_=np.ravel_multi_index((e[:,None,:]+off_[None]).transpose(2,0,1),nn); u,inv=np.unique(id_,return_inverse=True); inv=inv.reshape(-1,8); P=np.array(np.unravel_index(u,nn)).T*h+b
    dof=(inv[:,:,None]*3+np.arange(3)).reshape(-1,24); N=len(u)*3
    A=sp.coo_matrix((np.tile((K*h).ravel(),len(e)),(np.repeat(dof,24,1).ravel(),np.tile(dof,(1,24)).ravel())),(N,N)).tocsr()
    free=np.ones(N,bool); free[np.repeat(P[:,2]>148,3)]=False; Af=A[free][:,free]; 
    import pyamg; Q=P-P.mean(0); Bn=np.zeros((N,6))
    for i in range(3): Bn[i::3,i]=1
    Bn[0::3,3]=-Q[:,1];Bn[1::3,3]=Q[:,0];Bn[1::3,4]=-Q[:,2];Bn[2::3,4]=Q[:,1];Bn[2::3,5]=-Q[:,0];Bn[0::3,5]=Q[:,2]
    M=pyamg.smoothed_aggregation_solver(Af.tobsr((3,3)),B=Bn[free],max_coarse=500).aspreconditioner()
    sole=(P[:,2]<=P[:,2].min()+.6); toes=sole&(P[:,1]<np.percentile(P[sole,1],35)); print(side,'elements',len(e),'sole',sole.sum(),toes.sum())
    ct=X[g]; dd=d[g]
    for nm,ld,at in(('standing, 60 N under the toes',(0,0,60),toes),('side push out, 30 N at the sole',(30,0,0),sole),('side push in, 30 N at the sole',(-30,0,0),sole),('drag back, 30 N at the sole',(0,30,0),sole)):
        F=np.zeros(N)
        for i in range(3): F[np.flatnonzero(at)*3+i]=ld[i]/at.sum()
        x,ok=cg(Af,F[free],rtol=1e-5,maxiter=6000,M=M); U=np.zeros(N);U[free]=x
        s=(U[dof]@(S/h).T); sx,sy,sz,xy,yz,zx=s.T; vm=np.sqrt(.5*((sx-sy)**2+(sy-sz)**2+(sz-sx)**2)+3*(xy**2+yz**2+zx**2)); away=ct[:,2]<146
        def top(v,k): 
            i=np.argsort(-np.where(k,v,-9))[:20]; return round(float(v[i].mean()),1),ct[i[0]].round().tolist()
        T=(dd>-1)&(dd<DS+1)
        print('  ',nm,'solved' if ok==0 else ok,'| moves',round(float(np.linalg.norm(U.reshape(-1,3),axis=1).max()),2),'mm | peak stress',top(vm,away),'| pull between layers',top(sz,away),'| in the joint',top(vm,T&away),top(sz,T&away),flush=True)
run(sys.argv[1])
