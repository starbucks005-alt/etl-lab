import sys; from build import *; from ov_dens import dens; from thick import area
for s in('left','right'):
    o=make(s,s=='left'); r=[]
    for z in np.arange(134.5,160,.5):
        P=[np.array(p) for p in o['metal'].slice(z).to_polygons()]; P=[p for p in P if area(p)>1 and p[:,0].mean()>145 and p[:,1].mean()>138]
        if not P: continue
        h=CS(list(o['fur'].slice(z).to_polygons())).hull().to_polygons()[0]; q=dens(P[0],.2); from matplotlib.path import Path
        ins=Path(h).contains_points(q); d=cKDTree(dens(np.array(h),.1)).query(q)[0]; r.append((z,round(d[ins].max(),1) if ins.any() else 0,round(d[~ins].max(),1)))
    a=np.array(r); print(s,'disc/stub sunk below the leg surface around it: least of any height %.1f, middle %.1f, most %.1f; stands out most %.1f'%(a[:,1].min(),np.median(a[:,1]),a[:,1].max(),a[:,2].max())); print([(float(x),float(y)) for x,y,_ in r[::4]],r[-1],r[0])
