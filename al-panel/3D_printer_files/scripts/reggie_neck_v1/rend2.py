import glob
s=open('rend.py').read();exec(s.split("z=zipfile.ZipFile(")[0].replace("P=pickle.load(open('neckset.pkl','rb'));",""))
exec("from base3 import nk,F")
def ld(fn):
    t=zipfile.ZipFile(fn).read('3D/3dmodel.model').decode();v=np.array(re.findall(r'<vertex x="([-\d.]+)" y="([-\d.]+)" z="([-\d.]+)"',t),float);f=np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',t),int);p=re.findall(r'p1="(\d)" paint',t);return v,f,np.array(p,int) if p else None
exec(s[s.index("def view("):s.index("up=dict(")])
A=pickle.load(open('neckset.pkl','rb'));B=pickle.load(open('chest.pkl','rb'))
W=lambda v:v@F.T+nk            # neck frame to print frame
S=lambda p:np.stack([p[...,0],-p[...,2],p[...,1]],-1)   # standing: up is y
def item(v,t,col,N,off=0.):
    p,n,c=pts(S(W(np.asarray(v,float)+[0,0,off])),np.asarray(t,int),col,N);return p,n,c
flat=lambda c,t:np.tile(np.array(c,float),(len(t),1))
v,f,pc=ld('send/3_Reggie_chest_v12.3mf');cv,ct=B['chest'];o=np.r_[cv];w=W(cv);v=v-(v.min(0)+v.max(0))/2+(w.min(0)+w.max(0))/2;nv=(v-nk)@F
v2,f2,p2=ld('send/2_Reggie_neck_piece_v1.3mf');a,b=A['neck'];v2=v2-(v2.min(0)+v2.max(0))/2+(a.min(0)+a.max(0))/2
def scene(gn,gr):
    L=[item(nv,f,PAL[pc],14000000),item(v2,f2,PAL[p2],1500000,gn),item(*B['ring'],flat((200,120,70),B['ring'][1]),700000,gr),item(*B['switch'],flat((210,40,40),B['switch'][1]),150000)]
    return L
c0=np.array([134.,-85,165])
from concurrent.futures import ProcessPoolExecutor
def go(k): return [lambda:view(scene(0,0),(.55,-1,.3),4.0,(1000,1000),c0),lambda:view(scene(95,48),(.75,.55,.75),3.3,(1000,1000),c0+[0,-20,30])][k]()
if __name__=='__main__':
    with ProcessPoolExecutor(2) as e: a,b=list(e.map(go,(0,1)))
    W_=Image.new('RGB',(2000,1080),(244,244,244));W_.paste(a,(0,70));W_.paste(b,(1000,70));d=ImageDraw.Draw(W_);ft=ImageFont.truetype(sorted(glob.glob('/usr/share/fonts/**/DejaVuSans.ttf',recursive=True)+glob.glob('/usr/share/fonts/**/LiberationSans-Regular.ttf',recursive=True))[0],30)
    d.text((60,30),'Together, from the front',font=ft,fill=(30,30,30));d.text((1060,30),"Apart, from behind: neck, lock ring (orange), chest, nap switch (red)",font=ImageFont.truetype(ft.path,24),fill=(30,30,30));W_.save('send/reggie_chest_v12_picture.png')
