import sys;sys.path.insert(0,"/tmp/claude-0/s/628702859433/scratchpad")
# Reggie: the two copper shoulder arms (for looks), each on two M3 screws, curved over the shoulder, meeting the stub on the front leg
import pickle,numpy as np,time
exec(open('parts13.py').read().split('# ---- strap')[0].split("exec(")[0]);t0=time.time()
D=pickle.load(open('p13b.pkl','rb'));chest=ld(D['chest']).transform(bk);strap=ld(D['strap']).transform(bk);shield=ld(D['shield']).transform(bk)
off=lambda c,d:c.offset(d,J,2.0,96);ex=lambda c,a,b:MA.extrude(c,b-a).translate((0,0,a));cy=lambda r,a,b,x=0,y=0,s=96:MA.cylinder(b-a,r,r,s).translate((x,y,a))
SL={}
def sk(s,y,z):
    k=round(float(z),2)
    if k not in SL: SL[k]=chest.slice(k).to_polygons()
    b=[]
    for q in SL[k]:
        w=np.roll(q,-1,0);j=((q[:,1]-y)*(w[:,1]-y)<=0)&(q[:,1]!=w[:,1]);t=(y-q[j,1])/(w[j,1]-q[j,1]);b+=list(q[j,0]+t*(w[j,0]-q[j,0]))
    return max(s*v for v in b)            # outward distance along his side
Y0,Z0,Y1,Z1=13.9,53.7,108.,50.5;Y2=33.
END={1:161.0+84.18,-1:-(270-163.2-84.30)}       # outer face of the copper stub at the very top of front legs v4
zc=lambda y:Z0+(Z1-Z0)*(y-Y0)/(Y1-Y0)
arms=[];new=chest
for s in(1,-1):
    # disc: lies on the shoulder
    P=np.array([(sk(s,Y1+a,Z1+b),Y1+a,Z1+b) for a in range(-16,17,4) for b in range(-16,17,4) if a*a+b*b<=290])
    q,*_=np.linalg.lstsq(np.column_stack([P[:,1]-Y1,P[:,2]-Z1,np.ones(len(P))]),P[:,0],rcond=None);res=P[:,0]-(q[0]*(P[:,1]-Y1)+q[1]*(P[:,2]-Z1)+q[2])
    nd=np.array([1,-q[0],-q[1]]);nd/=np.linalg.norm(nd);lev=q[2]+(res.max()-1.3)*nd[0]      # base plane height at the middle
    face=lambda y,z:lev+q[0]*(y-Y1)+q[1]*(z-Z1)+2.6/nd[0]                                     # face of the arm on the disc's plane
    ys=np.arange(Y0-2,Y1+.1,2.);need=np.array([max(sk(s,max(y,13.5),zc(y)+b) for b in(-5,-2.5,0,2.5,5))+2.4 for y in ys]);E_=END[s]
    need[ys<Y0+3]=E_;need[ys>=Y1-18]=[face(y,zc(y)) for y in ys[ys>=Y1-18]]
    # lowest smooth curve over the needed heights
    f=need.copy()
    for _ in range(6000):
        g=f.copy();g[1:-1]=(f[:-2]+f[2:])/2;f=np.maximum(g,need);f[ys<Y0+3]=E_;f[ys>=Y1-18]=need[ys>=Y1-18]
    for _ in range(6): g=f.copy();g[2:-2]=(f[1:-3]+2*f[2:-2]+f[3:-1])/4;f=g;f[ys<Y0+3]=E_
    fx=lambda y:np.interp(y,ys,f)
    def st(y):
        t=np.array([(fx(y+1.5)-fx(y-1.5))/3 if Y0<y<Y1-3 else (q[0] if y>Y0+5 else 0.),1,(Z1-Z0)/(Y1-Y0)]);t/=np.linalg.norm(t);n=np.array([1,0,0])-t*t[0];n/=np.linalg.norm(n);b=np.cross(t,n);p=np.array([fx(y),y,zc(y)]);return p,t,n,b
    SEC=[(-5,-16),(5,-16),(5,-.8),(4.2,0),(-4.2,0),(-5,-.8)]
    def ring_(y): p,t,n,b=st(y);return np.array([p+b*u+n*h for u,h in SEC])
    g_=list(np.arange(Y0-1.9,Y1,2.))+[Y1];rs=[ring_(y) for y in g_];arm=MA.batch_boolean([MA.hull_points(np.vstack([rs[i],rs[i+1]])) for i in range(len(rs)-1)],mf.OpType.Add)
    u=np.array([q[0],1,0.]);u=u-nd*(u@nd);u/=np.linalg.norm(u);Rd=np.column_stack([u,np.cross(nd,u),nd,np.array([lev,Y1,Z1])])
    d2=CS.circle(17.,128);disc=ex(d2,-16,3.0)+ex(off(d2,-.6),2.9,3.6)+ex(off(d2,-1.2),3.5,4.2)
    disc=disc-(cy(13.6,3.4,9)-cy(11.4,0,9))
    for k in range(6): a=k*np.pi/3+.5;disc=disc-cy(1.,3.3,9,7.4*np.cos(a),7.4*np.sin(a),24)
    p,t,n,b=st(Y2);R2=np.column_stack([t,np.cross(n,t),n,p-2.6*n])
    m=arm+disc.transform(Rd);fr=(Rd,R2);dummy=[]
    m=m-MA.batch_boolean([cy(3.3,1.0,12).transform(R) for R in fr]+[cy(1.7,-30,12).transform(R) for R in fr],mf.OpType.Add)
    for y in(56,78): p,t,n,b=st(y);m=m+(MA.sphere(2.6,40).scale((1,1,.55)).translate((0,0,-.3))).transform(np.column_stack([t,np.cross(n,t),n,p]))
    # back to real sides
    fl=lambda k:k if s>0 else k.mirror((1,0,0))
    # screw seats inside the wall: material behind the skin, nut pocket open to the inside
    boss=[];cut=[]
    for R,nf in zip(fr,(-5.2,-10.0)):
        o=np.asarray(R)[:,3];nn=np.asarray(R)[:,2]
        skd=min(((np.array([sk(s,o[1]+a,o[2]+c),o[1]+a,o[2]+c])-o)@nn) for a in(-5,0,5) for c in(-5,0,5))   # lowest skin round the screw
        top=skd-.5;bot=nf-2.6;boss.append(cy(6.6,bot,top).transform(R));cut+=[cy(1.7,-30,12).transform(R),MA.cylinder(20,5.75/3**.5,5.75/3**.5,6).translate((0,0,-20+nf)).transform(R)]
        print('  screw: head seat 1.0, skin at',round(skd,1),'nut face',nf,'grip',1-nf,'material between skin and nut',round(skd-nf,1),' boss to',round(bot,1))
    boss=fl(MA.batch_boolean(boss,mf.OpType.Add));cut=fl(MA.batch_boolean(cut,mf.OpType.Add));m=fl(m)
    raw=(m-(new+boss)).trim_by_plane((0,1,0),Y0)
    pc=sorted(raw.decompose(),key=lambda k:-k.volume());o=np.array([lev*s,Y1,Z1]);A=max(pc[:6],key=lambda k:max(s*k.bounding_box()[0],s*k.bounding_box()[3]));arms.append(A);new=(new+boss)-cut
    print('side',s,'cm3 %.2f'%(A.volume()/1000),'others',[round(k.volume(),1) for k in pc[1:6]],'face',[(int(y),round(fx(y)-max(sk(s,y,zc(y)+b) for b in(-5,0,5)),1)) for y in range(16,108,10)],'disc edge over skin %.1f..%.1f'%(3.6+1.3-res.max()+(-(res-res.max())).min()-1.3+res.max()-0,3.6+(res.max()-1.3)-res.min()),'tilt',np.degrees(np.arccos(nd[0])).round(1))
new=max(new.decompose(),key=lambda k:k.volume())
print('chest',new.status(),round(new.volume()/1000,1),'pieces',len(new.decompose()),'arms on chest',[round((k^new).volume(),2) for k in arms],'on strap',[round((k^strap).volume(),2) for k in arms],'box',[np.round(k.bounding_box(),1).tolist() for k in arms],round(time.time()-t0))
pickle.dump(dict(chest=gm(new),strap=gm(strap),armL=gm(arms[0]),armR=gm(arms[1]),shield=gm(shield)),open('set14.pkl','wb'))
