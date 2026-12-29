import sys;ks=sys.argv[1:]
exec(open('band/build.py').read().split("if __name__=='__main__':")[0])
for k in ks:
    m=ld(pickle.load(open('band/w_%s.pkl'%k,'rb'))[0]);bad=[]
    for z in np.arange(-14.8,14.9,1.1):
        s=m.slice(float(z));base=len([p for p in s.decompose() if p.area()>1])
        for t in(1.2,1.6,2.,2.4):
            q=[p for p in s.offset(-t/2,J).decompose() if p.area()>.1]
            lost=(s-s.offset(-t/2,J).offset(t/2+.35,J))
            if len(q)!=base: bad.append((round(float(z),1),t,base,len(q),[np.round(p.bounds(),0).tolist() for p in sorted(q,key=lambda p:p.area())[:1]]));break
        th=[np.round(p.bounds(),1).tolist() for p in (s-s.offset(-.8,J).offset(1.2,J)).decompose() if p.area()>2.5]
        if th: bad.append(('thinner than 1.6 at',round(float(z),1),th[:3]))
    print(k,'height, wall where the count changes:',*bad,sep='\n    ')
