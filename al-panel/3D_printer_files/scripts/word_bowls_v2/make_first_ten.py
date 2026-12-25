import sys,os,json,shutil,glob
here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,here); import make_word_bowl as m
P,which=sys.argv[1:3]; K="#1b1c1f"
names=[("REGGIE",K,"#2166b8",(-215,0)),("BISCUIT","#5a3b2a","#b9763f",(0,0)),("MOCHI","#2166b8","#efe8d8",(215,0))]
days=[("MONDAY",K,"#6d1d33",(-322,240)),("TUESDAY",K,"#2166b8",(-107,240)),("WEDNESDAY",K,"#efe8d8",(107,240)),("THURSDAY",K,"#b9763f",(322,240)),("FRIDAY",K,"#b3654a",(-215,480)),("SATURDAY",K,"#e88fb0",(0,480)),("SUNDAY",K,"#3d8a4e",(215,480))]
ws=names+(days if which=="all" else [])
F=os.environ.get("FOOD",here+"/food"); places=json.load(open(F+"/places.json"))
for w,c,r,at in names+days: print(w,round(m.write(P,w,c,r,stl=F)["span"]),"degrees of the front")
m.write_food(P)
serve={"REGGIE":"trash_can","BISCUIT":"pizza_and_ball","MOCHI":"biscuit_and_leaf"}
a=m.assembly("Word bowls",[(w,at) for w,c,r,at in ws])[:-2]
for w,f in serve.items(): a+=m.food_lines(f,places,m.key(w),m.key(w)+"_bowl.center")
open(P+"/main.asm.txt","w").write(a+"}\n")
for f in m.FOOD:
    open(f"{P}/{f}_print.asm.txt","w").write(m.food_print(f))
    open(f"{P}/show_{f}.asm.txt","w").write(f'partdown 3\nassembly "{f}" {{\n  frame mid = place(origin: [0, 0, 0], z: [0, 0, 1])\n'+m.food_lines(f,places,"f","mid")+"}\n")
