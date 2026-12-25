"""Reggie's heart hatch: the metal shield is the door, the round board stands behind it. Dr. O's design, 2026-12-25.
Makes the shield (door v4) and the small white heart sheet (v4), and holds the sizes the front torso script uses.
Axes: x across, y toward the neck, z out of the chest, 0 = back of the shield, which leans 12 degrees with the chest.
Run: python reggie_heart_hatch.py OUTPUT_FOLDER   (never writes over a file that is there)"""
import os,sys
from reggie_heart_parts import cr,heart,off,ex,rr,cyl,ring,write,flat,CS,mf,np
ST=3.0; SHT=3.0               # shield thickness, heart sheet thickness
HW4=32.0                      # heart width
SEAT4=1.6                     # screw heads sit 1.6 mm in front of the shield's back, in round recesses
def outline(P):
    h=cr(np.array(P,float)); q=np.vstack([h,(h[1:-1]*[-1,1])[::-1]]); a=np.sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]); return CS([q if a>0 else q[::-1]])
SH=outline([(0,29),(13,29),(25,29.1),(33,29.7),(39.5,30.6),(43.6,29),(44.6,24.5),(42.6,17),(39.9,7),(37.7,-3),(35.5,-12),(32.6,-20),(27,-27),(18.5,-32.6),(9,-35.2),(0,-35.8)])
INS4=heart(HW4,11.8)
SCR4=[(s*x,y) for s in(-1,1) for x,y in((38.0,24.5),(10.0,-29.7))]     # a harness strap can go under the two upper ones later
RIV=[(s*x,y) for s in(-1,1) for x,y in((12.5,25.6),(26,25.7),(38.2,13.5),(35,1),(32.2,-11),(26,-21.8))]+[(0,-32)]
bx=lambda x0,x1,y0,y1,z0,z1:mf.Manifold.cube([x1-x0,y1-y0,z1-z0]).translate((x0,y0,z0))
SHEET4=off(SH,-2.0)^CS.square((44,80)).translate((-22,-53))            # tall and narrow: rests on the chest above and below the way in
# the round board, from the maker's drawing: 58 mm across, 48.8 mm tall, standing on its speaker end
BANDZ=-34.13; BR=29.0; ZA=BANDZ-BR; GLOW=-SHT/np.cos(np.radians(12))-BANDZ     # front of the glowing band, board radius, board's own axis, sheet to band
YL=-33.5; Y=lambda h:YL+h     # YL is where the case meets the speaker rim; the band is 29.5 to 37.6 above it
UP=14.9                       # the board goes in this much high, then drops into its holder
def yround(prof): return mf.Manifold.revolve(CS([prof]),128).transform(np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,ZA]],float))   # (radius, y) outline turned round the board's axis
def board():
    b=yround([(0,Y(-5.1)),(20,Y(-5.1)),(23.7,Y(-3)),(26.8,Y(0)),(29,Y(1)),(29,Y(43.7)),(0,Y(43.7))])
    for q in(-27,-41,-54,-67,-79,38): b=b+mf.Manifold.cube([2.5,2,4],True).translate((0,0,29.2)).rotate((0,q,0)).translate((0,Y(39.6),ZA))   # five buttons and the on/off switch
    return b
SIL=CS([[(-20,Y(-5.1)),(20,Y(-5.1)),(23.7,Y(-3)),(26.8,Y(0)),(29,Y(1)),(29,Y(43.7)),(-29,Y(43.7)),(-29,Y(1)),(-26.8,Y(0)),(-23.7,Y(-3))]])+CS.square((61,5)).translate((-30.5,Y(37.1)))
WAY=off(CS.batch_hull([SIL]).translate((0,UP)),.6)                     # the way in: the board's own outline and 0.6 mm
def shield():
    m=ex(SH,0,ST-.8)
    for i in range(4): m=m+ex(off(SH,-(i+.5)*.2),ST-.82+i*.2,ST-.6+i*.2)
    o=ex(INS4,-1,ST+1)
    for i in range(6): o=o+ex(off(INS4,1.2-(i+.5)*.2),ST-(i+1)*.2,ST-i*.2+(1 if i==0 else 0))
    m=m-o
    for x,y in SCR4: m=m-cyl(x,y,-1,9,1.7,48)-cyl(x,y,SEAT4,9,3.4,64)
    for x,y in RIV: m=m-(cyl(x,y,ST-.8,ST+1,2.8,64)-cyl(x,y,ST-1,ST-.59,2.1,64)-cyl(x,y,ST-.6,ST,2.1,64,1.6))   # a groove leaves a rivet head, so the face stays flat
    return m
def sheet():                  # sits flush in the chest behind the shield, with the two lower screws through it
    m=ex(SHEET4,-SHT,0)
    for x,y in SCR4: m=m-cyl(x,y,-SHT-1,1,1.7,48)
    return m
def screw(x,y): return cyl(x,y,SEAT4-12,SEAT4+.01,1.5,32)+cyl(x,y,SEAT4,SEAT4+2,2.9,48)
if __name__=="__main__":       # both print face down
    O=sys.argv[1]; m=shield(); print(m.status(),len(m.decompose()),"cm3 %.1f"%(m.volume()/1000),[round(v,1) for v in m.bounding_box()])
    v,t=flat(m,True); write(os.path.join(O,"8_Reggie_heart_shield_metal_v4.3mf"),v,t,np.zeros(len(t),int),[("Metal color","#8C6239")],None)
    m=sheet()
    for k in range(4): m=m+ring().translate((-15+k*10.0,-42.5,-SHT))
    v,t=flat(m,False); write(os.path.join(O,"9_Reggie_heart_insert_white_PETG_and_4_screw_rings_v4.3mf"),v,t,np.zeros(len(t),int),[("White translucent PETG","#F4F4F0")],None); print(len(m.decompose()),"pieces",sheet().bounding_box())
