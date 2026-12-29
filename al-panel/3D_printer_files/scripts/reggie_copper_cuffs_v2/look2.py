exec(open('band/asm2.py').read().split("\nif __name__")[0])
s_=open('rend.py').read();exec(s_.split("z=zipfile.ZipFile(")[0].replace("P=pickle.load(open('neckset.pkl','rb'));",""));exec(s_[s_.index("def view("):s_.index("up=dict(")])
import glob
cu=(196,112,66);ivory=(236,222,186);fur=(92,84,78)
ft=lambda n:ImageFont.truetype(sorted(glob.glob('/usr/share/fonts/**/DejaVuSans.ttf',recursive=True)+glob.glob('/usr/share/fonts/**/LiberationSans-Regular.ttf',recursive=True))[0],n)
Sd=lambda p:np.stack([p[...,0]-135,p[...,2]-120,p[...,1]-135],-1)   # nose at +y, belly down
def it(m,col,N):
    v,t=gm(m);p,n,c=pts(v.astype(float),t.astype(int),np.tile(np.array(col,float),(len(t),1)),N);return Sd(p),Sd(n)+[135,120,135],c
def main():
    I=[]
    for k in('front','middle','rear'): I.append(it(W[k],fur,4000000))
    for k in JT: I.append(it(W['leg_'+k],fur,1200000))
    for k in('B1','B2','cuff_RL','cuff_RR','cuff_FL','cuff_FR','tail_sock','tail_mv','strap','armL','armR','shield'): I.append(it(W[k],cu,1200000))
    A1=view(I,(1,.35,.22),2.45,(1180,900),np.array([0,0,-35.]));A2=view(I,(-.75,-.9,.3),2.45,(1000,900),np.array([0,0,-35.]))
    w=Image.new('RGB',(2180,900));w.paste(A1,(0,0));w.paste(A2,(1180,0));w.save('band/dog2.png')
main()
