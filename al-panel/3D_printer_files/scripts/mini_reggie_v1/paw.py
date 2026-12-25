from checks import *
b=G['body']
for x,y,h in FEET:
    r=[]
    for z in np.arange(.5,h+2,1.0):
        s=b.slice(float(z)); best=0
        for R in np.arange(1.3,9,.1):
            c=CS.circle(R,48).translate((x,y))-CS.circle(1.75,32).translate((x,y))
            if (c-s).area()>.02: break
            best=R
        r.append((round(float(z),1),round(best-1.25,1)))
    print('paw',x,y,'wall round pilot by height',r)
c=cyl(3.9,-6,2).translate((*WIRE,0))
for k in('lid','box','body'):
    m=c^G[k]
    if m.volume()>1e-3: print(k,round(m.volume(),2),m.bounding_box())
c=cyl(4.1,-7,4).translate((*WIRE,0)); print('WIRE',WIRE)
