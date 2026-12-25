import numpy as np,manifold3d as mf,heapq; from scipy.ndimage import distance_transform_edt as edt; from dog import pocket,fr,arr
d=dict(np.load('skin.npz')); V,F=d['V'],d['F']; M=mf.Manifold(mf.Mesh64(V,F.astype(np.uint64)))
n=np.array([.112,-.657,.745]); n/=np.linalg.norm(n); c=np.array([4.1,-58.6,126.0]); ex=np.cross((0,1,0),n); ex=np.array([1.,0,0])-n*n[0]; ex/=np.linalg.norm(ex); e2=np.cross(n,ex); o=c+4.0*n-1.5*ex-3.0*e2; FN=fr(o,e2,np.cross(n,e2),n); np.save('FN.npy',FN); print(FN.round(3))
h=.8; lo=np.array([-42,-80,0.]); hi=np.array([46,80,135.]); N=np.ceil((hi-lo)/h).astype(int); G=np.zeros(N,bool)
from matplotlib.path import Path
xs=lo[0]+h*(np.arange(N[0])+.5); ys=lo[1]+h*(np.arange(N[1])+.5); XY=np.stack(np.meshgrid(xs,ys,indexing='ij'),-1).reshape(-1,2)
for k in range(N[2]):
    q=np.zeros(len(XY),bool)
    for p in M.slice(lo[2]+h*(k+.5)).to_polygons(): q^=Path(p).contains_points(XY)
    G[:,:,k]=q.reshape(N[0],N[1])
D=edt(G)*h; np.save('D.npy',D); print('solid',G.sum()*h**3/1000)
bot=FN[:,:3]@np.array([5.5,0,-7.8-22.7-3])+FN[:,3]; print('pocket bottom',bot.round(1)); s=tuple(((bot-lo)/h).astype(int))
for sx in(-1,1):
    for back in (1,0):
        tgt=[]; 
        dist={s:0}; pre={}; H=[(0,s)]; end=None; 
        while H:
            q,a=heapq.heappop(H)
            if q>dist[a]: continue
            p=lo+h*(np.array(a)+.5)
            if a[2]==3 and np.sign(p[0])==sx and (p[1]>0)==bool(back): end=a; break
            for dx in(-1,0,1):
                for dy in(-1,0,1):
                    for dz in(-1,0,1):
                        b=(a[0]+dx,a[1]+dy,a[2]+dz)
                        if min(b)<0 or any(b[i]>=N[i] for i in range(3)) or D[b]<2: continue
                        w=q+np.sqrt(dx*dx+dy*dy+dz*dz)*(1+400/D[b]**3+ (20 if D[b]<5.5 else 0))
                        if w<dist.get(b,1e9): dist[b]=w; pre[b]=a; heapq.heappush(H,(w,b))
        if end is None: print(sx,back,'none'); continue
        P=[end]
        while P[-1]!=s: P.append(pre[P[-1]])
        P=np.array(P[::-1]); w=lo+h*(P+.5); r=np.array([D[tuple(x)] for x in P]); np.save(f'w{sx}{back}.npy',w); print('side',sx,'back' if back else 'front','tightest',r.min().round(1),'at',w[r.argmin()].round(1)); print([(*x.round(0).astype(int).tolist(),float(y.round(1))) for x,y in zip(w[::5],r[::5])])
