from disc import *
from PIL import Image,ImageDraw,ImageFont
d=pickle.load(open('../neckset.pkl','rb'));G={k:(v,t) for k,(v,t) in d.items()}
def gm(m): g=m.to_mesh();return np.asarray(g.vert_properties)[:,:3].astype(float),np.asarray(g.tri_verts)
W,H=2050,2480
def view(az,el):
    a,e=np.radians([az,el]);r=np.array([-np.sin(a),np.cos(a),0]);f=np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)]);return np.array([r,np.cross(f,r),f])
I=np.full((H,W,3),246.);Zb=np.full((H,W),-1e9)
def draw(m,col,R,s,cx,cy,dz=0):
    v,t=m;p=(v+[0,0,dz])@R.T;x=cx+p[:,0]*s;y=cy-p[:,1]*s;z=p[:,2];q=v@R.T
    n=np.cross(q[t[:,1]]-q[t[:,0]],q[t[:,2]]-q[t[:,0]]);l=np.linalg.norm(n,axis=1)+1e-12;n/=l[:,None]
    for i in np.where(n[:,2]>0)[0]:
        X=x[t[i]];Y=y[t[i]];x0,x1=int(np.floor(X.min())),int(np.ceil(X.max()));y0,y1=int(np.floor(Y.min())),int(np.ceil(Y.max()))
        if x1<0 or y1<0 or x0>=W or y0>=H: continue
        x0,y0=max(x0,0),max(y0,0);gx,gy=np.meshgrid(np.arange(x0,min(x1+1,W)),np.arange(y0,min(y1+1,H)));D=(Y[1]-Y[2])*(X[0]-X[2])+(X[2]-X[1])*(Y[0]-Y[2])
        if abs(D)<1e-9: continue
        a=((Y[1]-Y[2])*(gx-X[2])+(X[2]-X[1])*(gy-Y[2]))/D;b=((Y[2]-Y[0])*(gx-X[2])+(X[0]-X[2])*(gy-Y[2]))/D;c=1-a-b;Z=a*z[t[i,0]]+b*z[t[i,1]]+c*z[t[i,2]]
        k=(a>-.001)&(b>-.001)&(c>-.001)&(Z>Zb[gy,gx]);sh=.45+.55*max(0,n[i]@np.array([-.35,.6,.72]));Zb[gy[k],gx[k]]=Z[k];I[gy[k],gx[k]]=np.array(col)*sh
hd=cyl(62,Z1-6.5,40)-cyl(50.75,0,Z1)-cyl(45,0,60)-cyl(58,Z1+7.5,60);hd=hd-box(-80,80,-80,0,-5,80)
sus=(box(-35.5,35.5,-35.5,35.5,-6,-4.5)+box(-35.5,35.5,-35.5,35.5,1.5,3)+cyl(28,-6,3))-cyl(18,-7,4)-MA.batch_boolean([cyl(2.2,-9,9).translate((x*29.5,y*29.5,0)) for x in(1,-1) for y in(1,-1)],mf.OpType.Add)
tabs=lambda zb,g:MA.batch_boolean([place(tab.rotate((0,0,g)).translate((0,0,zb)),a) for a in ANG],mf.OpType.Add)
R=view(-65,24);s=5.0;cx=520
L=[('His head, bottom part, cut open',gm(hd),(205,150,95),230),('4 clamps, new',gm(tabs(0,0)),(235,150,45),187),('Head disc, new',gm(disc),(176,130,205),145),('Metal lazy Susan, carries his weight',gm(sus),(190,192,196),108),('Mounting plate, file 04',G['deck'],(85,135,190),72),('Neck, already printed',G['neck'],(105,85,70),10),('Servo link, new',gm(link),(225,95,85),-66),('Servo',G['servo'],(60,60,68),-76),('Servo plate, file 04',G['plate'],(110,165,115),-121)]
F=lambda k:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',k)
lab=[]
for n,m,c,dz in L:
    draw(m,c,R,s,cx,1400,dz);v=m[0]+[0,0,dz];p=v@R.T;lab.append((n,1400-(p[:,1].min()+p[:,1].max())/2*s))
# close views of the clamps from above
R2=view(-65,48);S=5.2
for cy,g in((640,-90),(1500,0)):
    draw(gm(disc),(176,130,205),R2,S,1690,cy);draw(gm(tabs(Z1+7.5,g)),(235,150,45),R2,S,1690,cy)
    if g==0: draw(gm(hd),(205,150,95),R2,S,1690,cy)
im=Image.fromarray(I.clip(0,255).astype('uint8'));q=ImageDraw.Draw(im)
q.text((1080,40),"How Reggie's head goes on",font=F(52),fill=(30,30,30))
for n,y in lab: q.text((960,y-16),n,font=F(27),fill=(30,30,30))
q.text((1400,330),'Clamps turned in: the head slides over them',font=F(24),fill=(30,30,30));q.text((1400,1040),'Clamps swung out: they hold his head down',font=F(24),fill=(30,30,30))
q.text((40,2425),'The servo only turns him. The metal lazy Susan carries the weight. No glue.',font=F(28),fill=(30,30,30))
im.save('reggie_head_disc_and_clamp_v1_picture.png')
