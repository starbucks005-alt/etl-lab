"""A clean, slightly smoothed copy of the body for the strength test only."""
from dog import *; from matplotlib.path import Path; from skimage.measure import marching_cubes; from scipy.ndimage import gaussian_filter
def clean(b,h=1.6):
    x0,y0,z0,x1,y1,z1=b.bounding_box(); lo=np.array([x0-3,y0-3,-3]); N=np.ceil((np.array([x1+3,y1+3,z1+3])-lo)/h).astype(int); xs=lo[0]+h*np.arange(N[0]); ys=lo[1]+h*np.arange(N[1]); XY=np.stack(np.meshgrid(xs,ys,indexing='ij'),-1).reshape(-1,2); G=np.zeros(N,np.float32)
    for k in range(N[2]):
        z=lo[2]+h*k
        if z<0: continue
        q=np.zeros(len(XY),bool)
        for p in b.slice(z).to_polygons(): q^=Path(p).contains_points(XY)
        G[:,:,k]=q.reshape(N[0],N[1])
    V,F,_,_=marching_cubes(gaussian_filter(G,.8),.5); V=V*h+lo; m=M_(V.astype(float),F[:,::-1]); m=m if m.volume()>0 else M_(V.astype(float),F); m=m.simplify(.35); m=m.trim_by_plane((0,0,1),.3).translate((0,0,-.3)); return max(m.decompose(),key=lambda q:q.volume())
if __name__=='__main__':
    m=clean(M_(*arr(make()['body']))); print(m.status(),m.num_tri(),m.volume()/1000,m.bounding_box()); V,F=arr(m); np.savez('bodyclean.npz',V=V,F=F)
