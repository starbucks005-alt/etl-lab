from build import *
o=make('left',True); foot=o['foot']; n=np.array([0,sa,ca]); ax=o['fr'][:,2]; pc=o['fr'][:,3]
for od in(30,31,32,33,34):
    best=(9e9,)
    ring=(cyl(od/2,-2,2,64)-cyl(12.6,-9,9,64)).transform(np.column_stack([o['fr'][:,:3],[0,0,0]]))
    for dx in(-3,-1.7,0):
      for tt in(0,10,17,24):
        for s0 in np.arange(10,26,2.):
            N=ring.rotate((-tt,0,0)).translate(tuple(pc-ax*s0+np.array([dx,0,0])))
            v=0
            for u in np.arange(0,36,3.):
                v=max(v,(foot^N.translate(tuple(n*u))).volume())
                if v>=best[0]: break
            if v<best[0]: best=(round(v,1),dx,tt,s0)
            N=ring.rotate((tt,0,0)).translate(tuple(pc-ax*s0+np.array([dx,0,0]))); v=0
            for u in np.arange(0,36,3.):
                v=max(v,(foot^N.translate(tuple(n*u))).volume())
                if v>=best[0]: break
            if v<best[0]: best=(round(v,1),dx,-tt,s0)
    print(od,best)
