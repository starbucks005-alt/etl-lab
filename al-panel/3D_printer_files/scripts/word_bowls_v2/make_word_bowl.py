#!/usr/bin/env python3
"""Shapes a word bowl, v2. Dr. O's idea: a bowl whose front spells any word in letters that look like LEDs.

  python3 make_word_bowl.py OUTPUT_FOLDER "WORD" [bowl color] [rim color] [letter color] [size]

Any name, day, meal or short phrase of up to 12 letters, numbers and spaces. Colors are like #1b1c1f.
Size is 1 to 1.25. It never goes under 1, so the pretend ball stays 50 mm or more across.
Writes three STL files (bowl, rim, letters) in mm, and the design files that use them.
Needs numpy, manifold3d and matplotlib.
"""
import sys, os, struct
import numpy as np, manifold3d as m3
b, a, q = 6.4, 10.8, 3.0
G, E = -6.4, 0      # every tube is whole: a bar starts on its upright, and no stroke has a break
def P(*p): return [(p[i], p[i+1]) for i in range(len(p)-1)]
def ring(b, q): return P((E,-a),(b-q,-a),(b,-a+q),(b,a-q),(b-q,a),(-b+q,a),(-b,a-q),(-b,-a+q),(-b+q,-a),(-E,-a))
stem = P((-b,-a),(-b,a))
top = P((-b,a),(b-q,a),(b,a-q),(b,q),(b-q,0),(G,0))
low_left = P((-E,-a),(-b+q,-a),(-b,-a+q))
low_right = P((E,-a),(b-q,-a),(b,-a+q))
arch = P((-b,a-q),(-b+q,a),(b-q,a),(b,a-q))
FONT = {
 'A': P((-b,-a),(-b,a-q))+arch+P((b,a-q),(b,-a))+P((b,-1.5),(G,-1.5)),
 'B': stem+top+P((b-q,0),(b,-q),(b,-a+q),(b-q,-a),(G,-a)),
 'C': P((b,6.2),(b,a-q))+arch+P((-b,a-q),(-b,-a+q))+low_left+low_right+P((b,-a+q),(b,-6.2)),
 'D': stem+P((-b,a),(b-q,a),(b,a-q),(b,-a+q),(b-q,-a),(G,-a)),
 'E': stem+P((-b,a),(b,a))+P((G,0),(4.4,0))+P((G,-a),(b,-a)),
 'F': stem+P((-b,a),(b,a))+P((G,0),(4.4,0)),
 'G': P((b,6.2),(b,a-q))+arch+P((-b,a-q),(-b,-a+q))+low_left+low_right+P((b,-a+q),(b,-0.5),(1.2,-0.5)),
 'H': stem+P((b,-a),(b,a))+P((b,0),(G,0)),
 'I': P((0,-a),(0,a)),
 'J': P((b,a),(b,-a+q))+low_right+low_left+P((-b,-a+q),(-b,-4)),
 'K': stem+P((b,a),(0.2,2.2))+P((1.6,4.2),(b,-a)),
 'L': stem+P((G,-a),(b,-a)),
 'M': P((-7.4,-a),(-7.4,a),(0,-1),(7.4,a),(7.4,-a)),
 'N': P((-b,-a),(-b,a),(b,-a),(b,a)),
 'O': ring(7.2,3.4),
 'P': stem+top,
 'Q': ring(7.2,3.4)+P((3.8,-5),(7.6,-a)),
 'R': stem+top+P((b-q,0),(b,-a)),
 'S': arch+P((-b,a-q),(-b,q),(-b+q,0),(-E,0))+P((E,0),(b-q,0),(b,-q),(b,-a+q))+low_right+low_left,
 'T': P((-7,a),(7,a))+P((0,-a),(0,a)),
 'U': P((-b,a),(-b,-a+q))+low_left+low_right+P((b,-a+q),(b,a)),
 'V': P((-b-.6,a),(0,-a),(b+.6,a)),
 'W': P((-7.8,a),(-4.2,-a),(0,2),(4.2,-a),(7.8,a)),
 'X': P((-b,-a),(b,a))+P((-b,a),(b,-a)),
 'Y': P((-b-.4,a),(0,0),(b+.4,a))+P((0,0),(0,-a)),
 'Z': P((-b,a),(b,a),(-b,-a))+P((-b,-a),(b,-a)),
 '0': ring(6.8,3.4),
 '1': P((-3.6,a-4),(0,a),(0,-a)),
 '2': arch+P((b,a-q),(b,3),(-b,-a),(b,-a)),
 '3': arch+P((b,a-q),(b,q),(b-q,0),(0,0))+P((b-q,0),(b,-q),(b,-a+q))+low_right+low_left,
 '4': P((-b,a),(-b,-2),(b,-2))+P((3,a),(3,-a)),
 '5': P((b,a),(-b,a),(-b,1),(b-q,1),(b,-2),(b,-a+q))+low_right+low_left,
 '6': P((b,a),(-b+q,a),(-b,a-q),(-b,-a+q))+low_left+low_right+P((b,-a+q),(b,-2),(b-q,1),(G,1)),
 '7': P((-b,a),(b,a),(-2,-a)),
 '8': arch+P((-b,a-q),(-b,-a+q))+low_left+low_right+P((b,-a+q),(b,a-q))+P((b,0),(G,0)),
 '9': P((-b,-a),(b-q,-a),(b,-a+q),(b,a-q))+arch+P((-b,a-q),(-b,3),(-b+q,0),(G,0)),
 ' ': [], '-': P((-4,0),(4,0)), '!': P((0,a),(0,-3))+P((0,-a),(0.01,-a)),
}

def key(word): return "".join(c if c.isalnum() else "_" for c in word.lower())
M, CS = m3.Manifold, m3.CrossSection
TUBE, UNIT, MID, LEAN = 4.2, (24-4.2)/21.6, 25.5, np.radians(8)
SKIN = 3.0          # the outer wall, solid behind the letters
out_r = lambda z: 95-z*np.tan(LEAN)
def revolve(pts): return M.revolve(CS([pts]), 240)
def body():
    """One wall all the way round. Nothing in it is held by a thin neck."""
    t = SKIN/np.cos(LEAN); c = 57.9+2.2*2**.5-26; mz = (95-t-c)/(1+np.tan(LEAN))
    return revolve([(0,0), (56.2,0), (60.2,25.2), (mz+c,mz), (95-t,0), (94.3,0), (out_r(.7),.7), (out_r(52),52), (82.5,52), (82.5,50.6), (57.9,26), (54,2.2), (0,2.2)])
def rim():
    o = out_r(54.4); arc = lambda x, z, s: [(x+1.6*np.cos(t), z+1.6*np.sin(t)) for t in s]
    return revolve([(82.5,52), (out_r(52),52)]+arc(o-1.6, 54.4, np.linspace(0, np.pi/2, 7))+arc(84.1, 54.4, np.linspace(np.pi/2, np.pi, 7)))
def text(lines, height, gap, mirror=False):
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    f = FontProperties(family="DejaVu Sans", weight="bold"); o = CS()
    for i, l in enumerate(lines):
        p = TextPath((0,0), l, size=height/.73, prop=f); polys = [x[:-1] if np.allclose(x[0], x[-1]) else x for x in p.to_polygons(closed_only=True)]
        c = CS([x[::-1] for x in polys]); c = c if c.area() > 0 else CS(polys); x0, y0, x1, y1 = c.bounds()
        o = o+c.translate((-(x0+x1)/2, ((len(lines)-1)/2-i)*gap-height/2))
    return o.scale((-1,1)) if mirror else o
def disc(p, r, h, n=20): return [(p[0]+r*np.cos(t), p[1]+r*np.sin(t), h) for t in np.linspace(0, 2*np.pi, n, endpoint=False)]
# (radius, height above the wall). Wider inside the wall than at its face, so a letter cannot be pulled out.
SECTION = [(2.9,-1.5), (2.9,-1.2), (2.1,-.25), (2.1,2.4), (1.75,3.05), (1.05,3.5)]
def letters(word):
    white, slope, x = [], [], 0
    for ch in word:
        s = FONT[ch]
        if not s: x += 13; continue
        xs = [p[0]*UNIT for g in s for p in g]; x += TUBE/2-min(xs)
        for p, r in s:
            p, r = [np.array([v[0]*UNIT+x, v[1]*UNIT]) for v in (p, r)]
            for (r0,h0), (r1,h1) in zip(SECTION, SECTION[1:]):
                white.append(M.hull_points(sum((disc(e, u, h) for e in (p, r) for u, h in ((r0,h0),(r1,h1))), [])))
            down = np.array([0, -.8*2.7])        # the slope under each stroke that lets it print with no supports
            slope.append(M.hull_points(sum((disc(e, 2., 2.3)+disc(e, 2., -.4)+disc(e+down, 2., -.4) for e in (p, r)), [])))
        x += max(xs)+TUBE/2+6.4
    x -= 6.4
    def bend(v):                                 # wrap the flat word round the leaning wall
        v = np.asarray(v); y, h = v[:,1], v[:,2]; r = out_r(MID)-y*np.sin(LEAN)
        t = (v[:,0]-x/2)/r; r = r+h*np.cos(LEAN)
        return np.stack([r*np.sin(t), -r*np.cos(t), MID+y*np.cos(LEAN)+h*np.sin(LEAN)], 1)
    span = np.degrees(x/out_r(MID))
    if span > 250: raise SystemExit("That is too long for the front of the bowl.")
    f = lambda l: M.batch_boolean(l, m3.OpType.Add).refine_to_length(2.5).warp_batch(bend)
    return f(white), f(slope), span
def save(path, m):
    if m.status() != m3.Error.NoError: raise SystemExit(f"{path}: {m.status()}")
    m = m.simplify(.002); me = m.to_mesh(); v = np.asarray(me.vert_properties)[:, :3]; v = v[np.asarray(me.tri_verts)]
    n = np.cross(v[:,1]-v[:,0], v[:,2]-v[:,0]); n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-12
    rec = np.zeros(len(v), dtype=[("d","<f4",12),("a","<u2")]); rec["d"] = np.concatenate([n, v.reshape(-1,9)], 1)
    open(path, "wb").write(b"mm".ljust(80)+struct.pack("<I", len(v))+rec.tobytes())
def shapes(folder, word):
    white, slope, span = letters(word)
    shell = body(); note = text(["Decoration only.", "Not for real", "food or water."], 6, 13, True).extrude(.6)
    shell = shell+(slope-(body_fill()))
    shell = shell-white-note
    shell = shell-well_words()
    shell = M.batch_boolean([p for p in shell.decompose() if p.volume() > 50], m3.OpType.Add)
    well = well_words()
    for n, m in (("bowl", shell), ("rim", rim()), ("letters", white+well)): save(f"{folder}/{key(word)}_{n}.stl", m)
    return dict(span=span, bowl=shell, letters=white, rim=rim())
def well_words(): return text(["Decoration.", "Not food.", "Not a pet toy."], 9, 17).extrude(1.3).translate((0, 0, 1.7))   # sunk 0.5 mm into the floor
def body_fill():
    """Everything inside the outer face of the wall, so a slope never pokes through behind it."""
    return revolve([(0,0), (94.6,0), (out_r(52)-.4,52), (0,52)])
PART = """partdown 3
part "%s" {
  // Shaped by make_word_bowl.py. The bowl, its rim and its letters print together as one solid piece.
  material "PLA"
  color "%s"
  made by print(walls: 4, infill: 20, supports: false, multicolor: true, piece: "%s bowl")
%s  shape = import("%s.stl", scale: size)
  frame center = place(origin: [0, 0, 0], z: [0, 0, 1])
}
"""
SIZE = '  param size: ratio = %s in 1..1.25 "Size of the bowl and its food"\n'
def write(out, word, bowl="#1b1c1f", rim="#2166b8", letters="#f7f8fa", size="1", stl=None):
    word = word.upper(); bad = [c for c in word if c not in FONT]
    if bad or not 1 <= len(word) <= 12: raise SystemExit(f"Use 1 to 12 letters, numbers or spaces. Not these: {bad}")
    if not 1 <= float(size) <= 1.25: raise SystemExit("Size is 1 to 1.25.")
    os.makedirs(out, exist_ok=True); os.makedirs(stl or out, exist_ok=True); w = key(word); r = shapes(stl or out, word)
    for k, c in (("bowl", bowl), ("rim", rim), ("letters", letters)):
        open(f"{out}/{w}_{k}.part.txt", "w").write(PART % (f"{word.title()} {k}", c, word.title(), SIZE % size, f"{w}_{k}"))
    return r
def lines(word, at):
    w = key(word); o = "".join(f'  use {w}_{k} = part("{w}_{k}.part")\n' for k in ("bowl","rim","letters"))
    o += f"  frame {w}_place = place(origin: [{at[0]} mm, {at[1]} mm, 0], z: [0, 0, 1])\n  joint {w}_bowl_at = fixed({w}_place, {w}_bowl.center, same_way: true)\n"
    return o+"".join(f"  joint {w}_{k}_at = fixed({w}_bowl.center, {w}_{k}.center, same_way: true)\n" for k in ("rim","letters"))
def assembly(title, bowls): return f'partdown 3\nassembly "{title}" {{\n'+"".join(lines(w, at) for w, at in bowls)+"}\n"
FOOD = {
 # food: [(treat, {color name: (color, material)})]. Every food fits every bowl of its size.
 'pizza_and_ball': ['pizza', 'ball'], 'trash_can': ['can', 'wrapper'], 'biscuit_and_leaf': ['biscuit', 'leaf'],
}
PIECES = {
 'pizza': ('Old pizza slice', {'crust': '#b9763f', 'cheese': '#f0a030', 'pepperoni': '#6d1d33', 'mold': '#3d8a4e'}),
 'ball': ('Ball', {'felt': '#3d8a4e', 'seam': '#efe8d8'}),
 'can': ('Empty can', {'metal': '#b3654a', 'label': '#2166b8', 'words': '#efe8d8', 'dark': '#1b1c1f'}),
 'wrapper': ('Crumpled wrapper', {'foil': '#f0a030', 'middle': '#6d1d33', 'stripe': '#efe8d8'}),
 'biscuit': ('Biscuit', {'inside': '#efe8d8', 'golden': '#b9763f', 'honey': '#f0a030'}),
 'leaf': ('Leaf', {'leaf': '#6d1d33', 'veins': '#f0a030'}),
 'bed_pizza_and_ball': ('Kibble bed for pizza and ball', {'brown': '#5a3b2a', 'tan': '#b9763f', 'red': '#6d1d33'}),
 'bed_trash_can': ('Kibble bed for trash can treat', {'brown': '#5a3b2a', 'tan': '#b9763f', 'red': '#6d1d33'}),
 'bed_biscuit_and_leaf': ('Kibble bed for biscuit and leaf', {'brown': '#5a3b2a', 'tan': '#b9763f', 'red': '#6d1d33'}),
}
def write_food(out, size=1):
    for p, (title, cols) in PIECES.items():
        for c, color in cols.items():
            open(os.path.join(out, f"{p}_{c}.part.txt"), "w").write(f"""partdown 3
part "{title}, {c}" {{
  // Shaped by make_food.py. The size matches the bowl's size.
  material "PLA"
  color "{color}"
  made by print(walls: 4, infill: 20, supports: false, multicolor: true, piece: "{title}")
{SIZE % size}  shape = import("{p}_{c}.stl", scale: size)
  frame own = place(origin: [0, 0, 0], z: [0, 0, 1])
}}
""")
def food_lines(food, places, tag, base):
    """One food in place. base is a frame at the middle of the bowl, at the table."""
    o = ""
    for p in [f"bed_{food}"] + FOOD[food]:
        at = places.get(p, {"at": [0, 0, 0], "z": [0, 0, 1], "x": [1, 0, 0]}); v = lambda a, u="": "[" + ", ".join(f"{x:.5g}{u}" for x in a) + "]"
        if p.startswith("bed"): fr = base
        else:
            fr = f"{tag}_{p}_seat"
            o += f"  joint {fr}_hold = 0\n"
        first = None
        for c in PIECES[p][1]:
            o += f'  use {tag}_{p}_{c} = part("{p}_{c}.part")\n'
            if first: o += f"  joint {tag}_{p}_{c}_at = fixed({first}.own, {tag}_{p}_{c}.own, same_way: true)\n"
            else:
                first = f"{tag}_{p}_{c}"
                off = "" if p.startswith("bed") else f", offset_a: place(origin: {v(at['at'], ' mm')}, z: {v(at['z'])}, x: {v(at['x'])})"
                o += f"  joint {first}_at = fixed({base}, {first}.own, same_way: true{off})\n"
    return "".join(l + "\n" for l in o.split("\n") if l and "_hold = 0" not in l)
def food_print(food):
    o = f'partdown 3\nassembly "{food.replace("_", " ").title()}, as printed" {{\n'
    for i, p in enumerate([f"bed_{food}"] + FOOD[food]):
        o += f"  frame spot_{i} = place(origin: [{i*170} mm, 0, 0], z: [0, 0, 1])\n"; first = None
        for c in PIECES[p][1]:
            o += f'  use {p}_{c} = part("{p}_{c}.part")\n  joint {p}_{c}_at = fixed({first + ".own" if first else f"spot_{i}"}, {p}_{c}.own, same_way: true)\n'; first = first or f"{p}_{c}"
    return o + "}\n"
if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    write(*sys.argv[1:])
    open(os.path.join(sys.argv[1], "main.asm.txt"), "w").write(assembly(sys.argv[2].title() + " bowl", [(sys.argv[2].upper(), (0, 0))]))
