# Textured preview of the current model (OBJ from tools/export_obj.js) in Blender (Cycles).
# usage: blender -b -P render_preview.py -- <model.obj> <outDir> [samples=48] [width=1600]
import bpy, sys, math, os
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
obj_path, out_dir = argv[0], argv[1]
samples = int(argv[2]) if len(argv) > 2 else 48
width = int(argv[3]) if len(argv) > 3 else 1600
os.makedirs(out_dir, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples
s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'
s.render.resolution_x = width; s.render.resolution_y = int(width * 0.62)
s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'None'; s.view_settings.exposure = 0.3
s.render.image_settings.file_format = 'PNG'

# world: soft sky
w = bpy.data.worlds.new('W'); s.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground')
bg.inputs[0].default_value = (0.55, 0.63, 0.75, 1); bg.inputs[1].default_value = 0.9
nt.links.new(bg.outputs[0], out.inputs[0])

# sun
sd = bpy.data.lights.new('Sun', 'SUN'); sd.energy = 4.0; sd.angle = math.radians(2.5); sd.color = (1, 0.96, 0.9)
sun = bpy.data.objects.new('Sun', sd); s.collection.objects.link(sun)
sun.rotation_euler = (math.radians(40), 0, math.radians(-35))

# model
bpy.ops.wm.obj_import(filepath=obj_path, forward_axis='Y', up_axis='Z')
if os.environ.get('KORD_OBJ'):   # baked Kord turret (blender/kord_export.py -> turret/obj/kord.obj), same coordinates
    bpy.ops.wm.obj_import(filepath=os.environ['KORD_OBJ'], forward_axis='Y', up_axis='Z')
objs = [o for o in s.objects if o.type == 'MESH']
for o in objs:
    for slot in o.material_slots:
        mat = slot.material
        if not mat or not mat.use_nodes: continue
        bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not bsdf: continue
        bsdf.inputs['Roughness'].default_value = 0.72
        if 'Specular IOR Level' in bsdf.inputs: bsdf.inputs['Specular IOR Level'].default_value = 0.35
        tex = next((n for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE'), None)
        if 'glass' in mat.name.lower():
            bsdf.inputs['Base Color'].default_value = (0.05, 0.07, 0.08, 1)
            bsdf.inputs['Roughness'].default_value = 0.05
            if tex: mat.node_tree.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
            else: bsdf.inputs['Alpha'].default_value = 0.35
        elif tex:
            # _co alpha is not opacity
            for l in list(mat.node_tree.links):
                if l.to_socket == bsdf.inputs['Alpha']: mat.node_tree.links.remove(l)
            bsdf.inputs['Alpha'].default_value = 1.0

# ground (concrete-ish) below the wheels
mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
for o in objs:
    for v in o.bound_box:
        p = o.matrix_world @ Vector(v); mn = Vector(map(min, mn, p)); mx = Vector(map(max, mx, p))
center = (mn + mx) / 2
bpy.ops.mesh.primitive_plane_add(size=60, location=(center.x, center.y, mn.z))
g = bpy.context.active_object; gm = bpy.data.materials.new('Ground'); gm.use_nodes = True
gb = gm.node_tree.nodes.get('Principled BSDF'); gb.inputs['Base Color'].default_value = (0.42, 0.40, 0.37, 1); gb.inputs['Roughness'].default_value = 0.9
g.data.materials.append(gm)

# optional procedural turret (tools/blender/turret_build.py): env DROK_TURRET=<elevation deg>
if os.environ.get('DROK_TURRET') is not None:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blender'))
    import turret_build
    parts = turret_build.build(detail=int(os.environ.get('DROK_TURRET_LOD', '0')), elevation_deg=float(os.environ['DROK_TURRET']))
    tm = bpy.data.materials.new('TurretPaint'); tm.use_nodes = True
    tb = tm.node_tree.nodes.get('Principled BSDF'); tb.inputs['Base Color'].default_value = (0.055, 0.058, 0.045, 1); tb.inputs['Roughness'].default_value = 0.7
    for o in parts.values():
        o.data.materials.append(tm)
        for p in o.data.polygons: p.use_smooth = False
# optional procedural Kord turret (tools/blender/kord_build.py): env KORD_TURRET=<elevation deg>[,<traverse deg>],
# plain colours per material class (paint / gun metal / ammo box / brass / glass)
if os.environ.get('KORD_TURRET') is not None:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'))
    import kord_build
    ev = [float(x) for x in os.environ['KORD_TURRET'].split(',')] + [0.0]
    parts = kord_build.build(detail=int(os.environ.get('KORD_TURRET_LOD', '0')), elevation_deg=ev[0], rotation_deg=ev[1])
    paint = tuple(float(x) for x in os.environ.get('KORD_PAINT', '0.075,0.082,0.058').split(','))
    cols = [(paint, 0.7, 1.0), ((0.022, 0.022, 0.022), 0.45, 1.0), ((0.06, 0.075, 0.035), 0.6, 1.0), ((0.45, 0.30, 0.10), 0.3, 1.0), ((0.05, 0.07, 0.08), 0.05, 0.35)]
    mats = []
    for c, r, a in cols:
        m = bpy.data.materials.new('Kord'); m.use_nodes = True; b = m.node_tree.nodes.get('Principled BSDF')
        b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Alpha'].default_value = a
        if c[0] > 0.4: b.inputs['Metallic'].default_value = 1.0
        mats.append(m)
    for o in parts.values():
        for m in mats: o.data.materials.append(m)
        ma = o.data.attributes['mat'].data
        for p in o.data.polygons: p.material_index = ma[p.index].value; p.use_smooth = False
    objs += list(parts.values())
    if os.environ.get('KORD_DUMMY'):   # 1.80 m mannequin standing in the hatch (eyes ~0.80 m above the roof)
        dm = bpy.data.materials.new('Dummy'); dm.use_nodes = True; dm.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (0.35, 0.22, 0.6, 1)
        base = Vector((0.003, -0.934 + 0.26, 2.431))
        for loc, kind, size in (((0, 0, -0.30), 'cyl', (0.17, 1.30)), ((0, 0, 0.78), 'sph', 0.11), ((0, 0, 0.52), 'cyl2', (0.22, 0.12)),
                                ((0.20, -0.25, 0.48), 'arm', None), ((-0.20, -0.25, 0.48), 'arm', None)):
            if kind == 'cyl': bpy.ops.mesh.primitive_cylinder_add(radius=size[0], depth=size[1], location=base + Vector(loc))
            elif kind == 'cyl2': bpy.ops.mesh.primitive_cylinder_add(radius=size[0], depth=size[1], location=base + Vector(loc))
            elif kind == 'sph': bpy.ops.mesh.primitive_uv_sphere_add(radius=size, location=base + Vector(loc))
            else:
                bpy.ops.mesh.primitive_cylinder_add(radius=0.045, depth=0.45, location=base + Vector(loc), rotation=(math.radians(70), 0, 0))
            bpy.context.active_object.data.materials.append(dm)
# optional procedural rear kit (tools/blender/bed_build.py): env DROK_BED=<detail>, plain colours per material class
if os.environ.get('DROK_BED') is not None:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blender'))
    import bed_build
    bo = bed_build.build(detail=int(os.environ['DROK_BED']))
    cols = [(0.055, 0.058, 0.045), (0.09, 0.10, 0.04), (0.08, 0.075, 0.045), (0.05, 0.06, 0.035), (0.015, 0.015, 0.014), (0.04, 0.037, 0.025)]
    for c in cols:
        m = bpy.data.materials.new('Bed'); m.use_nodes = True; m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = (*c, 1); bo.data.materials.append(m)
    pa = bo.data.attributes['part'].data
    for p in bo.data.polygons: p.material_index = pa[p.index].value; p.use_smooth = False
# optional ghost of the planned turret (2S41 STL at 1:50): env DROK_GHOST=1
if os.environ.get('DROK_GHOST'):
    gmat = bpy.data.materials.new('Ghost'); gmat.use_nodes = True
    gb2 = gmat.node_tree.nodes.get('Principled BSDF'); gb2.inputs['Base Color'].default_value = (0.35, 0.6, 1.0, 1); gb2.inputs['Alpha'].default_value = 0.28
    ax = Vector((0.003, -0.62, 2.431))  # turret axis on the roof (Arma x, z, y)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.60, depth=0.275, vertices=64, location=(ax.x, ax.y, ax.z + 0.1375))
    bpy.context.active_object.data.materials.append(gmat)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(ax.x, ax.y + 0.16, ax.z + 0.275 + 0.1725))
    o = bpy.context.active_object; o.scale = (1.13, 0.87, 0.345); o.data.materials.append(gmat)

cd = bpy.data.cameras.new('Cam'); cd.lens = 50; cd.clip_end = 500
cam = bpy.data.objects.new('Cam', cd); s.collection.objects.link(cam); s.camera = cam
radius = (mx - mn).length / 2

# model convention after export: front = -Y, left side = +X, up = +Z
views = {
    'front_left': (1.0, -1.25, 0.55),
    'rear_right': (-1.0, 1.25, 0.65),
    'left':       (1.0, 0.0, 0.10),
    'top_rear':   (-0.45, 1.0, 1.35),
}
if os.environ.get('DROK_EDITOR_JPG'):   # Eden editorPreview: one 455x256 JPEG (front-left)
    views = {'editor': (1.0, -1.25, 0.55)}
    s.render.resolution_x, s.render.resolution_y = 455, 256
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 92
if os.environ.get('DROK_CLOSE'):         # close-ups of the turret
    views = {'turret_fl': (1.0, -1.1, 0.6), 'turret_rr': (-1.0, 1.0, 0.7), 'turret_side': (1.0, 0.1, 0.25), 'turret_low': (-0.45, 1.0, -0.12)}
    center = Vector((0.003, -0.55, 2.431 + 0.35)); radius = 1.0
    if os.environ.get('KORD_TURRET') is not None or os.environ.get('KORD_OBJ') or os.environ.get('KORD_CAM'): center = Vector((0.003, -1.164, 2.431 + 0.45)); radius = 1.15
if os.environ.get('KORD_GUNCAM'):       # close-ups of the Kord itself
    views = {'kord_fl': (1.0, -0.9, 0.45), 'kord_fr': (-1.0, -0.9, 0.45), 'kord_rear': (-0.25, 1.0, 0.35), 'kord_top': (0.35, 0.2, 1.0)}
    center = Vector((0.003, -0.934 - 0.85, 2.431 + 0.62)); radius = 0.85
if os.environ.get('DROK_REAR'):          # close-ups of the open rear platform
    views = {'rear_rl': (1.0, 1.1, 0.75), 'rear_rr': (-1.0, 1.1, 0.75), 'rear_top': (0.25, 0.6, 1.3), 'rear_back': (0.15, 1.0, 0.35)}
    center = Vector((0.0, 1.45, 1.75)); radius = 1.15
for name, d in views.items():
    d = Vector(d).normalized()
    fov = 2 * math.atan(cd.sensor_width / (2 * cd.lens)) * min(1.0, s.render.resolution_y / s.render.resolution_x * 1.25)
    dist = radius / math.sin(fov / 2) * (0.80 if os.environ.get('DROK_EDITOR_JPG') else 0.92)
    cam.location = center + d * dist
    cam.rotation_euler = (center - cam.location).to_track_quat('-Z', 'Y').to_euler()
    s.render.filepath = os.path.join(out_dir, f'preview_{name}.' + ('jpg' if os.environ.get('DROK_EDITOR_JPG') else 'png'))
    bpy.ops.render.render(write_still=True)
    print('rendered', s.render.filepath)
