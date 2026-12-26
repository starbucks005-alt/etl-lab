import sys,pickle
o=sys.argv[1];sys.argv=['x','0'];src=open('trend2.py').read();exec(src[:src.index("views=[")])
from tbase import *
so,out=pickle.load(open('align.pkl','rb'))
def legI(f,sh):
    V,T,C=load3(f);W=np.column_stack([V[:,0]+sh[0],231.4+(159.8-V[:,2]),V[:,1]+sh[1]]);return it(W,T,col(C),900000)
V,T,C=load3(FR);I=[sd(it(V,T,col(C),2600000)),sd(legI(FRR,out['R',0,'as is'][0])),sd(legI(FL,out['L',1,'as is'][0]))]
V,T,C=load3(FM);C=C if o=='old' else np.load(f'mid_code_{o}.npy');I.append(sd(it(V*[1,-1,-1]+[-.1,259.9,0],T,col(C),2600000)))
view(I,(1,-.35,.35),1.75,(690,760),Sd(np.array([135.,190.,0.]))).save(f'ma_{o}.png')
