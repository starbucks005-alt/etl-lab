import zipfile,re,numpy as np,manifold3d as mf,glob
U='./'   # folder holding the print files, which are kept off this public repository
CS=mf.CrossSection;MA=mf.Manifold;J=mf.JoinType.Round
def load3(f):
    z=zipfile.ZipFile(U+f);n=max((i for i in z.infolist() if i.filename.endswith('.model')),key=lambda i:i.file_size);x=z.read(n).decode()
    V=np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',x),float);t=re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"([^>]*)>',x)
    T=np.array([q[:3] for q in t],int);C=[(re.search(r'paint_color="([^"]+)"',q[3]) or [0,''])[1] for q in t];ob=re.findall(r'<(?:base|m:color|color)[^>]*',x)[:6]
    return V,T,np.array(C)
mk=lambda V,T:MA(mf.Mesh(vert_properties=V.astype(np.float32),tri_verts=T.astype(np.uint32)))
gm=lambda m:(np.asarray(m.to_mesh().vert_properties)[:,:3],np.asarray(m.to_mesh().tri_verts))
FT='5_Reggie_body_tail_v2.3mf';FR='PRINTED_Reggie_body_torso_3_rear_v5.3mf';FL='Reggie_body_leg_rear_left_v2.3mf';FRR='Reggie_body_leg_rear_right_v2.3mf';FM='Reggie_body_torso_2_middle_belly_hatch_black_inside_v4.3mf'
