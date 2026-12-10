# Procedural MCTAGS-style gunner protection with a 12.7 mm Kord (6P49) for ACH_Typhoon_K4386_Kord.
# Own geometry after the layout of the M1151 MCTAGS kit (user's screenshots of rhsusf_m1151_m2_v3_usmc_d):
#   tall side plates with two armoured windows each (bolted outer frames, seam strip between the two plates),
#   rear wall and rear chamfers flaring outwards with a top rim, side plates stepping down in front of the windows,
#   low front chamfers; gun shield on arms in front of the pintle: lower plates, two framed glass panes on both sides
#   of the barrel, goal-post frame over the barrel. The gun follows the 6P49 proportions (1.625 m, 0.9 m barrel).
# Blender coordinates: X = left(+), Y = rear(+) / front(-), Z = up. Turret-local origin = ring axis on the roof.
# Face attributes:  part  0 = turret (bone otocvez), 1 = gun (otochlaven), 2 = static (hull, no bone)
#                   mat   0 = paint, 1 = gun metal, 2 = ammo box, 3 = brass, 4 = armoured glass
import bpy, bmesh, math
from mathutils import Vector, Matrix

RING_OUT, RING_IN = 0.62, 0.50           # static race on the roof (outer) / hatch opening (v5: wider for the RHS gunner)
RACE_OUT = 0.585                         # rotating race
Z_STATIC, Z_RACE, Z_DECK = 0.05, 0.11, 0.135
# v4 (2026-11-14, in-game check): the turret sits over the K4386 round roof hatch (lid r 0.29, centre x 0.003 z -0.934),
# the roof and the ceiling get a real hole (tools/kord_merge.js, r HOLE_R); the well tube runs down past the ceiling and
# a trim ring hides the cut edge from the cabin. The skirt goes below the roof: the roof slopes down at the front edge.
TURRET_ORIGIN = Vector((0.003, -0.934, 2.431))   # Blender coords (Arma x, z, y) = axis_turret
HOLE_R = 0.53
# v13 (2026-11-15, user: the ring hangs too low): the external LODs (res 0-4) have the cab ceiling at 2.24 -> the well
# tube + trim ring end right under it (0.20); View Pilot has the interior liner at ~2.12 -> it keeps 0.29.
# kord_export.py sets WELL_DEPTH per LOD set; the hole is always cut down to WELL_DEPTH_VP.
WELL_DEPTH = 0.19                        # roof skin 2.43 -> res ceiling ~2.26 (ring at 2.24)
WELL_DEPTH_VP = 0.335                    # View Pilot interior liner 2.10..2.12 (ring at 2.096, under it)
SKIRT_Z = -0.12
T_PLATE = 0.022                          # plate thickness
# Gun on the mount (all RHS, used with RHS permission, merged by tools/kord_merge.js with its RHS texture paths):
#   'KORD'  v3-v7 (2026-11-14): 6P49 from KORD_6u16sp.p3d (gun, belt and box; 6U16 stand, cradle, spare boxes cut).
#           Its elevation axis (osahlavne) sits RHS_SHIFT ahead of our own yoke trunnion; pose rhs_KORD_Gunner.
#   'DSHKM' v8 (2026-11-15, user: replace the Kord with the DShKM, author's permission): DShKM_mg.p3d (high tripod
#           version) - gun + 50-round box + cradle (elevating) and the tripod head (traversing) on our pintle post, the
#           tripod legs cut. The elevation axis IS the RHS osahlavne (no own yoke). Pose rhs_DShKM_Gunner: upright,
#           straight legs, the gunner stands 1.09 m behind the axis -> the gun, the pintle and the shield moved forward.
# RHS model coordinates (Arma x, y up, z back) map to turret-local by rhs() below.
GUN = 'DSHKM'
RHS_GUN = True
if GUN == 'DSHKM':
    # v9: 6 cm further forward; v10 (upright pose, the body 0.19 m nearer the gun than the RHS proxy): 10 cm back again
    # v11: the body 0.2 m lower (hips at the hatch ring) -> 5 cm forward again
    # v12 (2026-11-15, user: the side plates' top edge at the gunner's neck): gun + gunner + platform 0.17 m lower
    TRUNNION = Vector((0.0, -0.77, 0.49))    # = RHS osahlavne (turret-local)
    RHS_PIVOT = (0.001, 1.186, 0.087)        # osahlavne in DShKM_mg.p3d
    RHS_SHIFT = 0.0
    RHS_PROXY = (-0.029, -0.005, 1.181)      # gunner proxy (ground point) in DShKM_mg.p3d
    RHS_BORE_Y, RHS_MUZZLE_Z, RHS_KONEC_Z = 1.280, -0.982, 0.121
    RHS_VIEW = (0.0, 1.417, 0.754)           # gunnerview
    RHS_NAB = ((0.001, 1.316, 0.219), (0.001, 1.343, 0.231))   # nabojnicestart / end
    RHS_HEAD = (0.001, 1.026, -0.051)        # tripod head: bottom height, on osaveze -> our pintle post under it
    MAX_ELEV = 38                            # the barrel reaches the frame cross bar (FRAME_TOP) higher up
    FRAME_TOP = 0.96                         # v12: with the lower gun the cross bar still allows ~42 deg
    SHIELD_Y = -1.11                         # gun shield plane (front of the RHS cradle -1.01)
    SHIELD_LOW_TOP = 0.40                    # v12: plate under the barrel lowered (bore 0.58, -10 deg)
    FRONT_Y = -0.98                          # front low plates + deck edge (the pintle base sits on the deck)
else:
    TRUNNION = Vector((0.0, -0.50, 0.66))    # own yoke trunnion; the RHS gun axis RHS_SHIFT ahead of it
    SHIELD_LOW_TOP = 0.50
    RHS_PIVOT = (0.0, 1.292, 0.006)          # osahlavne in KORD_6u16sp.p3d
    RHS_SHIFT = -0.18                        # v5: the RHS gunner pose needs the room
    RHS_PROXY = (-0.001, -0.013, 0.966)      # v5: ground point 0.966 behind osahlavne
    RHS_BORE_Y, RHS_MUZZLE_Z, RHS_KONEC_Z = 1.286, -1.33, None
    RHS_VIEW = (0.0, 1.379, 0.870)
    RHS_NAB = None
    RHS_HEAD = None
    MAX_ELEV = 45                            # the frame over the barrel stops the gun higher up
    FRAME_TOP = 1.00
    SHIELD_Y = -0.80
    FRONT_Y = -0.62
def rhs(p):
    """RHS model point (Arma x, y, z) -> turret-local Vector (Blender axes)"""
    return Vector((p[0] - RHS_PIVOT[0], p[2] - RHS_PIVOT[2] + TRUNNION.y + RHS_SHIFT, p[1] - RHS_PIVOT[1] + TRUNNION.z))
PINTLE_Y = rhs(RHS_HEAD).y if RHS_HEAD else -0.62   # pintle post (in front of the hatch ring)
# shield arms height: under the RHS tripod head (DShKM), else under the Kord ammo box
ARM_Z = min(0.36, rhs(RHS_HEAD).z - 0.07) if RHS_HEAD else 0.36
GUNNER_LOCAL = tuple(rhs(RHS_PROXY))                # RHS gunner proxy -> feet height of the platform
# v9 (2026-11-15): own pose ACH_Typhoon_DShKM_Gunner (src/tools/anim/mkpose.js): RHS upper body, legs straight, feet side by
# side; the soles sit 0.05 below the RHS ground point and the footprint is centred on the proxy -> the platform right
# under the gunner (no side / fore-aft offset). Kord: RHS pose, one foot forward and one back.
if GUN == 'DSHKM':
    # v11 pose (tools/anim/mkpose_upright.js 8 0.78 6 0.20): FLOOR -0.253, footprint centre x 0, z -0.166 from the proxy
    PLAT_Z, PLAT_R, PLAT_DX, PLAT_DY = GUNNER_LOCAL[2] - 0.253, 0.27, GUNNER_LOCAL[0], -0.166   # v12: r 0.27 (front seat back)
else:
    PLAT_Z, PLAT_R, PLAT_DX, PLAT_DY = GUNNER_LOCAL[2], 0.40, 0.0, -0.04
if RHS_GUN:
    BORE_Z = RHS_BORE_Y - RHS_PIVOT[1] + TRUNNION.z
    MUZZLE_Y = rhs((0, 0, RHS_MUZZLE_Z)).y           # usti hlavne
else:
    BORE_Z = 0.685
    MUZZLE_Y = -1.68
SEG = {0: 40, 1: 32, 2: 20, 3: 12, 4: 8}   # round segments per detail level

# Plates: a -> b in top view, top height at a / at b, outward lean (deg), windows (u0, u1, z0, z1) with u from a,
# seam strips (u), top rim. 'L' plates are mirrored to the right side.
Z0_ENC, Z0_SHIELD = Z_DECK - 0.005, 0.18
WIN_Z = (0.40, 0.64)
PLATES = [
    dict(k='C', a=(-0.50, 0.80), b=(0.50, 0.80), za=0.70, zb=0.70, lean=12, rim=True),                        # rear wall
    dict(k='L', a=(0.50, 0.80), b=(0.64, 0.62), za=0.70, zb=0.70, lean=9, rim=True),                          # rear chamfer
    dict(k='L', a=(0.64, 0.62), b=(0.64, -0.12), za=0.70, zb=0.70, lean=5, rim=True, seams=[0.37],
         wins=[(0.05, 0.33, *WIN_Z), (0.41, 0.69, *WIN_Z)]),                                                 # side, 2 windows
    dict(k='L', a=(0.64, -0.12), b=(0.64, -0.30), za=0.46, zb=0.46, lean=5),                                 # side, stepped down
    dict(k='L', a=(0.64, -0.30), b=(0.46 if GUN == 'KORD' else 0.40, FRONT_Y), za=0.46, zb=0.34, lean=3),   # front chamfer
    dict(k='L', a=(0.46 if GUN == 'KORD' else 0.40, FRONT_Y), b=(0.24 if GUN == 'KORD' else 0.22, FRONT_Y), za=0.34, zb=0.34, lean=0),   # front low plate
    # gun shield on the pintle arms
    dict(k='C', a=(-0.07, SHIELD_Y), b=(0.07, SHIELD_Y), za=SHIELD_LOW_TOP, zb=SHIELD_LOW_TOP, lean=0, z0=Z0_SHIELD, shield=True),     # under the barrel
    dict(k='L', a=(0.07, SHIELD_Y), b=(0.46, SHIELD_Y + 0.10), za=0.94, zb=0.94, lean=0, z0=Z0_SHIELD, shield=True,
         wins=[(0.045, 0.37, 0.58, 0.90)]),                                                                  # plate + glass
]
# deck edge across the open front of the enclosure (carries the pintle); DShKM: on the line of the front low plates
DECK_CLOSE = ((-0.24, -0.70), (0.24, -0.70)) if GUN == 'KORD' else ((-0.22, FRONT_Y), (0.22, FRONT_Y))

_pieces = []
def _new(): return bmesh.new()
def _done(bm, part, mat=0):
    pl = bm.faces.layers.int.get('part') or bm.faces.layers.int.new('part')
    ml = bm.faces.layers.int.get('mat') or bm.faces.layers.int.new('mat')
    for f in bm.faces: f[pl] = part; f[ml] = mat
    me = bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('p', me); bpy.context.scene.collection.objects.link(o); _pieces.append(o)
def _bevel(bm, edges, off, segs=1):
    if off > 0 and edges: bmesh.ops.bevel(bm, geom=list(edges), offset=off, offset_type='OFFSET', segments=segs, profile=0.5, affect='EDGES', clamp_overlap=True)
def _hexa(bm, c):
    """box from 8 corners in the order (u0w0z0, u1w0z0, u1w1z0, u0w1z0, u0w0z1, u1w0z1, u1w1z1, u0w1z1)"""
    v = [bm.verts.new(p) for p in c]
    fs = [bm.faces.new([v[i] for i in q]) for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    bmesh.ops.recalc_face_normals(bm, faces=fs)
    return v
def _box(bm, x0, x1, y0, y1, z0, z1):
    return _hexa(bm, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)])
def _cyl(bm, r, depth, segs, mat=Matrix(), r2=None, caps=True):
    bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=depth, matrix=mat)
RY = Matrix.Rotation(math.pi / 2, 4, 'X')      # cylinder axis along Y
RX = Matrix.Rotation(math.pi / 2, 4, 'Y')      # cylinder axis along X
def _cyl_y(bm, r, y0, y1, x, z, segs, r2=None):
    _cyl(bm, r, abs(y1 - y0), segs, Matrix.Translation((x, (y0 + y1) / 2, z)) @ RY, r2)
def _rod(bm, p0, p1, r, segs):
    d = p1 - p0; rot = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    _cyl(bm, r, d.length, segs, Matrix.Translation((p0 + p1) / 2) @ rot)

class Panel:
    """plate between a and b (top view), thickness outward (away from the axis), leaning outward"""
    def __init__(s, a, b, z0, za, zb, lean):
        s.a, s.b = Vector((*a, 0)), Vector((*b, 0)); s.z0, s.za, s.zb = z0, za, zb
        d = s.b - s.a; s.L = d.length; s.d = d / s.L
        n = Vector((s.d.y, -s.d.x, 0))
        if n.dot((s.a + s.b) / 2) < 0: n = -n
        s.n = n; s.k = math.tan(math.radians(lean))
    def ztop(s, u): return s.za + (s.zb - s.za) * u / s.L
    def p(s, u, z, w=0.0):
        return s.a + s.d * u + s.n * (w + (z - s.z0) * s.k) + Vector((0, 0, z))
    def piece(s, bm, u0, u1, z0, z1, w0=0.0, w1=T_PLATE, top_follows=False):
        zt0 = s.ztop(u0) if top_follows else z1; zt1 = s.ztop(u1) if top_follows else z1
        return _hexa(bm, [s.p(u0, z0, w0), s.p(u1, z0, w0), s.p(u1, z0, w1), s.p(u0, z0, w1),
                          s.p(u0, zt0, w0), s.p(u1, zt1, w0), s.p(u1, zt1, w1), s.p(u0, zt0, w1)])
    def bolt(s, bm, u, z, segs=6, r=0.010, h=0.007, w=T_PLATE):
        rot = Matrix.Rotation(math.atan2(s.n.y, s.n.x), 4, 'Z') @ RX
        _cyl(bm, r, h, segs, Matrix.Translation(s.p(u, z, w + h / 2)) @ rot)

def plate_specs():
    """every plate as dict(P=Panel, spec) with the mirrored copies"""
    out = []
    for s in PLATES:
        for m in ((1, -1) if s['k'] == 'L' else (1,)):
            a, b = (m * s['a'][0], s['a'][1]), (m * s['b'][0], s['b'][1])
            out.append(dict(s, P=Panel(a, b, s.get('z0', Z0_ENC), s['za'], s['zb'], s['lean']), a=a, b=b))
    return out

def _outline_dist(theta):
    """distance from the axis to the inner face of the enclosure along direction theta (0 = front, + = left)"""
    ray = Vector((math.sin(theta), -math.cos(theta)))
    segs = [(s['a'], s['b']) for s in plate_specs() if not s.get('shield')] + [DECK_CLOSE]
    best = 9.0
    for a, b in segs:
        a, b = Vector(a), Vector(b); e = b - a
        den = ray.x * (-e.y) - ray.y * (-e.x)
        if abs(den) < 1e-9: continue
        t = (a.x * (-e.y) - a.y * (-e.x)) / den; u = (ray.x * a.y - ray.y * a.x) / den
        if t > 0 and -1e-6 <= u <= 1 + 1e-6: best = min(best, t)
    return best

def build_static(detail):
    rs = SEG[detail]; hi = detail <= 1
    bm = _new()
    _cyl(bm, RING_OUT, Z_STATIC - SKIRT_Z, rs, Matrix.Translation((0, 0, (Z_STATIC + SKIRT_Z) / 2)), r2=RING_OUT - 0.012, caps=False)
    a = bmesh.ops.create_circle(bm, cap_ends=False, segments=rs, radius=RING_OUT - 0.012, matrix=Matrix.Translation((0, 0, Z_STATIC)))['verts']
    b = bmesh.ops.create_circle(bm, cap_ends=False, segments=rs, radius=RING_IN, matrix=Matrix.Translation((0, 0, Z_STATIC)))['verts']
    for i in range(rs): bm.faces.new((a[i], a[(i + 1) % rs], b[(i + 1) % rs], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if hi:
        for i in range(30):
            t = 2 * math.pi * i / 30; _cyl(bm, 0.010, 0.012, 6, Matrix.Translation((math.cos(t) * (RING_OUT - 0.05), math.sin(t) * (RING_OUT - 0.05), Z_STATIC + 0.006)))
    _done(bm, 2, 0)
    # well tube + trim ring: dark (interior), own piece
    bm = _new()
    b = bmesh.ops.create_circle(bm, cap_ends=False, segments=rs, radius=RING_IN, matrix=Matrix.Translation((0, 0, Z_STATIC)))['verts']
    c = bmesh.ops.create_circle(bm, cap_ends=False, segments=rs, radius=RING_IN, matrix=Matrix.Translation((0, 0, -WELL_DEPTH)))['verts']
    for i in range(rs): bm.faces.new((b[i], b[(i + 1) % rs], c[(i + 1) % rs], c[i]))
    d = bmesh.ops.create_circle(bm, cap_ends=False, segments=rs, radius=HOLE_R + 0.05, matrix=Matrix.Translation((0, 0, -WELL_DEPTH)))['verts']
    for i in range(rs): bm.faces.new((c[i], c[(i + 1) % rs], d[(i + 1) % rs], d[i]))   # trim ring under the ceiling cut
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:   # the inner wall faces the axis
        cen = f.calc_center_median()
        if abs(cen.z + WELL_DEPTH) < 1e-4:
            if f.normal.z > 0: f.normal_flip()        # trim ring faces down into the cabin
        elif Vector((cen.x, cen.y, 0)).dot(f.normal) > 0: f.normal_flip()   # the tube faces the axis
    _done(bm, 2, 1)

def _plate(bm, s, hi, mid):
    """one plate with its windows (opening + outer frame), seam strips, top rim, bolts; returns glass pieces"""
    P = s['P']; wins = s.get('wins', []); glass = []
    zt = max(s['za'], s['zb'])
    if not wins:
        P.piece(bm, 0, P.L, P.z0, s['za'], top_follows=(s['za'] != s['zb']))
    else:
        cuts = sorted(wins)
        z0w, z1w = min(w[2] for w in cuts), max(w[3] for w in cuts)
        P.piece(bm, 0, P.L, P.z0, z0w); P.piece(bm, 0, P.L, z1w, zt)
        u = 0.0
        for (u0, u1, wz0, wz1) in cuts:
            if u0 > u: P.piece(bm, u, u0, z0w, z1w)
            u = u1
            glass.append((u0, u1, wz0, wz1))
        if u < P.L: P.piece(bm, u, P.L, z0w, z1w)
        if mid:   # bolted outer frames
            fw, ft = 0.035, 0.018
            for (u0, u1, wz0, wz1) in cuts:
                for (q0, q1, r0, r1) in ((u0 - fw, u1 + fw, wz0 - fw, wz0), (u0 - fw, u1 + fw, wz1, wz1 + fw), (u0 - fw, u0, wz0, wz1), (u1, u1 + fw, wz0, wz1)):
                    P.piece(bm, max(q0, 0), min(q1, P.L), r0, min(r1, zt), T_PLATE, T_PLATE + ft)
                if hi:
                    for uu in (u0 - fw / 2, u1 + fw / 2):
                        for zz in (wz0 - fw / 2, wz1 + fw / 2, (wz0 + wz1) / 2): P.bolt(bm, uu, zz, w=T_PLATE + ft)
    if mid:
        for us in s.get('seams', []):   # strip over the joint of two plates
            P.piece(bm, us - 0.03, us + 0.03, P.z0 + 0.01, zt - 0.04, T_PLATE, T_PLATE + 0.012)
            if hi:
                for zz in (P.z0 + 0.08, P.z0 + 0.22, zt - 0.10): P.bolt(bm, us, zz, w=T_PLATE + 0.012)
        if s.get('rim'):                # top rim: thick capping strip, proud on both faces
            P.piece(bm, 0, P.L, zt - 0.035, zt + 0.004, -0.012, T_PLATE + 0.025)
    if hi:
        n = max(2, int(P.L / 0.16))
        for t in range(1, n): P.bolt(bm, P.L * t / n, P.z0 + 0.04)
        if s.get('rim'):
            for t in range(1, n): P.bolt(bm, P.L * t / n, zt - 0.06)
    return glass

def build_turret(detail):
    rs = SEG[detail]; hi = detail <= 1; mid = detail <= 2
    # rotating race + inner wall + deck (race -> enclosure inner line)
    bm = _new()
    _cyl(bm, RACE_OUT, Z_RACE - Z_STATIC, rs, Matrix.Translation((0, 0, (Z_STATIC + Z_RACE) / 2)), caps=False)
    n = rs * 2
    inner_b = [bm.verts.new((math.sin(2 * math.pi * i / n) * RING_IN, -math.cos(2 * math.pi * i / n) * RING_IN, Z_RACE)) for i in range(n)]
    inner_t = [bm.verts.new((v.co.x, v.co.y, Z_DECK)) for v in inner_b]
    inner_s = [bm.verts.new((v.co.x, v.co.y, Z_STATIC)) for v in inner_b]
    outer_t, outer_b = [], []
    for i in range(n):
        th = 2 * math.pi * i / n; r = _outline_dist(th) + 0.004
        outer_t.append(bm.verts.new((math.sin(th) * r, -math.cos(th) * r, Z_DECK)))
        outer_b.append(bm.verts.new((math.sin(th) * r, -math.cos(th) * r, Z_RACE)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((inner_t[i], outer_t[i], outer_t[j], inner_t[j]))
        bm.faces.new((inner_b[j], outer_b[j], outer_b[i], inner_b[i]))
        bm.faces.new((outer_b[i], outer_b[j], outer_t[j], outer_t[i]))
        bm.faces.new((inner_t[i], inner_t[j], inner_s[j], inner_s[i]))     # hatch edge down to the static race
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    _done(bm, 0, 0)
    # plates
    specs = plate_specs()
    for s in specs:
        bm = _new(); gl = _plate(bm, s, hi, mid); _done(bm, 0, 0)
        if gl:   # armoured glass: in the opening, 2 cm thick
            bm = _new()
            for (u0, u1, wz0, wz1) in gl: s['P'].piece(bm, u0 - 0.004, u1 + 0.004, wz0 - 0.004, wz1 + 0.004, 0.0, 0.02)
            _done(bm, 0, 4)
    # corner rods along the joints of the enclosure plates (follow the lean), shield frame + arms
    bm = _new(); enc = [s for s in specs if not s.get('shield')]
    for s in enc:
        for t in enc:
            if s is t or (Vector(s['b']) - Vector(t['a'])).length > 1e-6: continue
            Ps, Pt = s['P'], t['P']; ztop = min(Ps.ztop(Ps.L), Pt.ztop(0))
            p0 = (Ps.p(Ps.L, Ps.z0, T_PLATE / 2) + Pt.p(0, Pt.z0, T_PLATE / 2)) / 2
            p1 = (Ps.p(Ps.L, ztop, T_PLATE / 2) + Pt.p(0, ztop, T_PLATE / 2)) / 2
            _rod(bm, p0, p1, 0.02, 8 if mid else 5)
    sy = SHIELD_Y
    for sx in (-1, 1):
        _box(bm, sx * 0.05, sx * 0.085, sy, sy + 0.035, SHIELD_LOW_TOP - 0.02, FRAME_TOP)                  # goal-post uprights
        _box(bm, sx * 0.12, sx * 0.15, sy + 0.035, PINTLE_Y + 0.02, ARM_Z, ARM_Z + 0.035)            # arms to the pintle (under the ammo box)
    _box(bm, -0.085, 0.085, sy, sy + 0.035, FRAME_TOP - 0.035, FRAME_TOP)                   # cross bar
    if mid:
        for sx in (-1, 1): _box(bm, sx * 0.05, sx * 0.20, sy + 0.035, sy + 0.06, ARM_Z, ARM_Z + 0.035)   # arm feet on the shield
    _box(bm, -0.15, 0.15, PINTLE_Y - 0.02, PINTLE_Y + 0.02, ARM_Z, ARM_Z + 0.035)                    # arm cross bar through the post
    _done(bm, 0, 0)
    # pintle in front of the hatch ring: base plate, post, yoke (narrow: the RHS box hangs right of the receiver),
    # yoke arms back to the trunnion, brace
    T = TRUNNION; py = PINTLE_Y; bm = _new()
    if RHS_HEAD:   # DShKM: plain post up into the RHS tripod head (merged on otocvez), no own yoke
        top = rhs(RHS_HEAD).z + 0.01; px = rhs(RHS_HEAD).x
        _cyl(bm, 0.06, 0.02, rs // 2, Matrix.Translation((px, py, Z_DECK + 0.01)))
        _cyl(bm, 0.04, top - Z_DECK, rs // 2, Matrix.Translation((px, py, (Z_DECK + top) / 2)))
        if mid:
            _cyl(bm, 0.05, 0.03, rs // 2, Matrix.Translation((px, py, top - 0.04)))            # clamp collar under the head
            _box(bm, -0.015, 0.015, py + 0.04, py + 0.16, Z_DECK, Z_DECK + 0.03)            # rib to the deck (rear)
    else:
        _cyl(bm, 0.075, 0.02, rs // 2, Matrix.Translation((0, py, Z_DECK + 0.01)))
        _cyl(bm, 0.045, T.z - 0.12 - Z_DECK, rs // 2, Matrix.Translation((0, py, (Z_DECK + T.z - 0.12) / 2)))
        _box(bm, -0.10, 0.10, py - 0.04, py + 0.04, T.z - 0.14, T.z - 0.10)                   # yoke base
        for sx in (-1, 1):
            _box(bm, sx * 0.068, sx * 0.088, py - 0.03, T.y + 0.035, T.z - 0.12, T.z - 0.09)    # arms back to the trunnion
            _box(bm, sx * 0.068, sx * 0.088, T.y - 0.035, T.y + 0.035, T.z - 0.09, T.z + 0.035) # cheeks
        if mid:
            _box(bm, -0.02, 0.02, py - 0.02, py + 0.12, Z_DECK, Z_DECK + 0.03)
    _done(bm, 0, 0)
    # hatch ring: raised collar with bolts around the opening
    bm = _new(); r0, r1, zt = RING_IN, RING_IN + 0.04, Z_DECK + 0.035
    _cyl(bm, r1, zt - Z_DECK, rs, Matrix.Translation((0, 0, (Z_DECK + zt) / 2)), r2=r1 - 0.008, caps=False)
    a = bmesh.ops.create_circle(bm, cap_ends=False, segments=rs, radius=r1 - 0.008, matrix=Matrix.Translation((0, 0, zt)))['verts']
    b = bmesh.ops.create_circle(bm, cap_ends=False, segments=rs, radius=r0, matrix=Matrix.Translation((0, 0, zt)))['verts']
    c = bmesh.ops.create_circle(bm, cap_ends=False, segments=rs, radius=r0, matrix=Matrix.Translation((0, 0, Z_DECK - 0.002)))['verts']
    for i in range(rs):
        j = (i + 1) % rs; bm.faces.new((a[i], a[j], b[j], b[i])); bm.faces.new((b[i], b[j], c[j], c[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        cen = f.calc_center_median(); rr = Vector((cen.x, cen.y, 0))
        if rr.length < r0 + 0.002 and rr.dot(f.normal) > 0: f.normal_flip()
        elif rr.length > r0 + 0.002 and abs(f.normal.z) < 0.5 and rr.dot(f.normal) < 0: f.normal_flip()
    if hi:
        for i in range(16): t = 2 * math.pi * (i + 0.5) / 16; _cyl(bm, 0.009, 0.01, 6, Matrix.Translation((math.cos(t) * (r0 + 0.02), math.sin(t) * (r0 + 0.02), zt + 0.005)))
    _done(bm, 0, 0)
    # hatch lid (the K4386 round lid, r 0.29, 8 bolts) opened back past vertical behind the gunner, hinge on the ring
    if mid:
        bm = _new(); lr, lt = 0.29, 0.03
        tilt = Matrix.Rotation(math.radians(-14), 4, 'X')                                   # top leans back (+Y)
        hinge = Vector((0, RING_IN + 0.03, zt))
        place = lambda m: Matrix.Translation(hinge) @ tilt @ m
        _cyl(bm, lr, lt, rs, place(Matrix.Translation((0, lt / 2, lr + 0.01)) @ RY))
        _cyl(bm, lr - 0.03, 0.012, rs, place(Matrix.Translation((0, lt + 0.006, lr + 0.01)) @ RY))   # raised centre (outer face, rear)
        _box(bm, -0.12, 0.12, RING_IN + 0.005, RING_IN + 0.05, zt - 0.005, zt + 0.03)        # hinge block on the ring
        for sx in (-1, 1): _cyl(bm, 0.02, 0.05, 10, Matrix.Translation((sx * 0.09, RING_IN + 0.03, zt + 0.01)) @ RX)
        if hi:
            for i in range(8):
                t = 2 * math.pi * i / 8; _cyl(bm, 0.012, 0.01, 6, place(Matrix.Translation((math.cos(t) * (lr - 0.045), lt + 0.016, lr + 0.01 + math.sin(t) * (lr - 0.045))) @ RY))
            _hexa(bm, [place(Matrix.Translation((x, y, z))).to_translation() for (x, y, z) in ((-0.06, -0.02, lr - 0.01), (0.06, -0.02, lr - 0.01), (0.06, 0.0, lr - 0.01), (-0.06, 0.0, lr - 0.01),
                                                                                  (-0.06, -0.02, lr + 0.03), (0.06, -0.02, lr + 0.03), (0.06, 0.0, lr + 0.03), (-0.06, 0.0, lr + 0.03))])   # handle (front face)
        _done(bm, 0, 0)
    # gunner's platform (turret basket floor) under the RHS gunner's feet (v6: centred under the stance, not the ring:
    # the pose has one foot forward and one back around GUNNER_LOCAL), hung from the ring on three rods
    if mid:
        bm = _new(); pr = PLAT_R; pc = Vector((PLAT_DX, GUNNER_LOCAL[1] + PLAT_DY, 0))
        _cyl(bm, pr, 0.025, rs, Matrix.Translation(pc + Vector((0, 0, PLAT_Z - 0.0125))))
        _cyl(bm, pr + 0.01, 0.03, rs, Matrix.Translation(pc + Vector((0, 0, PLAT_Z - 0.015))), caps=False)   # rim
        for k in range(3):
            t = math.pi / 2 + 2 * math.pi * k / 3; d = Vector((math.cos(t), math.sin(t), 0))
            top = d * (RING_IN - 0.03) + Vector((0, 0, -WELL_DEPTH)); bot = pc + d * (pr - 0.04) + Vector((0, 0, PLAT_Z))
            _rod(bm, top, bot, 0.015, 8)
        _done(bm, 0, 1)

# Kord 6P49 v2 (after the in-game look 2026-11-13, reference: RHS KORD_6u16sp): stepped barrel with gas tube and gas
# block, fork front sight, slotted rectangular muzzle brake, ribbed feed cover, rear sight block with knurled drums,
# rear plate with carry loop, spade grips; 150-round box with stamped ribs and a canvas handle on the RIGHT side,
# belt of cartridges into the right side of the receiver.
def rhs_box(a, b):
    """RHS bounding box corners -> turret-local (x0, x1, y0, y1, z0, z1)"""
    p, q = rhs(a), rhs(b); return (min(p.x, q.x), max(p.x, q.x), min(p.y, q.y), max(p.y, q.y), min(p.z, q.z), max(p.z, q.z))
if GUN == 'DSHKM':   # 50-round box on the LEFT of the receiver (DShKM_mg 'magazine'), receiver + cradle, barrel
    AMMO_BOX = rhs_box((0.075, 1.179, 0.144), (0.337, 1.437, 0.284))
    RECEIVER_BOX = rhs_box((-0.075, 1.11, -0.20), (0.085, 1.40, 0.656))
    BARREL = (rhs((0, 0, -0.20)).y, MUZZLE_Y, 0.04)       # y0, y1, r (cooling fins + muzzle brake)
    HEAD_BOX = rhs_box((-0.115, 1.026, -0.166), (0.115, 1.236, 0.136))
else:
    AMMO_BOX = ((-0.39, -0.10, 0.14 - 0.006 + TRUNNION.y + RHS_SHIFT, 0.31 - 0.006 + TRUNNION.y + RHS_SHIFT, 1.06 - 1.292 + TRUNNION.z, 1.29 - 1.292 + TRUNNION.z)
                if RHS_GUN else (-0.315, -0.155, -0.46, -0.16, BORE_Z - 0.245, BORE_Z - 0.01))   # x0, x1, y0, y1, z0, z1 (turret-local)
    RECEIVER_BOX = (-0.06, 0.06, -0.66, -0.03, BORE_Z - 0.13, BORE_Z + 0.09) if RHS_GUN else (-0.053, 0.053, -0.66, -0.02, BORE_Z - 0.155, BORE_Z + 0.06)
    BARREL = (-0.66, MUZZLE_Y, 0.038)
    HEAD_BOX = None

def _knurl(bm, c, r, w, segs, axis='x'):
    """knurled drum: cylinder + thin ridges"""
    rot = RX if axis == 'x' else RY
    _cyl(bm, r, w, segs, Matrix.Translation(c) @ rot)

def build_gun(detail):
    if RHS_GUN and RHS_HEAD:   # DShKM: the gun part is RHS only (cradle included); a tiny hidden stub keeps the part
        bm = _new(); _box(bm, -0.01, 0.01, TRUNNION.y - 0.01, TRUNNION.y + 0.01, TRUNNION.z - 0.01, TRUNNION.z + 0.01)
        _done(bm, 1, 1)
        return
    if RHS_GUN:   # trunnion pins between the yoke and the RHS receiver
        bm = _new()
        for sx in (-1, 1): _cyl(bm, 0.022, 0.03, SEG[detail] // 2 + 4, Matrix.Translation((sx * 0.063, TRUNNION.y, TRUNNION.z)) @ RX)
        _done(bm, 1, 1)
        return
    build_gun_own(detail)

def build_gun_own(detail):
    gs = SEG[detail] // 2 + 4; hi = detail <= 1; mid = detail <= 2
    T = TRUNNION; zb = BORE_Z; M0 = MUZZLE_Y
    # ---- receiver
    bm = _new(); _box(bm, -0.048, 0.048, -0.66, -0.15, zb - 0.10, zb + 0.03)
    _bevel(bm, [e for e in bm.edges if e.calc_length() > 0.09], 0.006 if mid else 0)
    _done(bm, 1, 1)
    bm = _new()
    _box(bm, -0.052, 0.052, -0.165, -0.14, zb - 0.11, zb + 0.04)                        # rear plate
    _box(bm, -0.051, 0.051, -0.66, -0.40, zb + 0.03, zb + 0.062)                        # feed cover
    if mid:
        for sx in (-1, 1):                                                              # side rails
            for z in (zb - 0.065, zb - 0.025): _box(bm, sx * 0.048, sx * 0.054, -0.62, -0.20, z, z + 0.012)
        for k in range(5): y = -0.63 + k * 0.05; _box(bm, -0.053, 0.053, y, y + 0.012, zb + 0.062, zb + 0.07)   # cover ribs
        # rear sight block with V notch and windage drums
        _box(bm, -0.03, 0.03, -0.37, -0.31, zb + 0.03, zb + 0.085)
        for sx in (-1, 1): _box(bm, sx * 0.006, sx * 0.022, -0.34, -0.33, zb + 0.085, zb + 0.11)
        for sx in (-1, 1): _knurl(bm, Vector((sx * 0.042, -0.34, zb + 0.07)), 0.022, 0.018, 14 if hi else 8)
        # carry loop on the rear plate
        for sx in (-1, 1): _box(bm, sx * 0.022, sx * 0.03, -0.16, -0.145, zb + 0.04, zb + 0.075)
        _box(bm, -0.03, 0.03, -0.16, -0.145, zb + 0.068, zb + 0.08)
        # charging handle (left side) and feed tray mouth (right side)
        _box(bm, 0.048, 0.06, -0.58, -0.42, zb - 0.055, zb - 0.035)
        _box(bm, 0.06, 0.09, -0.47, -0.45, zb - 0.06, zb - 0.03)
        _box(bm, -0.075, -0.048, -0.46, -0.34, zb - 0.02, zb + 0.03)
    # spade grips frame behind the rear plate
    _box(bm, -0.012, 0.012, -0.14, -0.06, zb - 0.075, zb - 0.045)
    _box(bm, -0.09, 0.09, -0.08, -0.055, zb - 0.075, zb - 0.045)
    _done(bm, 1, 1)
    bm = _new()   # rubberised spade grips + thumb trigger
    for sx in (-1, 1): _cyl(bm, 0.019, 0.14, 12 if mid else 6, Matrix.Translation((sx * 0.08, -0.068, zb - 0.06)))
    if mid: _box(bm, -0.018, 0.018, -0.07, -0.05, zb - 0.045, zb - 0.005)
    _done(bm, 1, 1)
    # ---- barrel: thick breech section, step, barrel, gas tube + block, fork front sight, folding handle
    bm = _new()
    _cyl_y(bm, 0.034, -0.66, -0.72, 0, zb, gs)
    _cyl_y(bm, 0.030, -0.72, -0.86, 0, zb, gs)
    _cyl_y(bm, 0.022, -0.86, M0 + 0.10, 0, zb, gs, r2=0.020)
    if mid:
        _cyl_y(bm, 0.012, -0.66, -1.12, 0, zb - 0.044, gs // 2)                          # gas tube
        _box(bm, -0.022, 0.022, -1.16, -1.10, zb - 0.062, zb + 0.004)                    # gas block
        _cyl_y(bm, 0.026, -1.17, -1.10, 0, zb, gs)                                     # gas block clamp
        fs = M0 + 0.30                                                                   # front sight on a fork
        _cyl_y(bm, 0.027, fs - 0.02, fs + 0.02, 0, zb, gs)
        _box(bm, -0.022, 0.022, fs - 0.015, fs + 0.015, zb, zb + 0.03)
        for sx in (-1, 1): _box(bm, sx * 0.012, sx * 0.022, fs - 0.01, fs + 0.01, zb + 0.03, zb + 0.095)
        _box(bm, -0.003, 0.003, fs - 0.005, fs + 0.005, zb + 0.03, zb + 0.085)
        _cyl_y(bm, 0.03, -0.90, -0.94, 0, zb, gs)                                      # handle clamp
        _box(bm, -0.05, -0.03, -0.93, -0.91, zb - 0.01, zb + 0.01)                     # folded handle: hinge
        _box(bm, -0.06, -0.045, -1.08, -0.90, zb - 0.012, zb + 0.012)                  # folded handle bar
    _done(bm, 1, 1)
    # ---- slotted rectangular muzzle brake
    bm = _new()
    _cyl_y(bm, 0.024, M0 + 0.10, M0, 0, zb, gs)
    n = 4 if mid else 1
    for k in range(n):
        y0 = M0 + k * 0.026 if mid else M0
        _box(bm, -0.034, 0.034, y0, y0 + (0.016 if mid else 0.10), zb - 0.026, zb + 0.026)
    if mid: _box(bm, -0.034, 0.034, M0 + 0.088, M0 + 0.10, zb - 0.02, zb + 0.02)
    _done(bm, 1, 1)
    # ---- cradle: side plates, bottom, trunnion
    bm = _new()
    for sx in (-1, 1): _box(bm, sx * 0.05, sx * 0.062, -0.62, -0.30, zb - 0.155, zb - 0.06)
    _box(bm, -0.062, 0.062, -0.62, -0.30, zb - 0.16, zb - 0.145)
    _cyl(bm, 0.032, 0.22, gs, Matrix.Translation(T) @ RX)
    _box(bm, -0.04, 0.04, T.y - 0.04, T.y + 0.04, T.z, zb - 0.145)
    bx0, bx1, by0, by1, bz0, bz1 = AMMO_BOX
    _box(bm, bx1, -0.062, -0.40, -0.33, zb - 0.16, zb - 0.135)                         # box bracket
    _box(bm, bx0 + 0.02, bx1 - 0.02, by0 + 0.02, by1 - 0.02, bz0 - 0.012, bz0)          # box tray
    _done(bm, 1, 1)
    # ---- ammo box: rounded body, stamped ribs, lid with rim, latch, canvas handle
    bm = _new(); _box(bm, bx0, bx1, by0, by1, bz0, bz1)
    _bevel(bm, [e for e in bm.edges], 0.014 if mid else 0, 3 if hi else 1)
    _done(bm, 1, 2)
    if mid:
        bm = _new()
        for z in (bz0 + 0.05, bz0 + 0.11, bz0 + 0.17):                                  # ribs on both long sides
            for x0, x1 in ((bx0 - 0.005, bx0 + 0.002), (bx1 - 0.002, bx1 + 0.005)):
                _box(bm, x0, x1, by0 + 0.035, by1 - 0.035, z - 0.009, z + 0.009)
        _box(bm, bx0 + 0.006, bx1 - 0.006, by0 + 0.006, by1 - 0.006, bz1, bz1 + 0.012)    # lid
        _box(bm, bx0 - 0.003, bx1 + 0.003, by0 - 0.003, by1 + 0.003, bz1 - 0.02, bz1 - 0.008)   # lid rim
        for y in (by0 + 0.04, by1 - 0.04):                                              # latches
            _box(bm, bx0 - 0.012, bx0, y - 0.018, y + 0.018, bz1 - 0.06, bz1 + 0.005)
        for y in (by0 + 0.07, by1 - 0.07): _box(bm, (bx0 + bx1) / 2 - 0.012, (bx0 + bx1) / 2 + 0.012, y - 0.01, y + 0.01, bz1 + 0.012, bz1 + 0.03)
        _done(bm, 1, 2)
        bm = _new()   # canvas handle arc
        cx = (bx0 + bx1) / 2; pts = [(by0 + 0.07, 0.03), (by0 + 0.11, 0.055), ((by0 + by1) / 2, 0.062), (by1 - 0.11, 0.055), (by1 - 0.07, 0.03)]
        for (ya, za), (yb, zbb) in zip(pts, pts[1:]):
            a, b = Vector((cx, ya, bz1 + za)), Vector((cx, yb, bz1 + zbb))
            _hexa(bm, [a + Vector((-0.012, 0, -0.003)), b + Vector((-0.012, 0, -0.003)), b + Vector((0.012, 0, -0.003)), a + Vector((0.012, 0, -0.003)),
                       a + Vector((-0.012, 0, 0.003)), b + Vector((-0.012, 0, 0.003)), b + Vector((0.012, 0, 0.003)), a + Vector((0.012, 0, 0.003))])
        _done(bm, 1, 3)   # brass/khaki class: canvas reads close enough
    # ---- belt: feed chute + cartridges (cases brass, bullets steel) climbing from the box to the receiver
    bm = _new(); _box(bm, bx1 - 0.01, -0.075, -0.46, -0.34, bz1 - 0.01, bz1 + 0.004); _done(bm, 1, 1)
    if mid:
        bm = _new(); bt = _new()
        steps = 5
        for k in range(steps):
            t = k / (steps - 1); x = bx1 + 0.005 + (-0.08 - bx1 - 0.005) * t; z = bz1 + 0.018 + (zb + 0.006 - bz1 - 0.018) * t
            _cyl_y(bm, 0.0105, -0.355, -0.455, x, z, 8 if hi else 6)                    # case (rear at -0.355)
            _cyl_y(bt, 0.0075, -0.455, -0.495, x, z, 8 if hi else 6, r2=0.003)          # bullet
        _done(bm, 1, 3); _done(bt, 1, 1)

def build(detail=0, origin=TURRET_ORIGIN, elevation_deg=0.0, rotation_deg=0.0):
    """returns {'static', 'turret', 'gun'} objects (joined per part, face attributes part/mat kept)"""
    global _pieces; _pieces = []
    build_static(detail); build_turret(detail); build_gun(detail)
    out = {}
    groups = {p: [o for o in _pieces if o.data.attributes['part'].data[0].value == p] for p in (0, 1, 2)}
    for part, name in ((2, 'static'), (0, 'turret'), (1, 'gun')):
        objs = groups[part]
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.name = name; out[name] = o
    T = TRUNNION
    out['gun'].matrix_world = Matrix.Translation(T) @ Matrix.Rotation(math.radians(-elevation_deg), 4, 'X') @ Matrix.Translation(-T)
    rot = Matrix.Rotation(math.radians(rotation_deg), 4, 'Z')
    for k in ('turret', 'gun'): out[k].matrix_world = rot @ out[k].matrix_world
    for o in out.values(): o.matrix_world = Matrix.Translation(origin) @ o.matrix_world
    return out
