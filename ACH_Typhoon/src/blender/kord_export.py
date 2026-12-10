# Bake + export the Kord turret (kord_build.py) for the MLOD merge (tools/kord_merge.js).
# usage: blender -b --factory-startup -P kord_export.py -- <outDir> <hullPngDir> [texSize=2048]
#   outDir/kord.json    : visual LODs (Arma coordinates), convex hulls, memory points, hitpoints, proxies
#   outDir/tex/*.png    : ach_typhoon_kord{,_dirt,_tan,_tan_dirt}_co.png
#   outDir/obj/kord.obj : res 0 for preview renders (tools/render_preview.py, env KORD_OBJ)
import bpy, bmesh, sys, os, json, math
import numpy as np
from mathutils import Vector, Matrix
argv = sys.argv[sys.argv.index('--') + 1:]
out_dir, hull_dir = argv[0], argv[1]
TEX = int(argv[2]) if len(argv) > 2 else 2048
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kord_build as KB
os.makedirs(os.path.join(out_dir, 'tex'), exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
ORIGIN = KB.TURRET_ORIGIN.copy()           # turret axis on the roof (over the K4386 round hatch), Blender coords
A = lambda v: [round(v.x, 5), round(v.z, 5), round(v.y, 5)]   # Blender -> Arma (x, y, z)
# plain-colour UV patches (u0, v0, u1, v1) in the right-hand column, one per material class (low LODs, glass none)
PATCH = {0: (0.955, 0.955, 0.995, 0.995), 1: (0.955, 0.905, 0.995, 0.945), 2: (0.955, 0.855, 0.995, 0.895), 3: (0.955, 0.805, 0.995, 0.845)}
GLASS = 4
GLASS_PATCH = (0.955, 0.755, 0.995, 0.795)   # glass faces only park here for the bake (they use their own texture in the model)

def joined(detail):
    parts = KB.build(detail=detail, origin=ORIGIN)
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts.values(): o.select_set(True)
    bpy.context.view_layer.objects.active = parts['turret']; bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.data.transform(o.matrix_world); o.matrix_world = Matrix()
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method='BEAUTY', ngon_method='BEAUTY')
    bm.to_mesh(o.data); bm.free()
    o.data.set_sharp_from_angle(angle=math.radians(35))
    o.name = f'kord_d{detail}'
    return o

def attr(o, name):   # face attributes must be read BEFORE edit mode
    return [x.value for x in o.data.attributes[name].data]

def unwrap(o, mats, patch_only=False):
    uv = o.data.uv_layers.new(name='UV0')
    def to_patch(ids, P):
        x0, y0, x1, y1 = P; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        for pi in ids:
            for k, li in enumerate(o.data.polygons[pi].loop_indices): uv.data[li].uv = (cx + 0.01 * math.cos(k * 2.1), cy + 0.01 * math.sin(k * 2.1))
    gl = [i for i, m in enumerate(mats) if m == GLASS]
    if not patch_only:
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        for p in o.data.polygons: p.select = mats[p.index] != GLASS
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.002, scale_to_bounds=True)
        bpy.ops.uv.pack_islands(margin=0.002, rotate=True)
        bpy.ops.object.mode_set(mode='OBJECT')
        uv = o.data.uv_layers['UV0']   # edit mode reallocates the layer
        for l in uv.data: l.uv = (l.uv[0] * 0.945, l.uv[1] * 0.945)   # keep the right-hand patches free
    else:
        for m, P in PATCH.items(): to_patch([i for i, x in enumerate(mats) if x == m], P)
    to_patch(gl, GLASS_PATCH)   # NOT 0..1: a full-texture glass quad would be baked over the whole atlas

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

def bake_edges(o, radius=0.008):
    def nodes(nt):
        bev = nt.nodes.new('ShaderNodeBevel'); bev.inputs['Radius'].default_value = radius; bev.samples = 8
        geo = nt.nodes.new('ShaderNodeNewGeometry')
        d = nt.nodes.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; nt.links.new(bev.outputs[0], d.inputs[0]); nt.links.new(geo.outputs['Normal'], d.inputs[1])
        inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; nt.links.new(d.outputs['Value'], inv.inputs[1])
        mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.use_clamp = True; mul.inputs[1].default_value = 6.0; nt.links.new(inv.outputs[0], mul.inputs[0])
        return mul.outputs[0]
    return _bake(o, nodes, 'EMIT', 16, 'edge')[:, :, 0]

def bake_class(o, mats):
    """material class per texel (colour attribute -> emission bake), decoded back to 0..4"""
    ca = o.data.color_attributes.new('cls', 'FLOAT_COLOR', 'CORNER')
    for p in o.data.polygons:
        c = (mats[p.index] / 8.0, 0, 0, 1)
        for li in p.loop_indices: ca.data[li].color = c
    def nodes(nt):
        a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'cls'; return a.outputs['Color']
    return np.rint(_bake(o, nodes, 'EMIT', 1, 'cls')[:, :, 0] * 8).astype(np.int32)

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

GUN = np.array([0.135, 0.135, 0.14], np.float32)      # blued / phosphated steel (sRGB domain like the crops)
BOX = np.array([0.25, 0.28, 0.17], np.float32)        # olive ammo box
BRASS = np.array([0.55, 0.42, 0.21], np.float32)        # aged brass / khaki canvas

def compose(cls, ao, cav, edge, det, base, grime, dirt):
    lum = det @ np.array([0.3, 0.59, 0.11], np.float32)
    rel = np.clip(lum / max(float(np.median(lum[lum > 0.002])), 1e-4), 0.8, 1.2) ** 0.7   # mild: strong hull grime read as camo blotches
    tint = np.clip(det / np.maximum(lum[:, :, None], 1e-4), 0.85, 1.2) ** 0.25
    shade = (0.40 + 0.60 * np.clip(ao, 0, 1)) * (0.70 + 0.30 * np.clip(cav, 0, 1))
    e = np.clip(edge, 0, 1)[:, :, None]
    # paint keeps the hull's mean tone: AO/cavity only darken relative to the typical texel of the paint class
    pshade = np.clip(shade / max(float(np.median(shade[cls == 0])), 1e-3), 0, 1.15)
    paint = base[None, None, :] * tint * (rel * pshade)[:, :, None]
    paint = paint * (1 - e * (0.45 if not dirt else 0.30)) + (base[None, None, :] * 1.55 + 0.015) * e * (0.45 if not dirt else 0.30)
    gun = GUN[None, None, :] * (0.55 + 0.45 * rel[:, :, None] ** 0.5) * shade[:, :, None]
    gun = gun * (1 - e * 0.5) + np.array([0.33, 0.33, 0.34], np.float32) * e * 0.5                    # polished edges
    box = BOX[None, None, :] * shade[:, :, None]; box = box * (1 - e * 0.35) + (BOX * 1.6) * e * 0.35
    brass = BRASS[None, None, :] * (0.6 + 0.4 * shade[:, :, None])
    col = np.where((cls == 1)[:, :, None], gun, np.where((cls == 2)[:, :, None], box, np.where((cls == 3)[:, :, None], brass, paint)))
    if dirt:   # grime in cavities (not on brass)
        m = (np.clip((1 - cav) * 1.8 + (1 - ao) * 0.5 - 0.12, 0, 1) * 0.75 * (cls != 3))[:, :, None]
        col = col * (1 - m) + grime[None, None, :] * (0.85 * shade)[:, :, None] * m
    pc = {0: base * (0.95 if not dirt else 0.88) + (grime * 0.12 if dirt else 0), 1: GUN * 0.9, 2: BOX * 0.9, 3: BRASS * 0.8}
    for k, P in PATCH.items():
        x0, y0, x1, y1 = [int(v * TEX) for v in P]; col[y0 - 6:y1 + 6, x0 - 6:x1 + 6] = pc[k]
    return np.concatenate([np.clip(col, 0, 1), np.ones((TEX, TEX, 1), np.float32)], 2)

def save(rgba, name):
    img = bpy.data.images.new(name, TEX, TEX, alpha=False); img.pixels[:] = rgba.ravel()
    img.filepath_raw = os.path.join(out_dir, 'tex', name + '.png'); img.file_format = 'PNG'; img.save()

def mesh_json(o, parts, mats):
    me = o.data; uv = me.uv_layers['UV0'].data; cn = me.corner_normals
    faces = []
    for p in me.polygons:
        loops = list(p.loop_indices)
        glass = mats[p.index] == GLASS   # glass: planar 0..1 for its own uniform texture
        faces.append({'p': parts[p.index], 'm': mats[p.index], 'v': [me.loops[l].vertex_index for l in loops],
                      'uv': [[float(k % 2), float(k // 2 % 2)] for k in range(len(loops))] if glass else [[round(uv[l].uv[0], 5), round(1 - uv[l].uv[1], 5)] for l in loops],
                      'n': [A(cn[l].vector) for l in loops]})
    return {'verts': [A(v.co) for v in me.vertices], 'faces': faces}

# ---------------------------------------------------------------- visual LODs
d0 = joined(0); parts0, mats0 = attr(d0, 'part'), attr(d0, 'mat')
unwrap(d0, mats0)
cls = bake_class(d0, mats0)
ao = bake_ao(d0, 0.5); cav = bake_ao(d0, 0.04); edge = bake_edges(d0)
if os.environ.get('KORD_DEBUG'):   # intermediate maps for checking the bake
    for nm, a in (('ao', ao), ('cav', cav), ('edge', edge), ('cls', cls / 4.0)):
        im = bpy.data.images.new('dbg_' + nm, TEX, TEX, alpha=False); g = np.clip(a, 0, 1).astype(np.float32)
        im.pixels[:] = np.dstack([g, g, g, np.ones_like(g)]).ravel(); im.filepath_raw = os.path.join(out_dir, 'tex', f'_dbg_{nm}.png'); im.file_format = 'PNG'; im.save()
res = {'res': {'0': mesh_json(d0, parts0, mats0)}}
# View Pilot (interior) variant of detail 2: well + trim ring down to the interior liner
_wd = KB.WELL_DEPTH; KB.WELL_DEPTH = KB.WELL_DEPTH_VP
o = joined(2); pr, ma = attr(o, 'part'), attr(o, 'mat'); unwrap(o, ma, patch_only=True); res['res']['vp'] = mesh_json(o, pr, ma)
KB.WELL_DEPTH = _wd
for d in (2, 3, 4):
    o = joined(d); pr, ma = attr(o, 'part'), attr(o, 'mat'); unwrap(o, ma, patch_only=True); res['res'][str(d)] = mesh_json(o, pr, ma)
# ---------------------------------------------------------------- textures
HULL_CROP = (1460, 1980, 1850, 2320)   # plain armour on the bonnet in the K4386 body textures (4096 px, top-left origin)
base = {}
for key, fname, name, dirt in (('green', 'MMM_K4386_body_co', 'ach_typhoon_kord_co', False), ('green_dirt', 'MMM_K4386_body_dirt_co', 'ach_typhoon_kord_dirt_co', True),
                               ('tan', 'MMM_K4386_body_tan_co', 'ach_typhoon_kord_tan_co', False), ('tan_dirt', 'MMM_K4386_body_tan_dirt_co', 'ach_typhoon_kord_tan_dirt_co', True)):
    crop = os.path.join(out_dir, 'tex', f'_crop_{key}.png')
    mean, lo = crop_png(os.path.join(hull_dir, fname + '.png'), HULL_CROP, crop); base[key] = (mean, lo)
    det = bake_projected(d0, crop)
    save(compose(cls, ao, cav, edge, det, mean, lo, dirt), name)
res['colors'] = {k: [list(map(float, v[0])), list(map(float, v[1]))] for k, v in base.items()}
# preview OBJ of res 0 with the dirty green texture
bpy.ops.object.select_all(action='DESELECT'); d0.select_set(True); bpy.context.view_layer.objects.active = d0
m = bpy.data.materials.new('ach_typhoon_kord'); m.use_nodes = True
tn = m.node_tree.nodes.new('ShaderNodeTexImage'); tn.image = bpy.data.images.load(os.path.join(out_dir, 'tex', 'ach_typhoon_kord_dirt_co.png'))
m.node_tree.links.new(tn.outputs['Color'], m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
g = bpy.data.materials.new('kord_glass'); g.use_nodes = True
d0.data.materials.clear(); d0.data.materials.append(m); d0.data.materials.append(g)
for p in d0.data.polygons: p.material_index = 1 if mats0[p.index] == GLASS else 0
os.makedirs(os.path.join(out_dir, 'obj'), exist_ok=True)
bpy.ops.wm.obj_export(filepath=os.path.join(out_dir, 'obj', 'kord.obj'), export_selected_objects=True, forward_axis='Y', up_axis='Z', path_mode='ABSOLUTE')

# ---------------------------------------------------------------- convex hulls (turret-local -> world)
def hull(points, part, extra):
    bm = bmesh.new(); vs = [bm.verts.new(ORIGIN + p) for p in points]
    bmesh.ops.convex_hull(bm, input=vs)
    for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.verts.index_update()
    d = {'part': part, 'verts': [A(v.co) for v in bm.verts], 'tris': [[v.index for v in f.verts] for f in bm.faces]}
    d.update(extra); bm.free(); return d
def box_pts(x0, x1, y0, y1, z0, z1): return [Vector((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
def cyl_pts(c, r, axis, h, segs):
    out = []
    for i in range(segs):
        a = 2 * math.pi * i / segs; u, v = r * math.cos(a), r * math.sin(a)
        for s in (-h / 2, h / 2): out.append(c + (Vector((s, u, v)) if axis == 'x' else Vector((u, s, v)) if axis == 'y' else Vector((u, v, s))))
    return out
def panels():
    """(Panel, windows) for every plate, same construction as kord_build"""
    return [(s['P'], s.get('wins', [])) for s in KB.plate_specs()]
def panel_pts(P, z0=None, z1=None, w0=0.0, w1=KB.T_PLATE):
    z0 = P.z0 if z0 is None else z0
    return [P.p(u, z, w) for u in (0, P.L) for w in (w0, w1) for z in (z0, (P.ztop(u) if z1 is None else z1))]

T, zb = KB.TRUNNION, KB.BORE_Z
ring_s = cyl_pts(Vector((0, 0, KB.Z_STATIC / 2)), KB.RING_OUT, 'z', KB.Z_STATIC, 16)
deck = [Vector((math.sin(t) * (KB._outline_dist(t)), -math.cos(t) * (KB._outline_dist(t)), z)) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False) for z in (KB.Z_STATIC, KB.Z_DECK)]
PAN = panels()
plates = [panel_pts(P) for P, _ in PAN]
glass = [[P.p(u, z, w) for u in (u0, u1) for z in (z0, z1) for w in (0.0, 0.02)] for P, wins in PAN for (u0, u1, z0, z1) in wins]
receiver = box_pts(*KB.RECEIVER_BOX)
by0, by1, br = KB.BARREL
barrel = cyl_pts(Vector((0, (by0 + by1) / 2, zb)), br, 'y', abs(by0 - by1), 8)
ammo = box_pts(*KB.AMMO_BOX[:5], KB.AMMO_BOX[5] + 0.08)
# pintle + yoke (Kord) / pintle post + RHS tripod head (DShKM), traversing part
pintle = (box_pts(KB.HEAD_BOX[0], KB.HEAD_BOX[1], KB.HEAD_BOX[2], KB.HEAD_BOX[3], KB.Z_DECK, KB.HEAD_BOX[5]) if KB.HEAD_BOX
          else box_pts(-0.13, 0.13, T.y - 0.12, T.y + 0.12, KB.Z_DECK, T.z + 0.03))
ARM, MET, GLS = r'a3\data_f\penetration\armour.rvmat', r'a3\data_f\penetration\metal_plate.rvmat', r'a3\data_f\penetration\glass_armored.rvmat'
# everything above the roof as one closed hull would block the gunner's own shots and get-in -> one hull per plate
res['hulls'] = {
    'geometry': [hull(ring_s, 2, {'mass': 120}), hull(deck, 0, {'mass': 110})] + [hull(p, 0, {'mass': 18}) for p in plates] +
                [hull(pintle, 0, {'mass': 25}), hull(receiver + barrel, 1, {'mass': 30}), hull(ammo, 1, {'mass': 25})],
    'physx': [hull(ring_s, 2, {}), hull(deck, 0, {})],
    'fire': [hull(ring_s, 2, {'mat': ARM}), hull(deck, 0, {'mat': ARM})] + [hull(p, 0, {'mat': ARM}) for p in plates] +
            [hull(g, 0, {'mat': GLS}) for g in glass] +
            [hull(pintle, 0, {'mat': MET}), hull(receiver, 1, {'mat': MET}), hull(barrel, 1, {'mat': MET}), hull(ammo, 1, {'mat': MET})],
    'shadow0': [hull(ring_s, 2, {}), hull(deck, 0, {})] + [hull(p, 0, {}) for p in plates] + [hull(receiver, 1, {}), hull(barrel, 1, {}), hull(ammo, 1, {})],
    'shadow10': [hull(ring_s, 2, {}), hull(deck, 0, {})] + [hull(p, 0, {}) for p in plates] + [hull(receiver + barrel, 1, {})],
}
# ---------------------------------------------------------------- memory points, proxies, hitpoints (Arma coords)
W = lambda v: A(ORIGIN + v)
EYE = Vector((0.0, 0.26 if KB.RHS_GUN else 0.10, 0.80))   # gunner's eyes: 1.80 m man standing in the hatch, behind the pistol grip
res['memory'] = {
    'axis_gun': {'pts': [W(T + Vector((0.12, 0, 0))), W(T + Vector((-0.12, 0, 0)))], 'bones': ['otocvez']},
    'konec hlavne': {'pts': [W(KB.rhs((0, KB.RHS_BORE_Y, KB.RHS_KONEC_Z)) if KB.RHS_KONEC_Z is not None else Vector((0, -0.49 if KB.RHS_GUN else -0.66, zb)))], 'bones': ['otochlaven']},
    'usti hlavne': {'pts': [W(Vector((0, KB.MUZZLE_Y, zb)))], 'bones': ['otochlaven']},
    # optics view: the RHS gunnerview (behind the rear sight, on the sight line), moving with the gun like on the RHS static
    'gunnerview': ({'pts': [W(KB.rhs(KB.RHS_VIEW))], 'bones': ['otochlaven']}
                   if KB.RHS_GUN else {'pts': [W(EYE)], 'bones': ['otocvez']}),
    'nabojnicestart': {'pts': [W(KB.rhs(KB.RHS_NAB[0])) if KB.RHS_NAB else W(Vector((0.033, -0.30, zb + 0.045))) if KB.RHS_GUN else W(Vector((-0.06, -0.40, zb - 0.10)))], 'bones': ['otochlaven']},
    'nabojniceend': {'pts': [W(KB.rhs(KB.RHS_NAB[1])) if KB.RHS_NAB else W(Vector((0.063, -0.30, zb + 0.045))) if KB.RHS_GUN else W(Vector((-0.30, -0.40, zb - 0.20)))], 'bones': ['otochlaven']},
}
# proxies: gunner (feet ~1.62 m below the eyes, on the turret), muzzle flash (at the muzzle, along -Z = forward)
res['proxies'] = {
    # v5: the RHS standing gunner (rhs_KORD_Gunner) needs the RHS proxy position relative to the gun
    'gunner': {'name': r'\a3\data_f\proxies\t100k\gunner', 'index': 1, 'pos': W(Vector(KB.GUNNER_LOCAL)) if KB.RHS_GUN else W(EYE + Vector((0, 0, -1.62))), 'bone': 'otocvez'},
    'zasleh': {'name': r'\a3\data_f\proxies\muzzle_flash\mf_machinegun_m2_50', 'index': 1, 'pos': W(Vector((0, KB.MUZZLE_Y, zb))), 'bone': 'otochlaven', 'sel': 'zasleh'},
}
hp_t = [W(Vector((math.sin(t) * 0.62, -math.cos(t) * 0.62, z))) for t in np.linspace(0, 2 * math.pi, 12, endpoint=False) for z in (0.25, 0.55)]
hp_g = [W(Vector((0, y, zb))) for y in np.linspace(T.y + 0.40 if KB.RHS_HEAD else -0.10, KB.MUZZLE_Y + 0.05, 7)]
res['hitpoints'] = {'turret': hp_t, 'gun': hp_g}
# hatch hole + turret axis for tools/kord_merge.js (Arma x / z of the axis, hole radius, height band of roof + ceiling)
res['hole'] = {'x': round(ORIGIN.x, 5), 'z': round(ORIGIN.y, 5), 'r': KB.HOLE_R, 'y0': round(ORIGIN.z - max(KB.WELL_DEPTH, KB.WELL_DEPTH_VP) - 0.05, 4), 'y1': round(ORIGIN.z + 0.06, 4)}
# RHS gun placement for tools/kord_merge.js: Arma translation of KORD_6u16sp.p3d so that its osahlavne lands RHS_SHIFT ahead of the trunnion
if KB.RHS_GUN:
    tgt = ORIGIN + T + Vector((0, KB.RHS_SHIFT, 0)); P = KB.RHS_PIVOT
    res['rhs_gun'] = {'translate': [round(tgt.x - P[0], 5), round(tgt.z - P[1], 5), round(tgt.y - P[2], 5)], 'kind': KB.GUN.lower(),
                      'file': 'models/k4386_dshkm/rhs_dshkm/mlod/DShKM_mg.p3d' if KB.GUN == 'DSHKM' else 'models/k4386_kord/rhs_kord/KORD_6u16sp.p3d'}
with open(os.path.join(out_dir, 'kord.json'), 'w') as f: json.dump(res, f)
print('EXPORT OK', {k: (len(v['verts']), len(v['faces'])) for k, v in res['res'].items()}, 'colors', res['colors'])
