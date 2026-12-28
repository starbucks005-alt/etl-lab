from disc import *
import trimesh,pickle
def T(m):
    return MA(mf.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)))
g=list(trimesh.load('../send/1_START_FIRST_Reggie_neck_test_and_servo_plates_v1.3mf').geometry.values())[0];g.merge_vertices()
P=g.split(only_watertight=False)
pl=T([q for q in P if abs(q.extents[0]-103)<.5 and q.extents[2]>30][0]);sv=T([q for q in P if abs(q.extents[0]-66)<1 and q.extents[2]<8][0])
C=(71.0,199.5);v0=pl.volume()
def cyl(x,y):return MA.cylinder(12,2.1,2.1,48).translate((x,y,-3))
for sx in(-1,1):
    for sy in(-1,1):
        pl=pl-MA.batch_hull([cyl(C[0]+sx*28.6,C[1]+sy*28.6),cyl(C[0]+sx*30.1,C[1]+sy*30.1)])
print('taken out mm3',round(v0-pl.volume(),1))
def at(m,x,y):
    b=m.bounding_box();return m.translate((x-b[0],y-b[1],-b[2]))
parts=[at(pl,18,18),at(disc,135,18),at(sv,18,135),at(link,100,138)]+[at(tab,165+(i%2)*32,140+(i//2)*25,) for i in range(4)]
A=MA.batch_boolean(parts,mf.OpType.Add)
print('pieces',[(round(k.volume()/1000,1),[round(q,1) for q in k.bounding_box()]) for k in A.decompose()])
FN='04_Reggie_neck_and_head_parts_ANY_v2.3mf';import zipfile
q=A.to_mesh();v=np.asarray(q.vert_properties)[:,:3].astype(float);f=np.asarray(q.tri_verts)
x='<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources><object id="2" type="model"><mesh><vertices>'+''.join('<vertex x="%.4f" y="%.4f" z="%.4f"/>'%tuple(p) for p in v)+'</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(t) for t in f)+'</triangles></mesh></object></resources><build><item objectid="2"/></build></model>'
src=zipfile.ZipFile('../send/1_START_FIRST_Reggie_neck_test_and_servo_plates_v1.3mf')
with zipfile.ZipFile(FN,'w',zipfile.ZIP_DEFLATED) as z:
    for n in('[Content_Types].xml','_rels/.rels'): z.writestr(n,src.read(n))
    z.writestr('3D/3dmodel.model',x)
m=list(trimesh.load(FN).geometry.values())[0];print('watertight',m.is_watertight,'bodies',len(m.split()),'cm3',round(m.volume/1000,1),m.bounds.round(1).tolist())
n=m.face_normals;b=(n[:,2]<-.75)&(m.triangles_center[:,2]>.05);print('bridging underside mm2',round(m.area_faces[b].sum(),1))
s=[p for p in m.split() if abs(p.extents[0]-103)<.5][0].section(plane_origin=[0,0,2],plane_normal=[0,0,1])
print('mounting plate holes',[np.round(np.ptp(d,axis=0)[:2],1).tolist() for d in s.discrete])
from PIL import Image,ImageDraw
im=Image.new('RGB',(1080,1080),'white');d=ImageDraw.Draw(im)
for q in m.section(plane_origin=[0,0,2],plane_normal=[0,0,1]).discrete:d.line([(p[0]*4,1080-p[1]*4) for p in q],fill='black',width=2)
im.save('one.png')
