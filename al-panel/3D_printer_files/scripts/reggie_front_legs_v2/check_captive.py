"""Can an ankle nut get out? 0.2 mm cubes. A 3.9 mm ball fits inside a lock nut (4.0 tall, 5.5 across) whichever way it turns, so where the ball cannot go the nut cannot go."""
import sys; from build import *; from skimage.draw import polygon2mask; from scipy.ndimage import distance_transform_edt as edt,label
side=sys.argv[1]; o=make(side,side=='left'); h=.2
for k,f in enumerate(o['fj']):
    inv=np.linalg.inv(np.vstack([f,[0,0,0,1]]))[:3]; J=lambda m:up(m).transform(inv)      # joint axes: x up, y sideways, z out
    lo=np.array([-22,-16,-24.]);n=(210,230,170); box=MM.cube([42,46,34]).translate(tuple(lo))
    def vox(m):
        m=(J(m)^box); g=np.zeros(n,bool)
        for q in range(n[2]):
            for p in m.slice(lo[2]+(q+.5)*h).to_polygons(): g[:,:,q]^=polygon2mask(n[:2],(p-lo[:2])/h-.5)
        return g
    L,F=vox(o['leg']),vox(o['foot']); seat=((np.array([0,0,-BW-NUT_H/2-.1])-lo)/h).astype(int)
    for nm,g in(('foot on, screw out',L|F),('foot off',L)):
        D=edt(~g)*h; l,_=label(D>=1.85); s=l[tuple(seat)]
        if s==0: s=l[tuple(slice(a-3,a+4) for a in seat)].max()
        i=np.argwhere(l==s)*h+lo if s else np.zeros((1,3)); edge=any((l==s).take(e,ax).any() for ax in range(3) for e in(0,-1)) if s else None
        print(side,'nut',k+1,nm,'| can reach the open' if edge else '| trapped','| ball centre moves over',(i.min(0)).round(1).tolist(),'to',i.max(0).round(1).tolist())
    nut=lambda dy,dz=0:(hexa(NUT_AF,-BW-NUT_H+dz,-BW+dz).rotate((0,0,90)) if 0 else hexa(NUT_AF,-BW-NUT_H+dz,-BW+dz).rotate((0,0,HX))).translate((0,dy,0))
    for HX in(0,30): print('   nut in seat, flats turned',HX,'overlap',round((J(o['leg'])^nut(0)).volume(),2))

    HX=min((0,30),key=lambda a:[globals().__setitem__('HX',a),(J(o['leg'])^nut(0)).volume()][1])
    print('   slide sideways, worst overlap at each step',[(round(y,1),round((J(o['leg'])^nut(y,0)).volume(),2)) for y in np.arange(0,SL+.1,.8)],'out through the window',[(z,round((J(o['leg'])^nut(SL,z)).volume(),2)) for z in(-.2,1,3,5)],'foot in the way',[(z,round((J(o['foot'])^nut(SL,z)).volume(),1)) for z in(0,1,2,3,5)])
    tip=cyl(1.5,1.4-10,1.4,24); print('   M3 x 10 screw: past the nut',round(BW*-1-NUT_H-(1.4-10),2),'mm, wall in front of the point',round(-9.5- -10.6,2),'overlap with leg',round((J(o['leg'])^tip).volume(),2),'collar material left of the shield',round((J(o['leg'])^cyl(2.5,-10.6,-9.5)).volume()/(np.pi*6.25*1.1),2))
