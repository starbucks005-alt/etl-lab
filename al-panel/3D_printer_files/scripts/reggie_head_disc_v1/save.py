from disc import *
import re,glob
sys_parts=[(disc.translate((90,190,-Z0)))]+[tab.translate((180,150+28*i,0)) for i in range(4)]+[link.translate((90,105,-H0))]
A=MA.batch_boolean(sys_parts,mf.OpType.Add);c=[(round(k.volume()/1000,1),round(k.bounding_box()[2],3)) for k in A.decompose()];print('pieces, cm3 and lowest point',c,'plate',[round(q) for q in A.bounding_box()])
FN='18_Reggie_head_disc_and_clamp_ANY_v1.3mf'
g=A.to_mesh();v=np.asarray(g.vert_properties)[:,:3].astype(float);f=np.asarray(g.tri_verts)
x='<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources><object id="2" type="model"><mesh><vertices>'+''.join('<vertex x="%.4f" y="%.4f" z="%.4f"/>'%tuple(p) for p in v)+'</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(t) for t in f)+'</triangles></mesh></object></resources><build><item objectid="2"/></build></model>'
src=zipfile.ZipFile('../send/1_START_FIRST_Reggie_neck_test_and_servo_plates_v1.3mf')
with zipfile.ZipFile(FN,'w',zipfile.ZIP_DEFLATED) as z:
    for n in('[Content_Types].xml','_rels/.rels'): z.writestr(n,src.read(n))
    z.writestr('3D/3dmodel.model',x)
import trimesh
m=list(trimesh.load(FN).geometry.values())[0];print('read back watertight',m.is_watertight,'cm3',round(m.volume/1000,1),'bodies',len(m.split()),m.extents.round(1))
# overhang: undersides flatter than 45 deg, not on the bed
n=m.face_normals;q=(n[:,2]<-.75)&(m.triangles_center[:,2]>.05);print('undersides that bridge, mm2',round(m.area_faces[q].sum(),1),'at heights',np.unique(m.triangles_center[q][:,2].round(1)))
