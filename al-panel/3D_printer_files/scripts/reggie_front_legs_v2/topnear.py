"""Wall near the top as the shortest straight way from the inside face to the outside face (no rays, so tiny corners do not fool it)."""
import sys; from build import *; from ov_dens import dens; from thick import area
s=sys.argv[1]; o=make(s,s=='left')
def w(m,z):
    P=[np.array(p) for p in m.slice(z).to_polygons()]; P=[p for p in P if abs(area(p))>.5]; big=max(P,key=lambda p:abs(area(p))); pos=[p for p in P if area(p)>0]; hol=[p for p in P if area(p)<-900]
    if not hol or abs(area(big))<2300: return 'ring broken open, %d separate pieces'%len(pos)
    d=cKDTree(dens(big,.1)).query(dens(hol[0],.3))[0]; return 'least %.2f middle %.2f%s'%(d.min(),np.median(d),'' if len(pos)==1 else ', %d pieces'%len(pos))
for t in(.1,.5,1,2,3,4,5,6,7,8,9,10,12,14,16,18,20,24,28): print(s,'%4.1f mm down'%t,'| original:',w(o['M'],160.05-t),'| fur colors only:',w(o['fur'],160.05-t),'| with metal:',w(o['leg'],160.05-t))
print({k:v for k,v in o['info'].items()})
