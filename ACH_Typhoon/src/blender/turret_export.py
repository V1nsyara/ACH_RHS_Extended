# Bake + export the procedural turret for the MLOD merge (tools/step4_merge_turret.js).
# usage: blender -b -P turret_export.py -- <outDir> <mmmDataPngDir> [texSize=1024]
#   outDir/turret.json   : visual LODs (Arma coordinates), convex hulls for geometry/fire/shadows, memory points
#   outDir/tex/*.png     : ach_2s41_turret{,_dirt,_tan,_tan_dirt}_co.png
import bpy, bmesh, sys, os, json, math
import numpy as np
from mathutils import Vector, Matrix
argv = sys.argv[sys.argv.index('--') + 1:]
out_dir, mmm_dir = argv[0], argv[1]
TEX = int(argv[2]) if len(argv) > 2 else 1024
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import turret_build as TB
os.makedirs(os.path.join(out_dir, 'tex'), exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
ORIGIN = Vector((0.003, -0.62, 2.431))      # turret axis on the roof, Blender coords (Arma x, z, y)
PATCH = (0.955, 0.955, 0.995, 0.995)        # plain-paint UV patch for the low LODs
A = lambda v: [round(v.x, 5), round(v.z, 5), round(v.y, 5)]   # Blender -> Arma (x, y, z)

def joined(detail):
    parts = TB.build(detail=detail, origin=ORIGIN, elevation_deg=0.0)
    for name, o in parts.items():
        a = o.data.attributes.new('part', 'INT', 'FACE'); a.data.foreach_set('value', [0 if name == 'turret' else 1] * len(o.data.polygons))
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts.values(): o.select_set(True)
    bpy.context.view_layer.objects.active = parts['turret']; bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.data.transform(o.matrix_world); o.matrix_world = Matrix()
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method='BEAUTY', ngon_method='BEAUTY')
    bm.to_mesh(o.data); bm.free()
    o.data.set_sharp_from_angle(angle=math.radians(35))
    o.name = f'turret_d{detail}'
    return o

GLASS_PATCH = (0.955, 0.905, 0.995, 0.945)  # dark sight window

def unwrap(o, patch_only=False, glass=None, flat=None):
    """flat: faces that get the plain-paint patch instead of an island (body underside) - they are left out of
    the unwrap/pack so they cost no texture space"""
    uv = o.data.uv_layers.new(name='UV0')
    def to_patch(poly_ids, P):
        x0, y0, x1, y1 = P; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        for pi in poly_ids:
            for k, li in enumerate(o.data.polygons[pi].loop_indices): uv.data[li].uv = (cx + 0.01 * math.cos(k * 2.1), cy + 0.01 * math.sin(k * 2.1))
    if patch_only:
        to_patch(range(len(o.data.polygons)), PATCH)
        if glass: to_patch([i for i, g in enumerate(glass) if g], GLASS_PATCH)
        return
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    for p in o.data.polygons: p.select = not (flat and flat[p.index])   # object-mode selection carries into edit mode
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.003, scale_to_bounds=True)
    bpy.ops.uv.pack_islands(margin=0.003, rotate=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    for l in uv.data: l.uv = (l.uv[0] * 0.94, l.uv[1] * 0.94)   # keep the right-hand patches free
    if flat: to_patch([i for i, g in enumerate(flat) if g], PATCH)
    if glass: to_patch([i for i, g in enumerate(glass) if g], GLASS_PATCH)

def _bake(o, build_nodes, kind='EMIT', samples=4, name='bake'):
    """bake into a float image; build_nodes(nt) must return the shader output socket for EMIT bakes"""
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

def bake_edges(o, radius=0.012):
    # convex/concave edges: 1 - dot(bevelled normal, true normal)
    def nodes(nt):
        bev = nt.nodes.new('ShaderNodeBevel'); bev.inputs['Radius'].default_value = radius; bev.samples = 8
        geo = nt.nodes.new('ShaderNodeNewGeometry')
        d = nt.nodes.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; nt.links.new(bev.outputs[0], d.inputs[0]); nt.links.new(geo.outputs['Normal'], d.inputs[1])
        inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; nt.links.new(d.outputs['Value'], inv.inputs[1])
        mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.use_clamp = True; mul.inputs[1].default_value = 6.0; nt.links.new(inv.outputs[0], mul.inputs[0])
        return mul.outputs[0]
    return _bake(o, nodes, 'EMIT', 16, 'edge')[:, :, 0]

def bake_projected(o, png, tile=0.55):
    # box-projected detail texture (object space, metres), mirrored tiling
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

def sample(png, box):
    im = bpy.data.images.load(png); w, h = im.size
    p = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[:, :, :3]
    x0, y0, x1, y1 = box   # pixel box in image coordinates (top-left origin)
    reg = p[h - y1:h - y0, x0:x1].reshape(-1, 3)
    lum = reg @ np.array([0.3, 0.59, 0.11]); lo = reg[lum <= np.percentile(lum, 12)].mean(0)
    return reg.mean(0), lo

def compose(ao, cav, edge, det, base, grime, dirt):
    """sRGB-domain composition: base paint (mean of the MMM hull crop) x AO x cavity x hull wear pattern, lighter worn
    edges, grime in cavities for the dirty variants. det = box-projected hull texture (linear, from the bake)."""
    lum = det @ np.array([0.3, 0.59, 0.11], np.float32)
    rel = np.clip(lum / max(float(np.median(lum[lum > 0.002])), 1e-4), 0.55, 1.45) ** 0.85          # scratches / stains pattern
    tint = np.clip(det / np.maximum(lum[:, :, None], 1e-4), 0.6, 1.6) ** 0.35                            # hue variation of the hull paint
    shade = (0.40 + 0.60 * np.clip(ao, 0, 1)) * (0.70 + 0.30 * np.clip(cav, 0, 1))
    col = base[None, None, :] * tint * (rel * shade)[:, :, None]
    e = np.clip(edge, 0, 1)[:, :, None] * (0.45 if not dirt else 0.30)
    col = col * (1 - e) + (base[None, None, :] * 1.55 + 0.015) * e                                       # worn edges
    if dirt:
        m = np.clip((1 - cav) * 1.8 + (1 - ao) * 0.5 - 0.12, 0, 1)[:, :, None] * 0.75
        col = col * (1 - m) + grime[None, None, :] * (0.85 * shade)[:, :, None] * m
    for P, c in ((PATCH, base * (0.95 if not dirt else 0.88) + (grime * 0.12 if dirt else 0)), (GLASS_PATCH, np.array([0.035, 0.045, 0.05], np.float32))):
        x0, y0, x1, y1 = [int(v * TEX) for v in P]; col[y0 - 6:y1 + 6, x0 - 6:x1 + 6] = c
    return np.concatenate([np.clip(col, 0, 1), np.ones((TEX, TEX, 1), np.float32)], 2)

def save(rgba, name):
    img = bpy.data.images.new(name, TEX, TEX, alpha=False); img.pixels[:] = rgba.ravel()
    img.filepath_raw = os.path.join(out_dir, 'tex', name + '.png'); img.file_format = 'PNG'; img.save()

def mesh_json(o, parts):
    me = o.data; uv = me.uv_layers['UV0'].data
    cn = me.corner_normals
    verts = [A(v.co) for v in me.vertices]
    faces = []
    for p in me.polygons:
        loops = list(p.loop_indices)
        faces.append({'p': parts[p.index], 'v': [me.loops[l].vertex_index for l in loops],
                      'uv': [[round(uv[l].uv[0], 5), round(1 - uv[l].uv[1], 5)] for l in loops],
                      'n': [A(cn[l].vector) for l in loops]})
    return {'verts': verts, 'faces': faces}

def hull(points, part, extra):
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in points]
    bmesh.ops.convex_hull(bm, input=vs)
    for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.verts.index_update()
    d = {'part': part, 'verts': [A(v.co) for v in bm.verts], 'tris': [[v.index for v in f.verts] for f in bm.faces]}
    d.update(extra); bm.free(); return d

def box_pts(x0, x1, y0, y1, z0, z1):
    return [ORIGIN + Vector((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
def cyl_pts(c, r, axis, h, segs):
    out = []
    for i in range(segs):
        a = 2 * math.pi * i / segs; u, v = r * math.cos(a), r * math.sin(a)
        for s in (-h / 2, h / 2):
            out.append(ORIGIN + c + (Vector((s, u, v)) if axis == 'x' else Vector((u, s, v)) if axis == 'y' else Vector((u, v, s))))
    return out

# ---------------------------------------------------------------- visual LODs
def attr(o, name):   # face attributes must be read BEFORE edit mode (UV unwrap drops them)
    a = o.data.attributes.get(name); return [x.value for x in a.data] if a else [0] * len(o.data.polygons)
d0 = joined(0); parts0, glass0, flat0 = attr(d0, 'part'), attr(d0, 'glass'), attr(d0, 'flat')
unwrap(d0, glass=glass0, flat=flat0)
ao = bake_ao(d0, 0.6); cav = bake_ao(d0, 0.05); edge = bake_edges(d0)
res = {'res': {}}
res['res']['0'] = mesh_json(d0, parts0)
for d in (2, 3, 4):
    o = joined(d); pr, gl = attr(o, 'part'), attr(o, 'glass'); unwrap(o, patch_only=True, glass=gl); res['res'][str(d)] = mesh_json(o, pr)
# ---------------------------------------------------------------- textures: wear pattern + paint from the MMM hull textures
HULL_CROP = (1460, 1980, 1850, 2320)   # plain armour between the bonnet seams in MMM_K4386_body*_co, 4096 px, top-left origin
base = {}
for key, fname, name, dirt in (('green', 'MMM_K4386_body_co', 'ach_2s41_turret_co', False), ('green_dirt', 'MMM_K4386_body_dirt_co', 'ach_2s41_turret_dirt_co', True),
                               ('tan', 'MMM_K4386_body_tan_co', 'ach_2s41_turret_tan_co', False), ('tan_dirt', 'MMM_K4386_body_tan_dirt_co', 'ach_2s41_turret_tan_dirt_co', True)):
    crop = os.path.join(out_dir, 'tex', f'_crop_{key}.png')
    mean, lo = crop_png(os.path.join(mmm_dir, fname + '.png'), HULL_CROP, crop); base[key] = (mean, lo)
    det = bake_projected(d0, crop)
    save(compose(ao, cav, edge, det, mean, lo, dirt), name)
res['colors'] = {k: [list(map(float, v[0])), list(map(float, v[1]))] for k, v in base.items()}
# ---------------------------------------------------------------- convex hulls (turret-local -> world)
B, S, T, G = TB.BODY, TB.SLOT, TB.TRUNNION, TB.GUN
ring = cyl_pts(Vector((0, 0, TB.RING_H / 2)), TB.RING_R, 'z', TB.RING_H, 12)
ring8 = cyl_pts(Vector((0, 0, TB.RING_H / 2)), TB.RING_R, 'z', TB.RING_H, 8)
zt = B['z1'] + TB.ROOF_T
body_l = box_pts(B['x0'], S['x0'], B['y0'], B['y1'], B['z0'], zt)
body_r = box_pts(S['x1'], B['x1'], B['y0'], B['y1'], B['z0'], zt)
body_b = box_pts(S['x0'], S['x1'], S['yb'], B['y1'], B['z0'], zt)
body_all = box_pts(B['x0'], B['x1'], B['y0'], B['y1'], B['z0'], zt)
cz0, cz1 = B['z0'] + 0.02, B['z1'] - 0.03
cheek_l = [ORIGIN + Vector((x, y, z)) for x, y in [(-0.245, B['y0']), (-0.17, -0.4025), (S['x0'], -0.4025), (S['x0'], B['y0'])] for z in (cz0, cz1)]
cheek_r = [ORIGIN + Vector((x, y, z)) for x, y in [(S['x1'], B['y0']), (S['x1'], -0.4025), (0.21, -0.4025), (0.275, B['y0'])] for z in (cz0, cz1)]
sight = box_pts(-0.39, -0.285, -0.35, -0.29, 0.45 + TB.DZ, 0.58 + TB.DZ)
ant = box_pts(-0.365, -0.165, B['y1'], 0.85, 0.40 + TB.DZ, B['z1'])
drum = cyl_pts(T, G['drum_r'], 'x', G['drum_w'], 10)
barrel_a = cyl_pts(T + Vector((0, -(G['thick_a'] + G['thick_b']) / 2, 0)), G['thick_r'], 'y', G['thick_b'] - G['thick_a'], 8)
barrel_b = cyl_pts(T + Vector((0, -(G['thick_b'] + G['muzzle']) / 2, 0)), G['lip_r'], 'y', G['muzzle'] - G['thick_b'], 8)
barrel_all = cyl_pts(T + Vector((0, -(G['thick_a'] + G['muzzle']) / 2, 0)), G['thick_r'], 'y', G['muzzle'] - G['thick_a'], 6)
ARM, MET = r'a3\data_f\penetration\armour.rvmat', r'a3\data_f\penetration\metal_plate.rvmat'
TURRET_MASS = 987.6   # brings the Geometry LOD back to the original 8000 kg
res['hulls'] = {
    'geometry': [hull(ring, 0, {'mass': 300}), hull(body_all, 0, {'mass': 600}), hull(drum + barrel_all, 1, {'mass': TURRET_MASS - 900})],
    'physx': [hull(ring, 0, {}), hull(body_all, 0, {})],
    'fire': [hull(ring, 0, {'mat': ARM}), hull(body_l, 0, {'mat': ARM}), hull(body_r, 0, {'mat': ARM}), hull(body_b, 0, {'mat': ARM}),
             hull(cheek_l, 0, {'mat': ARM}), hull(cheek_r, 0, {'mat': ARM}), hull(sight, 0, {'mat': MET, 'sight': 1}), hull(ant, 0, {'mat': MET}),
             hull(drum, 1, {'mat': MET}), hull(barrel_a, 1, {'mat': MET}), hull(barrel_b, 1, {'mat': MET})],
    'shadow0': [hull(ring, 0, {}), hull(body_l, 0, {}), hull(body_r, 0, {}), hull(body_b, 0, {}), hull(cheek_l, 0, {}), hull(cheek_r, 0, {}),
                hull(drum, 1, {}), hull(barrel_a, 1, {}), hull(barrel_b, 1, {})],
    'shadow10': [hull(ring8, 0, {}), hull(body_all, 0, {}), hull(barrel_all, 1, {})],
}
# ---------------------------------------------------------------- memory points (Arma coords)
W = lambda v: A(ORIGIN + v)
res['memory'] = {
    'axis_gun': {'pts': [W(T + Vector((-0.12, 0, 0))), W(T + Vector((0.12, 0, 0)))], 'bones': ['otocvez']},
    'konec hlavne': {'pts': [W(T)], 'bones': ['otochlaven']},
    'usti hlavne': {'pts': [W(T + Vector((0, -G['muzzle'], 0)))], 'bones': ['otochlaven']},
    'gunnerview': {'pts': [W(Vector((-0.3375, -0.36, 0.515 + TB.DZ)))], 'bones': ['otochlaven']},
}
# hitpoint clouds: turret body grid + gun line
hp_t = [W(Vector((x, y, z))) for x in np.linspace(B['x0'] + 0.08, B['x1'] - 0.08, 5) for y in np.linspace(B['y0'] + 0.08, B['y1'] - 0.08, 4) for z in (B['z0'] + 0.08, B['z1'] - 0.06)]
hp_t += [W(Vector((TB.RING_R * 0.8 * math.cos(a), TB.RING_R * 0.8 * math.sin(a), TB.RING_H / 2))) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]
hp_g = [W(T + Vector((0, -s, 0))) for s in np.linspace(0, G['muzzle'] - 0.05, 8)]
res['hitpoints'] = {'turret': [list(map(float, p)) for p in hp_t], 'gun': [list(map(float, p)) for p in hp_g]}
with open(os.path.join(out_dir, 'turret.json'), 'w') as f: json.dump(res, f)
print('EXPORT OK', {k: (len(v['verts']), len(v['faces'])) for k, v in res['res'].items()}, 'colors', res['colors'])
