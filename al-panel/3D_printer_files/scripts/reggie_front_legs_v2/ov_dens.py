import numpy as np
def dens(p,s=.3):
    p=np.asarray(p,float); q=np.roll(p,-1,0); return np.vstack([a+(b-a)*np.arange(0,1,s/max(np.linalg.norm(b-a),s))[:,None] for a,b in zip(p,q)])
