import sys,pickle
o=sys.argv[1];sys.argv=['x','0'];src=open('trend2.py').read();exec(src[:src.index("views=[")])
from tbase import *
so,out=pickle.load(open('align.pkl','rb'))
def legI(f,sh):
    V,T,C=load3(f);W=np.column_stack([V[:,0]+sh[0],231.4+(159.8-V[:,2]),V[:,1]+sh[1]]);return it(W,T,col(C),900000)
V,T,C=load3(FR);I=[sd(it(V,T,col(C),2600000)),sd(legI(FRR,out['R',0,'as is'][0])),sd(legI(FL,out['L',1,'as is'][0]))]
v_,f_,c_,_,_=pickle.load(open("mid3.pkl","rb"));I.append(sd(it(v_*[1,-1,-1]+[-.1,259.9,0],f_,col(c_),2600000)))
A_=view(I,(1,-.35,.35),1.75,(690,760),Sd(np.array([135.,190.,0.])));B_=view(I,(-.9,-.75,.45),1.75,(690,760),Sd(np.array([135.,190.,0.])));from PIL import Image as Im;W=Im.new("RGB",(1390,760),"white");W.paste(A_,(0,0));W.paste(B_,(700,0));W.save("send/reggie_middle_most_oak_v5.png")
