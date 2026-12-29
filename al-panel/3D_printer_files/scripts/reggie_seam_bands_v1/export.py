exec(open('band/plate.py').read().split("\nif __name__")[0])
import trimesh
Pp=pickle.load(open('band/plates.pkl','rb'));N=dict(J1='inside ring, front to middle',J2='inside ring, middle to rear',FL='inside ring, front left leg',FR='inside ring, front right leg',RL='inside ring, back left leg',RR='inside ring, back right leg',B1='copper band, front to middle',B2='copper band, middle to rear',BRL='copper band, back left leg',BRR='copper band, back right leg')
exec(open('seam0.py').read().split('for p in sys.argv')[0].replace('import sys,','import '))
for n,o in Pp.items():
    p='band/send/%s.3mf'%n;save({k:ld(q) for k,q in o.items()},N,p);z_=zipfile.ZipFile(p);t=z_.read('3D/3dmodel.model').decode();v=0
    for ob in re.findall(r'<object .*?</object>',t,re.S):
        V=np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',ob),float);T=np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',ob),int);m=trimesh.Trimesh(V,T,process=False);v+=m.volume;print(' ',re.search('name="([^"]+)',ob)[1],'closed',m.is_watertight,'low',V[:,2].min().round(3),'tall',V[:,2].max().round(1))
    print(n,round(v/1000,1),'cm3, solid weight',round(v/1000*1.24),'g',os.path.getsize(p)//1024,'KB')
