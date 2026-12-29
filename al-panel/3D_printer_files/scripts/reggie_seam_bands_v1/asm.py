import sys;sys.argv=['x']
exec(open('band/build.py').read().split("if __name__")[0])
O={k:ld(p) for k,p in pickle.load(open('band/out.pkl','rb')).items()};JT={k:(ld(a),ld(b)) for k,(a,b) in pickle.load(open('band/joint.pkl','rb')).items()}
inv=np.array([[1,0,0,0],[0,0,1,PL],[0,-1,0,0.]])        # leg joint axes back to the body
W={'front':F,'middle':A,'rear':R,'J1':O['J1'].translate((0,0,166.8)),'B1':O['B1'].translate((0,0,166.8)),'J2':O['J2'],'B2':O['B2']}
for k in JT: W['leg_'+k]=JT[k][0].transform(inv);W['ring_'+k]=O['ring_'+k].transform(inv)
for k in('RL','RR'): W['B_'+k]=O['B_'+k].transform(inv)
S=pickle.load(open('set16.pkl','rb'));sh=np.array(F.bounding_box())[3:]-np.array(ld(S['chest']).bounding_box())[3:]
for n in('strap','armL','armR','shield'): W[n]=ld(S[n]).translate(sh)
if __name__=='__main__':
    from itertools import combinations
    new=[k for k in W if k[:2] in('J1','J2','B1','B2','B_','ri')]
    print('anything touching anything (mm3):')
    for a in new:
        for b in W:
            if a!=b and not(b in new and new.index(b)<new.index(a)):
                v=(W[a]^W[b]).volume()
                if v>.05: q=(W[a]^W[b]).bounding_box();print(' ',a,b,round(v,1),np.round(q,1).tolist())
    # screws: what each one goes through, read along its line
    import trimesh
    tm=lambda m:trimesh.Trimesh(*gm(m),process=False)
    exec(open('band/build.py').read().split("z=4.2\n")[1].split("out['B1']")[0].strip() if 0 else 'z=4.2')
    sc=lambda g,th:[(g-6,z),(g-6,-z),(g+6,z),(g+6,-z)]+[(t,z if i%2 else -z) for i,t in enumerate(th)]
    As=A.translate((0,0,-166.8));Fs=F.translate((0,0,-166.8))
    J_={'B1':(As,Fs,'J1',sc(270,[325,20,60,120,160,215]),None,9.6),'B2':(R,A,'J2',sc(270,[325,20,60,120,160,215]),None,9.6)}
    for k,g in(('RL',180),('RR',0)): J_['B_'+k]=(*JT[k],'ring_'+k,[(g-9,z),(g-9,-z),(g+9,z),(g+9,-z)]+[(g+90,z),(g+180,-z),(g+270,z)],1,8.8)
    for k,(lo,hi,rg,sc_,nr,wl) in J_.items():
        b=O[k];s=b.slice(0.);P=[p for p in s.offset(3,J).to_polygons()];bb=s.bounds();c=np.array([(bb[0]+bb[2])/2,(bb[1]+bb[3])/2]);o=[]
        near=outer(lo,-3) if nr is None else outer(lo,-3)
        for t,zz in sc_:
            m=lo if zz<0 else hi;ol=outer(m,zz,near);q0,_=ray(ol,c,np.radians(t));a1,_=ray(ol,c,np.radians(t-2.5));a2,_=ray(ol,c,np.radians(t+2.5));e=a2-a1;n=np.array([e[1],-e[0]])/np.linalg.norm(e)
            def seg(M_):
                r=CS([np.array([q0+n*14+.05*np.array([-n[1],n[0]]),q0-n*14+.05*np.array([-n[1],n[0]]),q0-n*14-.05*np.array([-n[1],n[0]]),q0+n*14-.05*np.array([-n[1],n[0]])])])
                r=r if r.area()>0 else CS([r_[::-1] for r_ in [np.array([q0+n*14+.05*np.array([-n[1],n[0]]),q0-n*14+.05*np.array([-n[1],n[0]]),q0-n*14-.05*np.array([-n[1],n[0]]),q0+n*14-.05*np.array([-n[1],n[0]])])]])
                L=[]
                for g_ in (r^M_.slice(float(zz))).decompose():
                    u=np.vstack(g_.to_polygons());d=(u-q0)@n
                    if d.max()-d.min()>.15: L.append((round(float(d.max()),1),round(float(d.min()),1)))
                return sorted(L,reverse=True)
            w=seg(m);r_=seg(O[rg]);o.append((t%360,zz,'wall',[x for x in w if x[0]>-9][:3],'ring',r_[:1],'head to ring back',round(BG+BT-.35-r_[0][1],1) if r_ else None))
        print(k);[print('   ',*x) for x in o]
