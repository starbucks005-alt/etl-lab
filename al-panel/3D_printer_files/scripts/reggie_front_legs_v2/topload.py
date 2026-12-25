"""Same pushes on the old top and the new top. 0.6 mm cubes, solid PLA, the leg held 35 mm below its top edge. Cases: 1 original, 2 new with the metal taken out completely, 3 new with metal."""
import sys; sys.argv=[sys.argv[0],sys.argv[1]]; side=sys.argv[1]
src=open('strength.py').read().rsplit('run(sys.argv[1])',1)[0]; exec(src)
from scipy.ndimage import label
def go(m,nm,h=.6,E=2300.,lo=125.):
    b=np.array([98,118,lo]); n=(108,136,59); g=vox(m,b,n,h); l,k=label(g); bot=np.unique(l[:,:,0]); keep=max((q for q in bot if q),key=lambda q:(l==q).sum()); lost=(g&(l!=keep)).sum()*h**3; g=l==keep
    e=np.argwhere(g); nn=np.array(n)+1; K,S,c=ke(E,.35); of=((c+1)/2).astype(int); id_=np.ravel_multi_index((e[:,None,:]+of[None]).transpose(2,0,1),nn); u,inv=np.unique(id_,return_inverse=True); inv=inv.reshape(-1,8); P=np.array(np.unravel_index(u,nn)).T*h+b
    dof=(inv[:,:,None]*3+np.arange(3)).reshape(-1,24); N=len(u)*3; A=sp.coo_matrix((np.tile((K*h).ravel(),len(e)),(np.repeat(dof,24,1).ravel(),np.tile(dof,(1,24)).ravel())),(N,N)).tocsr()
    free=np.ones(N,bool); free[np.repeat(P[:,2]<lo+.01,3)]=False; Af=A[free][:,free]; import pyamg; Q=P-P.mean(0); Bn=np.zeros((N,6))
    for i in range(3): Bn[i::3,i]=1
    Bn[0::3,3]=-Q[:,1];Bn[1::3,3]=Q[:,0];Bn[1::3,4]=-Q[:,2];Bn[2::3,4]=Q[:,1];Bn[2::3,5]=-Q[:,0];Bn[0::3,5]=Q[:,2]
    Mx=pyamg.smoothed_aggregation_solver(Af.tobsr((3,3)),B=Bn[free],max_coarse=500).aspreconditioner(); X=b+(e+.5)*h
    top=P[:,2]>157.0; cx,cy=130.9,158.9; an=np.degrees(np.arctan2(P[:,1]-cy,P[:,0]-cx))
    for ln,F0,sel in(('30 N sideways on the whole edge',(30,0,0),top),('20 N pushed in on a thumb width of the outer edge',(-20,0,0),top&(np.abs(an)<10)),('20 N pushed in on the inner side edge',(20,0,0),top&(np.abs(an)>170)),('20 N pulled up on a thumb width of the front edge',(0,0,20),top&(np.abs(an+90)<10))):
        F=np.zeros(N); 
        for i in range(3): F[np.flatnonzero(sel)*3+i]=F0[i]/sel.sum()
        x,ok=cg(Af,F[free],rtol=1e-5,maxiter=4000,M=Mx); U=np.zeros(N);U[free]=x; s=(U[dof]@(S/h).T); sx,sy,sz,xy,yz,zx=s.T; vm=np.sqrt(.5*((sx-sy)**2+(sy-sz)**2+(sz-sx)**2)+3*(xy**2+yz**2+zx**2)); w=X[:,2]>lo+5
        t=lambda v:round(float(np.sort(v[w])[-30:].mean()),1); print(side,nm,'|',ln,'' if ok==0 else 'NOT SOLVED','| peak',t(vm),'MPa | between layers',t(sz),'| moves',round(float(np.linalg.norm(U.reshape(-1,3),axis=1).max()),2),'mm',flush=True)
    print(side,nm,'loose bits in the file near the top',round(lost,1),'mm3')
o=make(side,side=='left')
for m,nm in((o['M'],'1 original'),(o['fur'],'2 new, fur colors only'),(o['leg'],'3 new with metal')): go(m,nm)
