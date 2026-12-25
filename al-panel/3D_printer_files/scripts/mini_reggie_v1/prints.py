"""Writes the print files, each lying the way it prints, colors painted on. python3 prints.py OUTPUT_FOLDER  (never writes over a file that is there)"""
import sys,os,zipfile; from base import *; from dog import make,paint,HEADUP,FN,hub
CT='<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>'
RL='<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'
DOG=[("Black","#202022"),("Tan","#B07E4C"),("Brown","#603C28"),("Copper","#C4744A")]; DIN=[("Bed brown","#6E4529"),("Crust","#DCAE62"),("Pepperoni red","#B02C24"),("Black","#202022")]; PC=['4','8','0C','1C']
O=sys.argv[1]; os.makedirs(O,exist_ok=True)
def write(fn,V,T,L=None,bases=DOG,up=(0,0,1)):
    u=np.array(up,float); u/=np.linalg.norm(u); a=np.cross((0,1,0),u) if abs(u[1])<.9 else np.cross((1,0,0),u); a/=np.linalg.norm(a); V=V@np.stack([a,np.cross(u,a),u],1); b=V.min(0); t=V.max(0)
    if t[1]-b[1]<t[0]-b[0]: pass
    V=V+[135-(b[0]+t[0])/2,135-(b[1]+t[1])/2,-b[2]]; one=L is None; L=np.zeros(len(T),int) if one else L
    R=np.round(V,4);Q,inv=np.unique(R,axis=0,return_inverse=True);T=inv.reshape(-1)[T];k=(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2]);T=T[k];L=L[k]
    m="".join('<base name="%s" displaycolor="%sFF"/>'%q for q in bases); vs="".join('<vertex x="%.4f" y="%.4f" z="%.4f"/>'%tuple(q) for q in Q)
    ts="".join('<triangle v1="%d" v2="%d" v3="%d" pid="1" p1="%d"%s/>'%(*q,l,'' if one else ' paint_color="%s"'%PC[l]) for q,l in zip(T.tolist(),L.tolist()))
    s='<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources><basematerials id="1">'+m+'</basematerials><object id="2" type="model" pid="1" pindex="0"><mesh><vertices>'+vs+'</vertices><triangles>'+ts+'</triangles></mesh></object></resources><build><item objectid="2"/></build></model>'
    with zipfile.ZipFile(os.path.join(O,fn),"x",zipfile.ZIP_DEFLATED) as f: f.writestr("[Content_Types].xml",CT);f.writestr("_rels/.rels",RL);f.writestr("3D/3dmodel.model",s)
    c=M_(Q,T); A=np.linalg.norm(np.cross(Q[T[:,1]]-Q[T[:,0]],Q[T[:,2]]-Q[T[:,0]]),axis=1); print(fn,c.status().name,round(c.volume()/1000,1),'cm3','size',(t-b).round(1).tolist(),'colors %',(np.bincount(L,A,4)/A.sum()*100).round(1).tolist(),'fits' if (t-b).max()<=270 else 'TOO BIG',round(os.path.getsize(os.path.join(O,fn))/1e6,1),'MB')
def two(b,w,q=4):
    "black part with inlaid copper: the copper faces are marked"
    c=lambda m,v:m.set_properties(1,lambda p,o:[v]); m=c(b-w,1.)+c(w,float(q)); V,T,L=paint(m); 
    # joining leaves no seam inside
    assert abs(m.volume()-b.volume())<1; return V,T,L
if __name__=='__main__':
    d=make(); X_='DO_NOT_PRINT_YET_'; V,T,L=paint(d['body']); write('1_Reggie_body_v1.3mf',V,T,L); V,T,L=paint(d['head']); write('2_Reggie_head_v1.3mf',V,T,L,up=FN[:,2])
    b,w=make_box(); write('3_Reggie_box_v1.3mf',*two(b,w)); p,w=panel(0); write('4_Reggie_box_nose_end_v1.3mf',*two(p,w),up=(0,1,0)); p,w=panel(1); write('5_Reggie_box_speaker_end_v1.3mf',*two(p,w),up=(0,-1,0))
    r,c,_=door(); write('6_Reggie_cabinet_door_v1.3mf',*two(r,c),up=(1,0,0)); write('7_Reggie_cabinet_shelf_black_v1.3mf',*arr(shelf()),up=(0,0,-1),bases=DOG[:1])
    hb=hub(); lk=cam().transform(np.array([[0,0,1.,0],[0,1,0,0],[-1,0,0,0]])); k=np.array(lk.bounding_box()); g=np.array(hb.bounding_box()); hb=hb.translate((0,0,-g[2])); lk=lk.translate((g[3]+6-k[0],(g[1]+g[4]-k[1]-k[4])/2,-k[2])); assert len((hb+lk).decompose())==2; write('8_Reggie_neck_hub_and_lock_tongue_black_v1.3mf',*arr(hb+lk),bases=DOG[:1]); write('9_Reggie_coin_lock_copper_v1.3mf',*arr(lock()),up=(-1,0,0),bases=DOG[3:])
    write('10_'+X_+'Reggie_turf_lid_green_v1.3mf',*arr(lid()),bases=[("Green","#4A963A")]); write('11_'+X_+'Reggie_dog_bowl_copper_v1.3mf',*arr(bowl()),bases=DOG[3:]); write('12_'+X_+'Reggie_reader_holder_black_v1.3mf',*arr(holder()),up=(0,0,-1),bases=DOG[:1])
    al,t,r=dinner(); s=lambda m,v:m.set_properties(1,lambda p,o:[v]); V,T,L=paint((s(al-t-r,1.)+s(t,2.))+s(r,3.)); write('13_Mini_pizza_dinner_v1.3mf',V,T,L,bases=DIN); a,c=foodbox(); write('14_Mini_food_box_red_v1.3mf',*arr(a.translate((-24,0,0))+c.translate((24,0,0))),bases=[("Red","#C43E2C")])
