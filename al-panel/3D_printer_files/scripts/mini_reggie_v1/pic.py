import sys,pickle,numpy as np; from PIL import Image; from multiprocessing import Pool
from dog import HEADUP,FN,HUB_Z,hub,arr,servo
from base import *
O=pickle.load(open('base.pkl','rb')); d=dict(np.load('dogout.npz'))
C4=np.array([(42,42,47),(176,126,76),(110,72,50),(204,118,68)]); BK=(34,34,38); CU=(204,118,68); GR=(74,150,58); RED=(196,62,44)
def light(V,F,C,L=np.array([.45,-.55,.7])): return V,F,C
def scene(open_=False,turf=False,boxes=True,lid_=True,dog=True):
    S=[]; a=S.append; bk=GR if turf else BK; cu=(96,176,78) if turf else CU
    def put(k,c,f=None):
        V,F=O[k]; a((V if f is None else f(V),F,c))
    put('box',bk); put('nose',bk); put('tail',bk)
    if not turf: [puff_(S,O[k],k) for k in('box_cu','nose_cu','tail_cu')]
    if lid_: put('lid',GR); put('bowl',CU)
    if dog: a((d['W'],d['T'],C4[d['c']])); a((d['Wh']+HEADUP,d['Th'],C4[d['ch']]))
    def dr(V):
        if not open_: return V
        t=-np.radians(open_); p=np.array(PIV); q=V[:,:2]-p; return np.c_[q[:,0]*np.cos(t)-q[:,1]*np.sin(t)+p[0],q[:,0]*np.sin(t)+q[:,1]*np.cos(t)+p[1],V[:,2]]
    put('door',bk,dr); a((dr(pout(O['door_cu'][0],'x')),O['door_cu'][1],CU)); put('lock',CU,dr)
    if open_:
        put('shelf',bk)
        def lk(V): y,z=LK; q=V[:,1:]-[y,z]; return np.c_[V[:,0],y-q[:,1],z+q[:,0]]
        put('cam',BK,lambda V:dr(lk(V)))
        al,t,r=O['dinner'],O['din_t'],O['din_r']
        if boxes:
            for i in range(3):
                for j in range(2):
                    y=-12-45+45*i; x=ROWX-FT*j-.4*j
                    for q in('tray','cover'):
                        if j==0 or q=='tray': V,F=arr(boxed(y,x,q)); a((V,F,RED))
                    if j==0: a((np.array([[x+.05,y-17,SHZ+22-17],[x+.05,y+17,SHZ+22-17],[x+.05,y+17,SHZ+22+17],[x+.05,y-17,SHZ+22+17]]),np.array([[0,1,2],[0,2,3]]),(240,236,226)))
    # dinner in the bowl
    if lid_:
        for k,c in(('dinner',(112,70,44)),('din_t',(222,176,96)),('din_r',(178,44,36))): V,F=O[k]; e=0 if k=='dinner' else .06; a((V+[BOWL[0],BOWL[1],2.05+e],F,c))
    return S
def pout(V,ax): return V+[.05,0,0]
def puff_(S,m,k):
    V,F=m; V=V.copy(); 
    if k=='box_cu': V[:,0]+=np.sign(V[:,0])*.05
    else: V[:,1]+=np.sign(V[:,1])*.05
    S.append((V,F,CU))
def job(a):
    from ren import render; kw,v,wh,ss=a; return render(scene(**kw),v,W=wh[0],H=wh[1],ss=ss,bg=(236,238,241))
if __name__=='__main__':
    J=[(dict(),(1,-.42,.42),(1200,1000),1),(dict(open_=88),(1,-.15,.3),(1200,1000),1),(dict(),(-.55,1,.35),(1200,1000),1),(dict(turf=True),(1,-.42,.42),(1200,1000),1)]
    with Pool(4) as p: I=p.map(job,J)
    im=Image.new('RGB',(2400,2000)); [im.paste(x,((i%2)*1200,(i//2)*1000)) for i,x in enumerate(I)]; im.save('p1.png')
