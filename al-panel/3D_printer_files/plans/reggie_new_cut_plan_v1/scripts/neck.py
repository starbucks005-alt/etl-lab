import pickle; from plan import *
P=pickle.load(open('pieces.pkl','rb')); V,F=P['head']; m=MM(mf.Mesh64(V,F.astype(np.uint64))); a=V[F]; vv=np.einsum('ij,ij->i',a[:,0],np.cross(a[:,1],a[:,2]))/6; c=(a.sum(1)/4*vv[:,None]).sum(0)/vv.sum(); print('head part %.0f cm3, balance point'%(m.volume()/1000),c.round())
for M in(.55,.75,.95):
    for nm,N,o in(('tilted like the collar',np.array([0,-.669,.743]),np.array([-1,-166,398.])),('straight up',np.array([0,0,1.]),np.array([-1,-150,398.]))):
        r=c-o; off=r-N*(r@N); T=M*9.81*np.linalg.norm(off)*np.hypot(N[0],N[1])/1000; print('head %.2f kg, neck %s: %.0f mm off the turning line, holding turned 90 deg needs %.2f N m = %.1f kg cm; tipping load on the ring %.2f N m'%(M,nm,np.linalg.norm(off),T,T*10.2,M*9.81*np.hypot(*(c-o)[:2])/1000))
# legs with only a 3 mm shell counted
from scipy.ndimage import distance_transform_edt as e2
from skimage.draw import polygon2mask
y=LO[1]+(np.arange(A.shape[1])+.5)*H; x=LO[0]+(np.arange(A.shape[0])+.5)*H
for n,(xp,q) in LEG.items():
    w=(0,)
    for z in range(56,186,4):
        s=A[:,:,int((z-LO[2])/H)].copy(); s&=((x>xp) if xp>0 else (x<xp))[:,None]&polygon2mask(A.shape[1:],(np.array(q)-LO[1:])/H-.5)[:,int((z-LO[2])/H)][None]; s=np.kron(s,np.ones((4,4)))>0; s&=e2(s)*.5<=3; g=np.argwhere(s)*.5; I=((g-g.mean(0))**2).sum(0)*.25; cc=np.abs(g-g.mean(0)).max(0); w=max(w,(30*z/(I[0]/cc[0]),z,len(g)*.25))
    print(n,'3 mm shell alone, 30 N sideways at the sole: worst %.2f MPa at %d mm up, %d mm2'%w)
