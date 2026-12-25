"""Both front legs on Reggie's front body. The body is rebuilt from outlines every 4 mm, so its fur is smoother than the real one and its colors are only close. The side arm and shoulder disc on the body are a proposal for the next front body file."""
from pics import *; from body import load_body; from scipy.ndimage import gaussian_filter
import body
v,f=load_body(2.2); f=f[:,::-1]; c=v[f].mean(1); rng=np.random.default_rng(4); N=gaussian_filter(rng.normal(size=(60,60,60)),1.6); N/=N.std(); X0=50.6
n=N[tuple(((c-[X0,60,300])/6+30).astype(int).clip(0,59).T)]; side=np.abs(c[:,0]-X0)
black=((c[:,1]+n*9>160)&(c[:,2]>185))|(c[:,2]+n*8>300)|((side+n*5>98)&(c[:,2]<215)&(c[:,1]>135)); brown=~black&(((c[:,1]+n*9>150)&(c[:,2]>185))|(c[:,2]+n*8>288)|((side+n*5>93)&(c[:,2]<215)&(c[:,1]>130)))
B=(v,f,np.where(black[:,None],CC[0],np.where(brown[:,None],CC[2],CC[1])))
def arm(o,flip):                    # follows on from the disc on the leg
    fa=o['fa']; h=62.; vv=v if not flip else np.stack([2*X0-v[:,0],v[:,1],v[:,2]],1); fx=lambda y,z:200-float(ray(vv,f if not flip else f[:,::-1],(200,y,z),(-1,0,0))[0]); z0,y0=160.6,151.; z1,y1=160.05+44,154.
    a=np.array([fx(y0,166)-.5,y0,z0]); b=np.array([fx(y1,z1)-.5,y1,z1]); d=b-a; L=np.linalg.norm(d); F_=frame(a,np.cross(np.cross(d,[1,0,0]),d)*np.sign(np.cross(np.cross(d,[1,0,0]),d)[0]),d)
    sil=CS.square((L,10.)).translate((0,-5)); d2=CS.circle(13.5,128).translate((L,0)); S_=off(off(sil+d2,3),-3)^CS.square((200,99)).translate((0,-49)); m=ex(S_,-4,2.6)+ex(d2,-4,3.6)+ex(off(d2,-.6),3.5,4.4)
    m=m-(cyl(11,3.4,9,128)-cyl(9.2,0,9,128)).translate((L,0,0))-cyl(HEAD+1.4,3.0,9).translate((L,0,0))+(cyl(HEAD+.2,2,4.4)-hexa(3,3.4,9)).translate((L,0,0))
    for k in(9,22): m=m-(cyl(2.4,1.8,9,32)-cyl(1.6,0,9,32)).translate((k,0,0))
    return m.transform(F_)
L=make('left',True); R=make('right',False); shift=lambda Q,x:[(w+[x,0,0],g,c_) for w,g,c_ in Q]
dxr=-(84.3+84.18)
parts=[B]+P(L)+[(*arr_(arm(L,False)),CU)]
w,g=arr_(arm(R,True)); parts+=[(w*[-1,1,1]+[270+dxr,0,0],g[:,::-1],CU)] if False else []
parts+=shift(P(R,flip=True),dxr)
w,g=arr_(arm(L,False)); parts+=[(w*[-1,1,1]+[2*X0,0,0],g[:,::-1],CU)]
S=Image.new('RGB',(1900,1200)); S.paste(render(parts,(.52,-.85,.16),W=1100,H=1200,ss=2,bg=(214,212,208)),(0,0)); S.paste(render(parts,(1,-.12,.1),W=800,H=1200,ss=2,bg=(214,212,208)),(1100,0)); S.save('scene.png')
