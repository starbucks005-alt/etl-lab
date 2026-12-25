"""Writes the 3D page's project files. Run: python page.py PROJECT_FOLDER (after importing the STLs from page_stl)"""
import sys,json
P=sys.argv[1]; use=[];fix=[]; CU="#C46C42"
def part(n,title,col,desc,made,mat="PLA",extra=''):
    bed='  frame print_bed = place(origin: [135 mm, 150 mm, 160.05 mm], z: [0, 0, 1])\n' if n[:3]=='leg' else '  frame print_bed = place(origin: [135 mm, 110 mm, 0], z: [0, 0, -1])\n' if n[:4]=='foot' else ''
    open(f'{P}/{n}.part.txt','w').write(f'partdown 3\npart "{title}" {{\n  // {desc}\n  material "{mat}"\n  color "{col}"\n  {made}\n{extra}  shape = import("{n}.stl")\n  frame own = place(origin: [0, 0, 0], z: [0, 0, 1])\n{bed}}}\n')
for s,dx in(('left',-85),('right',-185)):
    use.append(f'  frame {s}_place = place(origin: [{dx} mm, -135 mm, 0], z: [0, 0, 1])'); mc=f'multicolor: true, piece: "{s} leg"'
    L=[(f'leg_{s}',f'Front {s} leg','#A9794B','why: Dr. O, the very top of the leg is its weakest spot, so the metal joint goes there on a closed band 3 mm thick or more. The real print files are painted black, tan, brown and metal.',f'made by print(walls: 4, infill: 40, {mc})'),
       (f'metal_{s}',f'Copper joint, printed in one with the {s} leg',CU,'why: not a loose part. It is the fourth color of the leg print, set into the leg, so nothing small can come off. Copper is Reggie\'s metal, chosen by Dr. O.',f'made by print(walls: 4, infill: 40, {mc})'),
       (f'foot_{s}',f'Front {s} foot'+(', reader: do not print yet' if s=='left' else ''),'#A9794B','Slides over the leg and holds with two screws, so it comes off again.','made by print(walls: 4, infill: 40)'),
       (f'screws_{s}','Two M3 x 10 screws and two lock nuts','#B9BCC2','why: nylon insert lock nuts in slots that the foot covers, so a nut stays in even with its screw out.','bought')]
    if s=='left': L+=[('bezel_left','Bezel, do not print yet',CU,'Held under the face of the reader. Hides the hole.','made by print(walls: 3, infill: 40)'),('reader_dummy_left','GM861 code reader','#26262A',"rough: size from the maker's manual, not measured.",'bought')]
    for n,t,c,d,m in L:
        ex='  designation "M3 x 10 mm screw with a low round head, 2, and M3 nylon insert lock nut, 2"\n' if n[:3]=='scr' else ''
        part(n,t,c,d,m,"304 stainless" if m=='bought' else "PLA",ex); use.append(f'  use {n} = part("{n}.part")'); fix.append(f'  joint {n}_at = fixed({s}_place, {n}.own, same_way: true)')
open(f'{P}/main.asm.txt','w').write('partdown 3\nassembly "Reggie\'s new front legs" {\n'+'\n'.join(use+fix)+'\n}\n')
open(f'{P}/printer.txt','w').write('{"name": "Snapmaker U1", "bed": ["270 mm", "270 mm", "270 mm"]}')
json.dump({"v":1,"createdOnFiles":{"v":1,"at":"2026-12-25T20:00:00Z"},"title":"Reggie's new front legs","units":"metric","up":"z","couldInjure":True,"risks":["child"]},open(f'{P}/design.json','w'))
json.dump({"title":"Metal joint at the top","reason":"Dr. O asked for the metal joint at the top of each leg, where the leg is weakest, printed in one with the leg."},open(f'{P}/change.json','w'))
S=lambda t,n,**k:dict(title=t,note=n,**k)
B={"title":"Build it","about":"Print the legs and put the feet on","show":"build","format":"4.159",
"buy":[{"name":"PLA in black, tan, brown and copper","parts":["leg_left.part","metal_left.part","leg_right.part","metal_right.part","foot_right.part","foot_left.part","bezel_left.part"],"note":"Copper is Reggie's metal. About 120 g for each leg and 55 to 70 g for each foot, with supports."},
 {"name":"Hook and loop strap, 3/8 inch (10 mm) wide or less","note":"Two short pieces, to hold the reader's wire.","count":2},
 {"name":"Round stick-on rubber pad, 1 1/2 inch (40 mm) wide, 1/16 inch (1.6 mm) thick","note":"One under each of his four feet, so he stands level. Not smaller: small pads are a choking hazard.","count":4}],
"tools":["2 mm hex key","Small flat screwdriver"],
"before":[S("Print only what is ready","Print the two legs and the right foot.\nDo NOT print the reader foot or the bezel yet. They wait for the reader, due January 14.\nDo not use the version 1 legs, metal pieces or right foot."),
 S("Set 4 walls and 40% infill","The files in the repository do not carry these. Set them by hand for every leg and foot.\nUse the painted files in reggie_front_legs_v2, so the fur colors are right.")],
"making":[{"parts":["leg_left.part","metal_left.part","leg_right.part","metal_right.part"],"steps":[S("Print the legs upside down","Top edge on the bed, foot end up.\n0.2 mm layers, 4 walls, 40% infill, supports from the bed only, 5 mm brim.\nThe copper prints in the same job as the leg.",do="printer_3d"),S("Take off the supports","Clear the inside of the top edge well. The joining ring sits there.\nLook at the top edge. It should be a closed band with no holes. If it has a hole or a crack, do not use the leg.")]},
 {"parts":["foot_right.part","foot_left.part"],"steps":[S("Print the right foot","Sole on the bed.\n0.2 mm layers, 4 walls, 40% infill, supports from the bed only.\nThe reader foot prints the same way, later.",do="printer_3d")]}],
"flexible":["screws_left","screws_right","metal_left","metal_right"],
"steps":[S("Stand the legs up","Do all of this with no children in the room.\nCount out 4 screws and 4 lock nuts.",moves=[{"add":["metal_left","leg_right","metal_right"],"on":"leg_left","from":"+z"}]),
 S("Slide in the lock nuts","Each leg has two windows low on the collar.\nPush a nut in through the window, nylon side facing in.\nPush it sideways past the small bump until it sits behind the screw hole.\nTurn the leg over and shake it. If a nut falls out, stop.",show=["leg_left","leg_right"]),
 S("Put the right foot on","Slide it straight on until it meets the leg.\nDrive both screws until the heads are down in their holes. The last turns are stiff: that is the nylon gripping.",moves=[{"add":"foot_right","on":"leg_right","from":[0,-0.363,-0.932]},{"add":"screws_right","on":"foot_right","from":"+y","by":"screw"}]),
 S("Later: put the reader in","Only after the reader is here and its hole has been tried.\nReader through the bezel and into the foot. Its nut goes on from inside, through the open top.\nPower off before you plug in or unplug the wire.",moves=[{"add":"foot_left","on":"leg_left","from":[0,-0.363,-0.932]},{"add":"bezel_left","on":"foot_left","from":[0,-0.788,0.615]},{"add":"reader_dummy_left","on":"bezel_left","from":[0,-0.788,0.615]}]),
 S("Tie the wire","There is a post inside the foot and one inside the leg.\nPut a strap behind each post and close it round the wire, clear of the screws. Snug, not tight.",show=["foot_left"]),
 S("Put the reader foot on","Feed the wire up the leg first and keep it out of the joint.\nSlide the foot on, then both screws.",moves=[{"add":"screws_left","on":"foot_left","from":"+y","by":"screw"}]),
 S("Stick on the four pads","One in the middle of each sole, front and back, all the same thickness.\nWipe the soles clean first."),
 S("Tug every joint","Pull hard on each foot and each leg, and try to twist it.\nNothing may move, click or come loose. If it does, he does not go near children."),
 S("Count when a foot comes off","Children out of the room first.\nCount 4 screws and 4 nuts out, and 4 and 4 back in.\nUse a new lock nut if a screw ever turns in easily with your fingers."),
 S("Using him","Do not sit or lean on him.\nKeep him on the floor around small children.\nNot for children under 3.")]}
json.dump(B,open(f'{P}/build_it.tab.txt','w'),indent=1)
