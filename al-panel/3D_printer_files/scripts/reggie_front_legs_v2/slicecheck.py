"""Slices a leg with PrusaSlicer (it shares its color painting with Orca) to see how deep the metal color really goes, and how much support and filament it takes. Not Dr. O's own slicer or profile."""
import sys,re,subprocess,zipfile,os,numpy as np
src,tag=sys.argv[1],sys.argv[2]; t=zipfile.ZipFile(src).read('3D/3dmodel.model').decode().replace('paint_color=','slic3rpe:mmu_segmentation=').replace('<model ','<model xmlns:slic3rpe="http://schemas.slic3r.org/3mf/2017/06" ',1).replace('<resources>','<metadata name="slic3rpe:Version3mf">1</metadata><metadata name="slic3rpe:MmPaintingVersion">1</metadata><resources>',1)
os.makedirs('sl',exist_ok=True); p=f'sl/{tag}.3mf'
with zipfile.ZipFile(src) as z,zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED) as o:
    for n in z.namelist(): o.writestr(n,t if n=='3D/3dmodel.model' else z.read(n))
a='prusa-slicer --export-gcode --nozzle-diameter 0.4,0.4,0.4,0.4 --filament-diameter 1.75,1.75,1.75,1.75 --bed-shape 0x0,270x0,270x270,0x270 --max-print-height 270 --layer-height 0.2 --perimeters 4 --fill-density 40% --fill-pattern gyroid --support-material --support-material-auto --support-material-buildplate-only --support-material-threshold 40 --brim-width 5 --gcode-comments --single-extruder-multi-material=0 --wipe-tower=0 --temperature 210,210,210,210'.split()
r=subprocess.run(a+['-o',f'sl/{tag}.gcode',p],capture_output=True,text=True); print(tag,r.returncode,(r.stdout+r.stderr)[-300:].replace('\n',' | '))
