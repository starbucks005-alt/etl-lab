"""Printed food boxes for Dr. O's dog food: a tray and a hinged lid that snaps shut. Lid face is always 720:766, the shape of Dr. O's box art.
python3 make_box.py big|mini OUTDIR FOOD_NPZ_DIR     The hinge pin is a piece of 1.75 mm filament. No screws, no soldering."""
import numpy as np,sys,json,zipfile
from manifold3d import Manifold as M,CrossSection as C,JoinType,Mesh
kind,out,fd=sys.argv[1:4]; big=kind=='big'
# food footprint and height in mm (big). Mini sizes come from the mini food
SETS={'Pizza':[('Pizza',1)],'Burger':[('Burger',1)],'Chicken_and_waffles':[('Waffle',2),('Chicken',1)],'Biscuit':[('Biscuit',1)],'Cake':[('Cake',1)],'Hot_dog':[('Hot_dog',1)],'Steak':[('Steak',1)],'Dog_biscuit':[('Dog_biscuit',1)]}
COL=dict(Pizza='#C9342B',Burger='#2A7F7A',Chicken_and_waffles='#D99A2B',Biscuit='#8A4A1E',Cake='#B8396B',Hot_dog='#C9342B',Steak='#5A3018',Dog_biscuit='#2F5F8F')
P=dict(tw=1.6,ts=1.6,clr=.35,back=2.4,fl=2.,lid=2.,R=3.2,hole=1.15,s=8.,lat=16.,p=.42,k=(6.,10.),notch=(22.,5.),room=4.) if big else dict(tw=1.2,ts=1.2,clr=.3,back=1.8,fl=1.4,lid=1.4,R=2.4,hole=1.1,s=4.,lat=8.,p=.34,k=(3.,5.),notch=(10.,2.4),room=2.)
g=type('g',(),P); GAP=.4; A=720/766
def rr(x0,y0,x1,y1,r): return C.square([x1-x0-2*r,y1-y0-2*r]).translate([x0+r,y0+r]).offset(r,JoinType.Round,2,48)
def box(x0,x1,y0,y1,z0,z1): return M.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def alongy(pts,y0,y1):                                                   # shape drawn in x,z and pulled along y
    c=C.hull_points(pts); return M.extrude(c,y1-y0).rotate([90,0,0]).translate([0,y1,0])
def circ(r,z,n=48): return [(r*np.cos(a),z+r*np.sin(a)) for a in np.linspace(0,2*np.pi,n,endpoint=False)]
def build(food):
    L=[(np.load(f'{fd}/{f}_{kind}_v1.npz'),n) for f,n in food]; dims=[]; 
    for d,n in L:
        e=np.ptp(d['v'],axis=0); dims.append((min(e[:2]),max(e[:2]),e[2]*n))
    w=max(d[0] for d in dims)+g.room; dd=max(d[1] for d in dims)+g.room; h=sum(d[2] for d in dims)+(2 if big else 1.2)
    inn=g.ts+g.clr; W=w+2*(g.tw+inn); D=dd+g.tw+inn+g.back; W,D=max(W,D*A),max(D,W/A); H=g.fl+h; c=g.R+.5; za=H+g.lid-g.R; led=H-g.s-.3; r=3. if big else 2.
    outer=rr(c,-W/2,c+D,W/2,r); x1=c+D; upper=rr(c,-W/2+inn,x1-inn,W/2-inn,max(.6,r-inn)); cav=rr(c+g.back,-W/2+inn+g.tw,x1-inn-g.tw,W/2-inn-g.tw,1.)
    # tray
    T=M.extrude(outer,led)+M.extrude(upper,H)-M.extrude(cav,H).translate([0,0,g.fl])
    nw,nh=g.notch; nh=min(nh,led-1.); T-=box(x1-inn,x1+1,-nw/2,nw/2,led-nh,led+.01)
    zb=H-(2.4 if big else 1.3); xb=x1-inn; T+=alongy([(xb-.3,zb-g.p-.3),(xb-.3,zb+g.p+.3),(xb+g.p,zb)],-g.lat/2,g.lat/2)
    # lid, drawn closed
    top=M.extrude(outer,g.lid).translate([0,0,H]); inner=rr(c-20,-W/2+g.ts,x1-g.ts,W/2-g.ts,max(.6,r-g.ts))
    S=M.extrude(outer-inner,g.s).translate([0,0,H-g.s]); S-=box(c-1,c+max(r,3),-W/2-1,W/2+1,H-g.s-1,H)
    xl=x1-g.ts; zl=zb-2*g.p-.12; S+=alongy([(xl+.3,zl-g.p-.3),(xl+.3,zl+g.p+.3),(xl-g.p,zl)],-g.lat/2,g.lat/2); K=top+S
    # two hinges: tray, lid, tray
    a,b=g.k; tot=2*a+b+2*GAP
    for sg in (-1,1):
        y=[0,a,a+GAP,a+GAP+b,a+2*GAP+b,tot]; o=W/2-(4 if big else 2)                        # y counts from the outside in
        seg=lambda i,j:(sorted([sg*(o-y[i]),sg*(o-y[j])]))
        for i,j in((0,1),(4,5)): T+=alongy(circ(g.R,za)+[(c+.5,za),(c+.5,za-c-1.4143*g.R-.5)],*seg(i,j))
        K+=alongy(circ(g.R,za)+[(-g.R,H+g.lid),(c-.1,H+g.lid),(c-.1,H)],*seg(2,3))+box(c-.2,c+2,*seg(2,3),H,H+g.lid)
        p0,p1=sorted([sg*(o+1),sg*(o-tot+1.2)]); pin=alongy(circ(g.hole,za),p0,p1); T-=pin; K-=pin
    T=T.trim_by_plane([0,0,1],0)
    return T,K,dict(W=round(W,1),D=round(D,1),H=round(H+g.lid,1),axis=za,c=c,pin=round(tot-1.2,0),label=[round(W-2*(1 if big else .7),1),round((W-2*(1 if big else .7))/A,1)],inside=[round(w,1),round(dd,1),round(h,1)],fl=g.fl,Hr=H),L
def check(T,K,i):
    az=i['axis']; worst=0
    for t in range(0,181,4):
        v=(T^K.translate([0,0,-az]).rotate([0,-t,0]).translate([0,0,az])).volume(); 
        if t==0: closed=v
        else: worst=max(worst,v)
    return closed,worst
def tri(m): q=m.to_mesh(); return np.asarray(q.vert_properties)[:,:3].astype(float),np.asarray(q.tri_verts)
def write(p,ms,name,col):
    x=[f'<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources><basematerials id="1"><base name="{name}" displaycolor="{col}FF"/></basematerials>']
    for k,(n,m) in enumerate(ms):
        v,f=tri(m); x.append(f'<object id="{k+2}" name="{n}" type="model" pid="1" pindex="0"><mesh><vertices>'+''.join(f'<vertex x="{a:.3f}" y="{b:.3f}" z="{c:.3f}"/>' for a,b,c in v)+'</vertices><triangles>'+''.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a,b,c in f)+'</triangles></mesh></object>')
    x.append('</resources><build>'+''.join(f'<item objectid="{k+2}"/>' for k in range(len(ms)))+'</build></model>')
    with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'); z.writestr('3D/3dmodel.model',''.join(x))
info={}
for n,food in SETS.items():
    T,K,i,L=build(food); cl,wo=check(T,K,i); pl=K.rotate([180,0,0]); pl=pl.translate([0,0,-pl.bounding_box()[2]])
    def put(m,y): b=m.bounding_box(); return m.translate([135-(b[0]+b[3])/2,y-(b[1]+b[4])/2,0])
    o=i['W']/2+4; a,b=put(T,135-o),put(pl,135+o); write(f'{out}/{n}_box_{kind}_v1.3mf',[('Tray',a),('Lid',b)],n,COL[n])
    # does the food really fit: put it inside and look for overlap
    z=i['fl']+.05; ov=0; F=[]
    for d,cnt in L:
        v=d['v'].copy(); v-=[*(v.min(0)+v.max(0))[:2]/2,v[:,2].min()]
        if np.ptp(v[:,1])>np.ptp(v[:,0])+.5: v=v[:,[1,0,2]]*[-1,1,1]
        for _ in range(cnt):
            q=v+[i['c']+g.back+(i['D']-g.back-g.tw-g.ts-g.clr)/2,0,z]; z+=np.ptp(v[:,2]); F.append(q); fm=M(Mesh(q.astype(np.float32),d['f'].astype(np.uint32))); ov+=(fm^(T+K)).volume() if fm.status().name=='NoError' else float('nan')
    i.update(food=[f for f,_ in food],col=COL[n]); info[n]=i; print(f"{n} {kind}: outside {i['W']} x {i['D']} x {i['H']} mm, label {i['label']}, pins {i['pin']:.0f} mm | pieces {len(T.decompose())}/{len(K.decompose())} closed overlap {cl:.2f} opening overlap {wo:.2f} food overlap {ov:.2f}")
    for t,m in(('T',T),('K',K)): v,f=tri(m); np.savez(f'{out}/{n}_{t}.npz',v=v,f=f)
    np.savez(f'{out}/{n}_F.npz',**{f'v{k}':q for k,q in enumerate(F)},**{f'f{k}':d['f'] for k,d in enumerate([d for d,cn in L for _ in range(cn)])},**{f'l{k}':d['l'] for k,d in enumerate([d for d,cn in L for _ in range(cn)])},**{f'c{k}':d['c'] for k,d in enumerate([d for d,cn in L for _ in range(cn)])})
    P2=a+b; v,f=tri(P2); import trimesh; trimesh.Trimesh(v,f,process=False).export(f'gc/{n}_{kind}.stl')
json.dump(info,open(f'{out}/info.json','w'))
