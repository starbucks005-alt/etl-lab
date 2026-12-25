"""The widest round thing that fits through the inside at each height, leg and foot together with screws and reader in place."""
import sys; from build import *; from export import screws; from skimage.draw import polygon2mask; from scipy.ndimage import distance_transform_edt as edt
for s in('left','right'):
    o=make(s,s=='left'); a=o['leg']+o['foot']+screws(o)
    if s=='left': a=a+o['reader_dummy'].transform(o['fr'])
    r=[]
    for z in np.arange(30,159,2.):
        g=np.zeros((400,600),bool); P=a.slice(z).to_polygons(); v=[p for p in P if np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])<-200]
        for p in v: g|=polygon2mask(g.shape,(p-[95,85])*4)
        for p in P:
            if np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])>0 and v and any(1 for q in v if q[:,0].min()<p[:,0].min() and q[:,0].max()>p[:,0].max() and q[:,1].min()<p[:,1].min() and q[:,1].max()>p[:,1].max()): g&=~polygon2mask(g.shape,(p-[95,85])*4)
        r.append((round(edt(g).max()/2,1),float(z)))
    print(s,'narrowest round way through: %.1f mm at height %.0f'%min(r),[x for x in r if x[1]>34][:16])
