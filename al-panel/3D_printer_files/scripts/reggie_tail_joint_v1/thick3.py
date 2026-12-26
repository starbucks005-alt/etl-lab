# true thickness in every direction: which parts of a piece cannot hold a ball of a given size
import sys,numpy as np
from tpack import *
from scipy.ndimage import distance_transform_edt as edt,label,find_objects
def vox(q,h):
    b=np.array(q.bounding_box());lo=b[:3]-4*h;n=np.ceil((b[3:]-b[:3])/h).astype(int)+8;g=np.zeros(n,bool)
    for k in range(n[2]):
        for p in sorted(q.slice(float(lo[2]+(k+.5)*h)).to_polygons(),key=lambda p:-abs(ar(p))): g[:,:,k]^=polygon2mask(n[:2],(p-lo[:2])/h-.5)
    return g,lo
from skimage.draw import polygon2mask
ar=lambda q:.5*(np.dot(q[:,0],np.roll(q[:,1],-1))-np.dot(q[:,1],np.roll(q[:,0],-1)))
if __name__=='__main__':
    k=sys.argv[1];h=.25;q=L[k];g,lo=vox(q,h);d=edt(g)*h;o0=np.array(q.bounding_box()[:3]);s=[f'{k} voxel cm3 {g.sum()*h**3/1000:.1f}']
    for t in(1.6,2.0):
        core=d>=t/2;op=edt(~core)*h<=t/2+h*.9;thin=g&~op;l,n=label(thin,np.ones((3,3,3)));sz=np.bincount(l.ravel())*h**3;sz[0]=0
        s.append(f'  cannot hold a {t} mm ball: {sz.sum():.0f} mm3 in {n} spots')
        F=find_objects(l)
        for i in np.argsort(-sz)[:6]:
            if sz[i]>1.5: s.append('     %.1f mm3 at '%sz[i]+str([(round(float(a.start*h+c-e),1),round(float(a.stop*h+c-e),1)) for a,c,e in zip(F[i-1],lo,o0)]))
    print('\n'.join(s))
