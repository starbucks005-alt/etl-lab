import trimesh,numpy as np,zipfile,re
from shapely.geometry import Polygon
from shapely.ops import unary_union
S={'plate':'plate4','test_plate':'test_plate4'}
names={'plate':('alice_face_plate_v4','Face plate v4',4,40,None),'test_plate':('alice_face_plate_fit_test_v4','Drilling guide v4',2,100,'zig-zag')}
for b,(fn,title,walls,inf,pat) in names.items():
    m=trimesh.load(f'refit/{S[b]}_bed.stl');m.merge_vertices()
    s=m.section(plane_origin=[0,0,.02],plane_normal=[0,0,1]);pl=s.to_2D(to_2D=np.eye(4))[0].polygons_full
    base=unary_union([p for p in pl]);foot=base.buffer(8).buffer(6).buffer(-6)
    f=trimesh.creation.extrude_polygon(foot.simplify(.02),.3)
    o=trimesh.boolean.union([m,f],engine='manifold');
    o.apply_translation([-(o.bounds[0,0]+o.bounds[1,0])/2,-(o.bounds[0,1]+o.bounds[1,1])/2,-o.bounds[0,2]])
    o.export(f'copper-stl/{fn}.stl')
    v=o.vertices+[135,135,0]
    z=zipfile.ZipFile(f'refit/{S[b]}_bed.3mf');out=zipfile.ZipFile(f'copper-stl/{fn}.3mf','w',zipfile.ZIP_DEFLATED)
    col='#c0703a'
    model=f'''<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources><object id="2" name="{title}" type="model"><mesh><vertices>'''+''.join('<vertex x="%.5f" y="%.5f" z="%.5f"/>'%tuple(p) for p in v)+'</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(t) for t in o.faces)+'</triangles></mesh></object></resources><build><item objectid="2"/></build></model>'
    kv=[('wall_loops',walls),('sparse_infill_density',f'{inf}%')]+([('sparse_infill_pattern',pat)] if pat else [])+[('layer_height','0.16'),('outer_wall_speed','50')]
    rng='<?xml version="1.0" encoding="UTF-8"?><objects><object id="1"><range min_z="0" max_z="117"><option opt_key="extruder">0</option>'+''.join(f'<option opt_key="{k}">{x}</option>' for k,x in kv)+'</range></object></objects>'
    kv2=kv+[('enable_support','0'),('brim_type','no_brim')]
    ms=f'<?xml version="1.0" encoding="UTF-8"?><config><object id="2"><metadata key="name" value="{title}"/>'+''.join(f'<metadata key="{k}" value="{x}"/>' for k,x in kv2)+f'<part id="2" subtype="normal_part"><metadata key="name" value="{title}"/></part></object></config>'
    pr=f'<?xml version="1.0" encoding="UTF-8"?><config><object id="2"><metadata type="object" key="name" value="{title}"/><metadata type="object" key="perimeters" value="{walls}"/><metadata type="object" key="fill_density" value="{inf}%"/>'+('<metadata type="object" key="fill_pattern" value="rectilinear"/>' if pat else '')+f'<metadata type="object" key="layer_height" value="0.16"/><metadata type="object" key="external_perimeter_speed" value="50"/><metadata type="object" key="support_material" value="0"/><volume firstid="0" lastid="{len(o.faces)-1}"><metadata type="volume" key="name" value="{title}"/></volume></object></config>'
    for n in z.namelist():
        d={'3D/3dmodel.model':model,'Metadata/layer_config_ranges.xml':rng,'Metadata/model_settings.config':ms,'Metadata/Slic3r_PE_model.config':pr}.get(n) or z.read(n)
        out.writestr(n,d)
    out.close()
