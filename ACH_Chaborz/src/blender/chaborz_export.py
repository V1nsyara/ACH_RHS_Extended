# Chaborz M-6 (DShKM): 00_src.blend (chaborz_prep.py, scale 1.10) -> export.json with every mesh/hull/point the MLOD needs,
# in MLOD coordinates (front -Z, left +X, up +Y, ground y = 0) = work (x, z, y). Consumed by tools/chaborz_build.js.
#   Parts (visual): body (opaque, camo1), cut (alpha cut-outs of the same texture: grilles, mesh panels, camo2),
#     glass (driver's screen), wheel_X_Y (tyre + rim + hub), ring (static), post (Kord pintle post -> turns with otocvez),
#     pkp_bracket (source swing arm on the dash, static), lens copies for the lights.
#   Removed: Kord gun/cradle/box (Kord_mount), Kord fork on the post, source PKP gun.
#   LODs: res 0 (full), 1 (0.5), 2 (0.25), 3 (0.12, no cut-outs, wheels as cylinders), 4 (0.05, idem).
#   Hulls: geo (collision / View Geometry), physx (body above the ground clearance), fire pieces (see below).
# usage: blender -b 00_src.blend -P chaborz_export.py -- <layout.json> <out.json> <BaseColor.png for the alpha test>
import bpy, bmesh, sys, json, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

a = sys.argv[sys.argv.index('--') + 1:]
LAY, OUT, BASECOLOR = a[:3]
J = json.load(open(LAY)); K = J['scale']

def mlod(v): return [round(v.x, 5), round(v.z, 5), round(v.y, 5)]
O = {o.name.split('__')[-1]: o for o in bpy.data.objects if o.type == 'MESH'}
ch, ring_o, pkp_o = O['Chassis'], O['Turret'], O['PKP']

# ---- alpha of the base colour (cut-out faces) ----
img = bpy.data.images.load(BASECOLOR); TW, TH = img.size
ALPHA = np.array(img.pixels[:], dtype=np.float32).reshape(TH, TW, 4)[:, :, 3]
def is_cut(me, poly, uvl):
    us = [uvl[li].uv for li in poly.loop_indices]; c = sum(us, Vector((0, 0))) / len(us)
    for q in us + [c] + [(u + c) / 2 for u in us]:
        if ALPHA[min(TH - 1, int((q.y % 1.0) * TH)), min(TW - 1, int((q.x % 1.0) * TW))] < 0.5: return True
    return False

# ---- wheels: tyre islands measured with probe_islands.py (scale 1.10): r 0.411, width 0.29, centre x +-0.90 ----
WHEELS = {'wheel_1_1': (0.900, -1.755), 'wheel_1_2': (0.902, 1.390), 'wheel_2_1': (-0.900, -1.755), 'wheel_2_2': (-0.902, 1.390)}
WR, WW, WZ = 0.411, 0.29, 0.411
def wheel_of(vs):
    for n, (x, y) in WHEELS.items():
        if all(abs(v.x - x) <= WW / 2 + 0.012 and math.hypot(v.y - y, v.z - WZ) <= WR + 0.006 for v in vs): return n
    return None

# ---- face classes of the chassis ----
me = ch.data; uvl = me.uv_layers.active.data; mats = [m.name for m in me.materials]
CLS = {}
for p in me.polygons:
    vs = [me.vertices[i].co for i in p.vertices]
    if 'Glass' in mats[p.material_index]: c = 'glass'
    else:
        c = wheel_of(vs) or ('cut' if is_cut(me, p, uvl) else 'body')
    CLS[p.index] = c
cnt = {}
for c in CLS.values(): cnt[c] = cnt.get(c, 0) + 1
print('chassis classes', cnt)
# lens islands (front faces of the 4 headlights, the 2 tail lights): by box
LENS = {
    'l svetlo':  dict(x=(0.13, 0.30), y=(-2.338, -2.333), z=(0.84, 0.97)),  'p svetlo':  dict(x=(-0.30, -0.13), y=(-2.338, -2.333), z=(0.84, 0.97)),
    'l svetlo2': dict(x=(0.44, 0.56), y=(-2.262, -2.257), z=(0.74, 0.88)),  'p svetlo2': dict(x=(-0.56, -0.44), y=(-2.262, -2.257), z=(0.74, 0.88)),
    'tail_l':    dict(x=(0.61, 0.85), y=(2.203, 2.236), z=(0.99, 1.07)),    'tail_r':    dict(x=(-0.85, -0.61), y=(2.203, 2.236), z=(0.99, 1.07)),
}
def in_box(vs, b): return all(b['x'][0] <= v.x <= b['x'][1] and b['y'][0] <= v.y <= b['y'][1] and b['z'][0] <= v.z <= b['z'][1] for v in vs)
LENS_F = {k: [p.index for p in me.polygons if CLS[p.index] in ('body', 'cut') and in_box([me.vertices[i].co for i in p.vertices], b)] for k, b in LENS.items()}
print('lens faces', {k: len(v) for k, v in LENS_F.items()})

def sub_object(src, keep, name):
    m2 = src.data.copy(); ob = bpy.data.objects.new(name, m2); bpy.context.scene.collection.objects.link(ob)
    bm = bmesh.new(); bm.from_mesh(m2); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f)], context='FACES'); bm.to_mesh(m2); bm.free(); return ob

# ---- steering wheel (rim + spokes + hub, not the column): islands (welded by position) inside the box around the rim ----
STEER_BOX = dict(x=(0.18, 0.52), y=(-0.635, -0.485), z=(0.95, 1.27))   # work coords, scale 1.10 (probe_islands.py)
par = list(range(len(me.vertices)))
def find(a):
    while par[a] != a: par[a] = par[par[a]]; a = par[a]
    return a
key = {}
for v in me.vertices:
    k = tuple(round(c / 0.0005) for c in v.co)
    if k in key: par[find(v.index)] = find(key[k])
    else: key[k] = v.index
for p in me.polygons:
    for i in p.vertices[1:]: par[find(i)] = find(p.vertices[0])
isl = {}
for p in me.polygons:
    if CLS[p.index] == 'body': isl.setdefault(find(p.vertices[0]), []).append(p.index)
steer_isl = []
for fs in isl.values():
    vs = [me.vertices[i].co for f in fs for i in me.polygons[f].vertices]
    if all(STEER_BOX['x'][0] <= v.x <= STEER_BOX['x'][1] and STEER_BOX['y'][0] <= v.y <= STEER_BOX['y'][1] and STEER_BOX['z'][0] <= v.z <= STEER_BOX['z'][1] for v in vs):
        steer_isl.append(fs)
for fs in steer_isl:
    for f in fs: CLS[f] = 'steer'
rim = max(steer_isl, key=len)
rv = np.array([tuple(me.vertices[i].co) for f in rim for i in me.polygons[f].vertices])
rc = rv.mean(axis=0); w, V = np.linalg.eigh(np.cov((rv - rc).T))
nrm = Vector(V[:, 0]); nrm = nrm if nrm.y > 0 else -nrm          # plane normal toward the driver (+Y = rear)
side = Vector((1, 0, 0)) - nrm * nrm.x; side.normalize()           # in the rim plane, horizontal
rad = float(np.mean(np.linalg.norm(rv - rc, axis=1)))
RC = Vector(rc)
STEER = dict(center=mlod(RC), axis=mlod(RC + nrm * 0.1), normal=[round(nrm.x, 4), round(nrm.z, 4), round(nrm.y, 4)], radius=round(rad, 4),
             grip_l=mlod(RC + side * rad), grip_r=mlod(RC - side * rad))
print('steering wheel: %d islands, %d faces, centre %s, radius %.3f, normal %s' % (len(steer_isl), sum(len(f) for f in steer_isl), STEER['center'], rad, STEER['normal']))

PARTS = {}
for c in ('body', 'cut', 'glass', 'steer', *WHEELS):
    PARTS[c] = sub_object(ch, lambda f, c=c: CLS[f.index] == c, c)
# ring: tube static; post (under the removed fork) turns with the DShKM
def in_post(v): return abs(v.co.x) <= 0.031 * K and 0.20 * K <= v.co.y <= 0.28 * K and 1.755 * K <= v.co.z <= 1.862 * K
PARTS['post'] = sub_object(ring_o, lambda f: all(in_post(v) for v in f.verts), 'post')
PARTS['ring'] = sub_object(ring_o, lambda f: all(v.co.z < 1.83 * K for v in f.verts) and not all(in_post(v) for v in f.verts), 'ring')
PARTS['pkp_bracket'] = sub_object(pkp_o, lambda f: all(v.co.z <= 1.125 * K and -0.80 * K <= v.co.y <= -0.64 * K for v in f.verts), 'pkp_bracket')
print('parts', {k: len(o.data.polygons) for k, o in PARTS.items()})

def mesh_of(obj, ratio=1.0, only=None):
    m2 = obj.data
    if only is not None:
        bm = bmesh.new(); bm.from_mesh(m2); bm.faces.ensure_lookup_table()
        keep = set(only); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep], context='FACES')
        m2 = bpy.data.meshes.new('o'); bm.to_mesh(m2); bm.free()
    if ratio < 1.0:
        ob = bpy.data.objects.new('tmp', m2); bpy.context.scene.collection.objects.link(ob)
        md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = ratio; md.use_collapse_triangulate = False
        dg = bpy.context.evaluated_depsgraph_get(); m2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bm = bmesh.new(); bm.from_mesh(m2)
    big = [f for f in bm.faces if len(f.verts) > 4]
    if big: bmesh.ops.triangulate(bm, faces=big)
    t = bpy.data.meshes.new('t'); bm.to_mesh(t); bm.free()
    uv = t.uv_layers.active.data if t.uv_layers.active else None
    cn = t.corner_normals
    P = [c for v in t.vertices for c in mlod(v.co)]
    F, N, U = [], [], []
    for poly in t.polygons:
        if poly.area < 1e-9: continue
        F.append(list(poly.vertices))
        for li in poly.loop_indices:
            n = cn[li].vector; N += [round(n.x, 4), round(n.z, 4), round(n.y, 4)]
            if uv: u = uv[li].uv; U += [round(u.x, 5), round(1 - u.y, 5)]
            else: U += [0, 0]
    return dict(p=P, f=F, n=N, uv=U)

LODS = [(0, 1.0, True, True), (1, 0.5, True, True), (2, 0.25, True, True), (3, 0.12, False, False), (4, 0.05, False, False)]
lods = []
for res, r, cut, wheels in LODS:
    parts = {'body': mesh_of(PARTS['body'], r), 'glass': mesh_of(PARTS['glass'], 1.0), 'ring': mesh_of(PARTS['ring'], max(r, 0.3)),
             'post': mesh_of(PARTS['post'], 1.0), 'steer': mesh_of(PARTS['steer'], max(r, 0.25)), 'pkp_bracket': mesh_of(PARTS['pkp_bracket'], max(r, 0.3))}
    if cut: parts['cut'] = mesh_of(PARTS['cut'], 1.0 if res == 0 else max(r, 0.5))
    if wheels:
        for n in WHEELS: parts[n] = mesh_of(PARTS[n], r)
    print('res', res, {k: len(v['f']) for k, v in parts.items()})
    lods.append(dict(res=res, parts=parts))
lens = {k: mesh_of(ch, 1.0, only=v) for k, v in LENS_F.items()}

# ---- hulls ----
def hull(points):
    bm = bmesh.new()
    for p in points: bm.verts.new(p)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0005)
    r = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    kill = list({g for g in r['geom_interior'] + r['geom_unused'] if isinstance(g, bmesh.types.BMVert)})
    if kill: bmesh.ops.delete(bm, geom=kill, context='VERTS')
    bmesh.ops.dissolve_degenerate(bm, dist=0.0005, edges=bm.edges[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.verts.index_update()
    out = dict(p=[c for v in bm.verts for c in mlod(v.co)], f=[[v.index for v in f.verts] for f in bm.faces]); bm.free(); return out
def box(x0, x1, y0, y1, z0, z1):
    return hull([Vector((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])
BV = [v.co.copy() for v in PARTS['body'].data.vertices] + [v.co.copy() for v in PARTS['cut'].data.vertices]
def pts_in(x0, x1, y0, y1, z0, z1): return [v for v in BV if x0 <= v.x <= x1 and y0 <= v.y <= y1 and z0 <= v.z <= z1]
YMIN, YMAX = min(v.y for v in BV), max(v.y for v in BV)
FLOOR_BOTTOM = min(v.z for v in BV if abs(v.x) < 0.6 and -1.0 < v.y < 1.0)
print('body y %.3f..%.3f, floor bottom %.3f' % (YMIN, YMAX, FLOOR_BOTTOM))
# collision (Geometry / View Geometry): tub slabs up to the side panels, hood, bed + racks, roof panel + cage top
SL = [YMIN, -1.45, -0.75, 0.0, 0.75, 1.45, YMAX]
geo = []
for y0, y1 in zip(SL[:-1], SL[1:]):
    ps = pts_in(-1.2, 1.2, y0 - 0.02, y1 + 0.02, FLOOR_BOTTOM - 0.01, 1.10 * K)
    if len(ps) >= 8: geo.append(hull(ps))
roof = pts_in(-0.9, 0.9, -0.65 * K, 0.20 * K, 1.30 * K, 1.80 * K)
if len(roof) >= 8: geo.append(hull(roof))
cage = pts_in(-1.1, 1.1, 0.10 * K, 1.30 * K, 1.55 * K, 2.0 * K)
if len(cage) >= 8: geo.append(hull(cage))
rack = pts_in(-1.1, 1.1, 1.05 * K, YMAX + 0.01, 1.0 * K, 1.85 * K)
if len(rack) >= 8: geo.append(hull(rack))
# PhysX: body above the ground clearance, one box per slab (simple and closed, like the Qilin)
physx = []
for y0, y1 in zip(SL[:-1], SL[1:]):
    ps = [v for v in pts_in(-1.1, 1.1, y0, y1, FLOOR_BOTTOM, 1.0 * K)]
    if len(ps) >= 8:
        z0 = max(FLOOR_BOTTOM, 0.30 * K)
        physx.append(box(min(v.x for v in ps), max(v.x for v in ps), y0, y1, z0, max(v.z for v in ps)))
# roof panel, cage top and rear rack too (2026-11-21): without them an overturned buggy rested on the 1.0*K slabs and the
# roll frames sank into the ground (the Geometry LOD had them, PhysX did not)
for h in geo[len(physx):]:
    physx.append(h)
# Fire Geometry: thin plates where the buggy has sheet metal, solid boxes only for engine/fuel/bed, so bullets can reach
# the crew through the open sides (each piece: closed convex, material set in the build)
T = 0.02
xs = max(v.x for v in pts_in(0, 1.2, -0.7 * K, 0.6 * K, 0.30 * K, 0.85 * K))
fire = {
    'floor': box(-0.82 * K, 0.82 * K, -1.1 * K, 1.05 * K, FLOOR_BOTTOM, FLOOR_BOTTOM + T),
    'side_l': box(xs - T, xs, -1.25 * K, 1.0 * K, FLOOR_BOTTOM, 0.80 * K), 'side_r': box(-xs, -xs + T, -1.25 * K, 1.0 * K, FLOOR_BOTTOM, 0.80 * K),
    'hood': hull(pts_in(-1.2, 1.2, YMIN - 0.01, -1.25 * K, FLOOR_BOTTOM, 1.15 * K)),
    'roof': box(-0.62 * K, 0.62 * K, -0.62 * K, 0.18 * K, 1.36 * K, 1.36 * K + T),
    'firewall': box(-0.75 * K, 0.75 * K, 0.88 * K, 0.88 * K + T, 0.45 * K, 1.15 * K),
    'engine': box(-0.45 * K, 0.45 * K, 1.05 * K, 1.85 * K, 0.30 * K, 0.70 * K),
    'bed': box(-0.85 * K, 0.85 * K, 0.95 * K, 2.05 * K, 0.70 * K, 0.72 * K),
    'fuel': box(-0.70 * K, -0.40 * K, 1.0 * K, 1.5 * K, 0.30 * K, 0.62 * K),
}
# ---- named points ----
pts = {}
def lens_c(k): ps = [me.vertices[i].co for f in LENS_F[k] for i in me.polygons[f].vertices]; return sum(ps, Vector()) / max(1, len(ps))
for k, d in (('L svetlo', 'l svetlo'), ('P svetlo', 'p svetlo'), ('L svetlo2', 'l svetlo2'), ('P svetlo2', 'p svetlo2')):
    c = lens_c(d); pts[k] = mlod(c + Vector((0, -0.03, 0))); pts['konec ' + k] = mlod(c + Vector((0, -1.0, -0.05)))
for i, k in ((1, 'tail_l'), (2, 'tail_r')):
    c = lens_c(k); pts['reverse_light_%d_pos' % i] = mlod(c + Vector((0, 0.03, 0))); pts['reverse_light_%d_dir' % i] = mlod(c + Vector((0, 0.8, -0.1)))
allv = BV + [v.co for n in WHEELS for v in PARTS[n].data.vertices] + [v.co for v in PARTS['ring'].data.vertices]
pts['bbox_min'] = mlod(Vector([min(v[i] for v in allv) for i in range(3)])); pts['bbox_max'] = mlod(Vector([max(v[i] for v in allv) for i in range(3)]))
pts['floor_bottom'] = FLOOR_BOTTOM
wheels = [dict(name=n, c=mlod(Vector((x, y, WZ))), r=WR, w=WW) for n, (x, y) in WHEELS.items()]
json.dump(dict(scale=K, steer=STEER, lods=lods, lens=lens, hulls=dict(geo=geo, physx=physx, fire=fire), points=pts, wheels=wheels), open(OUT, 'w'))
print('hulls geo %d physx %d fire %d' % (len(geo), len(physx), len(fire)))
print('written', OUT)
