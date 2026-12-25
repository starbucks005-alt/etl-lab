# STOPPED by Dr. O, 2026-12-25. Unfinished and not checked. Do not print anything made from this file.
"""Reggie's white light box, v1. It slips in behind the heart sheet, in front of the round board's glowing band.
World axes as in the front torso file, measured from the panel centre: x across, y toward the neck, z out of the chest.
Run: python reggie_light_box.py OUTPUT_FOLDER   (never writes over a file that is there)"""
import os,sys
from reggie_heart_parts import *
TILT=np.radians(12.0)
OPX,OPY=31.0,26.0             # half size of the way in through the chest
GLOW=28.0                     # heart sheet to the front of the glowing band
SHEET=-(T+IT)/np.cos(TILT)    # back of the heart sheet at mid height
BANDZ=SHEET-GLOW; BR=29.0; ZA=BANDZ-BR    # front of the band, board radius, height of the board's own axis
YL=-33.5                      # where the case meets the speaker rim; the band is 29.5 to 37.6 above it
Y=lambda h:YL+h
TF0=np.array([[1,0,0,0],[0,np.cos(TILT),-np.sin(TILT),0],[0,np.sin(TILT),np.cos(TILT),0]])
bx=lambda x0,x1,y0,y1,z0,z1:mf.Manifold.cube([x1-x0,y1-y0,z1-z0]).translate((x0,y0,z0))
TABS=[(s*12.25,t) for s in(-1,1) for t in(-1,1)]      # four small tabs behind the heart sheet keep the box from sliding back
def yround(prof):              # turn a (radius, y) outline round the board's axis
    return mf.Manifold.revolve(CS([prof]),128).transform(np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,ZA]],float))
def board():                   # 58 mm across, 48.8 mm tall, standing on its speaker end
    b=yround([(0,Y(-5.1)),(20,Y(-5.1)),(23.7,Y(-3)),(26.8,Y(0)),(29,Y(1)),(29,Y(43.7)),(0,Y(43.7))])
    for q in(-27,-41,-54,-67,-79,38):                 # five buttons and the on/off switch stick out a little
        a=np.radians(q); b=b+mf.Manifold.cube([2.5,2,4],True).translate((0,0,29.2)).rotate((0,q,0)).translate((0,Y(39.6),ZA))
    return b
def light_box():
    zb=BANDZ+.7; W=1.6
    m=ex(rr(61.2,51.2,2.0),zb,12)-ex(rr(58,48,1.0),zb+W,13)
    m=m+bx(-29.5,29.5,-24.5,-23.2,zb,12)              # thicker floor, with a shallow place for a short strip of lights
    m=m-bx(-26,26,-24.0,-23,-27.5,-16.5)
    m=m-bx(-28.2,28.2,-4.8,4.8,zb-1,zb+W+.01)         # window for the glowing band
    m=m-bx(-7.5,7.5,4,Y(39.2)+4.3,zb-1,zb+W+.01)      # USB plug
    m=m-bx(12.5,23.5,4,Y(39.2)+3.2,zb-1,zb+W+.01)     # on/off switch
    m=m-bx(-26,-17,-23.2,-18,zb-1,zb+W+.01)           # the strip's wires
    lim=ex(CS.square((200,200),True),-80,-T-IT-.2).transform(TF0)
    tab=[]
    for x,t in TABS:
        tab.append(mf.Manifold.batch_hull([bx(x-3.75,x+3.75,min(t*24.5,t*27.3),max(t*24.5,t*27.3),-.4,0),bx(x-3.75,x+3.75,min(t*24.5,t*25.5),max(t*24.5,t*25.5),-2.1,0)]).transform(TF0@np.vstack([np.c_[np.eye(3),[0,0,-T-IT-.2]],[0,0,0,1]])))
    for q in tab: m=m+(q-ex(rr(58,48,1.0),-60,60))
    return (m^lim)-bx(-8.2,8.2,-30,-24.3,-T-IT-2.3,0).transform(TF0)       # room for the two pads on the heart sheet
def tab_pockets():             # in the chest: pockets for the tabs, and for the two pads on the heart sheet
    o=[bx(x-4.1,x+4.1,min(t*25,t*27.8),max(t*25,t*27.8),-T-IT-2.35,-T-IT) for x,t in TABS]+[bx(-8.5,8.5,-29.2,-24,-T-IT-2.35,-T-IT)]
    return mf.Manifold.batch_boolean(o,mf.OpType.Add).transform(TF0)
if __name__=="__main__":       # prints on its back plate, open side up
    m=light_box(); print(m.status(),len(m.decompose()),"cm3 %.1f"%(m.volume()/1000),[round(v,1) for v in m.bounding_box()],"board clash",(m^board()).volume())
    v,t=flat(m,False); write(os.path.join(sys.argv[1],"10_Reggie_heart_light_box_white_v1.3mf"),v,t,np.zeros(len(t),int),[("White","#F6F6F2")],None)
