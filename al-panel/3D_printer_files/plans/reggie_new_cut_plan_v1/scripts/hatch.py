from pic import *
V=S2; b=V.bounds(); print('shield size x',round(b[0]),round(b[2]),'z',round(b[1]),round(b[3]),'area',V.area())
import itertools
def fit(w,h,g):
    s=V.offset(-g,mf.JoinType.Round) if g else V; best=None
    for x in np.arange(-12,8,1.):
        for z in np.arange(235,280,1.):
            r=mf.CrossSection.square((w,h),True).translate((x,z)); q=(r-s).area()
            if best is None or q<best[0]: best=(q,x,z)
    return best
for w,h in((62,50),(58,48.8),(50,44),(48.8,30)): print(w,h,'outside the shield outline by mm2:',[round(fit(w,h,g)[0]) for g in(0,3)],'at',fit(w,h,0)[1:])
# how far must the hatch grow evenly all round to pass the board
for g in range(0,16):
    if fit(62,50,-g+2)[0]<1: print('62 x 50 passes with 2 mm landing when the hatch is',g,'mm bigger all round'); break
