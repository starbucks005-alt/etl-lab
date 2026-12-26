import glob,pickle,sys
s=open('rend.py').read();exec(s.split("z=zipfile.ZipFile(")[0].replace("P=pickle.load(open('neckset.pkl','rb'));",""));exec(s[s.index("def view("):s.index("up=dict(")])
D=pickle.load(open('tj.pkl','rb'));O=D['P'];cu=(196,112,66);k=int(sys.argv[1])
PC={'4':(48,46,52),'8':(196,142,82),'0C':(112,64,38),'1C':(232,220,190),'':(48,46,52)}
# dog upright: back of the dog toward +Y', up = -y
Sd=lambda p:np.stack([p[...,0],p[...,2],-p[...,1]],-1)
def it(v,t,c,N):
    p,n,c=pts(np.asarray(v,float),np.asarray(t,int),np.asarray(c,float),N);return p,n,c
def turn(I,a):
    a=np.radians(a);M=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]);return (I[0]-O)@M.T+O,I[1]@M.T,I[2]
col=lambda C:np.array([PC[c] for c in C],float)
v,t,c=D['rear'];rear=it(v,t,col(c),6500000);v,t,c=D['tail'];tail=it(v,t,col(c),2200000)
sock=it(*D['sock'],np.tile(cu,(len(D['sock'][1]),1)),2500000);mv=it(*D['mv'],np.tile(cu,(len(D['mv'][1]),1)),2000000)
sd=lambda I:(Sd(I[0]),Sd(I[1]),I[2])
views=[((.75,1,.45),4.2,0,(700,760),(4,12,0)),((0,1,.35),4.2,0,(700,760),(0,10,0)),((0,1,.9),3.6,-15,(700,760),(0,20,0)),((0,1,.9),3.6,15,(700,760),(0,20,0))]
d,sc,a,sz,o=views[k];c0=Sd(np.array([O[0],92.,165.]))+np.array(o)
view([sd(rear),sd(sock),sd(turn(mv,a)),sd(turn(tail,a))],d,sc,sz,c0).save(f'tv{k}.png')
