# Bake + export the rear-platform kit (tools/blender/bed_build.py) for tools/step4b_merge_bed.js.
# usage: blender -b -P bed_export.py -- <outDir> <mmmDataPngDir> [texSize=2048] [occluder.obj]
#   outDir/bed.json      : visual LODs (Arma coordinates), convex hulls for fire geometry / shadows
#   outDir/tex/*.png     : ach_2s41_bed{,_dirt,_tan,_tan_dirt}_co.png
#   occluder.obj         : the vehicle (tools/export_obj.js) - only used as an occluder for the AO bakes
# Material classes (face attribute 'part'): PAINT follows the vehicle camo variant; wood crates, canvas, jerrycans,
# dark metal and straps keep their own colours in every variant.
import bpy, bmesh, sys, os, json, math
import numpy as np
from mathutils import Vector, Matrix
argv = sys.argv[sys.argv.index('--') + 1:]
out_dir, mmm_dir = argv[0], argv[1]
TEX = int(argv[2]) if len(argv) > 2 else 2048
OCCL = argv[3] if len(argv) > 3 else None
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bed_build as BB
os.makedirs(os.path.join(out_dir, 'tex'), exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
A = lambda v: [round(v.x, 5), round(v.z, 5), round(v.y, 5)]   # Blender -> Arma (x, y, z)
NPART = 6
PATCH = {k: (0.955, 0.955 - 0.05 * k, 0.995, 0.995 - 0.05 * k) for k in range(NPART)}   # flat-colour UV patches (low LODs)

def joined(detail):
    o = BB.build(detail)
    o.data.transform(o.matrix_world); o.matrix_world = Matrix()
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method='BEAUTY', ngon_method='BEAUTY')
    bm.to_mesh(o.data); bm.free()
    o.data.set_sharp_from_angle(angle=math.radians(35))
    return o

def parts_of(o):   # read BEFORE edit mode (UV unwrap drops face attributes)
    return [x.value for x in o.data.attributes['part'].data]
def set_parts(o, parts):
    a = o.data.attributes.get('part') or o.data.attributes.new('part', 'INT', 'FACE')
    a.data.foreach_set('value', parts)

def to_patch(o, uv, poly_ids, P):
    x0, y0, x1, y1 = P; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for pi in poly_ids:
        for k, li in enumerate(o.data.polygons[pi].loop_indices): uv.data[li].uv = (cx + 0.01 * math.cos(k * 2.1), cy + 0.01 * math.sin(k * 2.1))

def unwrap(o, parts, patch_only=False):
    uv = o.data.uv_layers.new(name='UV0')
    if patch_only:
        for k in range(NPART): to_patch(o, uv, [i for i, p in enumerate(parts) if p == k], PATCH[k])
        return
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.003, scale_to_bounds=True)
    bpy.ops.uv.pack_islands(margin=0.003, rotate=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    for l in o.data.uv_layers['UV0'].data: l.uv = (l.uv[0] * 0.94, l.uv[1] * 0.94)   # right-hand strip: flat patches

def _bake(o, build_nodes, kind='EMIT', samples=4, name='bake'):
    img = bpy.data.images.new(name, TEX, TEX, alpha=False, float_buffer=True)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    if build_nodes:
        em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(build_nodes(nt), em.inputs['Color']); nt.links.new(em.outputs[0], out.inputs['Surface'])
    else:
        nt.links.new(nt.nodes.new('ShaderNodeBsdfDiffuse').outputs[0], out.inputs['Surface'])
    tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = img; nt.nodes.active = tn
    o.data.materials.clear(); o.data.materials.append(m)
    scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = samples
    scene.render.bake.margin = 8
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type=kind)
    return np.array(img.pixels[:], dtype=np.float32).reshape(TEX, TEX, 4)[:, :, :3]

def bake_ao(o, distance):
    if not scene.world: scene.world = bpy.data.worlds.new('W')
    scene.world.light_settings.distance = distance
    return _bake(o, None, 'AO', 64, f'ao{distance}')[:, :, 0]

def bake_edges(o, radius=0.010):
    def nodes(nt):
        bev = nt.nodes.new('ShaderNodeBevel'); bev.inputs['Radius'].default_value = radius; bev.samples = 8
        geo = nt.nodes.new('ShaderNodeNewGeometry')
        d = nt.nodes.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; nt.links.new(bev.outputs[0], d.inputs[0]); nt.links.new(geo.outputs['Normal'], d.inputs[1])
        inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; nt.links.new(d.outputs['Value'], inv.inputs[1])
        mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.use_clamp = True; mul.inputs[1].default_value = 6.0; nt.links.new(inv.outputs[0], mul.inputs[0])
        return mul.outputs[0]
    return _bake(o, nodes, 'EMIT', 16, 'edge')[:, :, 0]

def bake_part(o):
    def nodes(nt):
        at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_type = 'GEOMETRY'; at.attribute_name = 'part'
        m = nt.nodes.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; m.inputs[1].default_value = 0.1; nt.links.new(at.outputs['Fac'], m.inputs[0])
        return m.outputs[0]
    return np.rint(_bake(o, nodes, 'EMIT', 1, 'part')[:, :, 0] * 10).astype(np.int32)

def bake_grain(o):
    """R: wood grain along the crate length (Arma z), G: plank seams, B: canvas noise"""
    def nodes(nt):
        tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sx.inputs[0])
        u = nt.nodes.new('ShaderNodeMath'); u.operation = 'ADD'; nt.links.new(sx.outputs['X'], u.inputs[0]); nt.links.new(sx.outputs['Z'], u.inputs[1])
        cv = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(u.outputs[0], cv.inputs['X']); nt.links.new(sx.outputs['Y'], cv.inputs['Y'])
        wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'
        wv.inputs['Scale'].default_value = 45.0; wv.inputs['Distortion'].default_value = 7.0; wv.inputs['Detail'].default_value = 3.0
        nt.links.new(cv.outputs[0], wv.inputs['Vector'])
        dv = nt.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = 0.09; nt.links.new(u.outputs[0], dv.inputs[0])
        fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'; nt.links.new(dv.outputs[0], fr.inputs[0])
        lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.035; nt.links.new(fr.outputs[0], lt.inputs[0])
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 70.0; nz.inputs['Detail'].default_value = 6.0; nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        cc = nt.nodes.new('ShaderNodeCombineColor')
        nt.links.new(wv.outputs['Fac'], cc.inputs[0]); nt.links.new(lt.outputs[0], cc.inputs[1]); nt.links.new(nz.outputs['Fac'], cc.inputs[2])
        return cc.outputs[0]
    return _bake(o, nodes, 'EMIT', 1, 'grain')

def bake_projected(o, png, tile=0.55):
    def nodes(nt):
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / tile, 1 / tile, 1 / tile)
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(png); im.projection = 'BOX'; im.projection_blend = 0.3; im.extension = 'MIRROR'
        nt.links.new(mp.outputs[0], im.inputs['Vector']); return im.outputs['Color']
    return _bake(o, nodes, 'EMIT', 1, 'det')

def crop_png(src, box, dst):
    im = bpy.data.images.load(src); w, h = im.size
    p = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
    x0, y0, x1, y1 = box; c = p[h - y1:h - y0, x0:x1].copy()
    out = bpy.data.images.new(os.path.basename(dst), c.shape[1], c.shape[0], alpha=False); out.pixels[:] = c.ravel()
    out.filepath_raw = dst; out.file_format = 'PNG'; out.save()
    rgb = c[:, :, :3].reshape(-1, 3); lum = rgb @ np.array([0.3, 0.59, 0.11])
    return rgb.mean(0), rgb[lum <= np.percentile(lum, 12)].mean(0)

# fixed colours (sRGB) of the non-paint classes; PAINT comes from the MMM hull crop of each variant
FIXED = {BB.WOOD: (0.235, 0.255, 0.150), BB.CANVAS: (0.230, 0.222, 0.158), BB.CAN: (0.150, 0.172, 0.112),
         BB.METAL: (0.075, 0.075, 0.070), BB.STRAP: (0.150, 0.142, 0.098)}
WEAR = {BB.PAINT: 0.45, BB.WOOD: 0.22, BB.CANVAS: 0.06, BB.CAN: 0.38, BB.METAL: 0.55, BB.STRAP: 0.04}

def compose(part, ao, cav, edge, det, grain, base_paint, grime, dirt):
    lum = det @ np.array([0.3, 0.59, 0.11], np.float32)
    rel = np.clip(lum / max(float(np.median(lum[lum > 0.002])), 1e-4), 0.55, 1.45) ** 0.85
    tint = np.clip(det / np.maximum(lum[:, :, None], 1e-4), 0.6, 1.6) ** 0.35
    shade = (0.40 + 0.60 * np.clip(ao, 0, 1)) * (0.70 + 0.30 * np.clip(cav, 0, 1))
    base = np.empty((TEX, TEX, 3), np.float32); pat = np.ones((TEX, TEX), np.float32); wear_c = np.empty_like(base); wear_k = np.zeros((TEX, TEX), np.float32)
    for k in range(NPART):
        m = part == k
        if not m.any(): continue
        b = np.array(base_paint if k == BB.PAINT else FIXED[k], np.float32)
        base[m] = b; wear_k[m] = WEAR[k] * (0.67 if dirt else 1.0)
        if k == BB.PAINT: base[m] = b * tint[m]; pat[m] = rel[m]
        elif k in (BB.CAN, BB.METAL): pat[m] = 0.75 + 0.25 * rel[m]
        elif k == BB.WOOD: pat[m] = (0.80 + 0.40 * grain[m][:, 0]) * (1 - 0.45 * grain[m][:, 1]) * (0.85 + 0.15 * rel[m])
        else: pat[m] = 0.80 + 0.40 * grain[m][:, 2]
        wear_c[m] = (np.array((0.30, 0.29, 0.27), np.float32) if k == BB.METAL else np.array((0.40, 0.36, 0.26), np.float32) if k == BB.WOOD else b * 1.55 + 0.015)
    col = base * (pat * shade)[:, :, None]
    e = (np.clip(edge, 0, 1) * wear_k)[:, :, None]
    col = col * (1 - e) + wear_c * e
    if dirt:
        mm = np.clip((1 - cav) * 1.8 + (1 - ao) * 0.5 - 0.12, 0, 1)[:, :, None] * 0.75
        col = col * (1 - mm) + grime[None, None, :] * (0.85 * shade)[:, :, None] * mm
    for k, P in PATCH.items():
        c = np.array(base_paint if k == BB.PAINT else FIXED[k], np.float32) * (0.95 if not dirt else 0.88)
        x0, y0, x1, y1 = [int(v * TEX) for v in P]; col[y0 - 4:y1 + 4, x0 - 4:x1 + 4] = c
    return np.concatenate([np.clip(col, 0, 1), np.ones((TEX, TEX, 1), np.float32)], 2)

def save(rgba, name):
    img = bpy.data.images.new(name, TEX, TEX, alpha=False); img.pixels[:] = rgba.ravel()
    img.filepath_raw = os.path.join(out_dir, 'tex', name + '.png'); img.file_format = 'PNG'; img.save()

def mesh_json(o, parts):
    me = o.data; uv = me.uv_layers['UV0'].data; cn = me.corner_normals
    faces = []
    for p in me.polygons:
        loops = list(p.loop_indices)
        faces.append({'p': parts[p.index], 'v': [me.loops[l].vertex_index for l in loops],
                      'uv': [[round(uv[l].uv[0], 5), round(1 - uv[l].uv[1], 5)] for l in loops], 'n': [A(cn[l].vector) for l in loops]})
    return {'verts': [A(v.co) for v in me.vertices], 'faces': faces}

def hull(points, extra=None):
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in points]
    bmesh.ops.convex_hull(bm, input=vs)
    for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.verts.index_update()
    d = {'part': 0, 'verts': [A(v.co) for v in bm.verts], 'tris': [[v.index for v in f.verts] for f in bm.faces]}
    d.update(extra or {}); bm.free(); return d
def abox(x0, x1, y0, y1, z0, z1): return [BB.V(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
def acyl(p0, p1, r, segs):   # Arma end points -> Blender hull points
    a, b = BB.V(*p0), BB.V(*p1); t = (b - a).normalized(); n = t.orthogonal().normalized(); m = t.cross(n)
    return [c + (n * math.cos(2 * math.pi * k / segs) + m * math.sin(2 * math.pi * k / segs)) * r for c in (a, b) for k in range(segs)]

# ---------------------------------------------------------------- occluder (AO only)
if OCCL:
    bpy.ops.wm.obj_import(filepath=OCCL, forward_axis='Y', up_axis='Z')
    for o in [o for o in scene.objects if o.type == 'MESH']: o.name = 'occluder_' + o.name
# ---------------------------------------------------------------- visual LODs
d0 = joined(0); parts0 = parts_of(d0)
unwrap(d0, parts0); set_parts(d0, parts0)
part_map = bake_part(d0)
ao = bake_ao(d0, 0.6); cav = bake_ao(d0, 0.05); edge = bake_edges(d0); grain = bake_grain(d0)
res = {'res': {'0': mesh_json(d0, parts0)}}
for d in (2, 3, 4):
    o = joined(d); pr = parts_of(o); unwrap(o, pr, patch_only=True); res['res'][str(d)] = mesh_json(o, pr)
# ---------------------------------------------------------------- textures
HULL_CROP = (1460, 1980, 1850, 2320)   # same plain armour crop as the turret (MMM_K4386_body*_co, 4096 px)
for key, fname, name, dirt in (('green', 'MMM_K4386_body_co', 'ach_2s41_bed_co', False), ('green_dirt', 'MMM_K4386_body_dirt_co', 'ach_2s41_bed_dirt_co', True),
                               ('tan', 'MMM_K4386_body_tan_co', 'ach_2s41_bed_tan_co', False), ('tan_dirt', 'MMM_K4386_body_tan_dirt_co', 'ach_2s41_bed_tan_dirt_co', True)):
    crop = os.path.join(out_dir, 'tex', f'_crop_{key}.png')
    mean, lo = crop_png(os.path.join(mmm_dir, fname + '.png'), HULL_CROP, crop)
    det = bake_projected(d0, crop)
    save(compose(part_map, ao, cav, edge, det, grain, mean, lo, dirt), name)
# ---------------------------------------------------------------- hulls (Arma -> Blender points)
YT, C, J, R = BB.YT, BB.CRATE, BB.CANS, BB.RAIL
equip = abox(0.61, 1.11, YT, 2.12, 1.075, 1.40)
zipb = abox(0.66, 1.02, YT, 1.85, 1.62, 1.86)
tarp = acyl((0.64, YT + 0.078, 1.505), (1.09, YT + 0.078, 1.505), 0.08, 8)
crates = abox(C['x0'], C['x1'], YT, YT + 2 * C['h'], C['z0'], C['z1'])
cans = abox(J['x0'], J['x1'], YT, YT + J['h'], J['z'][0][0], J['z'][1][1])
rails = []
for s in (1, -1):
    x = s * R['x']
    rails += [acyl((x, YT, R['z_post']), (x, R['y'], R['z_post']), 0.032, 6), acyl((x, R['y'], R['z_front']), (x, R['y'], R['z_post']), 0.032, 6)]
MET, WOODM = r'a3\data_f\penetration\metal_plate.rvmat', r'a3\data_f\penetration\metal_plate.rvmat'
res['hulls'] = {
    'fire': [hull(equip, {'mat': MET}), hull(zipb, {'mat': MET}), hull(crates, {'mat': WOODM}), hull(cans, {'mat': MET})],
    'shadow0': [hull(equip), hull(zipb), hull(tarp), hull(crates), hull(cans)] + [hull(r) for r in rails],
    'shadow10': [hull(equip), hull(crates), hull(cans), hull(zipb)],
}
with open(os.path.join(out_dir, 'bed.json'), 'w') as f: json.dump(res, f)
print('EXPORT OK', {k: (len(v['verts']), len(v['faces'])) for k, v in res['res'].items()}, 'parts', np.bincount(part_map.ravel(), minlength=NPART).tolist())
