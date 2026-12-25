from base import *; import time; t=time.time(); O={}
O['box'],O['box_cu']=make_box(); O['nose'],O['nose_cu']=panel(0); O['tail'],O['tail_cu']=panel(1); O['door'],O['door_cu'],tb=door(); O['lock']=lock(); O['cam']=cam(); O['lscrew']=lock_screw(); O['shelf']=shelf(); O['lid']=lid(); O['bowl']=bowl(); O['window']=window(); O['holder']=holder(); O['reader']=reader(); O['board']=board(); O['usb']=socket_body(); O['dinner'],O['din_t'],O['din_r']=dinner(); O['tray'],O['cover']=foodbox()
print('letters',np.round(tb,1))
for k,m in O.items(): b=np.array(m.bounding_box()); print(k,m.status().name,round(m.volume()/1000,1),'cm3',len([q for q in m.decompose() if q.volume()>.01]),np.round(b,1),(b[3:]-b[:3]).round(1))
import pickle; pickle.dump({k:arr(m) for k,m in O.items()},open('base.pkl','wb')); print(time.time()-t)
