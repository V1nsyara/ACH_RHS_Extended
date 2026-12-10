# Layout preview for the user's OK (before any build): source Chaborz (00_src.blend) + tools/layout.js output
# (<base>_parts.obj: RHS DShKM + RHS PKP, <base>_men.obj: posed mannequins; exported with ACH_Typhoon tools/export_obj.js).
#   Source edits shown: Kord gun/cradle/box (Kord_mount) and the Kord fork on the ring post removed; source PKP gun removed,
#   its swing-arm bracket on the dash kept; a preview pintle (layout.json pkpPintle) carries the RHS PKP.
#   Prints the head clearance of every mannequin under the roof panel.
# usage: blender -b <00_src.blend> -P layout_render.py -- <parts.obj> <men.obj> <layout.json> <rhs tex dir> <out dir> [samples]
import bpy, bmesh, sys, os, math, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree

a = sys.argv[sys.argv.index('--') + 1:]
PARTS, MEN, JS, TEX, OUT = a[:5]
SAMPLES = int(a[5]) if len(a) > 5 else 0
J = json.load(open(JS))
K = J.get('scale', 1.0)          # source measurements below are at scale 1.0
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
W = lambda p: Vector((p[0], p[2], p[1]))          # MLOD (x, y up, z back) -> work (x, y back, z up)

def strip(obj, drop):
    bm = bmesh.new(); bm.from_mesh(obj.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if drop(f)], context='FACES'); bm.to_mesh(obj.data); bm.free()
bpy.data.objects.remove(next(o for o in bpy.data.objects if o.name.endswith('Kord_mount')))
# ring: keep the tube (z < 1.83) and the post under the fork (y 0.207..0.277, z <= 1.861)
strip(next(o for o in bpy.data.objects if o.name.endswith('Turret')),
      lambda f: not all(v.co.z < 1.83 * K or (0.20 * K <= v.co.y <= 0.28 * K and abs(v.co.x) <= 0.031 * K and v.co.z <= 1.862 * K) for v in f.verts))
strip(next(o for o in bpy.data.objects if o.name.endswith('PKP')),
      lambda f: not all(v.co.z <= 1.125 * K and -0.80 * K <= v.co.y <= -0.64 * K for v in f.verts))
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    for s in o.material_slots:
        m = s.material
        if m and m.use_nodes and 'Glass' not in m.name:
            b = m.node_tree.nodes.get('Principled BSDF')
            for l in list(b.inputs['Alpha'].links): m.node_tree.links.remove(l)
chassis_bvh = None
bm = bmesh.new()
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.endswith('Chassis'): bm.from_mesh(o.data)
chassis_bvh = BVHTree.FromBMesh(bm)

def imp(path):
    before = set(bpy.data.objects); bpy.ops.wm.obj_import(filepath=path, forward_axis='Y', up_axis='Z'); return list(set(bpy.data.objects) - before)
for o in imp(PARTS):
    for s in o.material_slots:
        m = s.material; b = m.node_tree.nodes.get('Principled BSDF'); base = m.name.split('.')[0]
        png = os.path.join(TEX, base + '.png')
        if os.path.exists(png):
            n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(png)
            m.node_tree.links.new(n.outputs['Color'], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = 0.55
man = bpy.data.materials.new('mannequin'); man.use_nodes = True
mb = man.node_tree.nodes['Principled BSDF']; mb.inputs['Base Color'].default_value = (0.62, 0.48, 0.34, 1); mb.inputs['Roughness'].default_value = 0.85
men = imp(MEN)
for o in men:
    o.data.materials.clear(); o.data.materials.append(man)
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o], selected_editable_objects=[o]):
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    o.data.shade_smooth()
# preview pintle under the PKP
pm = bpy.data.materials.new('pintle'); pm.use_nodes = True; pm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.12, 0.13, 0.11, 1)
for p0, p1 in J['pkpPintle']:
    v0, v1 = W(p0), W(p1); d = v1 - v0
    bpy.ops.mesh.primitive_cylinder_add(radius=0.018, depth=d.length, location=(v0 + v1) / 2)
    c = bpy.context.object; c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); c.data.materials.append(pm)

# head clearance: highest mannequin points near each seat vs the first chassis hit straight above them
print('HEAD CLEARANCE (m, negative = through the roof):')
for name, s in J['seats'].items():
    h = W(s['head']); worst = None
    for o in men:
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            if (p - h).length > 0.16 or p.z < h.z: continue
            hit = chassis_bvh.ray_cast(Vector((p.x, p.y, p.z - 0.30)), Vector((0, 0, 1)), 0.6)
            if hit[0] is None or hit[0].z < h.z - 0.05: continue
            gap = hit[0].z - p.z
            worst = gap if worst is None else min(worst, gap)
    print('  %-8s head top %.3f  clearance %s' % (name, max((o.matrix_world @ v.co).z for o in men for v in o.data.vertices if ((o.matrix_world @ v.co) - h).length < 0.16),
                                              'open above' if worst is None else '%.3f' % worst))

# ---- scene ----
if SAMPLES:
    sc.render.engine = 'CYCLES'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
else:
    sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
sc.view_settings.view_transform = 'AgX'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.62, 0.68, 0.76, 1); bg.inputs[1].default_value = 1.0
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3.5; sun.data.angle = math.radians(3)
sun.rotation_euler = (math.radians(45), 0, math.radians(-30)); sc.collection.objects.link(sun)
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
gm = bpy.data.materials.new('ground'); gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.35, 0.33, 0.29, 1); bpy.context.object.data.materials.append(gm)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
VIEWS = {   # work coords: X left, Y rear, Z up
    '1_front_right': ((-4.2, -5.2, 2.6), (0, 0, 1.0), 35),
    '2_rear_left':   ((3.8, 5.0, 3.2), (0, 0.4, 1.2), 35),
    '3_side_left':   ((7.5, 0, 1.3), (0, 0, 1.1), 40),
    '4_top':         ((0, 0.01, 9.0), (0, 0, 0.8), 40),
    '5_gunner_close':((2.2, 3.2, 2.8), (0, 0.8, 1.8), 30),
    '6_pkp_close':   ((-2.2, -2.2, 1.9), (-0.35, -0.5, 1.15), 30),
    '7_driver_close':((1.9, -2.3, 1.9), (0.3, -0.5, 1.0), 30),
}
only = os.environ.get('VIEWS')
for k, (loc, tgt, lens) in VIEWS.items():
    if only and k not in only.split(','): continue
    cam.location = loc; cam.data.lens = lens
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, k + '.png'); bpy.ops.render.render(write_still=True)
