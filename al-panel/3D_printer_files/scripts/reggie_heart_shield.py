# STOPPED by Dr. O, 2026-12-25. Unfinished and not checked. Do not print anything made from this file.
"""Reggie's bronze heart shield, door v4. Look by Dr. O, 2026-12-25. Same four screws and same heart sheet as door v3.
A flat shield lies on the frame; a 72 x 84 mm step on its back fills the frame, as door v3 does. Local axes as in reggie_heart_parts.
Run: python reggie_heart_shield.py OUTPUT_FOLDER   (never writes over a file that is there)"""
import os,sys
from reggie_heart_parts import *
UPT=2.4                       # how far the shield stands in front of the frame
P=np.array([(0,45.4),(12,45.4),(23,45.8),(33,47.8),(42,51.6),(48.5,52.4),(51.6,48),(49.4,40),(45.4,28),(42.8,14),(41.8,0),(41.4,-14),(40.9,-28),(39.4,-39),(35.2,-46.5),(27.5,-52.3),(15,-56.6),(0,-58)],float)
def outline():
    h=cr(P); q=np.vstack([h,(h[1:-1]*[-1,1])[::-1]]); a=np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]); return CS([q if a>0 else q[::-1]])
SH=outline()
half=[(12.5,36.6),(40.4,28),(37.3,8),(36.4,-13),(18.5,-46.8)]          # rivets, besides the four screws
RIV=[(s*x,y) for s in(-1,1) for x,y in half]+[(0,-51.5)]
STRAP=[(s*45.2,45.6) for s in(-1,1)]                                   # one 3.4 mm hole in each upper corner, for a harness strap later
def shield():
    m=ex(DOOR,-T,.01)+ex(SH,0,UPT-.8)
    for i in range(4): m=m+ex(off(SH,-(i+.5)*.2),UPT-.81-.01+i*.2,UPT-.6+i*.2)
    o=ex(INS,-T-1,UPT+1)
    for i in range(6): o=o+ex(off(INS,1.2-(i+.5)*.2),UPT-(i+1)*.2,UPT-i*.2+(1 if i==0 else 0))
    m=m-o
    for x,y in SCREWS: m=m-cyl(x,y,-T-1,9,1.7,48)-cyl(x,y,0,9,3.5,64)-cyl(x,y,UPT-.6,UPT+.01,3.5,64,4.1)       # the head sits in a round recess
    for x,y in RIV: m=m-(cyl(x,y,UPT-.8,UPT+1,3.5,64)-cyl(x,y,UPT-1,UPT-.59,2.75,64)-cyl(x,y,UPT-.6,UPT,2.75,64,2.2))   # a groove leaves a rivet head, so the face stays flat
    for x,y in STRAP: m=m-cyl(x,y,-1,9,1.7,48)
    return m
if __name__=="__main__":       # prints face down
    m=shield(); print(m.status(),len(m.decompose()),"cm3 %.1f"%(m.volume()/1000),[round(v,1) for v in m.bounding_box()])
    v,t=flat(m,True); write(os.path.join(sys.argv[1],"8_Reggie_heart_door_shield_bronze_v4.3mf"),v,t,np.zeros(len(t),int),[("Bronze","#8C6239")],None)
