# Chaborz M-6: Chaborz_M6_Lineup.obj (4 variants side by side, yawed) -> one variant in Blender work coordinates.
#   Work coords (same as ACH_Typhoon blender/): X = left (+), Y = rear (+) / front (-), Z = up, ground z = 0,
#   x centred on the wheel track, y centred on the chassis bounding box.  MLOD = (x, z, y).
#   OBJ is Y-up metres (header "Y up, metres"); the importer maps it to Blender Z-up, then we yaw it.
#   Uniform scale SCALE (user's decision 2026-11-16: x1.10, the Arma crew's heads went through the roof at x1.0):
#   source chassis 4.29 x 1.90 x 1.93 m -> 4.72 x 2.09 x 2.12 m.
# usage: blender -b --factory-startup -P chaborz_prep.py -- <obj> <variant prefix e.g. 2_> <out.blend> [scale=1.10]
import bpy, bmesh, sys, math
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
OBJ, PREFIX, OUT = argv[:3]
SCALE = float(argv[3]) if len(argv) > 3 else 1.10

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.obj_import(filepath=OBJ, forward_axis='NEGATIVE_Z', up_axis='Y')
for o in list(bpy.context.scene.objects):
    if not o.name.startswith(PREFIX):
        bpy.data.objects.remove(o)
O = {o.name[len(PREFIX):]: o for o in bpy.context.scene.objects}
for o in O.values():
    o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
chassis = next(o for k, o in O.items() if k.endswith('Chassis'))
cv = [v.co.copy() for v in chassis.data.vertices]

# yaw: minimum-area bounding rectangle of the chassis in XY (coarse 0.25 deg, then 0.01 deg)
def extent(a):
    c, s = math.cos(a), math.sin(a)
    us = [c * p.x + s * p.y for p in cv]; ws = [-s * p.x + c * p.y for p in cv]
    return (max(us) - min(us)) * (max(ws) - min(ws)), max(us) - min(us), max(ws) - min(ws)
best = min((extent(math.radians(a / 4)) [0], a / 4) for a in range(0, 720))[1]
best = min((extent(math.radians(best + d / 100))[0], best + d / 100) for d in range(-50, 51))[1]
a = math.radians(best)
_, du, dw = extent(a)
# rotate so the long side lies along Y
rot = -a + (math.pi / 2 if du > dw else 0)
R = Matrix.Rotation(rot, 4, 'Z')
for o in O.values(): o.data.transform(R)
# front = towards the PKP pintle (it stands at the windscreen, the ring turret behind it)
pkp = next(o for k, o in O.items() if k.endswith('PKP'))
cy = sum(v.co.y for v in chassis.data.vertices) / len(chassis.data.vertices)
py = sum(v.co.y for v in pkp.data.vertices) / len(pkp.data.vertices)
if py > cy:   # PKP must be at -Y (front)
    R2 = Matrix.Rotation(math.pi, 4, 'Z')
    for o in O.values(): o.data.transform(R2)
# centre: x on the wheel track (lowest 15 cm of the chassis = tyres), y on the bbox, ground z = 0
vs = [v.co for v in chassis.data.vertices]
z0 = min(v.z for v in vs)
low = [v for v in vs if v.z < z0 + 0.15]
cx = (min(v.x for v in low) + max(v.x for v in low)) / 2
cyy = (min(v.y for v in vs) + max(v.y for v in vs)) / 2
T = Matrix.Scale(SCALE, 4) @ Matrix.Translation((-cx, -cyy, -z0))
for o in O.values(): o.data.transform(T)
print('yaw %.2f deg, source chassis %.3f x %.3f m, scale %.3f' % (best, min(du, dw), max(du, dw), SCALE))
for k, o in O.items():
    vs = [v.co for v in o.data.vertices]
    mn = [min(v[i] for v in vs) for i in range(3)]; mx = [max(v[i] for v in vs) for i in range(3)]
    print('%-14s faces %6d  min %s  max %s' % (k, len(o.data.polygons), ' '.join('%.3f' % x for x in mn), ' '.join('%.3f' % x for x in mx)))
    o.name = k
bpy.ops.wm.save_as_mainfile(filepath=OUT)
