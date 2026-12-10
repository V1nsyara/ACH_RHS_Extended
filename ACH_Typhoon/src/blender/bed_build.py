# Procedural kit for the open rear platform of ACH_2S41_Drok (step 4b), after the in-game review "the rear looks
# like a toy too": locker lids with hinges/latches (cover the flat cut caps), bolted armour plates on the bulkhead
# walls above the lockers, anti-slip floor ribs, side guard rails (reference photo), and stowage:
#   left  (+x) locker: louvred equipment box, rolled tarp, spare-parts (ZIP) box
#   right (-x) locker: two strapped 82 mm ammo crates, two jerrycans in a strapped rack
# All positions are absolute, measured on model/stages/05_final.p3d (res 0):
#   locker tops y=1.65, x |0.53..1.16|, z 1.045..1.90; floor channel y=1.07, x +-0.45; bulkhead caps at z=1.045,
#   x |0.57..1.16| up to y~2.2, chamfered to x |0.67..0.96| at y=2.40; antennas at x +-1.0, z 1.93; hooks on the
#   outer edges (y<=1.65); flat fittings at x |1.06..1.11| z 1.73..1.80 (y<=1.68). The crew door (axis x=0.492)
#   swings into the floor channel, so the channel stays empty.
# Blender coordinates: X = Arma x (left +), Y = Arma z (rear +), Z = Arma y (up). Helpers take ARMA coordinates.
# Face attribute 'part' = material class (texture compose): PAINT, WOOD, CANVAS, CAN, METAL, STRAP.
import bpy, bmesh, math
from mathutils import Vector, Matrix

PAINT, WOOD, CANVAS, CAN, METAL, STRAP = range(6)
Y_LID, LID_T = 1.65, 0.012
YT = Y_LID + LID_T                       # top of the locker lids
Y_FLOOR = 1.07
RAIL = dict(x=1.07, z_post=1.85, y=2.20, r=0.024, bend=0.08, z_front=1.067)
SEGS = {0: 16, 1: 16, 2: 10, 3: 8, 4: 6}

def V(x, y, z): return Vector((x, z, y))          # Arma (x, y up, z rear) -> Blender

_pieces = []
def _done(bm, part):
    if not bm.faces: bm.free(); return
    lay = bm.faces.layers.int.get('part') or bm.faces.layers.int.new('part')
    for f in bm.faces: f[lay] = part
    me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('b', me); bpy.context.scene.collection.objects.link(o); _pieces.append(o)

AXIS = {'x': 0, 'y': 2, 'z': 1}         # Arma axis -> Blender axis index

def box(part, x0, x1, y0, y1, z0, z1, bevel=0.0, hide=()):
    """Arma box. hide: sides that are never seen, e.g. '-y' (bottom on a lid), '-z' (front against the bulkhead).
    Chamfers go on the edges that do not touch a hidden side."""
    bm = bmesh.new(); mn, mx = V(x0, y0, z0), V(x1, y1, z1); c = (mn + mx) / 2; s = mx - mn
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal((s.x, s.y, s.z, 1.0)))
    planes = [(AXIS[h[1]], (mx if h[0] == '+' else mn)[AXIS[h[1]]]) for h in hide]
    on = lambda vs, ax, val: all(abs(v.co[ax] - val) < 1e-6 for v in vs)
    if bevel > 0:
        edges = [e for e in bm.edges if not any(on(e.verts, ax, val) for ax, val in planes)]
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, offset_type='OFFSET', segments=1, profile=0.5, affect='EDGES', clamp_overlap=True)
    kill = [f for f in bm.faces if any(on(f.verts, ax, val) for ax, val in planes)]
    if kill: bmesh.ops.delete(bm, geom=kill, context='FACES_ONLY')
    _done(bm, part)

def obox(part, center, size, rot=Matrix()):
    """oriented box in BLENDER space: center (Vector), size (local x, y, z), rot (4x4 rotation)"""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(center) @ rot @ Matrix.Diagonal((size[0], size[1], size[2], 1.0)))
    _done(bm, part)

def prism_z(part, outline, z0, z1, bevel=0.0, hide_front=True):
    """prism from an Arma (x, y) outline, extruded along Arma z (front face at z0 hidden when it sits on a wall)"""
    bm = bmesh.new(); vs = [bm.verts.new(V(x, y, z0)) for x, y in outline]
    f = bm.faces.new(vs); r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, verts=[e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)], vec=(0, z1 - z0, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    on_front = lambda vs: all(abs(v.co.y - z0) < 1e-6 for v in vs)
    if bevel > 0: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if not (hide_front and on_front(e.verts))], offset=bevel, offset_type='OFFSET', segments=1, profile=0.5, affect='EDGES', clamp_overlap=True)
    if hide_front: bmesh.ops.delete(bm, geom=[g for g in bm.faces if on_front(g.verts)], context='FACES_ONLY')
    _done(bm, part)

def cyls(part, centers, r, h, axis, segs=6):
    """group of small cylinders (bolts, rivets): Blender centers, axis 'x'|'y'|'z' (Blender)"""
    bm = bmesh.new()
    rot = {'z': Matrix(), 'x': Matrix.Rotation(math.pi / 2, 4, 'Y'), 'y': Matrix.Rotation(math.pi / 2, 4, 'X')}[axis]
    for c in centers: bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=r, depth=h, matrix=Matrix.Translation(c) @ rot)
    _done(bm, part)

def tube(part, path, r, segs, caps=True, squash=1.0):
    """pipe along a Blender-space polyline (parallel-transported rings)"""
    bm = bmesh.new(); path = [Vector(p) for p in path]; rings = []
    t = (path[1] - path[0]).normalized(); n = t.orthogonal().normalized()
    for i, p in enumerate(path):
        if 0 < i < len(path) - 1: t = ((path[i] - path[i - 1]).normalized() + (path[i + 1] - path[i]).normalized()).normalized()
        elif i == len(path) - 1: t = (path[i] - path[i - 1]).normalized()
        n = (n - t * n.dot(t)).normalized(); b = t.cross(n)
        rings.append([bm.verts.new(p + (n * math.cos(a) + b * math.sin(a) * squash) * r) for a in (2 * math.pi * k / segs for k in range(segs))])
    for r1, r2 in zip(rings, rings[1:]):
        for k in range(segs): bm.faces.new((r1[k], r1[(k + 1) % segs], r2[(k + 1) % segs], r2[k]))
    if caps: bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    _done(bm, part)

def arc(c, u, v, R, a0, a1, n):
    """points on an arc: c + R(cos a u + sin a v), a0..a1 (deg)"""
    return [c + (u * math.cos(math.radians(a)) + v * math.sin(math.radians(a))) * R for a in (a0 + (a1 - a0) * k / n for k in range(n + 1))]

# ------------------------------------------------------------------ pieces
def lids(d):
    hi = d <= 1
    for s in (1, -1):
        x0, x1 = sorted((s * 0.575, s * 1.145))
        box(PAINT, x0, x1, Y_LID, YT, 1.06, 1.885, bevel=0.003 if d <= 2 else 0, hide=('-y',))
        if d > 3: continue
        hx = s * 1.152; segs = 8 if hi else 6
        if hi:   # piano hinge knuckles + leaf
            cyls(METAL, [V(hx, Y_LID + 0.004, 1.10 + 0.15 * k + 0.06) for k in range(5)], 0.008, 0.12, 'y', segs)
            box(METAL, *sorted((s * 1.128, s * 1.150)), YT, YT + 0.002, 1.10, 1.85)
        else:
            cyls(METAL, [V(hx, Y_LID + 0.004, 1.475)], 0.008, 0.75, 'y', segs)
        if hi:   # two latches at the inner edge + lifting handle
            for z in (1.22, 1.72):
                box(METAL, *sorted((s * 0.585, s * 0.635)), YT, YT + 0.010, z - 0.022, z + 0.022, bevel=0.002, hide=('-y',))
                box(METAL, *sorted((s * 0.568, s * 0.590)), Y_LID - 0.035, YT + 0.006, z - 0.012, z + 0.012, bevel=0.002)
            bolts = [V(s * x, YT + 0.002, z) for x in (0.60, 1.12) for z in (1.08, 1.47, 1.865)]
            cyls(PAINT, bolts, 0.008, 0.005, 'z', 6)

def bulkhead_plates(d):
    hi = d <= 1
    for s in (1, -1):
        out = [(0.60, 1.70), (1.12, 1.70), (1.12, 2.14), (1.06, 2.24), (0.60, 2.24)]
        prism_z(PAINT, [(s * x, y) for x, y in (out if s > 0 else out[::-1])], 1.045, 1.057, bevel=0.004 if d <= 2 else 0)
        if hi:
            pts = [(x, y) for x in (0.63, 0.80, 0.97) for y in (1.73, 2.21)] + [(x, y) for x in (0.63, 1.09) for y in (1.90, 2.05)]
            cyls(PAINT, [V(s * x, y, 1.057 + 0.003) for x, y in pts], 0.010, 0.006, 'y', 6)

def floor_ribs(d):
    if d > 2: return
    for k in range(6):
        z = 1.13 + 0.1 * k
        box(PAINT, -0.42, 0.42, Y_FLOOR - 0.004, Y_FLOOR + 0.014, z - 0.016, z + 0.016, bevel=0.004 if d <= 1 else 0, hide=('-y',))

def guard_rails(d):
    R = RAIL; segs = SEGS[d]; up, rear = Vector((0, 0, 1)), Vector((0, 1, 0))
    for s in (1, -1):
        x = s * R['x']
        if d <= 3:
            c = V(x, R['y'] - R['bend'], R['z_post'] - R['bend'])
            path = [V(x, YT + 0.008, R['z_post'])] + arc(c, rear, up, R['bend'], 0, 90, 6 if d <= 1 else 3) + [V(x, R['y'], R['z_front'])]
        else:
            path = [V(x, YT + 0.008, R['z_post']), V(x, R['y'], R['z_post']), V(x, R['y'], R['z_front'])]
        tube(PAINT, path, R['r'], segs)
        if d > 3: continue
        # base plate + clamp, front flange on the bulkhead plate
        box(PAINT, x - 0.04, x + 0.04, YT, YT + 0.008, R['z_post'] - 0.035, R['z_post'] + 0.035, bevel=0.002, hide=('-y',))
        box(PAINT, x - 0.04, x + 0.04, R['y'] - 0.045, R['y'] + 0.04, 1.057, R['z_front'], bevel=0.002, hide=('-z',))   # flange: the wall is chamfered above y~2.2
        if d <= 1:
            box(PAINT, x - 0.033, x + 0.033, YT + 0.008, YT + 0.07, R['z_post'] - 0.033, R['z_post'] + 0.033, bevel=0.004)
            cyls(PAINT, [V(x + dx, YT + 0.010, R['z_post'] + dz) for dx in (-0.028, 0.028) for dz in (-0.026, 0.026)], 0.006, 0.006, 'z', 6)
            cyls(PAINT, [V(x + dx, R['y'] + dy, R['z_front'] + 0.003) for dx in (-0.028, 0.028) for dy in (-0.032, 0.028)], 0.007, 0.006, 'y', 6)

def louvres(d, fixed, face_axis, sign, u0, u1, v0, v1, n_slats):
    """louvre field on a box face (Arma): fixed = coordinate of the face along face_axis ('x' or 'z');
    (u along the slats, v vertical = Arma y). Dark back plate, frame and tilted slats."""
    t = 0.012
    def B(u, v, w): return V(fixed + sign * w, v, u) if face_axis == 'x' else V(u, v, fixed + sign * w)
    # back plate (dark) flush on the face
    if face_axis == 'x': box(METAL, *sorted((fixed, fixed + sign * 0.002)), v0, v1, u0, u1)
    else: box(METAL, u0, u1, v0, v1, *sorted((fixed, fixed + sign * 0.002)))
    # frame
    fw = 0.018
    for (a0, a1, b0, b1) in ((u0 - fw, u1 + fw, v0 - fw, v0), (u0 - fw, u1 + fw, v1, v1 + fw), (u0 - fw, u0, v0, v1), (u1, u1 + fw, v0, v1)):
        if face_axis == 'x': box(PAINT, *sorted((fixed, fixed + sign * t)), b0, b1, a0, a1, bevel=0.002 if d <= 1 else 0)
        else: box(PAINT, a0, a1, b0, b1, *sorted((fixed, fixed + sign * t)), bevel=0.002 if d <= 1 else 0)
    if d > 2: return
    step = (v1 - v0) / n_slats; L = u1 - u0
    for k in range(n_slats):
        v = v0 + step * (k + 0.5); c = B((u0 + u1) / 2, v, t * 0.55)
        if face_axis == 'x':   # slats run along Blender Y; tilt about Blender Y
            obox(PAINT, c, (0.004, L, step * 1.25), Matrix.Rotation(math.radians(-40 * sign), 4, 'Y'))
        else:                  # slats run along Blender X; tilt about Blender X
            obox(PAINT, c, (L, 0.004, step * 1.25), Matrix.Rotation(math.radians(40 * sign), 4, 'X'))

def equipment_box(d):
    hi = d <= 1
    x0, x1, z0, z1, y1 = 0.61, 1.11, 1.075, 1.40, 2.105
    box(PAINT, x0, x1, YT, y1, z0, z1, bevel=0.010 if d <= 2 else 0, hide=('-y', '-z'))
    box(PAINT, x0 - 0.008, x1 + 0.008, y1, y1 + 0.016, z0 - 0.004, z1 + 0.008, bevel=0.004 if d <= 2 else 0)   # lid
    if d > 3: return
    louvres(d, x1, 'x', 1, z0 + 0.045, z1 - 0.045, 1.76, 2.04, 9 if hi else 5)
    louvres(d, z1, 'z', 1, x0 + 0.06, x1 - 0.06, 1.74, 2.05, 10 if hi else 5)
    if hi:
        # lid latches on the outer side, lifting handles on the lid, data plate, feet
        for z in (1.15, 1.33):
            box(METAL, x1, x1 + 0.012, y1 - 0.045, y1 + 0.006, z - 0.018, z + 0.018, bevel=0.002)
        for x in (0.70, 1.02):
            tube(PAINT, [V(x, y1 + 0.016, 1.16), V(x, y1 + 0.040, 1.18), V(x, y1 + 0.040, 1.30), V(x, y1 + 0.016, 1.32)], 0.007, 6)
        box(METAL, 0.74, 0.98, 1.695, 1.725, z1, z1 + 0.003)
        for x in (x0 + 0.03, x1 - 0.03):
            box(PAINT, x - 0.025, x + 0.025, YT, YT + 0.03, z0 + 0.02, z1 - 0.02, hide=('-y',))
        cyls(PAINT, [V(x1 + 0.003, YT + 0.06, z) for z in (z0 + 0.04, z1 - 0.04)] + [V(x1 + 0.003, y1 - 0.06, z) for z in (z0 + 0.04, z1 - 0.04)], 0.009, 0.006, 'x', 6)

def tarp_roll(d):
    segs = SEGS[d]; zc, yc, r = 1.505, YT + 0.078, 0.08
    tube(CANVAS, [V(0.64, yc, zc), V(1.09, yc, zc)], r, segs, squash=0.95)
    if d > 2: return
    for x in (0.72, 1.01):
        tube(STRAP, [V(x - 0.015, yc, zc), V(x + 0.015, yc, zc)], r + 0.004, segs, squash=0.95)
        if d <= 1: box(METAL, x - 0.02, x + 0.02, yc + r - 0.002, yc + r + 0.008, zc - 0.022, zc + 0.022, bevel=0.002)

def zip_box(d):
    x0, x1, z0, z1, y1 = 0.66, 1.02, 1.62, 1.86, 1.85     # x1 clears the rear rail post
    box(PAINT, x0, x1, YT, y1, z0, z1, bevel=0.008 if d <= 2 else 0, hide=('-y',))
    if d > 2: return
    box(PAINT, x0 - 0.005, x1 + 0.005, y1 - 0.032, y1 - 0.012, z0 - 0.005, z1 + 0.005, bevel=0.003)   # lid lip
    if d <= 1:
        for x in (0.73, 0.95):
            box(METAL, x - 0.016, x + 0.016, y1 - 0.06, y1 - 0.01, z1 + 0.004, z1 + 0.014, bevel=0.002)
        tube(METAL, [V(0.78, y1, 1.74), V(0.79, y1 + 0.03, 1.74), V(0.905, y1 + 0.03, 1.74), V(0.915, y1, 1.74)], 0.007, 6)

CRATE = dict(x0=-0.965, x1=-0.625, z0=1.09, z1=1.81, h=0.18)
def ammo_crates(d):
    C = CRATE; hi = d <= 1
    if d > 3:
        box(WOOD, C['x0'], C['x1'], YT, YT + 2 * C['h'], C['z0'], C['z1'], hide=('-y',)); return
    for k in range(2):
        y0 = YT + k * C['h']; y1 = y0 + C['h']
        box(WOOD, C['x0'], C['x1'], y0, y1, C['z0'], C['z1'], bevel=0.006 if d <= 2 else 0, hide=('-y',) if k == 0 else ('-y',))
        if d > 2: continue
        for z0, z1 in ((C['z0'] - 0.004, C['z0'] + 0.05), (C['z1'] - 0.05, C['z1'] + 0.004)):     # end cleats
            box(WOOD, C['x0'] - 0.008, C['x1'] + 0.008, y0 + 0.004, y1 - 0.004, z0, z1, bevel=0.003 if hi else 0)
        if hi:
            for z in (1.27, 1.63):    # clasps on the inner (channel) side
                box(METAL, C['x1'], C['x1'] + 0.008, y1 - 0.055, y1 - 0.012, z - 0.016, z + 0.016, bevel=0.0015)
            for zf, sg in ((C['z1'] + 0.004, 1), (C['z0'] - 0.004, -1)):   # rope handles on the end cleats
                xc, yc = (C['x0'] + C['x1']) / 2, (y0 + y1) / 2 + 0.01
                pts = [V(xc + 0.05 * math.cos(math.radians(a)), yc - 0.035 * math.sin(math.radians(a)) * 0.9, zf + sg * (0.012 + 0.02 * math.sin(math.radians(a)))) for a in range(0, 181, 20)]
                tube(CANVAS, pts, 0.006, 6)
    if d > 2: return
    # two straps over the stack, with buckles
    top = YT + 2 * C['h']; t = 0.003
    for z in (1.30, 1.60):
        for a0, a1, b0, b1 in ((C['x0'] - t, C['x0'], YT, top), (C['x1'], C['x1'] + t, YT, top), (C['x0'] - t, C['x1'] + t, top, top + t)):
            box(STRAP, a0, a1, b0, b1, z - 0.018, z + 0.018, hide=('-y',) if b0 == YT else ())
        if hi: box(METAL, (C['x0'] + C['x1']) / 2 - 0.03, (C['x0'] + C['x1']) / 2 + 0.03, top + t, top + t + 0.008, z - 0.024, z + 0.024, bevel=0.002)

CANS = dict(x0=-1.145, x1=-0.985, h=0.455, z=((1.09, 1.435), (1.465, 1.81)))
def jerrycans(d):
    J = CANS; hi = d <= 1; y1 = YT + J['h']
    if d > 3:
        box(CAN, J['x0'], J['x1'], YT, y1, J['z'][0][0], J['z'][1][1], hide=('-y',)); return
    for z0, z1 in J['z']:
        box(CAN, J['x0'], J['x1'], YT, y1, z0, z1, bevel=0.012 if d <= 2 else 0, hide=('-y',))
        if d > 2: continue
        zc, yc = (z0 + z1) / 2, (YT + y1) / 2
        # pressed X on both big faces + rim
        dz, dy = (z1 - z0) * 0.62, (y1 - YT) * 0.62; ang = math.atan2(dy, dz); L = math.hypot(dz, dy)
        for xf, sg in ((J['x1'], 1), (J['x0'], -1)):
            for a in (ang, -ang):
                obox(CAN, V(xf + sg * 0.002, yc, zc), (0.006, L, 0.028), Matrix.Rotation(-a, 4, 'X'))
        # triple handle, spout with cap
        xc = (J['x0'] + J['x1']) / 2
        if hi:
            for k in (-1, 0, 1):
                zk = zc + k * 0.075
                tube(CAN, [V(xc, y1 - 0.004, zk - 0.03), V(xc, y1 + 0.028, zk - 0.03), V(xc, y1 + 0.028, zk + 0.03), V(xc, y1 - 0.004, zk + 0.03)], 0.008, 6)
        cyls(CAN, [V(xc, y1 + 0.016, z1 - 0.045)], 0.022, 0.034, 'z', 10 if hi else 6)
        if hi: box(METAL, xc - 0.008, xc + 0.008, y1 + 0.03, y1 + 0.045, z1 - 0.07, z1 - 0.02, bevel=0.002)
    if d > 2: return
    # rack: outer angle rail + strap around both cans
    box(PAINT, J['x0'] - 0.008, J['x0'], YT, YT + 0.05, J['z'][0][0] - 0.01, J['z'][1][1] + 0.01, hide=('-y',))
    t = 0.003; ys0, ys1 = YT + 0.27, YT + 0.30
    zA, zB = J['z'][0][0] - t, J['z'][1][1] + t
    for a0, a1, b0, b1 in ((J['x0'] - t, J['x0'], zA, zB), (J['x1'], J['x1'] + t, zA, zB)):
        box(STRAP, a0, a1, ys0, ys1, b0, b1)
    for zz in ((zA, zA + t), (zB - t, zB)):
        box(STRAP, J['x0'] - t, J['x1'] + t, ys0, ys1, *zz)
    if hi: box(METAL, J['x0'] - 0.012, J['x0'] - t, ys0 - 0.006, ys1 + 0.006, 1.42, 1.48, bevel=0.002)

def build(detail=0):
    """returns one joined object 'bed' (face attribute 'part')"""
    global _pieces; _pieces = []
    for fn in (lids, bulkhead_plates, floor_ribs, guard_rails, equipment_box, tarp_roll, zip_box, ammo_crates, jerrycans): fn(detail)
    bpy.ops.object.select_all(action='DESELECT')
    for o in _pieces: o.select_set(True)
    bpy.context.view_layer.objects.active = _pieces[0]; bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = f'bed_d{detail}'
    return o
