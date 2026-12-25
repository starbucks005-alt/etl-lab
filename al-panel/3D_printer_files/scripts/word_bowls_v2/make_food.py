#!/usr/bin/env python3
"""Shapes the pretend food for the word bowls. Dr. O's idea: each treat is one big piece molded to fit the bowl.

  python3 make_food.py OUTPUT_FOLDER

Writes STL files, one for each color, in mm for a bowl of size 1. The design file scales them with the bowl.
Needs numpy, scipy, scikit-image, manifold3d and pillow.
"""
import sys, os, struct, json
import numpy as np
from skimage.measure import marching_cubes
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter
import manifold3d as m3
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)
def grid(lo, hi, h=0.6):
    ax = [np.arange(a-2*h, b+2.01*h, h, dtype=np.float32) for a, b in zip(lo, hi)]
    return ax, np.meshgrid(*ax, indexing='ij', sparse=True), h
def smin(a, b, k):
    t = np.clip(0.5+0.5*(b-a)/k, 0, 1); return b+(a-b)*t-k*t*(1-t)
def smax(a, b, k): return -smin(-a, -b, k)
def noise(shape, s, seed):
    n = gaussian_filter(np.random.default_rng(seed).standard_normal(shape).astype(np.float32), s); return n/n.std()
def save(name, field, ax, h, tol=0.12):
    f = np.pad(field.astype(np.float32), 1, constant_values=5.0); f = np.where(np.abs(f) < .02, np.where(f < 0, -.02, .02), f).astype(np.float32)
    v, t, _, _ = marching_cubes(f, 0.0, spacing=(h,)*3)
    v = v + np.array([a[0]-h for a in ax])
    m = m3.Manifold(m3.Mesh(v.astype(np.float32), t[:, ::-1].astype(np.uint32)))
    if m.status() != m3.Error.NoError: raise SystemExit(f'{name}: {m.status()}')
    if m.volume() < 0: m = m3.Manifold(m3.Mesh(v.astype(np.float32), t.astype(np.uint32)))
    parts = [p for p in m.decompose() if p.volume() > 12]     # crumbs smaller than 12 mm3 are dropped
    m = m3.Manifold.batch_boolean(parts, m3.OpType.Add).simplify(tol)
    me = m.to_mesh(); v = np.asarray(me.vert_properties)[:, :3]; t = np.asarray(me.tri_verts)
    a = v[t]; n = np.cross(a[:,1]-a[:,0], a[:,2]-a[:,0]); n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-12
    rec = np.zeros(len(t), dtype=[('d','<f4',12),('a','<u2')]); rec['d'] = np.concatenate([n, a.reshape(-1,9)], 1)
    with open(f'{OUT}/{name}.stl', 'wb') as o: o.write(b'mm'.ljust(80)+struct.pack('<I', len(t))+rec.tobytes())
    print(f'{name}: {len(t)} triangles, {len(parts)} pieces, {m.volume()/1000:.1f} cm3, box', np.round(m.bounding_box(),1))
SOLID = {}
# Pegs that hold each treat: x, y in the bowl, radius, and how far it goes up into the treat. The peg is on the piece below.
PEGS = {'pizza': [(-20,24,4,4.5), (12,24,4,4.5)], 'ball': [(36,-32,5.5,12)], 'can': [(-28,8,4.5,9), (4,25,4.5,9)], 'wrapper': [(9,-40,4,9), (29,-32,4,9)], 'biscuit': [(-22,0,5,10), (22,0,5,10)], 'leaf': [(-7,-2,3.5,2.6), (9,-2,3.5,2.6)]}
HOST = {'leaf': 'biscuit'}; PEG_AT = {}
def under(name, x, y):
    """Height in the bowl of the treat's underside at x, y"""
    R, t = PLACE[name]; z = np.arange(20, 110, .05); L = [R[0,i]*(x-t[0])+R[1,i]*(y-t[1])+R[2,i]*(z-t[2]) for i in range(3)]
    s = sample(name, L) < 0; assert s.any(), (name, x, y); return z[np.argmax(s)]
def sample(name, L):
    from scipy.ndimage import map_coordinates
    d, ax, h = SOLID[name]; c = [(np.asarray(l)-a[0])/h for l, a in zip(L, ax)]; sh = np.broadcast(*c).shape
    return map_coordinates(d, [np.broadcast_to(x, sh) for x in c], order=1, cval=9.)
def colors(name, d, masks, ax, h):
    """masks: {color: field below 0 where that color goes}, the first that fits wins; the last takes the rest."""
    SOLID[name] = (np.broadcast_to(d, np.broadcast(*np.meshgrid(*ax, indexing='ij', sparse=True)).shape).astype(np.float32), ax, h)
    v, t, _, _ = marching_cubes(np.pad(SOLID[name][0], 1, constant_values=5.), 0., spacing=(h,)*3); w = np.cross(v[t[:,1]]-v[t[:,0]], v[t[:,2]]-v[t[:,0]]); a = np.linalg.norm(w, axis=1)
    nz = -w[:,2]/(a+1e-9); nz = nz if (v[t].mean(1)*w).sum() < 0 else -nz; zz = v[t][:,:,2].min(1); steep = (nz < -.87) & (zz > zz.min()+1.2)
    print(f'{name}: {a[steep].sum()/2:.0f} mm2 of undersides flatter than 30 degrees, on the bed {a[(nz<-.99)&(zz<zz.min()+.8)].sum()/2:.0f} mm2')
    if name in PEGS:                                                # a socket in the treat for each peg
        R, t = PLACE[name]; X, Y, Z = np.meshgrid(*ax, indexing='ij', sparse=True); B = [R[i,0]*X+R[i,1]*Y+R[i,2]*Z+t[i] for i in range(3)]
        for x, y, r, up in PEGS[name]:
            u = under(name, x, y); PEG_AT.setdefault(HOST.get(name, 'bed'), []).append((name, x, y, r, u, u+up))
            d = np.maximum(d, -np.maximum(np.hypot(B[0]-x, B[1]-y)-r-.25, np.abs(B[2]-u+20)-20-up-.4))
            print(f'  peg {2*r} mm across, {up} mm into {name}')
    left = d
    for c, k in list(masks.items())[:-1]:
        save(f'{name}_{c}', np.maximum(left, k), ax, h); left = np.maximum(left, -k)
    save(f'{name}_{list(masks)[-1]}', left, ax, h)
def cap(p, a, b, r):
    a, b = np.array(a, float), np.array(b, float); ab = b-a; q = sum((p[i]-a[i])*ab[i] for i in range(len(a)))/(ab@ab)
    q = np.clip(q, 0, 1); return np.sqrt(sum((p[i]-a[i]-q*ab[i])**2 for i in range(len(a))))-r
def poly(X, Y, pts):
    """signed distance to a polygon"""
    pts = np.array(pts, float); d = np.full(np.broadcast(X, Y).shape, 1e9); s = np.ones_like(d)
    for i in range(len(pts)):
        a, b = pts[i], pts[i-1]; e = b-a; wx, wy = X-a[0], Y-a[1]; t = np.clip((wx*e[0]+wy*e[1])/(e@e), 0, 1)
        d = np.minimum(d, (wx-e[0]*t)**2+(wy-e[1]*t)**2)
        c = np.stack(np.broadcast_arrays(Y >= a[1], Y < b[1], e[0]*wy > e[1]*wx)); s = np.where(c.all(0) | (~c).all(0), -s, s)
    return s*np.sqrt(d)
def text2d(word, height, X, Y, font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
    from PIL import Image, ImageDraw, ImageFont
    px = 0.1; f = ImageFont.truetype(font, int(height/px/0.73)); w = f.getlength(word)
    W, H = int(w+80), int(height/px*1.8); im = Image.new('L', (W, H)); ImageDraw.Draw(im).text((W/2, H/2), word, 255, f, anchor='mm')
    a = np.array(im) > 127; sd = (edt(~a)-edt(a))*px
    i = np.clip((X/px+W/2).astype(int), 0, W-1); j = np.clip((H/2-Y/px).astype(int), 0, H-1)
    out = np.hypot(np.maximum(np.abs(X)-W*px/2, 0), np.maximum(np.abs(Y)-H*px/2, 0)); return sd[j, i]+out
def rot(rx, ry, rz):
    rx, ry, rz = np.radians([rx, ry, rz]); c, s = np.cos, np.sin
    return np.array([[c(rz),-s(rz),0],[s(rz),c(rz),0],[0,0,1]]) @ np.array([[c(ry),0,s(ry)],[0,1,0],[-s(ry),0,c(ry)]]) @ np.array([[1,0,0],[0,c(rx),-s(rx)],[0,s(rx),c(rx)]])

treats = {}   # name: (function of its own x, y, z that gives a rough distance, place in the bowl, turn)

# ---- An old slice of pizza, with a bite out of its point. It lies flat to print.
def pizza_plan(X, Y):
    d = poly(X, Y, [(0,-62), (41,46), (0,54), (-41,46)])
    for c in ((-9,-43,10.5), (5,-46,11), (16,-38,8)): d = smax(d, c[2]-np.hypot(X-c[0], Y-c[1]), 1.0)
    return d
def pizza_body(X, Y, Z):
    plan = pizza_plan(X, Y); dough = np.maximum(plan-1.5, np.abs(Z-3.6)-3.6)
    arc = np.abs(Y-(51-0.0042*X*X)); lump = 1.3*np.sin(X/5.1+.6)+0.9*np.sin(X/2.9+2)
    crust = np.sqrt((arc/1.15)**2+(np.maximum(np.abs(X)-40, 0))**2+((Z-6.5))**2)-(8.6+lump*.7)
    return smin(dough, crust, 3)
def pizza():
    ax, (X, Y, Z), h = grid((-54,-48,0), (54,64,17)); sh = np.broadcast(X, Y, Z).shape
    n = noise(sh, 7, 1)
    body = pizza_body(X, Y, Z)-0.25*noise(sh, 2.5, 2)
    wav = 1.6*np.sin(Y/4.3+X/9)+1.1*np.sin(Y/2.6+1)
    plan = pizza_plan(X, Y)
    top = 8.6+0.7*n+1.0*np.exp(-(plan+4)**2/8)
    cheese = smax(np.maximum(plan-0.9-0.25*wav, Y-43+0.004*X*X+0.8*n), Z-top, 1.5)
    for x, y, l, w in ((-31.5,18,2.2,4.6),(30.5,16,3.4,4.4),(-20,-13,3.6,4.2),(23.5,-4,1.6,4)):   # drips down the edge
        cheese = smin(cheese, np.sqrt(np.maximum(np.maximum(l-Z, Z-7.5), 0)**2+(X-x)**2+(Y-y)**2)-w*.86, 2)
    cheese = np.maximum(cheese, 1.4-Z)
    pep = np.full(sh, 9., np.float32)
    for x, y, r in ((-13,24,11.5), (15,20,11.5), (1,-9,11)):
        q = np.hypot(X-x, Y-y); pep = np.minimum(pep, np.maximum(q-r-.4*np.sin(5*np.arctan2(Y-y, X-x)), np.abs(Z-9.6)-(1.7+0.9*np.exp(-(q-r+1.8)**2/3))))
    mold = np.full(sh, 9., np.float32)
    for x, y, r in ((1,36.5,8), (-24,6,6.5), (17,-1.5,5.5)):
        mold = np.minimum(mold, np.sqrt((X-x)**2+(Y-y)**2+((Z-8.6)*2.2)**2)-r-0.9*noise(sh, 2.2, int(r*10)))
    d = np.maximum(smin(smin(body, cheese, .6), np.minimum(pep, mold), .4), -Z)
    colors('pizza', d, {'pepperoni': pep-.02, 'mold': np.maximum(mold, 7.2-Z), 'cheese': cheese-.05, 'crust': None}, ax, h)
treats['pizza'] = (lambda X, Y, Z: np.minimum(pizza_body(X, Y, Z), np.maximum(pizza_plan(X, Y)-3.2, np.abs(Z-5)-5)), (-6, 5, 48.6), (12, 0, -6))

# ---- A ball, 50 mm across, cut flat where it stands.
BR = 25.; BZ = BR*0.76
def ball_body(X, Y, Z): return np.sqrt(X*X+Y*Y+(Z-BZ)**2)-BR
def ball():
    ax, (X, Y, Z), h = grid((-26,-26,0), (26,26,45), .5); sh = np.broadcast(X, Y, Z).shape
    d = np.maximum(ball_body(X, Y, Z)-0.18*noise(sh, 1.6, 4), -Z)
    t = np.linspace(0, 2*np.pi, 500); A, B = .44*np.pi, .5      # the seam of a tennis ball
    la = (np.pi/2-A)*np.cos(2*t)*1.0; lo = t+0.5*np.sin(4*t)*.55
    sx, sy, sz = np.cos(la*3.2)*np.cos(lo), np.cos(la*3.2)*np.sin(lo), np.sin(la*3.2)
    R = rot(25, 35, 10); S = (R@np.stack([sx, sy, sz])).T*BR+[0, 0, BZ]
    from scipy.spatial import cKDTree
    P = np.stack([np.broadcast_to(c, sh).ravel() for c in (X, Y, Z)], 1); near = np.abs(np.broadcast_to(d, sh).ravel()) < 5
    seam = np.full(P.shape[0], 9., np.float32); seam[near] = cKDTree(S).query(P[near])[0]-2.3; seam = seam.reshape(sh)
    d = smax(d, -(seam+1.6), .5) if False else d
    colors('ball', d, {'seam': seam, 'felt': None}, ax, h)
treats['ball'] = (ball_body, (36, -32, 38), (0, 0, 0))

# ---- An empty can. It stands on its end to print, and lies on its side in the bowl.
CR, CL = 27., 84.
def can_r(T, Z):
    dent = 3.6*np.exp(-((T-2.6)/.38)**2-((Z-36)/11)**2)+2.8*np.exp(-((T+0.5)/.33)**2-((Z-58)/9)**2)+2.2*np.exp(-((T+2.1)/.4)**2-((Z-22)/10)**2)
    neck = 2.2*np.clip((9-Z)/6, 0, 1)+2.2*np.clip((Z-(CL-9))/6, 0, 1)
    bead = 1.6*np.exp(-((Z-2.2)/1.7)**2)+1.6*np.exp(-((Z-CL+2.2)/1.7)**2)
    return CR-dent-neck+bead
def can_body(X, Y, Z): return np.maximum(np.hypot(X, Y)-can_r(np.arctan2(Y, X), Z), np.maximum(-Z, Z-CL))
def can():
    ax, (X, Y, Z), h = grid((-28,-28,0), (28,28,CL)); T = np.arctan2(Y, X); q = np.hypot(X, Y); r = can_r(T, Z)
    d = smax(q-r, np.abs(Z-CL/2)-CL/2, 1.6)
    d = smax(d, -np.maximum(q-(CR-5.2), (CL-13)-Z), 1.2)          # the open end
    inside = np.maximum(q-(CR-3.6), (CL-15)-Z)
    label = np.maximum(np.maximum(np.abs(Z-CL/2+1)-28.5-.6*np.sin(5*T), r-2.2-q), -9)
    TX = -(T-np.pi/2)*CR*-1                                         # reads along the can when it lies down
    u, v = Z-CL/2+1, -TX
    word = np.minimum(text2d('MYSTERY', 7.6, u, v-6), text2d('MEAT', 9.5, u, v+6.5))
    letters = np.maximum(np.maximum(word, r-1.3-q), np.abs(T-np.pi/2)-1.3)
    band = np.maximum(np.minimum(np.abs(np.abs(Z-CL/2+1)-24.5)-1.1, 9), r-1.3-q)
    colors('can', d, {'dark': inside, 'words': np.minimum(letters, band), 'label': label, 'metal': None}, ax, h)
treats['can'] = (can_body, None, None)

# ---- A crumpled candy wrapper with twisted ends. It lies on a flat side to print.
def wrap_raw(X, Y, Z):
    zz = Z-13.5
    q = np.sqrt(Y*Y+zz*zz); a = np.arctan2(zz, Y); s = np.abs(X)
    mid = np.sqrt((X/27)**2+(Y/21)**2+(zz/19.5)**2); mid = (mid-1)*19
    fan = 6.5+np.clip((s-24)/18, 0, 1)*12.5; pleat = 1.7*np.clip((s-22)/12, 0, 1)*np.cos(7*a+np.sign(X)*.8)
    ends = smax(q-fan-pleat, np.maximum(s-43-1.2*np.cos(7*a+1), 18-s), 1.5)
    return smin(mid, ends, 4)
def wrap_body(X, Y, Z): return np.maximum(wrap_raw(X, Y, Z)-1.2, -Z)
def wrapper():
    ax, (X, Y, Z), h = grid((-46,-24,0), (46,24,37)); r = np.random.default_rng(5); f = 0
    for i in range(7):                                              # flat facets and sharp folds
        n = r.standard_normal(3); n /= np.linalg.norm(n); l = r.uniform(11, 19)
        u = (X*n[0]+Y*n[1]+Z*n[2])/l+r.random(); f = f+np.abs(2*(u-np.floor(u))-1)-.5
    d = smax(wrap_raw(X, Y, Z)+f*1.35, -Z, .01)
    u = X+5*np.sin(Y/9)+3*np.sin(Z/7+1)+1.5*f
    colors('wrapper', d, {'stripe': np.abs(np.abs(u-1)-13)-2.6, 'middle': np.abs(u-1)-10.5, 'foil': None}, ax, h)
treats['wrapper'] = (wrap_body, None, None)

# ---- A big soft biscuit with honey on it, and an autumn leaf that lies in a shallow pocket on top.
def bis_r(T, Z):
    k = 0
    for i, z in enumerate((6, 13.5, 21, 28.5)): k = np.maximum(k, 2.6*np.exp(-((Z-z-1.2*np.sin(2*T+i*1.7)-.7*np.sin(5*T+i))/2.9)**2))
    return 47+k+0.9*np.sin(3*T+1)+.6*np.sin(5*T)
def bis_body(X, Y, Z): return np.maximum(np.hypot(X, Y)-bis_r(np.arctan2(Y, X), Z)-.4, np.maximum(-Z, Z-42))
def leaf_plan(X, Y):
    half = [(0,-19), (7,-20), (18,-24), (16,-16), (31,-10), (26,-4), (37,9), (24,8.5), (24,17), (13,12), (15,27), (8,25), (0,41)]
    pts = half+[(-x, y) for x, y in half[-2:0:-1]]; d = poly(X, Y, pts)-2.2
    return smin(d, cap((X, Y), (0,-18), (5,-36), 4.6), 2)
def biscuit():
    ax, (X, Y, Z), h = grid((-54,-54,0), (54,54,46), .7); sh = np.broadcast(X, Y, Z).shape; T = np.arctan2(Y, X); q = np.hypot(X, Y)
    n = noise(sh, 6, 9); fine = noise(sh, 1.8, 10)
    topz = 38.6-0.0011*q*q+.5*n
    d = smax(q-bis_r(T, Z)-.35*fine, Z-topz-.2*fine, 7); d = np.maximum(d, -Z)
    golden = np.minimum(31.5+1.3*np.sin(4*T)+1.2*n-Z, Z-3-.5*n)
    honey = smax(q-37-4*np.sin(3*T+2.2)-2*np.sin(5*T), np.abs(Z-topz-.3)-1.7, 1.2)
    for a, zlow in ((-1.95, 15), (-1.2, 22), (-.35, 13), (2.7, 19)):
        w = 5.4; rr = bis_r(T, Z)+.2; side = (np.mod(T-a+np.pi, 2*np.pi)-np.pi)*47
        drip = np.sqrt(side**2+np.maximum(zlow-Z, 0)**2)-w; drip = smax(drip, np.maximum(np.abs(q-rr)-1.9, Z-topz-1.6), 1.4)
        path = smax(np.abs(side)-w+.4, np.maximum(np.maximum(30-q, q-rr-1.2), np.abs(Z-topz)-1.9), 1.2); 
        edge = smax(np.abs(side)-w+.2, np.abs(smax(q-rr, Z-topz, 7)-0.2)-1.9, 1.2); edge = np.maximum(edge, np.maximum(27-Z, 32-q))
        honey = smin(honey, smin(drip, smin(path, edge, 1), 1.5), 1.5)
    d = smin(d, honey, .5)
    leaf = np.maximum(leaf_plan(X-1, Y+1)-.3, 36.6-Z); d = np.maximum(d, -leaf); bt = PLACE['biscuit'][1]
    for _, x, y, r, z0, z1 in PEG_AT['biscuit']: d = np.minimum(d, np.maximum(np.hypot(X+bt[0]-x, Y+bt[1]-y)-r, np.maximum(z0-3-Z-bt[2], Z+bt[2]-z1)))
    colors('biscuit', d, {'honey': honey, 'golden': golden, 'inside': None}, ax, h)
treats['biscuit'] = (bis_body, (0, 0, 37), (0, 0, 0))
def leaf():
    ax, (X, Y, Z), h = grid((-42,-44,0), (42,46,11), .5); p = leaf_plan(X, Y); sh = np.broadcast(X, Y, Z).shape
    q = np.hypot(X, Y+10)
    top = 5.0+2.6*np.clip((q-14)/32, 0, 1)**1.5+.5*np.sin(X/6)*np.cos(Y/7)
    d = smax(p, Z-top, 1.3)
    v = cap((X, Y), (0,-20), (0,33), 1.5)
    for a, b in (((0,-14),(28,5)), ((0,-16),(20,-11)), ((0,2),(12,18)), ((14,-4.5),(22,-6))):
        v = np.minimum(v, np.minimum(cap((X, Y), a, b, 1.25), cap((X, Y), (-a[0], a[1]), (-b[0], b[1]), 1.25)))
    v = np.minimum(v, cap((X, Y), (0,-18), (5,-36), 4.9))
    veins = smax(np.maximum(v, p+.0), Z-top-1.0, .8)
    d = np.maximum(smin(d, veins, .4), -Z)
    colors('leaf', d, {'veins': np.maximum(v, 3.2-Z), 'leaf': None}, ax, h)

# ---- Where each treat sits. x, y, z of its own origin, then its turns.
def lay_can():
    R = rot(0, 0, 28) @ rot(0, -7, 0) @ rot(0, 90, 0) @ rot(0, 0, 127)   # on its side, open end up a little, words to the front
    c = np.array([-12, 17, 61.5]); return R, c-R@np.array([0, 0, CL/2])
PLACE = {}
for k, (f, at, tn) in treats.items():
    if at is not None: PLACE[k] = (rot(*tn), np.array(at, float))
PLACE['can'] = lay_can(); PLACE['wrapper'] = (rot(0, 0, 24), np.array([19, -36, 41.0]))
PLACE['leaf'] = (np.eye(3), np.array([1, -1, 36.7]) + PLACE['biscuit'][1])

# ---- The bed of kibble. Its sloped underside is molded to the bowl's flare, and it has a pocket for each treat.
SHIFT = 57.9-26-0.75                      # the flare is r = z + 31.9. This leaves about 0.5 mm all round.
def bed(name, inside, seed):
    ax, (X, Y, Z), h = grid((-81,-81,25.5), (81,81,62), .7); sh = np.broadcast(X, Y, Z).shape; q = np.hypot(X, Y)
    hug = np.maximum(np.maximum((q-Z-SHIFT)/np.sqrt(2), q-81.2), 25.5-Z)
    fs = []; need = np.full(sh[:2], 46.5, np.float32); pockets = np.full(sh, 9., np.float32)
    for k in inside:
        R, t = PLACE[k]; L = [R[0,i]*(X-t[0])+R[1,i]*(Y-t[1])+R[2,i]*(Z-t[2]) for i in range(3)]
        f = sample(k, L); low = np.minimum.accumulate(f, axis=2)      # open upward, so the treat drops in
        pockets = np.minimum(pockets, low-.45)
        solid = f < 1.0; first = np.where(solid.any(2), np.argmax(solid, 2), -1)
        zf = np.where(first >= 0, np.asarray(ax[2])[np.maximum(first, 0)], np.nan)
        # raise the bed until it holds the treat
        near = edt(first < 0, return_indices=True, sampling=h); zz = zf[tuple(near[1])]
        need = np.maximum(need, np.where(near[0] < 7, np.minimum(zz+3.5-near[0]*.2, 57), 0))
    need = gaussian_filter(need, 3)
    d = np.maximum(hug, (Z-need[:, :, None])*.9)
    r = np.random.default_rng(seed); pts = []; best = np.full(sh, 9., np.float32); col = np.zeros(sh, np.int8)
    for _ in range(9000):
        a = r.uniform(-76, 76, 2)
        if np.hypot(*a) < 73.5 and all((a[0]-p[0])**2+(a[1]-p[1])**2 > 11.3**2 for p in pts): pts.append(a)
    for i, (x, y) in enumerate(pts):
        ix = np.where(np.abs(ax[0]-x) < 13)[0]; iy = np.where(np.abs(ax[1]-y) < 13)[0]; s = np.s_[ix[0]:ix[-1]+1, iy[0]:iy[-1]+1, :]
        z0 = need[np.argmin(np.abs(ax[0]-x)), np.argmin(np.abs(ax[1]-y))]+.8
        R = rot(*r.uniform(-24, 24, 2), r.uniform(0, 360)); P = [X[s[0]]-x, Y[:, s[1]]-y, Z-z0]
        L = [R[0,j]*P[0]+R[1,j]*P[1]+R[2,j]*P[2] for j in range(3)]; kind = r.integers(0, 3)
        if kind == 0:                                               # little bones
            c = np.min([np.hypot(L[0]-sx*5.6, L[1]-sy*2.6)-3.4 for sx in (-1,1) for sy in (-1,1)], 0); c = np.minimum(c, np.maximum(np.abs(L[0])-6, np.abs(L[1])-2.9))
        elif kind == 1: c = np.hypot(L[0], L[1])-6.9                # rounds
        else: c = np.hypot(L[0], L[1])-6.3-1.3*np.cos(4*np.arctan2(L[1], L[0]))   # crosses
        e = smax(c, np.abs(L[2])-3.9, 2.2)
        b = best[s]; w = e < b; best[s] = np.where(w, e, b); cc = col[s]; cc[w] = i % 5
    d = smin(d, best, .8); d = smax(d, hug, .2); d = np.maximum(d, -pockets)
    for k, x, y, r, z0, z1 in PEG_AT['bed']:
        if k in inside: d = np.minimum(d, np.maximum(np.hypot(X-x, Y-y)-r, np.maximum(z0-4-Z, Z-z1)))
    words = np.minimum(np.minimum(text2d('Decoration.', 9, -X, Y-17), text2d('Not food.', 9, -X, Y)), text2d('Not a pet toy.', 9, -X, Y+17))
    d = np.maximum(d, -np.maximum(words, Z-26.5))                   # cut into the underside
    skin = best-.25
    tan = np.where((col == 1) | (col == 3), skin, 5.); red = np.where(col == 4, skin, 5.)
    colors(name, d, {'tan': tan, 'red': red, 'brown': None}, ax, h)
which = sys.argv[2:] or ['pizza','ball','can','wrapper','leaf','biscuit','beds']
for k in which:
    if k != 'beds': globals()[k]()
if 'beds' in which:
    bed('bed_pizza_and_ball', ['pizza','ball'], 1); bed('bed_trash_can', ['can','wrapper'], 2); bed('bed_biscuit_and_leaf', ['biscuit'], 3)
json.dump({k: {'x': R[:,0].tolist(), 'z': R[:,2].tolist(), 'at': t.tolist()} for k, (R, t) in PLACE.items()}, open(f'{OUT}/places.json', 'w'))
