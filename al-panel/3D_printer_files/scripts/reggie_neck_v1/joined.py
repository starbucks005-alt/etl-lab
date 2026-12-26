# which faces belong to the same surface, with numpy only (no scipy on the print computer)
import numpy as np
class sp:
    @staticmethod
    def coo_matrix(a,shape=None): return a[1],shape[0]
class gr:
    @staticmethod
    def connected_components(m,directed=False):
        (a,b),n=m;l=np.arange(n)
        while True:
            x,y=l[a],l[b];lo=np.minimum(x,y);k=l.copy();np.minimum.at(k,x,lo);np.minimum.at(k,y,lo)
            while True:
                j=k[k]
                if (j==k).all(): break
                k=j
            if (k==l).all(): break
            l=k
        u,i=np.unique(l,return_inverse=True);return len(u),i.ravel()
