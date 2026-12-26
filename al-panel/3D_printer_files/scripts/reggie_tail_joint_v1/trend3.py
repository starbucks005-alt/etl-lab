import sys;sys.argv=['x','0'];src=open('trend2.py').read();exec(src[:src.index("views=[")])
from tpack import L
cols=[(196,112,66)]*9;I=[]
from tbase import gm
for k,m in L.items():
    v,t=gm(m);p,n,c=it(v,t,np.tile((196,112,66),(len(t),1)),1600000 if k=='plate' else 700000);I.append((p*[-1,1,1] if False else p,n,c))
view(I,(-.35,-1,1.1),3.6,(1100,760),np.array([130,125,12.])).save('tl.png')
