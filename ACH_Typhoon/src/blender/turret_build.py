# Procedural 2S41 "Drok" mortar turret, v2 (own geometry; proportions measured from the vbertz STL at 1:50).
# v2 (after the in-game review "looks like a toy next to the BM-30-D"): bevelled one-piece body, applique armour
# panels with bolts, roof hatch + bolts + lifting eyes, gun cradle/mantlet, trunnion caps, barrel bands, recoil
# buffer, sight window (face attribute "glass"), ring skirt.
# Blender coordinates: X = left(+), Y = rear(+) / front(-), Z = up.  Turret-local origin = ring axis on the roof.
import bpy, bmesh, math
from mathutils import Vector, Matrix

RING_R, RING_H = 0.598, 0.1375                         # ring height halved vs. the STL (user, 2026-11-12)
DZ = RING_H - 0.275                                    # everything above the ring follows the ring top
BODY = dict(x0=-0.56, x1=0.57, y0=-0.27, y1=0.59, z0=RING_H, z1=0.60 + DZ)
ROOF_T, ROOF_LIP = 0.025, 0.012
SLOT = dict(x0=-0.095, x1=0.185, yb=-0.0475)          # mortar slot, open from roof to ring
TRUNNION = Vector((0.045, -0.21, 0.46 + DZ))           # gun pivot (turret-local)
GUN = dict(drum_r=0.1275, drum_w=0.214, thick_r=0.0725, thick_a=0.12, thick_b=0.78,
           thin_r=0.0525, thin_a=0.825, muzzle=1.50, lip_r=0.058, lip_l=0.03, bore_r=0.041)
SEG = {0: (64, 28), 1: (40, 20), 2: (24, 14), 3: (14, 10), 4: (10, 8)}   # (ring, gun) segments per LOD

# ------------------------------------------------------------------ helpers (each piece = own bmesh -> object)
_pieces = []
def _new(): return bmesh.new()
def _done(bm, part, glass=False):
    gl = bm.faces.layers.int.get('glass') or bm.faces.layers.int.new('glass')
    for f in bm.faces: f[gl] = 1 if glass else f[gl]
    me = bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('p', me); bpy.context.scene.collection.objects.link(o); _pieces.append((o, part))
def _bevel(bm, edges, off, segs=1):
    if off > 0 and edges: bmesh.ops.bevel(bm, geom=list(edges), offset=off, offset_type='OFFSET', segments=segs, profile=0.5, affect='EDGES', clamp_overlap=True)
def _prism(bm, outline, z0, z1, skip_bottom=False, skip_top=False):
    """closed prism from a 2D outline (any winding); hidden caps can be skipped (they only waste texture space)"""
    vs = [bm.verts.new((x, y, z0)) for x, y in outline]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    top = [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=top, vec=(0, 0, z1 - z0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    kill = [g for g in bm.faces if len(g.verts) == len(outline) and ((skip_bottom and all(abs(v.co.z - z0) < 1e-6 for v in g.verts)) or (skip_top and all(abs(v.co.z - z1) < 1e-6 for v in g.verts)))]
    if kill: bmesh.ops.delete(bm, geom=kill, context='FACES_ONLY')
def _drop_down_faces(bm, z, tol=1e-4):   # faces lying on the roof / on the ring, facing down: never visible
    kill = [g for g in bm.faces if g.normal.z < -0.9 and all(abs(v.co.z - z) < tol for v in g.verts)]
    if kill: bmesh.ops.delete(bm, geom=kill, context='FACES_ONLY')
def _box(bm, x0, x1, y0, y1, z0, z1):
    _prism(bm, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)
def _cyl(bm, r, depth, segs, mat=Matrix(), r2=None):
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=depth, matrix=mat)
def _top_edges(bm, z, tol=1e-5): return [e for e in bm.edges if all(abs(v.co.z - z) < tol for v in e.verts)]
def _vertical_edges(bm): return [e for e in bm.edges if abs(e.verts[0].co.x - e.verts[1].co.x) < 1e-6 and abs(e.verts[0].co.y - e.verts[1].co.y) < 1e-6]
def _bolts(bm, pts, z, r=0.011, h=0.008, segs=6):
    for x, y in pts: _cyl(bm, r, h, segs, Matrix.Translation((x, y, z + h / 2)))
def _bolts_on_wall(bm, pts, axis, at, sign, r=0.011, h=0.008, segs=6):   # bolts on a vertical wall, axis 'x' or 'y'
    rot = Matrix.Rotation(math.pi / 2, 4, 'Y' if axis == 'x' else 'X')
    for u, z in pts:
        c = (at + sign * h / 2, u, z) if axis == 'x' else (u, at + sign * h / 2, z)
        _cyl(bm, r, h, segs, Matrix.Translation(c) @ rot)

def build_turret(detail=0):
    rs, gs = SEG[detail]; B, S = BODY, SLOT; hi = detail <= 1
    bev = 0.022 if detail <= 2 else 0.0
    # ring + bottom skirt + top chamfer
    bm = _new(); _cyl(bm, RING_R, RING_H - 0.02, rs, Matrix.Translation((0, 0, (RING_H - 0.02) / 2)))
    _cyl(bm, RING_R, 0.02, rs, Matrix.Translation((0, 0, RING_H - 0.01)), r2=RING_R - 0.02)
    zi = RING_H - 0.02   # the two caps between the ring and its chamfer are inside the solid
    bmesh.ops.delete(bm, geom=[g for g in bm.faces if all(abs(v.co.z - zi) < 1e-5 for v in g.verts)], context='FACES_ONLY')
    if hi:
        a = bmesh.ops.create_circle(bm, cap_ends=False, segments=rs, radius=RING_R + 0.018)['verts']
        b = bmesh.ops.create_circle(bm, cap_ends=False, segments=rs, radius=RING_R + 0.018, matrix=Matrix.Translation((0, 0, 0.022)))['verts']
        c = bmesh.ops.create_circle(bm, cap_ends=False, segments=rs, radius=RING_R, matrix=Matrix.Translation((0, 0, 0.022)))['verts']
        for r1, r2 in ((a, b), (b, c)):
            for i in range(rs): bm.faces.new((r1[i], r1[(i + 1) % rs], r2[(i + 1) % rs], r2[i]))
    if hi:
        for i in range(36):
            a = 2 * math.pi * i / 36; _cyl(bm, 0.009, 0.012, 6, Matrix.Translation((math.cos(a) * (RING_R - 0.04), math.sin(a) * (RING_R - 0.04), RING_H + 0.006)))
        for i in range(-2, 3):
            a = -math.pi / 2 + i * 0.32; _cyl(bm, 0.022, 0.016, 5, Matrix.Translation((math.cos(a) * 0.46, math.sin(a) * 0.46, RING_H + 0.008)))
        for i in range(24):  # skirt bolts
            a = 2 * math.pi * i / 24; c = Vector((math.cos(a), math.sin(a), 0)) * (RING_R + 0.018); rot = Matrix.Rotation(math.atan2(c.y, c.x), 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
            _cyl(bm, 0.008, 0.008, 6, Matrix.Translation(c + Vector((0, 0, 0.011))) @ rot)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); _drop_down_faces(bm, 0.0)
    _done(bm, 0)
    # body: one U-shaped prism around the slot, bevelled outer verticals and top perimeter
    outline = [(B['x0'], B['y0']), (S['x0'], B['y0']), (S['x0'], S['yb']), (S['x1'], S['yb']), (S['x1'], B['y0']), (B['x1'], B['y0']), (B['x1'], B['y1']), (B['x0'], B['y1'])]
    # the bottom stays: the rectangular body overhangs the round ring at the corners and at the rear (in game the
    # turret was see-through from below). It goes on the flat-colour UV patch (face attribute 'flat').
    bm = _new(); _prism(bm, outline, B['z0'], B['z1'], skip_top=True)
    corners = {(B['x0'], B['y0']), (B['x1'], B['y0']), (B['x1'], B['y1']), (B['x0'], B['y1'])}
    vert = [e for e in _vertical_edges(bm) if (round(e.verts[0].co.x, 4), round(e.verts[0].co.y, 4)) in {(round(x, 4), round(y, 4)) for x, y in corners}]
    _bevel(bm, vert, bev * 1.4, 2 if hi else 1)
    fl = bm.faces.layers.int.new('flat')
    for g in bm.faces:
        if g.normal.z < -0.9 and all(abs(v.co.z - B['z0']) < 1e-6 for v in g.verts): g[fl] = 1
    _done(bm, 0)   # top edge rounding comes from the roof plate lip
    # roof plate with lip (U outline grown by the lip), bevelled top edge
    L = ROOF_LIP; z0, z1 = B['z1'], B['z1'] + ROOF_T
    roof = [(B['x0'] - L, B['y0'] - L), (S['x0'], B['y0'] - L), (S['x0'], S['yb']), (S['x1'], S['yb']), (S['x1'], B['y0'] - L), (B['x1'] + L, B['y0'] - L), (B['x1'] + L, B['y1'] + L), (B['x0'] - L, B['y1'] + L)]
    bm = _new(); _prism(bm, roof, z0, z1); _bevel(bm, _top_edges(bm, z1), 0.008 if detail <= 2 else 0); _done(bm, 0)
    if hi:
        # roof hatch (rear left) with hinges and handle, roof perimeter bolts, lifting eyes
        hx0, hx1, hy0, hy1 = 0.10, 0.44, 0.20, 0.50
        bm = _new(); _box(bm, hx0, hx1, hy0, hy1, z1, z1 + 0.014); _bevel(bm, _top_edges(bm, z1 + 0.014), 0.006); _done(bm, 0)
        bm = _new()
        for y in (0.25, 0.45): _cyl(bm, 0.014, 0.05, 10, Matrix.Translation((hx1 + 0.012, y, z1 + 0.014)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
        _box(bm, 0.18, 0.30, 0.215, 0.235, z1 + 0.014, z1 + 0.04); _box(bm, 0.18, 0.195, 0.215, 0.235, z1 + 0.014, z1 + 0.04); _box(bm, 0.285, 0.30, 0.215, 0.235, z1 + 0.014, z1 + 0.04)
        per = []
        for t in range(9):
            x = B['x0'] + 0.04 + t * (B['x1'] - B['x0'] - 0.08) / 8
            if not (S['x0'] - 0.03 < x < S['x1'] + 0.03): per.append((x, B['y0'] + 0.025))
            per.append((x, B['y1'] - 0.025))
        for t in range(7):
            y = B['y0'] + 0.04 + t * (B['y1'] - B['y0'] - 0.08) / 6; per += [(B['x0'] + 0.025, y), (B['x1'] - 0.025, y)]
        _bolts(bm, per, z1, 0.012, 0.008, 6)
        for x, y in ((B['x0'] + 0.06, B['y0'] + 0.06), (B['x1'] - 0.06, B['y0'] + 0.06), (B['x0'] + 0.06, B['y1'] - 0.06), (B['x1'] - 0.06, B['y1'] - 0.06)):
            _box(bm, x - 0.03, x + 0.03, y - 0.006, y + 0.006, z1, z1 + 0.05)
            _cyl(bm, 0.018, 0.016, 10, Matrix.Translation((x, y, z1 + 0.032)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
        _done(bm, 0)
    # applique armour panels: front half of both sides, rear wall (2), with corner bolts
    pz0, pz1, t = B['z0'] + 0.03, B['z1'] - 0.035, 0.016
    if detail <= 2:
        bm = _new()
        for sx, wall in ((-1, B['x0']), (1, B['x1'])):
            x0, x1 = (wall - t, wall) if sx < 0 else (wall, wall + t)
            _box(bm, x0, x1, B['y0'] + 0.03, -0.03, pz0, pz1)
        for xa, xb in ((B['x0'] + 0.05, -0.08), (0.10, B['x1'] - 0.05)):
            _box(bm, xa, xb, B['y1'], B['y1'] + t, pz0, pz1)
        _bevel(bm, [e for e in bm.edges if e.calc_length() > 0.1 and e.is_boundary is False and e.calc_face_angle(0) > 0.5], 0.004 if hi else 0)
        if hi:
            for sx, wall in ((-1, B['x0'] - t), (1, B['x1'] + t)):
                _bolts_on_wall(bm, [(u, z) for u in (B['y0'] + 0.055, -0.055) for z in (pz0 + 0.025, pz1 - 0.025)], 'x', wall, sx)
            for xa, xb in ((B['x0'] + 0.05, -0.08), (0.10, B['x1'] - 0.05)):
                _bolts_on_wall(bm, [(u, z) for u in (xa + 0.025, xb - 0.025) for z in (pz0 + 0.025, pz1 - 0.025)], 'y', B['y1'] + t, 1)
        _done(bm, 0)
    # front cheeks (bevelled wedges) with bolts
    cz0, cz1 = B['z0'] + 0.02, B['z1'] - 0.03
    bm = _new()
    _prism(bm, [(-0.245, B['y0']), (-0.17, -0.4025), (S['x0'], -0.4025), (S['x0'], B['y0'])], cz0, cz1)
    _prism(bm, [(S['x1'], B['y0']), (S['x1'], -0.4025), (0.21, -0.4025), (0.275, B['y0'])], cz0, cz1)
    _bevel(bm, _top_edges(bm, cz1), 0.012 if detail <= 2 else 0)
    if hi: _bolts(bm, [(-0.13, -0.33), (-0.13, -0.38), (0.22, -0.33), (0.20, -0.38)], cz1, 0.011, 0.008, 6)
    _done(bm, 0)
    # sight housing (front right) with a window, rear antenna box + mast, rear light box
    bm = _new(); _box(bm, -0.39, -0.285, -0.35, -0.29, 0.45 + DZ, 0.58 + DZ); _bevel(bm, _top_edges(bm, 0.58 + DZ), 0.008 if detail <= 2 else 0); _done(bm, 0)
    if detail <= 2:
        bm = _new(); _box(bm, -0.375, -0.30, -0.356, -0.350, 0.475 + DZ, 0.555 + DZ); _done(bm, 0, glass=True)
        bm = _new()   # window frame
        for (a0, a1, b0, b1) in ((-0.383, -0.292, 0.465, 0.475), (-0.383, -0.292, 0.555, 0.565)):
            _box(bm, a0, a1, -0.358, -0.350, b0 + DZ, b1 + DZ)
        _done(bm, 0)
    bm = _new(); _box(bm, -0.365, -0.165, B['y1'], 0.85, 0.40 + DZ, B['z1']); _bevel(bm, _top_edges(bm, B['z1']), 0.01 if detail <= 2 else 0)
    _cyl(bm, 0.03, 0.03, 10, Matrix.Translation((-0.30, 0.74, B['z1'] + 0.015)))
    _cyl(bm, 0.018, 0.16, 8, Matrix.Translation((-0.30, 0.74, B['z1'] + 0.11)))
    if detail <= 2: _cyl(bm, 0.006, 0.9, 6, Matrix.Translation((-0.30, 0.74, B['z1'] + 0.19 + 0.45)))
    _box(bm, 0.23, 0.405, B['y1'], 0.66, 0.50 + DZ, 0.59 + DZ); _done(bm, 0)

def build_gun(detail=0):
    _, gs = SEG[detail]; G = GUN; hi = detail <= 1; T = TRUNNION
    rx = Matrix.Rotation(math.pi / 2, 4, 'Y')       # axis along X (trunnion drum)
    ry = Matrix.Rotation(math.pi / 2, 4, 'X')       # axis along Y (barrel)
    bm = _new(); _cyl(bm, G['drum_r'], G['drum_w'], gs + 4, Matrix.Translation(T) @ rx)
    if detail <= 2:   # trunnion caps up to the slot walls
        for sx in (-1, 1): _cyl(bm, 0.055, 0.035, gs, Matrix.Translation(T + Vector((sx * (G['drum_w'] / 2 + 0.0175), 0, 0))) @ rx)
    _done(bm, 1)
    if detail <= 2:   # cradle / mantlet in front of the drum, bevelled
        bm = _new(); _box(bm, T.x - 0.10, T.x + 0.10, T.y - 0.34, T.y - 0.06, T.z - 0.10, T.z + 0.10)
        _bevel(bm, [e for e in bm.edges], 0.018 if hi else 0.01, 2 if hi else 1); _done(bm, 1)
    def seg(r, a, b, segs, r2=None):
        c = T + Vector((0, -(a + b) / 2, 0)); bmx = _new(); _cyl(bmx, r, b - a, segs, Matrix.Translation(c) @ ry, r2); _done(bmx, 1)
    seg(G['thick_r'], G['thick_a'], G['thick_b'], gs)
    bm = _new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=gs, radius1=G['thick_r'], radius2=G['thin_r'], depth=G['thin_a'] - G['thick_b'],
                                     matrix=Matrix.Translation(T + Vector((0, -(G['thick_b'] + G['thin_a']) / 2, 0))) @ ry); _done(bm, 1)
    seg(G['thin_r'], G['thin_a'], G['muzzle'] - G['lip_l'], gs)
    if hi:   # clamp bands + recoil buffer under the thick part
        for s, r in ((0.40, G['thick_r'] + 0.009), (0.62, G['thick_r'] + 0.009), (1.05, G['thin_r'] + 0.008)): seg(r, s - 0.014, s + 0.014, gs)
        bm = _new(); _cyl(bm, 0.026, 0.42, 12, Matrix.Translation(T + Vector((0, -0.55, -0.085))) @ ry); _done(bm, 1)
    if detail <= 2:
        bm = _new()
        a = bmesh.ops.create_circle(bm, cap_ends=False, segments=gs, radius=G['lip_r'], matrix=Matrix.Translation(T + Vector((0, -(G['muzzle'] - G['lip_l']), 0))) @ ry)['verts']
        b = bmesh.ops.create_circle(bm, cap_ends=False, segments=gs, radius=G['lip_r'], matrix=Matrix.Translation(T + Vector((0, -G['muzzle'], 0))) @ ry)['verts']
        c = bmesh.ops.create_circle(bm, cap_ends=False, segments=gs, radius=G['bore_r'], matrix=Matrix.Translation(T + Vector((0, -G['muzzle'], 0))) @ ry)['verts']
        d = bmesh.ops.create_circle(bm, cap_ends=False, segments=gs, radius=G['bore_r'], matrix=Matrix.Translation(T + Vector((0, -(G['muzzle'] - 0.12), 0))) @ ry)['verts']
        for r1, r2 in ((a, b), (b, c), (c, d)):
            for i in range(gs): bm.faces.new((r1[i], r1[(i + 1) % gs], r2[(i + 1) % gs], r2[i]))
        bm.faces.new(list(reversed(d)))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); _done(bm, 1)
    else:
        seg(G['lip_r'], G['muzzle'] - G['lip_l'], G['muzzle'], gs)

def build(detail=0, origin=Vector((0.003, -0.62, 2.431)), elevation_deg=0.0):
    """returns {'turret': obj, 'gun': obj}; face attribute 'glass' marks the sight window"""
    global _pieces; _pieces = []
    build_turret(detail); build_gun(detail)
    out = {}
    for part, name in ((0, 'turret'), (1, 'gun')):
        objs = [o for o, p in _pieces if p == part]
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.name = name; out[name] = o
    g = out['gun']; piv = TRUNNION
    g.matrix_world = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(-elevation_deg), 4, 'X') @ Matrix.Translation(-piv)
    for o in out.values(): o.matrix_world = Matrix.Translation(origin) @ o.matrix_world
    return out
