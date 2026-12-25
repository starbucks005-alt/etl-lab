"""Mini Reggie's talking base: box, end panels, door, coin lock, shelf, turf lid, bowl, reader holder, boxed pizza dinner.
All ideas and decisions are Dr. O's. mm. x across (door side is plus), y nose to tail, z up. The lid's flat pads are z = 0, where his paws stand."""
import numpy as np, manifold3d as mf
from dog import M,CS,U,box,cyl,arr,skin,M_,FEET
X=63.5; Y0,Y1=-142.0,111.5; ZB,ZF,ZT=-76.0,-72.0,-5.0; W=3.0; YA,YB=Y0+W,Y1-W      # outside, floor, top of the walls; the end panels are 3 thick
P1=(-82.0,-79.5); P2=(55.5,58.0); DUCT=(-50.5,-48.5); XI=X-W                          # walls each side of the cabinet, wire duct behind it
BOWL=(0.0,-109.5); BX,BZ=22.5,-39.0; BR=29.0; BL=48.8                                  # round board lies on its side, speaker to the tail end
LIDS=[(56.5,-135),(-56.5,-135),(56.5,104.5),(-56.5,104.5),(56.5,-86),(-44,-86),(56.5,62),(-44,62)]
PANZ=(-24.0,-66.0); WIRE=(-24.0,67.6); BSCR=[(BOWL[0]+23.7*np.cos(a),BOWL[1]+23.7*np.sin(a)) for a in np.radians((0,120,240))]
PIV=(X-3.0,-76.0); DY=(-79.0,55.0); DZ=(ZF+.5,ZT-.5); LK=(47.0,-38.0)
SHZ=-50.6; SHX=52.5; USB=(84.0,-50.0)
WAV=(-22.0,-40.5,-59.0); LAM=126.75
yz=lambda s,x0,x1: s.extrude(x1-x0).transform(np.array([[0,0,1.,x0],[1,0,0,0],[0,1,0,0]]))   # flat shape in (y, z), made thick along x
xz=lambda s,y0,y1: s.extrude(y1-y0).transform(np.array([[1.,0,0,0],[0,0,-1,y1],[0,1,0,0]]))   # flat shape in (x, z), made thick along y
def poly(P): 
    P=np.array(P,float); a=(P[:,0]*np.roll(P[:,1],-1)-P[:,1]*np.roll(P[:,0],-1)).sum(); return CS([P if a>0 else P[::-1]])
def wave(s0,s1,k,ph=0,band=5.0,amp=6.0):
    s=np.linspace(s0,s1,120); z=WAV[k]+amp*np.sin(2*np.pi*(s-Y0)/LAM+np.radians(35)*k+ph); dz=amp*2*np.pi/LAM*np.cos(2*np.pi*(s-Y0)/LAM+np.radians(35)*k+ph); h=band/2*np.sqrt(1+dz*dz)
    return poly(np.vstack([np.c_[s,z-h],np.c_[s,z+h][::-1]]))
INL=1.6
def sq(x0,x1,y0,y1): return CS.square((x1-x0,y1-y0)).translate((x0,y0))
def hexes(cx,cz,r,p=5.2):
    return [(cx+(i+.5*(j%2))*p,cz+j*p*.866) for i in range(-9,10) for j in range(-9,10) if np.hypot((i+.5*(j%2))*p,j*p*.866)<=r]
def cx(r,x0,x1,y,z,n=24,r2=None): return cyl(r,0,x1-x0,n,r2).transform(np.array([[0,0,1.,x0],[1,0,0,y],[0,1,0,z]]))
def cy(r,y0,y1,x,z,n=24,r2=None): return cyl(r,0,y1-y0,n,r2).transform(np.array([[1.,0,0,x],[0,0,1,y0],[0,-1,0,z]]))
def csk(d=6.4,L=5): return cyl(d/2,0,.3,32)+cyl(d/2,.3,.3+(d-3.4)/2,32,1.7)+cyl(1.7,0,L,24)      # head side at z = 0, going up
def make_box():
    b=box(-X,X,YA,YB,ZB,ZF)+box(-X,-XI,YA,YB,ZF,ZT)+box(XI,X,YA,P1[1],ZF,ZT)+box(XI,X,P2[0],YB,ZF,ZT)
    b=b+box(DUCT[0],XI,*P1,ZF,ZT)+box(DUCT[0],XI,*P2,ZF,ZT)+box(*DUCT,P1[0],P2[1],ZF,ZT)
    e=.01
    for sx in(-1,1):                                                       # corner posts, for the lid and the end panels
        for y0,y1 in((YA,YA+8),(YB-8,YB)): b=b+box(min(sx*52.5,sx*(XI+e)),max(sx*52.5,sx*(XI+e)),y0,y1,ZF,ZT)
    b=b+box(52.5,XI+e,-90,P1[0]+e,ZF,ZT)+box(-48.5-1.5,-40,-90,P1[0]+e,ZF,ZT)+box(52.5,XI+e,P2[1]-e,66,ZF,ZT)+box(-48.5,-40,P2[1]-e,66,ZF,ZT)
    # weight pockets each side of the reader, open at the top
    b=b+box(27,29,-129,P1[0],ZF,ZT-.5)+box(27,XI,-131,-129,ZF,ZT-.5)+box(-29,-27,-120,P1[0],ZF,ZT-.5)+box(-50.5,-48.5,-120,P1[0],ZF,ZT-.5)+box(-50.5,-27,-122,-120,ZF,ZT-.5)
    # rails for the reader holder
    for s in(-1,1):
        r=poly([(24.3,ZF-e),(27+e,ZF-e),(27+e,-66),(22,-66),(22,-66.9),(24.3,-69.2)]); r=r if s>0 else r.mirror((1,0)); b=b+xz(r,-133,P1[0])
    b=b+box(-25,25,-84.5,P1[0],ZF,-69)
    # cradle for the round board
    for y in(66,97): b=b+(box(BX-20,BX+20,y,y+3,ZF,-54)-cy(BR+.4,y-1,y+4,BX,BZ,96))
    # shelf rails
    t=poly([(0,SHZ-2.4),(2.2,SHZ-2.4),(0,SHZ-4.8)])
    b=b+xz(poly([(0,SHZ-2.4),(-2.2,SHZ-2.4),(0,SHZ-4.8)]).mirror((1,0)),-79.5,55.5).translate((DUCT[1],0,0))
    b=b+yz(t.translate((P1[1],0)),DUCT[1],SHX)+yz(t.mirror((1,0)).translate((P2[0],0)),DUCT[1],SHX)
    # cuts
    c=[cyl(1.3,ZT-11,ZT+1,24).translate((x,y,0)) for x,y in LIDS]
    for x in(-56.5,56.5):
        for z in PANZ: c+=[cy(1.3,YA-1,YA+10.5,x,z),cy(1.3,YB-10.5,YB+1,x,z)]
    c.append(cyl(2.3,ZF-3.2,ZF+1,32).translate((*PIV,0)))                 # lower hinge hole
    c.append(box(53.6,57.7,P2[0]-1,62.4,LK[1]-5.8,LK[1]+14.0))      # the lock's tongue turns in here; its low side stops the turn
    c+=[cx(1.6,XI-1,X+1,y,z) for y in(72.4,77.0) for z in np.arange(-60,-16,5.2)]          # light from the round board's ring
    c+=[cx(1.6,-X-1,-XI+1,y,z) for y in np.arange(64,101,5.2) for z in(-14,-19.2)]           # air
    y,z=USB; c.append(box(-X-1,-XI+1,y-6,y+6,z-3,z+3)); c+=[cx(1.6,-X-1,-XI+1,y+s,z) for s in(-14,14)]
    b=b-U(c)
    w=U([yz(wave(YA,YB,k),X-INL,X+1)+yz(wave(YA,YB,k),-X-1,-X+INL) for k in range(3)])
    return b,b^w
def panel(tail):
    p=box(-X,X,Y1-W,Y1,ZB,ZT) if tail else box(-X,X,Y0,Y0+W,ZB,ZT); c=[]
    for x in(-56.5,56.5):
        for z in PANZ:
            k=csk().translate((x,-z,0)); c.append(k.transform(np.array([[1.,0,0,0],[0,0,-1 if tail else 1,Y1 if tail else Y0],[0,-1,0,0]])))
    if tail: c+=[cy(1.6,Y1-W-1,Y1+1,x,z) for x,z in hexes(BX,BZ,22)]
    p=p-U(c); w=U([xz(wave(-X,X,k,2*np.pi*((Y1 if tail else Y0)-Y0+(X if tail else -X))/LAM),*((Y1-INL,Y1+1) if tail else (Y0-1,Y0+INL))) for k in range(3)])
    if tail: w=U([xz(wave(-X,X,k,0).mirror((1,0)) if False else wave(-X,X,k,0),Y1-INL,Y1+1) for k in range(3)])
    else: w=U([xz(wave(-X,X,k,0),Y0-1,Y0+INL) for k in range(3)])
    return p,p^w
def text(s,h,font='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'):
    from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
    t=TextPath((0,0),s,size=100,prop=FontProperties(fname=font)); P=[np.array(p[:-1] if np.allclose(p[0],p[-1]) else p) for p in t.to_polygons()]
    c=CS(P,mf.FillRule.EvenOdd) if hasattr(mf,'FillRule') else CS(P); b=c.bounds(); k=h/(b[3]-b[1]); return c.translate((-(b[0]+b[2])/2,-(b[1]+b[3])/2)).scale((k,k))
def door():
    x,y=PIV; d=box(X-6,X,y,DY[1],*DZ)+cyl(3,*DZ,48).translate((x,y,0)); d=d+cyl(2.0,ZF-2.7,DZ[0]+.01,32).translate((x,y,0))+cyl(2.0,DZ[1]-.01,ZT+3.0,32).translate((x,y,0))
    d=d-cx(5.25,X-7,X+1,*LK,48); ring=yz(CS.circle(11.5,64).translate(LK),X-INL,X+1)
    w=U([yz(wave(DY[0]-1,DY[1]+1,k),X-INL,X+1) for k in(0,2)]); T=text('REGGIE',19.0); T=T.translate((-17.5,WAV[1])); L=yz(T,X-1.0,X+1.6)
    b=T.bounds(); cop=((d^w)-yz(T.offset(1.2,mf.JoinType.Round,2.,16),X-INL-.1,X+2))+L; return d+L,cop,b
def lock():
    k=cx(5.0,X-6.3,X+.21,*LK,48)+cx(9.0,X+.2,X+2.6,*LK,64)-box(X+.9,X+4,LK[0]-7.5,LK[0]+7.5,LK[1]-1.0,LK[1]+1.0)
    s=box(X-9.3,X-6.29,LK[0]-3.4,LK[0]+3.4,LK[1]-3.4,LK[1]+3.4)^cx(4.6,X-10,X,*LK,48); return k+s-cx(1.25,X-10,X-.6,*LK,20)
def cam():
    p=CS.batch_hull([CS.circle(6.8,48),sq(0,14,-4.5,4.5)])-sq(-3.55,3.55,-3.55,3.55); return yz(p.translate(LK),X-9.2,X-6.3)
def lock_screw(): return cx(1.2,X-10,X-1.2,*LK,20)+cx(3.4,X-9.95,X-9.3,*LK,32)+cx(2.75,X-11.9,X-9.95,*LK,32)
def shelf():
    s=box(DUCT[1]+.3,SHX,P1[1]+.3,P2[0]-.3,SHZ-2.3,SHZ)+box(SHX-2.4,SHX,P1[1]+3,P2[0]-3,SHZ-5.0,SHZ)+box(-1.2,1.2,P1[1]+3,P2[0]-3,SHZ-4.5,SHZ)
    return s
def feet_flat():
    V,F,K=skin(); B=M_(V,F); s=CS.batch_boolean([B.slice(z) for z in(.3,1.5,3,4.5)],mf.OpType.Add); return s
def lid(seed=5):
    R=np.random.default_rng(seed); a=np.linspace(0,1,40,endpoint=False); Q=[]
    x0,x1,y0,y1=-X-1.3,X+1.3,Y0-1.3,Y1+1.3
    n1,n2=34,66
    for k in range(n1): Q.append((x0+(x1-x0)*k/n1,y0))
    for k in range(n2): Q.append((x1,y0+(y1-y0)*k/n2))
    for k in range(n1): Q.append((x1-(x1-x0)*k/n1,y1))
    for k in range(n2): Q.append((x0,y1-(y1-y0)*k/n2))
    Q=np.array(Q); c=np.array([0,(y0+y1)/2]); d=np.sign(Q-c)*(abs(np.abs(Q-c)-[X+1.3,(y1-y0)/2])<1e-6); Q=Q+d*(R.uniform(-.5,.45,len(Q))[:,None])
    edge=poly(Q); L=edge.extrude(5).translate((0,0,ZT))
    ft=feet_flat(); flat=ft.offset(1.3,mf.JoinType.Round,2.,24)+CS.circle(27.9,96).translate(BOWL)+CS.circle(4.7,48).translate(WIRE)
    holes=CS.batch_boolean([CS.circle(3.5,32).translate(p) for p in LIDS],mf.OpType.Add)
    turf=(edge-flat-holes); L=L+turf.extrude(1.01).translate((0,0,-.01)); T=[]; p=3.7
    for i in range(-20,21):
        for j in range(-42,43):
            q=np.array([(i+.5*(j%2))*p,(y0+y1)/2+j*p*.866*1.0])+R.uniform(-.75,.75,2); h=R.uniform(2.3,3.7); l=R.uniform(-.8,.8,2)
            if not(x0+1.6<q[0]<x1-1.6 and y0+1.6<q[1]<y1-1.6): continue
            T.append(M.batch_hull([cyl(1.95,.5,.7,8).rotate((0,0,R.uniform(0,45))).translate((*q,0)),cyl(1.0,h-.45,h,8).translate((*(q+l),0)),cyl(1.3,h-1.0,h-.9,8).translate((*(q+l*.8),0))]))
    G=U(T)-(flat+holes).extrude(9).translate((0,0,-1)); L=L+G
    c=[cyl(1.7,ZT-1,2,24).translate((x,y,0))+cyl(3.3,-2.4,9,32).translate((x,y,0)) for x,y in LIDS]
    c+=[csk().translate((x,y,ZT)) for x,y,_ in FEET]+[csk().translate((x,y,ZT)) for x,y in BSCR]
    c+=[cyl(4.4,ZT-1,9,40).translate((*WIRE,0)),cyl(16.5,ZT-1,1,96).translate((*BOWL,0)),cyl(19.6,-3.3,9,96).translate((*BOWL,0))^box(-40,40,-200,0,-3.3,.01)]
    c.append(cyl(2.3,ZT-1,ZT+3.4,32).translate((*PIV,0)))
    L=L-U(c); D=L.decompose(); D.sort(key=lambda m:-m.volume()); return D[0]
def bowl():
    P=[(16.5,0),(27.0,0),(27.0,1.2),(24.6,12.4),(24.0,13.0),(22.2,13.0),(21.7,12.5),(20.7,2.0),(16.5,2.0)]; b=poly(P).revolve(128)
    b=b-U([cyl(1.25,-1,7.6,20).translate((x-BOWL[0],y-BOWL[1],0)) for x,y in BSCR]); return b.translate((*BOWL,0))
def window(): return cyl(19.05,-3.25,-.08,96).translate((*BOWL,0))
RT=-56.0
def holder():
    """Holds the GM861 reader face up. Slides in from the nose end under two rails."""
    y0,y1=-133.0,-84.8; f=box(-24,24,y0,y1,ZF+.1,-69.4)-box(-16.6,16.6,y0-1,y1+1,-80,-60)
    b=f+box(-19,-16.6,y0,y1,-69.5,RT)+box(16.6,19,y0,y1,-69.5,RT)+box(-19,19,y0,y1,RT-3,RT)-cyl(12.75,RT-9,RT+1,96).translate((*BOWL,0)); return b
def reader(): return (cyl(14,0,3,96)+cyl(12.5,-12,0,96)).translate((*BOWL,RT))
def board(): return cy(BR,YB-1.0-BL,YB-1.0,BX,BZ,96)
def socket_body(): y,z=USB; return box(-XI+0,-XI+14,y-6,y+6,z-4,z+4)
# ---- the boxed dinner ----
def dinner():
    R=np.random.default_rng(11); bed=cyl(19.6,0,3.2,96); L=[]
    for k in range(150):
        r=17.4*np.sqrt(R.random()); a=R.uniform(0,2*np.pi); s=R.uniform(1.9,2.7); L.append(M.sphere(1,14).scale((s,s,s*.85)).translate((r*np.cos(a),r*np.sin(a),R.uniform(3.0,4.6))))
    for a in np.arange(0,2*np.pi,2*np.pi/26): L.append(M.sphere(2.3,14).translate((17.3*np.cos(a),17.3*np.sin(a),2.6)))
    bed=(bed+U(L))^cyl(20,0,30,96)
    tri=CS.batch_hull([CS.circle(1.6,24).translate((0,-15.2)),CS.circle(2.0,24).translate((-10.6,9.5)),CS.circle(2.0,24).translate((10.6,9.5))])
    ch=tri.extrude(3.4)+U([cyl(1.1,-1.6-R.random()*1.5,2,16).translate((x,y,0)) for x,y in((-6.6,0),(-3.4,-7.5),(5.0,-4.0),(8.2,3.4))])+U([M.sphere(1.1,12).translate((x,y,3.2)) for x,y in((-1,-9),(4,3),(-7,6),(1.2,0.6),(7.4,7))])
    cr=M.batch_hull([M.sphere(2.7,20).translate((-10.6,10.6,2.3)),M.sphere(2.9,20).translate((0,12.2,2.5))])+M.batch_hull([M.sphere(2.9,20).translate((0,12.2,2.5)),M.sphere(2.7,20).translate((10.6,10.6,2.3))])
    pe=U([cyl(2.7,2,4.5,32,2.4).translate((x,y,0)) for x,y in((-5.0,3.4),(4.6,6.0),(.2,-4.2),(-.6,-11.0+.6))]); pe=pe^tri.extrude(9)
    tilt=lambda m:m.rotate((6,0,0)).translate((0,0,6.0))
    tan=tilt(ch+cr); red=tilt(pe); under=tilt(tri.extrude(6).translate((0,0,-6)))^cyl(18.5,1,30,96); bed=bed+(under^cyl(18.5,1,8.2,96)); tan=tan-red
    k=box(-11.1,11.1,-11.1,11.1,-1,.5); al=(bed+tan)+red; al=(al^cyl(20,0,14.6,96))-k; r=red^al; t=(tan-red)^al; return al,t,r
FT,FH=18.0,44.0
def foodbox():
    """Two halves the same size, so neither half is small. Lies face down here: x across the face, y up the box, z through it."""
    h=FH/2; rr=lambda w,r:CS.square((w-2*r,w-2*r),True).offset(r,mf.JoinType.Round,2.,24)
    a=rr(FH,2.2).extrude(FT-1.6)-rr(FH-2.8,1.0).extrude(30).translate((0,0,1.6)); a=a-CS.square((36,36),True).extrude(.31).translate((0,0,-.01))
    for s in(-1,1): a=a-cyl(6,FT-1.6-1.6,FT,32).translate((s*(h+4.2),0,0))
    b=rr(FH,2.2).extrude(1.6); lip=(rr(FH-2.8-.3,.9)-rr(FH-2.8-.3-2.4,.6)); keep=CS.square((60,60),True)-CS.square((60,24.6),True)-CS.square((24.6,60),True)
    b=b+(lip^keep).extrude(4.6)-CS.square((24,24),True).extrude(.31).translate((0,0,-.01)); return a,b
ROWX=SHX-2.7
def boxed(y,x,part):
    """Stands a food box on the shelf with its label to the door. x is its label side."""
    a,b=foodbox(); T=np.array([[0,0,-1.,x],[1,0,0,y],[0,1,0,SHZ+FH/2+.05]])
    if part=='tray': return a.transform(T)
    c=b.mirror((0,0,1)).translate((0,0,FT)); return c.transform(T)
