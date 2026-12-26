import glob
s=open('rend.py').read();exec(s.split("z=zipfile.ZipFile(")[0].replace("P=pickle.load(open('neckset.pkl','rb'));",""));exec(s[s.index("def view("):s.index("up=dict(")])
from base3 import nk,F,V,T,L
from scipy.spatial import cKDTree
Q=pickle.load(open('set13.pkl','rb'));A=pickle.load(open('neckset.pkl','rb'));B=pickle.load(open('chest.pkl','rb'))
Sd=lambda p:np.stack([p[...,0],-p[...,2],p[...,1]],-1);cu=(196,112,66)
tr=cKDTree(V[T].mean(1))
def it(v,t,col,N,fur=False):
    p,n,c=pts(np.asarray(v,float),np.asarray(t,int),np.tile(np.array(col,float),(len(t),1)),N)
    if fur:
        d,i=tr.query(p,workers=-1);c=np.where(((d<2.2)&(((p-nk)@F)[:,2]<-.6))[:,None],PAL[L[i]],PAL[0])
    return Sd(p),Sd(n),c
w=lambda v:np.asarray(v,float)@F.T+nk
I=[it(*Q['chest'],PAL[0],9000000,True),it(w(A['neck'][0]),A['neck'][1],PAL[0],2500000,True),it(*Q['strap'],cu,1500000),it(*Q['armL'],cu,400000),it(*Q['armR'],cu,400000),it(*Q['shield'],cu,900000),it(w(B['switch'][0]),B['switch'][1],(25,25,28),100000)]
c0=np.array([134.,-85,118])
a=view(I,(.75,-1,.25),3.75,(1000,1080),c0+[0,0,-2]);b=view(I,(1,-.12,.2),4.2,(1000,1080),c0+[0,0,3])
W=Image.new('RGB',(2000,1080));W.paste(a,(0,0));W.paste(b,(1000,0));d=ImageDraw.Draw(W);ft=ImageFont.truetype(sorted(glob.glob('/usr/share/fonts/**/DejaVuSans.ttf',recursive=True)+glob.glob('/usr/share/fonts/**/LiberationSans-Regular.ttf',recursive=True))[0],28);d.text((30,1030),'New chest with robot parts, front',font=ft,fill=(30,30,30));d.text((1030,1030),'His left side',font=ft,fill=(30,30,30));W.save('send/reggie_chest_robot_parts_look_v1.png')
