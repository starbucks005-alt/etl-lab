from base import *; from dog import make; import json
P='../cad-test/project/'; import trimesh,os
def put(k,m,w,inf,o,u,box_):
    V,T=arr(m); trimesh.Trimesh(V,T,process=False).export(P+'../'+k+'.stl')
    open(P+k+'.part.txt','w').write(f'partdown 3\npart "{k}" {{\n  material "PLA"\n  made by print(walls: {w}, infill: {inf})\n  shape = import("{k}.stl")\n  frame own = place(origin: [0, 0, 0], z: [0, 0, 1])\n  frame print_bed = place(origin: [{o[0]} mm, {o[1]} mm, {o[2]} mm], z: [{-u[0]}, {-u[1]}, {-u[2]}])\n}}\n')
def plain_lid():
    "the lid without the grass, so without any strength the grass adds"
    e=box(-X-1,X+1,Y0-1,Y1+1,ZT,0); c=[cyl(1.7,ZT-1,2,24).translate((x,y,0))+cyl(3.3,-2.4,9,32).translate((x,y,0)) for x,y in LIDS]+[csk().translate((x,y,ZT)) for x,y,_ in FEET]+[cyl(4.4,ZT-1,9,40).translate((*WIRE,0)),cyl(19.6,ZT-1,9,64).translate((*BOWL,0))]
    return e-U(c)
d=make(); _=np.load('bodyclean.npz') if 0 else __import__('numpy').load('bodyclean.npz'); body=M_(_['V'],_['F']); print('shells',len(body.decompose()),body.genus()); print(body.num_tri(),body.bounding_box())
put('bodyw',body,4,20,(0,20,0),(0,0,1),0); L=plain_lid(); print('lid',L.num_tri(),L.bounding_box()); put('lidw',L,4,25,(0,-15,-5),(0,0,1),0)
dr,_,_=door(); put('doorw',dr,4,20,(57.5,-10,-38),(1,0,0),0); print(dr.bounding_box())
open(P+'main.asm.txt','w').write('partdown 3\nassembly "t" {\n'+''.join(f'  use {k} = part("{k}.part")\n' for k in('bodyw','lidw','doorw'))+'  joint a = fixed(bodyw.own, lidw.own, same_way: true)\n  joint b = fixed(bodyw.own, doorw.own, same_way: true)\n}\n')
json.dump({"v":1,"createdOnFiles":{"v":1,"at":"2026-12-25T21:00:00Z"},"title":"t","units":"metric","up":"z","couldInjure":True,"risks":["child"],"suggest":[]},open(P+'design.json','w'))
def T(n,body,cl,fo,**k): json.dump({"title":n[:20],"format":"5.0","target":2,"body":body,"down":[0,0,-1],"loadDuration":0,"inputs":["1 mm = 1 mm"],"clamps":cl,"forces":fo,**k},open(P+n+'.test.txt','w'))
import numpy as np
def ray(m,p,u): h=m.ray_cast(p,tuple(np.array(p)+np.array(u)*400)); return [tuple(round(float(q),3) for q in x.position) for x in h]
mm=lambda *a:[f'{x} mm' for x in a]
def paw(x,y,r=6,z=1.0): return {"name":f"Paw {'left' if x>0 else 'right'} {'front' if y<0 else 'back'}","faces":[mm(*ray(body,(x+4.2,y,-9),(0,0,1))[0])],"between":{"x":mm(x-r,x+r),"y":mm(y-r,y+r),"z":mm(-1,1.6)}}
PW=[(x,y) for x,y,_ in FEET]
import numpy as np
def ray(m,p,u): h=m.ray_cast(p,tuple(np.array(p)+np.array(u)*400)); return [tuple(round(float(q),2) for q in x.position) for x in h]
sd=ray(body,(-200,-40,115),(1,0,0)); print('neck side',sd[:1]); bk=ray(body,(0,-10,300),(0,0,-1)); print('back',bk[:1])
s=sd[0]; T('side_push','bodyw',[paw(*p) for p in PW],[{"name":"Push","faces":[mm(*s)],"spot":mm(*s),"force":["20 N",0,0]}])
n=ray(body,(0,-300,100),(0,1,0))[0]; T('front_push','bodyw',[paw(*p) for p in PW],[{"name":"Push","faces":[mm(*n)],"spot":mm(*n),"force":[0,"20 N",0]}])
# lid: Reggie lifted hard by the body, 40 N up through the four paw screws, held by the eight lid screws (a hand picks the whole thing up by the dog)
top=lambda x,y:ray(L,(x,y,60),(0,0,-1))[0]
cl=[{"name":f"Screw {i+1}","faces":[mm(x+3.2,y,-5)],"between":{"x":mm(x-4,x+4),"y":mm(y-4,y+4)}} for i,(x,y) in enumerate(LIDS)]
fo=[{"name":f"Paw {i+1}","faces":[mm(*top(x+4.5,y))],"spot":mm(*top(x+4.5,y)),"force":[0,0,"10 N"],"supports":False} for i,(x,y) in enumerate(PW)]
print([top(x+4.5,y) for x,y in PW]); T('lid_lift','lidw',cl,fo)
# sideways push at the head turns into up on one side and down on the other: 6 N x 236 mm / 57 mm
z=6*(203+5)/55/2; T('lid_tip','lidw',cl,[{"name":f"Paw {i+1}","faces":[mm(*top(x+4.5,y))],"spot":mm(*top(x+4.5,y)),"force":[0,0,f"{(1 if x>0 else -1)*z*3:.1f} N"],"supports":False} for i,(x,y) in enumerate(PW)])
dt=ray(dr,(80,47,-28.5),(-1,0,0))[0]; ins=ray(dr,(0,30,-38),(1,0,0))[0]; print(dt,ins)
T('door_pull','doorw',[{"name":"Hinge","faces":[[f"{PIV[0]} mm",f"{PIV[1]-3} mm","-38 mm"]]},{"name":"Lock","faces":[mm(*ray(dr,(0,54,-38),(1,0,0))[0])],"between":{"y":mm(41,56),"z":mm(-44,-32)}}],[{"name":"Pull","faces":[mm(*ins)],"spot":["57.5 mm","-10 mm","-38 mm"],"force":["50 N",0,0]}])
