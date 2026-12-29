exec(open('band/check.py').read().split("print('INSIDE")[0])
FR_=pickle.load(open('band/frames.pkl','rb'))
for k,rg in(('B1','J1'),('B2','J2'),('B_RL','ring_RL'),('B_RR','ring_RR')):
    o=[]
    for f in FR_[k]:
        i=np.linalg.inv(np.vstack([f,[0,0,0,1]]))[:3];q=O[rg].transform(i)^cyl(1.2,-24,2,24);b=q.bounding_box();bt=None
        if q.volume()<.1: o.append('MISSES RING');continue
        o.append((round(-b[5]-.4,1),round(-b[2]-.4,1)))
    print(k,'under the head to the ring: from, to',o)
