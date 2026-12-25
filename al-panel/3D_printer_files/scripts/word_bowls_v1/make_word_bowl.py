#!/usr/bin/env python3
"""Writes the design files for a word bowl. Dr. O's idea: a bowl whose front spells any word in letters that look like LEDs.

  python3 make_word_bowl.py OUTPUT_FOLDER "WORD" [bowl color] [rim color] [letter color] [size]

Any name, day, meal or short phrase of up to 12 letters, numbers and spaces. Colors are like #1b1c1f.
Size 1 is the usual bowl. Another size scales the bowl, and the food for it takes the same number.
"""
import sys, os
b, a, q = 6.4, 10.8, 3.0
# A tube never closes a loop, and it breaks for 2 mm under any part of the wall that would hang in the air while printing.
G = -0.2  # where a bar starts beside an upright
E = 3.1   # half of a break in the middle of a bar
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
# A thin pin holds up a point of the wall while it prints: (x, bottom, top). Snip these out before the letters go in.
PINS = {'M': [(0,-6,5.5)], 'N': [(3.7,-13,0)], 'V': [(0,-14,0)], 'W': [(-3.5,-14,1),(3.5,-14,1)], 'X': [(0,-6,6)], 'Y': [(0,-14,6.5)], 'Z': [(-3.2,-14,-5)], '2': [(-3.2,-14,-5)], '4': [(-1.7,-5,0)], '5': [(-1.7,-2,4)]}
def n(v): return f"{round(v,3):g}"
def glyph(ch, w):
    return "(" + " +\n      ".join(f"slot(from: [{n(p[0])} * unit, {n(p[1])} * unit], to: [{n(r[0])} * unit, {n(r[1])} * unit], width: {w})" for p, r in FONT[ch]) + ")"
def pins(ch):
    return "".join(f" - rect(pin_w, {n(t-l)} * unit, center: [{n(x)} * unit + pin_off, {n((t+l)/2)} * unit])" for x, l, t in PINS.get(ch, []))
def key(word): return "".join(c if c.isalnum() else "_" for c in word.lower())

SIZE = '  param size: ratio = %s in 0.8..1.25 "Size of the bowl and its food"\n'
def shape(size): return SIZE % size + """  param lean = 8 deg in 5..10 deg "Lean of the side"
  let base_r = 95 mm * size
  let height = 56 mm * size
  let wall = 2.2 mm
  let base = 2.2 mm

  // The well. Its wall flares at 45 degrees up to the rim, so the bowl prints upright with no supports.
  // why: every bowl of one size has this same well, so any food of that size fits any bowl.
  let floor_r = 54 mm * size
  let knee_r = 57.9 mm * size
  let knee_z = 26 mm * size
  let lip_r = 82.5 mm * size
  let lip_z = knee_z + lip_r - knee_r
  let rim_z = lip_z + 1.4 mm
  let out_r = formula(z, is: base_r - z * tan(lean))
"""
def bowl_part(word, color, size=1):
    N = len(word)
    o = f"""partdown 3
part "{word.title()} bowl" {{
  material "PLA"
  color "{color}"
  made by print(walls: 2, infill: 12, supports: false, multicolor: true, piece: "{word.title()} bowl")

  // The word is {word}. For another word, run make_word_bowl.py.
{shape(size)}  param letter = {n(24*float(size))} mm in 16..32 mm "Letter height"
  param tube = 4.2 mm in 3.4..5 mm "Width of a letter tube"
  param gap = 0.2 mm in 0.1..0.4 mm "Gap round the letters"
  param pitch = {n(25.6*float(size))} mm in 18..34 mm "Letter spacing"
  param pins: count = 1 in 0..1 "Thin pins that hold up the wall while it prints (1), or snipped out (0)"
  let pin_w = 1 mm
  let pin_off = [60 mm, 0 mm][pins]
  let letters = {N}
  let mid_z = 25.5 mm * size
  let unit = (letter - 4.2 mm) / 21.6

  let meet_z = knee_z + (base_r - wall / cos(lean) - knee_r - wall * sqrt(2) - knee_z * tan(lean)) / (1 + tan(lean))
  sketch side_view on xz {{
    side = polygon([[0, 0], [floor_r + wall, 0], [knee_r + wall * 1.05, knee_z - wall * 0.36], [out_r(meet_z) - wall / cos(lean), meet_z], [base_r - wall / cos(lean), 0], [base_r, 0], [out_r(rim_z), rim_z], [lip_r, rim_z], [lip_r, lip_z], [knee_r, knee_z], [floor_r, base], [0, base]])
  }}
  bowl = revolve(side_view, axis: y)
  soft_foot = chamfer(edges(bowl.side(side.edge[4]), bowl.side(side.edge[5])), 0.7 mm)

  // A low bead that the letter keeper's fingers click over.
  sketch bead_view on xz {{ bead = polygon([[floor_r + 1 mm, 0], [floor_r + wall + 0.5 mm, 0], [floor_r + wall + 1.2 mm, 0.7 mm], [floor_r + wall + 1.2 mm, 1.6 mm], [floor_r + wall - 0.6 mm, 3.4 mm]]) }}
  bead = revolve(bead_view, axis: y)

  // Each letter sits on its own small flat behind the round wall. These flats meet at straight folds.
  let thin = 1.4 mm
  let level_r = out_r(mid_z) - thin / cos(lean)
  let step = 2 * atan(pitch / 2 / level_r)
  let tile_h = letter + 7 mm
  let low = -tile_h / 2 - 0.4 mm
  let high = tile_h / 2 + 0.4 mm
  let fold_at = formula(y, is: (level_r - y * sin(lean)) * tan(step / 2) + 0.02 mm)
  let turn_of = formula(k, is: (k - (letters - 1) / 2) * step)
"""
    for k in range(N):
        o += f"  frame seat_{k+1} = place(origin: [level_r * sin(turn_of({k})), -level_r * cos(turn_of({k})), mid_z], z: [sin(turn_of({k})) * cos(lean), -cos(turn_of({k})) * cos(lean), sin(lean)], x: [cos(turn_of({k})), sin(turn_of({k})), 0])\n"
    for k in range(N):
        o += f"  sketch flat_plan_{k+1} on seat_{k+1} {{ flat = polygon([[-fold_at(low), low], [fold_at(low), low], [fold_at(high), high], [-fold_at(high), high]]) }}\n  flat_{k+1} = cut(flat_plan_{k+1}, depth: 3 mm)\n"
    for k, ch in enumerate(word):
        if FONT[ch]: o += f"  // {ch}\n  sketch slot_plan_{k+1} on seat_{k+1} {{\n    outline = {glyph(ch, 'tube + 2 * gap')}{pins(ch)}\n  }}\n  slot_{k+1} = cut(slot_plan_{k+1}, both: true, depth: 9 mm)\n"
    o += """
  // A way out at the back for the cord of a plug-in USB light strip.
  sketch cord_plan on xz(-base_r + 8 mm) { cord = slot(from: [0, -3 mm], to: [0, 2.6 mm], width: 6 mm) }
  cord_way = cut(cord_plan, depth: 12 mm)

  sketch notice_plan on bowl.bottom {
    line_1 = text("Decoration only.", height: 6 mm * size, font: bold, at: [0, 11 mm * size], align: center)
    line_2 = text("Not for real", height: 6 mm * size, font: bold, at: [0, -3 mm * size], align: center)
    line_3 = text("food or water.", height: 6 mm * size, font: bold, at: [0, -17 mm * size], align: center)
  }
  notice = cut(notice_plan, depth: 0.6 mm)

  frame center = place(origin: [0, 0, 0], z: [0, 0, 1])
  frame well_floor = place(origin: [0, 0, base], z: [0, 0, 1])
  frame print_bed = place(bowl.bottom, at: [0, 0])
}
"""
    return o
def rim_part(word, color, size=1):
    return f"""partdown 3
part "{word.title()} rim" {{
  material "PLA"
  color "{color}"
  made by print(walls: 2, infill: 12, supports: false, multicolor: true, piece: "{word.title()} bowl")

  // The rim prints on top of the bowl in one go, as a change of color.
{shape(size)}
  sketch rim_view on xz {{ rim = polygon([[lip_r, rim_z], [out_r(rim_z), rim_z], [out_r(rim_z), height], [lip_r, height]]) }}
  rim = revolve(rim_view, axis: y)
  soft_rim = fillet(edges(rim.side(rim.edge[2])), 1.6 mm)
  frame center = place(origin: [0, 0, 0], z: [0, 0, 1])
}}
"""
def letters_part(word, color):
    N = len(word); w = key(word)
    o = f"""partdown 3
part "{word.title()} letters" {{
  material "PETG"
  color "{color}"
  made by print(walls: 3, infill: 100)
  use bowl = part("{w}_bowl.part")

  // why: all the letters are one piece, joined by a thin strip that bends between them, so none can come loose.
  param flat: count = 1 in 0..1 "Flat for printing (1) or bent as fitted (0)"
  param proud = 4 mm in 2..5 mm "How far the letters stand out"
  param back = 1.6 mm in 1.2..2.4 mm "Thickness behind a letter"
  param bend = 0.6 mm in 0.4..0.8 mm "Thickness of the bending strip"
  let play = 0.1 mm
  let unit = bowl.unit
  let rise = back + play + bowl.thin + proud
  let back_r = bowl.level_r - (back + play) * cos(bowl.lean)
  let apex = back_r / sin(bowl.lean)
  let half = tan(bowl.step / 2)
  let fold = 2 * atan(sin(bowl.lean) * half)
  let tile_w = bowl.pitch - 4.6 mm
  let low = -bowl.tile_h / 2
  let high = bowl.tile_h / 2
  let edge_at = formula(y, is: (back_r - y * sin(bowl.lean)) * half + 0.12 mm)
  let turn_of = formula(k, is: (k - (bowl.letters - 1) / 2) * bowl.step)
  let fan_of = formula(k, is: (k - (bowl.letters - 1) / 2) * fold)
"""
    for k in range(N):
        o += f"  frame at_{k+1} = place(origin: [[back_r * sin(turn_of({k})), -back_r * cos(turn_of({k})), bowl.mid_z - (back + play) * sin(bowl.lean)], [apex * sin(fan_of({k})), apex - apex * cos(fan_of({k})), 0 mm]][flat], z: [[sin(turn_of({k})) * cos(bowl.lean), -cos(turn_of({k})) * cos(bowl.lean), sin(bowl.lean)], [0, 0, 1]][flat], x: [[cos(turn_of({k})), sin(turn_of({k})), 0], [cos(fan_of({k})), sin(fan_of({k})), 0]][flat])\n"
    for k in range(N):
        L, Lt = ("-edge_at(low)", "-edge_at(high)") if k else ("-tile_w / 2", "-tile_w / 2")
        R, Rt = ("edge_at(low)", "edge_at(high)") if k < N-1 else ("tile_w / 2", "tile_w / 2")
        o += f"  sketch strip_plan_{k+1} on at_{k+1} {{ strip = polygon([[{L}, low], [{R}, low], [{Rt}, high], [{Lt}, high]]) }}\n  strip_{k+1} = extrude(strip_plan_{k+1}, bend)\n"
    for k in range(N):
        o += f"  sketch tile_plan_{k+1} on at_{k+1} {{ tile = rect(tile_w, bowl.tile_h, corner: 2 mm) }}\n  tile_{k+1} = extrude(tile_plan_{k+1}, back)\n"
    for k, ch in enumerate(word):
        if FONT[ch]: o += f"  // {ch}\n  sketch letter_plan_{k+1} on at_{k+1} {{\n    outline = {glyph(ch, 'bowl.tube')}\n  }}\n  letter_{k+1} = extrude(letter_plan_{k+1}, rise)\n  round_{k+1} = chamfer(edges(letter_{k+1}.end), 0.9 mm)\n"
    return o + "  frame center = place(origin: [0, 0, 0], z: [0, 0, 1])\n}\n"
def fitted_part(word, color):
    return f"""partdown 3
part "{word.title()} letters, fitted" {{
  // The same letters as they sit in the bowl. Print the flat ones, then bend them in.
  material "Printed white letters" (density: 1270 kg/m3)
  color "{color}"
  made by "bend by hand"
  use flat_letters = part("{key(word)}_letters.part", flat: 0)
  letters = import(flat_letters)
  frame center = place(origin: [0, 0, 0], z: [0, 0, 1])
}}
"""
def keeper_part(word, color):
    w = key(word)
    return f"""partdown 3
part "{word.title()} letter keeper" {{
  material "PLA"
  color "{color}"
  made by print(walls: 2, infill: 12)
  use bowl = part("{w}_bowl.part")

  // why: this curved channel holds the letters from behind, clicks in with no glue or screws, and leaves room for a USB light strip up to 10 mm wide.
  param wall = 1.6 mm in 1.6..3 mm "Back wall"
  param play = 0.25 mm in 0.1..0.5 mm "Gap to the letters"
  let tl = tan(bowl.lean)
  let face_at = formula(z, is: bowl.level_r - 1.7 mm / cos(bowl.lean) - play - (z - bowl.mid_z) * tl)
  let low = 3.6 mm
  let tile_low = bowl.mid_z - bowl.tile_h / 2 * cos(bowl.lean)
  let tile_top = bowl.mid_z + bowl.tile_h / 2 * cos(bowl.lean)
  let deep = 5 mm
  let lip = 2.4 mm
  let back_at = formula(z, is: face_at(z) - deep)
  sketch side_view on xz {{
    channel = polygon([[back_at(low) - wall, low], [face_at(low) - 0.4 mm, low], [face_at(tile_low + lip), tile_low + lip], [back_at(tile_low + lip), tile_low + lip], [back_at(tile_top - lip - deep), tile_top - lip - deep], [face_at(tile_top - lip), tile_top - lip], [face_at(tile_top), tile_top], [back_at(tile_top), tile_top], [back_at(tile_top - wall) - wall, tile_top - wall]])
  }}
  channel = revolve(side_view, axis: y)
  let half = bowl.letters / 2 * bowl.step - 1 deg
  let far = 300 mm
  sketch front_only on xy(100 mm) {{ wedge = polygon([[0, 0], [-far * sin(half), -far * cos(half)], [-far * sin(half / 2) * 1.6, -far * cos(half / 2) * 1.6], [0, -far * 1.6], [far * sin(half / 2) * 1.6, -far * cos(half / 2) * 1.6], [far * sin(half), -far * cos(half)]]) }}
  trimmed = cut(front_only, outside: true)

  // Three arms reach the back of the well. Each ends in a springy finger that clicks over the bead.
  let well_at = formula(z, is: bowl.floor_r + bowl.wall + z * (bowl.knee_r + bowl.wall * 0.05 - bowl.floor_r) / (bowl.knee_z - bowl.wall * 0.36) + 0.3 mm)
  let flare = bowl.knee_r + bowl.wall * sqrt(2) - bowl.knee_z + 0.5 mm
  let arm_r = back_at(low) - wall + 0.6 mm
  let arm_top = formula(r, is: r - flare - 0.4 mm)
  let hang_z = low + 17 mm
  let tip_r = well_at(hang_z)
  let end_r = back_at(tile_top - wall) - wall + 0.6 mm
  let arm_turn = half - 9 deg
"""+ "".join(f"""  sketch arm_plan_{i+1} on place(origin: [0, 0, 0], z: [-({c}), -({s}), 0], x: [{s}, -({c}), 0]) {{
    arm = polygon([[well_at(low) , low], [well_at(low) + 1.6 mm, low], [tip_r + 1.6 mm, hang_z], [arm_r, max(low, hang_z - (arm_r - tip_r - 1.6 mm))], [end_r, min(arm_top(end_r), tile_top - wall)], [well_at(bowl.knee_z - 1 mm) + 0.4 mm, arm_top(well_at(bowl.knee_z - 1 mm) + 0.4 mm)]])
  }}
  arm_{i+1} = extrude(arm_plan_{i+1}, 9 mm, both: true)
""" for i, (c, s) in enumerate([("1","0"),("cos(arm_turn)","sin(arm_turn)"),("cos(arm_turn)","-sin(arm_turn)")])) + """  frame center = place(origin: [0, 0, 0], z: [0, 0, 1])
  frame print_bed = place(channel.bottom, at: [0, 0])
}
"""
def write(out, word, bowl="#1b1c1f", rim="#2166b8", letters="#f4f7ff", size="1"):
    word = word.upper()
    bad = [c for c in word if c not in FONT]
    if bad or not 1 <= len(word) <= 12: raise SystemExit(f"Use 1 to 12 letters, numbers or spaces. Not these: {bad}")
    os.makedirs(out, exist_ok=True); w = key(word)
    for kind, t in (("bowl", bowl_part(word, bowl, size)), ("rim", rim_part(word, rim, size)), ("letters", letters_part(word, letters)), ("letters_fitted", fitted_part(word, letters)), ("keeper", keeper_part(word, bowl))):
        open(os.path.join(out, f"{w}_{kind}.part.txt"), "w").write(t)
    open(os.path.join(out, f"{w}_print.asm.txt"), "w").write(print_plate(word))
def lines(word, at):
    w = key(word)
    o = "".join(f'  use {w}_{k} = part("{w}_{f}.part"{x})\n' for k, f, x in (("bowl","bowl",", pins: 0"),("rim","rim",""),("letters","letters_fitted",""),("keeper","keeper","")))
    o += f"  frame {w}_place = place(origin: [{at[0]} mm, {at[1]} mm, 0], z: [0, 0, 1])\n  joint {w}_bowl_at = fixed({w}_place, {w}_bowl.center, same_way: true)\n"
    return o + "".join(f"  joint {w}_{k}_at = fixed({w}_bowl.center, {w}_{k}.center, same_way: true)\n" for k in ("rim","letters","keeper"))
def assembly(title, bowls): return f'partdown 3\nassembly "{title}" {{\n' + "".join(lines(w, at) for w, at in bowls) + "}\n"
def print_plate(word):
    """The parts of one bowl as they print: the letters flat, and the thin pins in place."""
    w = key(word)
    return f"""partdown 3
assembly "{word.title()} bowl, as printed" {{
  use bowl = part("{w}_bowl.part")
  use rim = part("{w}_rim.part")
  use keeper = part("{w}_keeper.part")
  use letters = part("{w}_letters.part", flat: 1)
  joint rim_at = fixed(bowl.center, rim.center, same_way: true)
  frame beside = place(origin: [0, -260 mm, 0], z: [0, 0, 1])
  joint keeper_at = fixed(beside, keeper.center, same_way: true)
  frame below = place(origin: [0, -420 mm, 0], z: [0, 0, 1])
  joint letters_at = fixed(below, letters.center, same_way: true)
}}
"""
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
  made by print(walls: 2, infill: 8, multicolor: true, piece: "{title}")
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
