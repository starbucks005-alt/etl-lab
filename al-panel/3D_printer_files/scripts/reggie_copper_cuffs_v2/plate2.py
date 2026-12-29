exec(open('band/plate.py').read().split("\nif __name__")[0]);import trimesh,re,zipfile
N={k:ld(pickle.load(open('band/w_%s.pkl'%k,'rb'))[0]) for k in('B1','B2','RL','RR','FL','FR')}
P2={k:sit(flip(m) if k[0]=='F' else m) for k,m in N.items()}         # front cuffs print upside down, so the elbow notch is at the top
for k,m in P2.items():
    b=np.array(m.bounding_box());print(k,(b[3:]-b[:3]).round(1),'first layer mm2',round(m.slice(.15).area()),'reaches out',steep(m))
NM=dict(B1='copper band, front to middle',B2='copper band, middle to rear',RL='copper cuff, back left leg',RR='copper cuff, back right leg',FL='copper cuff, front left leg',FR='copper cuff, front right leg')
G={'18_Reggie_front_seam_band_Co_v2':dict(B1=(135,135,0)),'19_Reggie_rear_seam_band_and_front_leg_cuffs_Co_v2':dict(B2=(135,135,0),FL=(173,131,0),FR=(97,131,0)),'20_Reggie_back_leg_cuffs_Co_v2':dict(RL=(185,135,0),RR=(85,135,0))}
Q={}
for n,pos in G.items():
    o=lay(P2,pos);Q[n]={k:gm(m) for k,m in o.items()};p='band/send2/%s.3mf'%n;save(o,NM,p);t=zipfile.ZipFile(p).read('3D/3dmodel.model').decode();v=0
    for ob in re.findall(r'<object .*?</object>',t,re.S):
        V=np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',ob),float);T=np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',ob),int);m=trimesh.Trimesh(V,T,process=False);v+=m.volume;print(' ',re.search('name="([^"]+)',ob)[1],'closed',m.is_watertight,'low',V[:,2].min().round(3))
    print(n,round(v/1000,1),'cm3',round(v/1000*1.24),'g')
pickle.dump(Q,open('band/plates2.pkl','wb'))
