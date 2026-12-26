import pickle,numpy as np
exec(open('chest13_strap_draft.py').read().split('# ---- strap')[0].split("exec(")[0])
D=pickle.load(open('p13.pkl','rb'));chest=ld(D['chest']).transform(bk);strap=ld(D['strap']).transform(bk);strap=max((strap-chest).decompose(),key=lambda k:k.volume())
off=lambda c,d:c.offset(d,J,2.0,96);ex=lambda c,a,b:MA.extrude(c,b-a).translate((0,0,a));cy=lambda r,a,b,x=0,y=0,s=96:MA.cylinder(b-a,r,r,s).translate((x,y,a))
hexa=lambda af,a,b,x:MA.cylinder(b-a,af/3**.5,af/3**.5,6).translate((x,0,a))
def rayx(s,y,z):          # outermost skin along x
    c=chest.slice(float(z));b=[]
    for q in c.to_polygons():
        w=np.roll(q,-1,0);k=((q[:,1]-y)*(w[:,1]-y)<=0)&(q[:,1]!=w[:,1]);t=(y-q[k,1])/(w[k,1]-q[k,1]);b+=list(q[k,0]+t*(w[k,0]-q[k,0]))
    return (max if s>0 else min)(b)
arms=[];new=chest
for s in(1,-1):
    y0,z0,y1,z1=13.4,53.7,80.,47.
    sm=lambda y,z:np.median([rayx(s,y+a,z+b) for a in(0,3) for b in(-4,0,4)])
    a=np.array([sm(y0+1,z0),y0,z0]);b=np.array([sm(y1,z1),y1,z1]);d=b-a;L=np.linalg.norm(d);u=d/L;nn=np.array([s,0,-.17]);nn=nn-u*(nn@u);nn/=np.linalg.norm(nn);R=np.column_stack([u,np.cross(nn,u),nn,a])
    sil=CS.square((L,10.)).translate((0,-5));d2=CS.circle(17.,128).translate((L,0));S_=off(off(sil+d2,3),-3)^CS.square((200,99)).translate((0,-49))
    pts=np.array([(x,y) for x in np.arange(2,L+13,3) for y in np.arange(-12,13,3)])
    m=ex(S_,-16,2.6)+ex(d2,-16,3.6)+ex(off(d2,-.6),3.5,4.4)
    m=m-(cy(13.6,3.4,9)-cy(11.6,0,9)).translate((L,0,0))
    for x in(L,17.): m=m-cy(3.2,1.4 if x<L else 1.4,9,x)-cy(1.7,-20,20,x)
    for k in(29,L-25): m=m-(cy(2.4,1.8,9,k)-cy(1.6,0,9,k))
    boss=MA.batch_boolean([cy(6.6,-9.2,-.8,x) for x in(L,17.)],mf.OpType.Add)
    boss=boss.transform(R)
    # keep the boss under the skin: only on the inside of the fur
    cut=MA.batch_boolean([cy(1.7,-30,12,x) for x in(L,17.)]+[hexa(5.75,-30,-5.2,x) for x in(L,17.)],mf.OpType.Add).transform(R)
    boss=boss-ex(CS.square((200,99)).translate((-20,-49)),-.79,30).transform(R)
    raw=(m.transform(R)-(new+boss)).trim_by_plane((0,1,0),13.9)
    loc_=np.column_stack([R[:,:3].T,-(R[:,:3].T@a)]);pc=raw.decompose();out=max(pc,key=lambda k:k.transform(loc_).bounding_box()[5]);arms.append(out);print('  pieces: kept %.1f of'%out.volume(),[round(k.volume(),1) for k in pc][:8])
    new=(new+boss)-cut-(MA.batch_boolean([cy(4,-.8,20,x) for x in(L,17.)],mf.OpType.Add).transform(R)*1 if False else MA())
    print('side',s,'len',round(L,1),'a',a.round(1),'b',b.round(1),'cm3 %.2f'%(out.volume()/1000),'boss left',round((boss^new).volume()),'thickness range over skin',np.round(out.transform(np.column_stack([R[:,:3].T,-(R[:,:3].T@a)])).bounding_box(),1),'lost bits',round((m.transform(R)-(new+boss)).volume()-out.volume(),1))
new=max(new.decompose(),key=lambda k:k.volume())
print('chest',new.status(),round(new.volume()/1000,1),'pieces',len(new.decompose()),'arms on chest',[round((k^new).volume(),2) for k in arms],'arms on strap',[round((k^strap).volume(),2) for k in arms])
pickle.dump(dict(chest=gm(new),strap=gm(strap),armL=gm(arms[0]),armR=gm(arms[1]),shield=gm(ld(D['shield']).transform(bk))),open('set13.pkl','wb'))
for m,nm in zip(arms,'LR'): print(nm,'sits off the fur: volume over skin only',round(m.volume()/1000,2))
