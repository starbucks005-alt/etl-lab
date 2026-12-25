import numpy as np; from scipy.ndimage import gaussian_filter; from skimage.measure import marching_cubes; from scipy.spatial import cKDTree; from ren import render
z=np.load('reggie_planning_grid_2mm.npz'); A=z['A'].transpose(2,1,0); C=z['C'].transpose(2,1,0); LO=z['lo']; H=2.
RGB=np.array([(38,37,41),(196,148,108),(112,72,48),(196,108,66)])
i=np.argwhere(C>=0); T=cKDTree(LO+(i+.5)*H); K=C[tuple(i.T)]
def mesh(G,s=.7):
    B=np.pad(G.astype(np.float32),2); v,f,_,_=marching_cubes(gaussian_filter(B,s) if s else B,.5); return v*H+LO-1.5*H,f[:,::-1]
def col(v,f): return RGB[K[T.query(v[f].mean(1))[1]]]
