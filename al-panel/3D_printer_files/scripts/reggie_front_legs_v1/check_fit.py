from build import *
def vol(m): return round(m.volume(),1)
for side,rd in(('left',True),('right',False)):
    o=make(side,rd); n=np.array([0,sa,ca]); leg,foot=o['leg'],o['foot']
    parts={'arm':o['arm'].transform(o['fa']),'knee':o['knee'].transform(o['f_knee']),'ankle':o['ankle'].transform(o['f_ankle'])}
    if rd:
        parts['bezel']=o['bezel'].transform(o['fr']); parts['reader']=o['reader_dummy'].transform(o['fr'])
        nut=(cyl(15.5,-RD_WALL-4,-RD_WALL,96)-cyl(12.6,-30,0,96)).transform(o['fr']); parts['nut']=nut
        plug=MM.cube([9,8,9],True).translate((0,0,-17.5)).transform(o['fr']); parts['plug']=plug
    A_=dict(leg=leg,foot=foot,**parts); k=list(A_)
    print(side,o['info']); print(' clashes',[(a,b,vol(A_[a]^A_[b])) for i,a in enumerate(k) for b in k[i+1:] if (a,b)!=('reader','nut') and vol(A_[a]^A_[b])>0.5])
    grp=foot+sum((parts[x] for x in('bezel','reader','nut','plug')),MM()) if rd else foot
    print(' putting the foot on',[(s,vol(leg^grp.translate(tuple(-n*s)))) for s in(1,3,6,9,12,15,20)])
    if rd: # nut lowered in through the open top, then slid forward onto the thread
        axis=o['fr'][:,2]
        print(' nut in place, moving back along the reader line',[(s,vol(foot^nut.translate(tuple(-axis*s)))) for s in(0,2,4,8,12,14)])
        t=np.degrees(np.arcsin(axis@n)); best=None
        N0=nut.translate(tuple(-o['fr'][:,3]))
        for s0 in np.arange(10,27,2.):
            for tt in(0,t/2,t,t*1.3):
                N1=N0.translate(tuple(axis*6.2)).rotate((-tt,0,0)).translate(tuple(o['fr'][:,3]-axis*(s0+6.2)))
                v=max(vol(foot^N1.translate(tuple(n*u_))) for u_ in np.arange(0,34,3.)); best=min(best or (9e9,),(v,float(s0),round(float(tt),1)))
        print('  nut 31 across: tilted and lifted out through the open top, worst overlap',best)
    for nm in('leg','foot'):
        m=o[nm]; w=np.inf
        W=np.array(m.to_mesh64().vert_properties)[:,:3]; G=np.array(m.to_mesh64().tri_verts).astype(int); c=W[G].mean(1); nr=np.cross(W[G[:,1]]-W[G[:,0]],W[G[:,2]]-W[G[:,0]]); a=np.linalg.norm(nr,axis=1); ok=(a>.4)&(c[:,2]<151); c,nr=c[ok],nr[ok]/a[ok][:,None]
        rng=np.random.default_rng(1); idx=rng.choice(len(c),min(2500,len(c)),False); out=[]
        for i in idx:
            t=ray(W,G,c[i]-nr[i]*.01,-nr[i]); t=t[t>0]
            if len(t): out.append((round(float(t[0]),2),*c[i].round(0).tolist()))
        out.sort(); print(' thin',nm,out[:12],'under1.2:',sum(x[0]<1.2 for x in out),len(out))
