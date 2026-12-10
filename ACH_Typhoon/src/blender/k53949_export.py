# KamAZ-53949 "Typhoon-K": FBX (Downloads/kamaz-typhoon-k) -> JSON of every mesh the MLOD needs, in MLOD coordinates.
#   FBX after import: front = -Y, left = +X, up = +Z, normalized to 2 units long.
#   MLOD (like the K4386): front = -Z, left = +X, up = +Y, ground at y = 0  ->  mlod = (x, z, y) of the scaled/shifted FBX.
#   Uniform scale to 6.374 m long (user's decision), x/y centred on the bounding box, wheel bottoms on the ground.
# Output (consumed by tools/k53949_build.js):
#   xf        {S, cx, cy, z0}: mlod = ((x*S-cx), (z*S-z0), (y*S-cy)) of FBX coords
#   lods[]    {res, parts{name: mesh}}  mesh = {p:[x,y,z..], f:[[i..]..], n:[corner normals], uv:[corner uv], g:[group per face]}
#   hulls     {geo:[mesh], physx:[mesh]} closed convex pieces (triangles)
#   seats[]   {origin, back}  proxy origin (MLOD) and unit direction toward the backrest
#   points    named MLOD points from raycasts (headlights, reverse lights, ...)
#   wheels[]  {name, c, r, w}
# usage: blender -b --factory-startup -P k53949_export.py -- <fbx> <out.json>
import bpy, bmesh, sys, json, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index('--') + 1:]
FBX, OUT = argv[:2]
LENGTH = 6.374

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=FBX)
O = {o.name: o for o in bpy.context.scene.objects if o.type == 'MESH'}
for o in O.values():
    o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
allv = [v.co for o in O.values() for v in o.data.vertices]
fy0, fy1 = min(v.y for v in allv), max(v.y for v in allv)
S = LENGTH / (fy1 - fy0)
wv = [v.co for v in O['model_0'].data.vertices]
fx0, fx1 = min(v.x for v in wv), max(v.x for v in wv)  # x centred on the wheel track (mirrors/snorkel are asymmetric)
z0 = min(v.co.z for v in O['model_0'].data.vertices) * S
cx, cy = (fx0 + fx1) / 2 * S, (fy0 + fy1) / 2 * S
print('scale %.4f  centre (%.4f %.4f) ground %.4f' % (S, cx, cy, z0))
M = Matrix.Translation((-cx, -cy, -z0)) @ Matrix.Scale(S, 4)
for o in O.values(): o.data.transform(M)
# Normals: the FBX custom normals are smoothed over hard edges (10 % of the corners lean 15-30 deg off their face), which
# shows in game as dark/light wedges on flat panels. Recompute them: smooth, split at 35 deg (v2, 2026-11-13).
for o in O.values():
    if o.data.has_custom_normals:
        with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o], selected_editable_objects=[o]):
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
    o.data.shade_smooth()
    o.data.set_sharp_from_angle(angle=math.radians(35))
    print('normals', o.name, 'custom', o.data.has_custom_normals, 'sharp', sum(1 for e in o.data.edges if e.use_edge_sharp))


def fbx(x, y, z):  # FBX normalized coords -> scaled Blender coords
    return M @ Vector((x, y, z))


def mlod(v): return [round(v.x, 5), round(v.z, 5), round(v.y, 5)]


def bvh(objs):
    bm = bmesh.new()
    for o in objs: bm.from_mesh(o.data)
    return BVHTree.FromBMesh(bm)


# ---- split the wheels mesh into 4 wheels (left = +X, front = -Y) ----
def split(src, name, keep):
    me = src.data.copy(); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.calc_center_median())], context='FACES')
    bm.to_mesh(me); bm.free(); return ob


W = {}
for side, sx in (('1', 1), ('2', -1)):
    for axle, sy in (('1', -1), ('2', 1)):
        n = 'wheel_%s_%s' % (side, axle)
        W[n] = split(O['model_0'], n, lambda c, sx=sx, sy=sy: c.x * sx > 0 and c.y * sy > 0)
wheels = []
for n, o in W.items():
    vs = [v.co for v in o.data.vertices]
    mn = Vector([min(v[i] for v in vs) for i in range(3)]); mx = Vector([max(v[i] for v in vs) for i in range(3)])
    c = (mn + mx) / 2
    wheels.append(dict(name=n, c=mlod(c), r=round((mx.z - mn.z) / 2, 4), w=round(mx.x - mn.x, 4),
                       inner=round(min(abs(mn.x), abs(mx.x)), 4), outer=round(max(abs(mn.x), abs(mx.x)), 4)))
    print('wheel', n, 'centre', mlod(c), 'r %.3f w %.3f' % ((mx.z - mn.z) / 2, mx.x - mn.x))

body, chassis, glass = O['model_1'], O['model_2'], O['model_3']
TB, TC = bvh([body]), bvh([chassis])

# ---- glass groups ----
def glass_group(c):  # c: scaled coords; classify on FBX normalized coords
    p = M.inverted() @ c
    if p.y < -0.28 and abs(p.x) < 0.36: return 'glass1'                      # windscreen
    if abs(p.x) > 0.37 and p.y < -0.05: return 'glass2' if p.x > 0 else 'glass3'  # front doors
    if abs(p.x) > 0.37 and p.y < 0.3: return 'glass4' if p.x > 0 else 'glass5'   # middle windows
    return 'glass6'                                                          # rear side + rear door


# ---- interior (removed from the far LODs) ----
def interior(c):
    p = M.inverted() @ c
    return abs(p.x) < 0.355 and -0.33 < p.y < 0.745 and 0.15 < p.z < 0.62


def mesh_of(obj, ratio=1.0, drop=None, small=0):
    me = obj.data
    if ratio < 1.0 or drop or small:
        bm = bmesh.new(); bm.from_mesh(me)
        if drop:
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if drop(f.calc_center_median())], context='FACES')
        if small:  # drop tiny islands (tyre lugs) by vertex count
            bm.verts.ensure_lookup_table(); seen = set(); kill = []
            for v in bm.verts:
                if v.index in seen: continue
                st = [v]; comp = []; seen.add(v.index)
                while st:
                    x = st.pop(); comp.append(x)
                    for e in x.link_edges:
                        w = e.other_vert(x)
                        if w.index not in seen: seen.add(w.index); st.append(w)
                if len(comp) < small: kill += comp
            bmesh.ops.delete(bm, geom=kill, context='VERTS')
        me = bpy.data.meshes.new('tmp'); bm.to_mesh(me); bm.free()
        if ratio < 1.0:
            ob = bpy.data.objects.new('tmp', me); bpy.context.scene.collection.objects.link(ob)
            md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = ratio; md.use_collapse_triangulate = False
            dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg)
            me = bpy.data.meshes.new_from_object(ev)
    bm = bmesh.new(); bm.from_mesh(me)
    big = [f for f in bm.faces if len(f.verts) > 4]
    if big: bmesh.ops.triangulate(bm, faces=big)
    # v3: Binarize recomputes vertex normals from the points shared by faces (our MLOD normals are not used), so hard
    # edges must not share points: split them (> 35 deg) -> flat panels stay flat in game (v1/v2: dark/mirror wedges)
    hard = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(35)]
    if hard: bmesh.ops.split_edges(bm, edges=hard)
    bm.faces.ensure_lookup_table()
    tmp = bpy.data.meshes.new('t2'); bm.to_mesh(tmp); bm.free()
    uvl = tmp.uv_layers.active.data if tmp.uv_layers.active else None
    cn = tmp.corner_normals
    P = [c for v in tmp.vertices for c in mlod(v.co)]
    F, N, U, G = [], [], [], []
    for poly in tmp.polygons:
        if poly.area < 1e-10: continue
        F.append(list(poly.vertices))
        for li in poly.loop_indices:
            nn = cn[li].vector; N += [round(nn.x, 4), round(nn.z, 4), round(nn.y, 4)]
            if uvl: u = uvl[li].uv; U += [round(u.x, 5), round(1 - u.y, 5)]
            else: U += [0, 0]
        if obj is glass: G.append(glass_group(poly.center))
    return dict(p=P, f=F, n=N, uv=U, g=G)


LODS = [  # res, ratio, drop interior, small-island threshold for wheels
    (0, 1.0, False, 0), (1, 0.5, False, 0), (2, 0.25, False, 0), (3, 0.1, True, -1), (4, 0.04, True, -1)]  # -1: wheels are cylinders made by k53949_build.js
lods = []
for res, ratio, dropi, small in LODS:
    parts = {}
    parts['body'] = mesh_of(body, ratio)
    parts['chassis'] = mesh_of(chassis, ratio, drop=interior if dropi else None)
    parts['glass'] = mesh_of(glass, 1.0)
    if small >= 0:
        for n, o in W.items(): parts[n] = mesh_of(o, ratio)
    print('res', res, {k: len(v['f']) for k, v in parts.items()})
    lods.append(dict(res=res, parts=parts))

# ---- convex hull pieces (Geometry / Fire / View / Shadow and PhysX) ----
SLABS = [-1.0, -0.62, -0.36, 0.05, 0.42, 0.80, 1.0]


def hull(points, flat=False):
    bm = bmesh.new()
    for p in points: bm.verts.new(p)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0005)  # v10: clamped points coincide -> sliver faces
    r = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    kill = list({g for g in r['geom_interior'] + r['geom_unused'] if isinstance(g, bmesh.types.BMVert)})
    if kill: bmesh.ops.delete(bm, geom=kill, context='VERTS')
    bmesh.ops.dissolve_degenerate(bm, dist=0.0005, edges=bm.edges[:])  # zero-area slivers get mis-oriented in the build
    if flat:  # v15 clipped cells: cut points lie ON hull edges -> zero-area triangles; merge coplanar faces, drop them
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.3), verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.verts.index_update(); bm.normal_update()
    out = dict(p=[c for v in bm.verts for c in mlod(v.co)], f=[[v.index for v in f.verts] for f in bm.faces])
    bm.free(); return out


def pieces(zcut, margin=0.04):
    res = []
    src = [v.co.copy() for o in (body, chassis) for v in o.data.vertices]
    Mi = M.inverted()
    loc = [(c, Mi @ c) for c in src]
    for a, b in zip(SLABS[:-1], SLABS[1:]):
        pts = [c for c, p in loc if a - margin <= p.y <= b + margin and p.z >= zcut and abs(p.x) <= 0.44]
        if len(pts) >= 8: res.append(hull(pts))
    return res


hulls = dict(geo=pieces(-0.085), physx=pieces(-0.022))


# ---- shadow volume (v5, 2026-11-14) ----
# The game uses the shadow VOLUME for this vehicle (Geometry prefershadowvolume=1, like the K4386). v1-v4 used the
# collision hulls: their tops are spanned by the lifting eyes / rails / snorkel above the roof and their faces lie ON the
# hood and the walls -> the vehicle shadowed itself (dark/light straight-edged patches on roof and sides, light bands at
# the slab joints). Here: per slab only points under the roof (70th percentile of downward rays) and inside the walls
# (rays from the sides), convex hull, then every face moved 5 cm inward -> the volume lies under the visible surface.
def inset_points(points, d):  # convex hull, every face moved d inward -> points
    bm = bmesh.new()
    for p in points: bm.verts.new(p)
    r = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    kill = list({g for g in r['geom_interior'] + r['geom_unused'] if isinstance(g, bmesh.types.BMVert)})
    if kill: bmesh.ops.delete(bm, geom=kill, context='VERTS')
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.normal_update()
    new = []
    for v in bm.verts:
        n = v.normal; mind = min(f.normal.dot(n) for f in v.link_faces)
        new.append(v.co - n * (d / max(mind, 0.4)))
    bm.free()
    return new


def hull_inset(points, d):
    return hull(inset_points(points, d))  # hull of the moved points: stays convex (tiny faces could fold when moved one by one)


def hull_ve(points):  # convex hull in Blender coords -> (vertices, edges)
    bm = bmesh.new()
    for p in points: bm.verts.new(p)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0005)
    r = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    kill = list({g for g in r['geom_interior'] + r['geom_unused'] if isinstance(g, bmesh.types.BMVert)})
    if kill: bmesh.ops.delete(bm, geom=kill, context='VERTS')
    bm.verts.index_update()
    V = [v.co.copy() for v in bm.verts]; E = [(e.verts[0].index, e.verts[1].index) for e in bm.edges]
    bm.free(); return V, E


def clip_convex(points, planes):  # convex solid ∩ half-spaces n·p <= d (exact: re-hull after every plane)
    for n, d in planes:
        if len(points) < 4: return None
        V, E = hull_ve(points)
        keep = [v for v in V if n.dot(v) <= d]
        for i, j in E:
            da, db = n.dot(V[i]) - d, n.dot(V[j]) - d
            if da * db < 0: keep.append(V[i] + (V[j] - V[i]) * (da / (da - db)))
        points = []  # cut points next to old vertices -> needle triangles that the build mis-orients: merge within 5 mm
        for p in keep:
            if all((p - q).length > 0.005 for q in points): points.append(p)
    if len(points) < 4: return None
    ext = [max(p[k] for p in points) - min(p[k] for p in points) for k in range(3)]
    return points if min(ext) > 0.02 else None


# v15 (2026-11-17): the ends of the vehicle are not flat. The rear has a 0.55 m deep stair recess in the middle, the
# front a recessed grille behind the bumper. One convex piece per slab bridged them (hull from the bumper/steps to the
# roof edge) and stood 15-20 cm OUT of the rear wall -> 90 % of the rear skin facing the sun was in the vehicle's own
# shadow (measured on the v14 PBO model; k53949_shadowcheck_skin.js only tested the sides/roof). Now every slab whose
# end lies inside it is cut into cells (x lanes x height bands); each cell is clipped by rays from the rear / front to
# 5 cm under the first surface. Holes (windows, recess openings) leave gaps here; the crew capsule stays covered by the
# liner prisms, so its ground shadow does not change.
TBC = bvh([body, chassis])
CELL_X = [-1.45 + 0.29 * i for i in range(11)]  # MLOD x (Blender x), 0.29 m lanes
CELL_H = [-0.05 + 0.3 * i for i in range(12)]   # height (Blender z), 0.3 m bands
END_GAP, HOLE = 0.05, 0.8                       # under the end surface; deeper hits = rays through openings


def end_limit(x0, x1, h0, h1, rear):
    sg = 1 if rear else -1; hits = []
    for i in range(4):
        for j in range(4):
            x, h = x0 + (x1 - x0) * (i + 0.5) / 4, h0 + (h1 - h0) * (j + 0.5) / 4
            r = TBC.ray_cast(Vector((x, sg * 6.0, h)), Vector((0, -sg, 0)), 12)
            if r[0] is not None: hits.append(r[0].y)
    if not hits: return None
    out = max(hits) if rear else min(hits)
    ok = [y for y in hits if abs(y - out) <= HOLE]
    return (min(ok) - END_GAP) if rear else (max(ok) + END_GAP)


# v18 (2026-11-17, user: black straight-edged shadows on the roof at a low sun): one horizontal top per slab (70th
# percentile of the roof) stood level with the lower roof in front of the hatch (2.649 vs 2.65) and above the sloping
# hood. Now every lane gets its own top: a plane fitted to the rays from above (y + length + width slope) and moved
# down until it is 5 cm under every hit. Hits deeper than TOP_HOLE under the highest one (windscreen, openings) are
# ignored. Returns (d, b, c) of  z <= d + b*y + c*x  or None.
TOP_HOLE = 0.35


def top_plane(x0, x1, y0, y1):
    hs = []
    for i in range(5):
        for j in range(8):
            x, y = x0 + (x1 - x0) * (i + 0.5) / 5, y0 + (y1 - y0) * (j + 0.5) / 8
            r = TBC.ray_cast(Vector((x, y, 6.0)), Vector((0, 0, -1)), 12)
            if r[0] is not None: hs.append((x, y, r[0].z))
    if len(hs) < 3: return None
    zmax = max(h[2] for h in hs); hs = [h for h in hs if h[2] > zmax - TOP_HOLE]
    import numpy as np
    A = np.array([[1, h[1], h[0]] for h in hs]); z = np.array([h[2] for h in hs])
    sol, *_ = np.linalg.lstsq(A, z, rcond=None); d, b, c = (float(v) for v in sol)
    if len(set(round(h[0], 3) for h in hs)) < 2: c = 0.0
    if len(set(round(h[1], 3) for h in hs)) < 2: b = 0.0
    d += min(h[2] - (d + b * h[1] + c * h[0]) for h in hs) - END_GAP
    return (round(d, 3), round(b, 3), round(c, 3))


def end_cells(slab):  # slab: inset points (Blender coords) -> list of hull dicts
    y0, y1 = min(p.y for p in slab), max(p.y for p in slab)
    tops = {a: top_plane(CELL_X[a], CELL_X[a + 1], y0, y1) for a in range(len(CELL_X) - 1)}
    grid = {}
    for a in range(len(CELL_X) - 1):
        for b in range(len(CELL_H) - 1):
            rl = end_limit(CELL_X[a], CELL_X[a + 1], CELL_H[b], CELL_H[b + 1], True)
            fl = end_limit(CELL_X[a], CELL_X[a + 1], CELL_H[b], CELL_H[b + 1], False)
            tp = tops[a]  # only bands that reach the plane need it (keeps lower bands mergeable across lanes)
            if tp is not None and CELL_H[b + 1] + 0.01 < tp[0] + min(tp[1] * y0, tp[1] * y1) + min(tp[2] * CELL_X[a], tp[2] * CELL_X[a + 1]): tp = None
            grid[a, b] = (round(rl, 2) if rl is not None and rl < y1 else None,
                          round(fl, 2) if fl is not None and fl > y0 else None, tp)
    # merge runs of equal limits: along x in each band, then identical runs in neighbouring bands (rectangles stay convex)
    rects = []
    for b in range(len(CELL_H) - 1):
        a = 0
        while a < len(CELL_X) - 1:
            e = a
            while e + 1 < len(CELL_X) - 1 and grid[e + 1, b] == grid[a, b]: e += 1
            rects.append([a, e + 1, b, b + 1, grid[a, b]]); a = e + 1
    merged = []
    for r in rects:
        m = next((q for q in merged if q[0] == r[0] and q[1] == r[1] and q[3] == r[2] and q[4] == r[4]), None)
        if m: m[3] = r[3]
        else: merged.append(r)
    out = []
    for a0, a1, b0, b1, (rl, fl, tp) in merged:
        ov = 0.01  # overlap the neighbours: no light slits between cells
        pl = [(Vector((-1, 0, 0)), -(CELL_X[a0] - ov)), (Vector((1, 0, 0)), CELL_X[a1] + ov),
              (Vector((0, 0, -1)), -(CELL_H[b0] - ov)), (Vector((0, 0, 1)), CELL_H[b1] + ov)]
        if a0 == 0: pl = pl[1:]                      # outer lanes / bands: no cut on the outside
        if a1 == len(CELL_X) - 1: pl = [q for q in pl if q[0].x <= 0]
        if b0 == 0: pl = [q for q in pl if q[0].z >= 0]
        if b1 == len(CELL_H) - 1: pl = [q for q in pl if q[0].z <= 0]
        if rl is not None: pl.append((Vector((0, 1, 0)), rl))
        if fl is not None: pl.append((Vector((0, -1, 0)), -fl))
        if tp is not None: pl.append((Vector((-tp[2], -tp[1], 1)), tp[0]))  # z - b*y - c*x <= d
        c = clip_convex(slab, pl)
        if c: out.append(hull(c, flat=True))
    return out


def pct(vals, q): s = sorted(vals); return s[min(len(s) - 1, int(len(s) * q))]


def shadow_pieces():
    # v10 (2026-11-15). Two parts, both closed:
    #  (a) OUTER pieces: per slab, convex hull of points SAMPLED over the body/chassis faces (~12 cm; the roof is a few
    #      big faces, vertices alone left middle slabs without a roof), clamped under the roof (70th percentile of
    #      downward rays) and inside the walls (rays from the sides), then every face 5 cm inward. They cast the
    #      vehicle's shadow and stay under the outer skin, so the skin is never shadowed by them (v1-v4 problem).
    #  (b) LINER under every inner panel of the crew capsule: a 1 cm thick closed prism 0.6..1.6 cm behind the panel,
    #      i.e. inside the wall between panel and skin. Any sun ray to an inner panel crosses it -> the interior is in
    #      shadow except where light comes through the windows; the outer skin stays outside it.
    #      v6-v9 tried to put convex pieces into the middle of the wall: convex hulls cannot follow recessed doors and
    #      chamfers, so either the skin got shadowed or the panels were lit (installed v8: 34 % of the visible interior
    #      lit, measured with vischeck.js).
    res = []; Mi = M.inverted()
    loc = []
    for o in (body, chassis):
        me = o.data; me.calc_loop_triangles(); V = me.vertices
        for t in me.loop_triangles:
            a3, b3, c3 = (V[i].co for i in t.vertices)
            k = max(1, int(max((b3 - a3).length, (c3 - b3).length, (a3 - c3).length) / 0.12))
            for i in range(k + 1):
                for j in range(k + 1 - i):
                    q = a3 + (b3 - a3) * (i / k) + (c3 - a3) * (j / k)
                    loc.append((q, Mi @ q))
    for si, (a, b) in enumerate(zip(SLABS[:-1], SLABS[1:])):
        ys = [a + (b - a) * (k + 0.5) / 6 for k in range(6)]
        tops = [h[0].z for xn in [-0.32 + 0.08 * i for i in range(9)] for yn in ys
                for h in [TB.ray_cast(fbx(xn, yn, 1.5), Vector((0, 0, -1)), 50)] if h[0] is not None]
        if not tops: continue
        top = pct(tops, 0.7); lim = {}
        for sg in (1, -1):
            ws = [abs(h[0].x) for zn in (0.12, 0.22, 0.32, 0.42) for yn in ys
                  for h in [TB.ray_cast(fbx(sg * 1.2, yn, zn), Vector((-sg, 0, 0)), 50)] if h[0] is not None]
            lim[sg] = pct(ws, 0.3) - 0.03
        ztop = top - 0.03
        pts = [Vector((max(-lim[-1], min(lim[1], c.x)), c.y, min(ztop, c.z))) for c, p in loc
               if a - 0.02 <= p.y <= b + 0.02 and p.z >= -0.085]
        if len(pts) < 8: continue
        cells = end_cells(inset_points(pts, 0.02)); res.extend(cells)
        print('shadow slab %.2f..%.2f top %.3f sides %.3f/%.3f pieces %d' % (a, b, ztop - 0.02, lim[1] - 0.02, lim[-1] - 0.02, len(cells)))
    # (b) liner prisms behind the inner panels of the capsule (normalized y from -0.36 = windscreen to the rear door)
    y0, y1 = fbx(0, -0.36, 0).y, fbx(0, 1.0, 0).y
    nl = nx = 0
    for pl in body.data.polygons:
        c = pl.center; n = pl.normal
        if not (y0 <= c.y <= y1 and abs(c.x) < 1.32 and 1.15 < c.z < 2.85) or pl.area < 0.002: continue
        C = Vector((0, min(max(c.y, y0 + 0.6), y1 - 0.6), 1.9))  # capsule axis point near the face
        to = C - c
        if to.length < 1e-6 or n.dot(to.normalized()) < 0.55: continue  # face must look into the capsule
        hb = TB.ray_cast(c - n * 0.001, -n, 0.2)  # the wall behind it (>= 8 mm): the prism takes 25..65 % of its thickness
        if hb[0] is None or hb[3] < 0.003: continue  # 3 mm: thin hatch lid too
        th = hb[3]
        # v18: a ceiling panel whose "wall behind" is a raised roof plate or the hatch: the prism ended up in the open gap
        # between roof and plate, 1-3 cm above the roof, and threw black wedges onto the roof at a low sun. A prism
        # inside a real wall cavity is enclosed sideways; one in an open gap is not -> drop it if a horizontal ray escapes.
        if n.z < -0.5:
            mid = c - n * (0.45 * th)
            if any(TBC.ray_cast(mid, Vector(d), 4.0)[0] is None for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))):
                nx += 1; continue
        vs = [body.data.vertices[i].co for i in pl.vertices]
        cen = sum(vs, Vector()) / len(vs); vs = [cen + (v - cen) * 1.04 for v in vs]  # 4 % bigger: overlap neighbours
        for k in range(1, len(vs) - 1):
            tri = [vs[0], vs[k], vs[k + 1]]
            if (tri[1] - tri[0]).cross(tri[2] - tri[0]).length < 4e-5: continue  # degenerate: mis-oriented prism
            inner = [p - n * (0.25 * th) for p in tri]; outer = [p - n * (0.65 * th) for p in tri]
            # v18: tilted ceiling panels (+4 % growth) pushed prism corners up to 3.4 cm through the roof skin. Such a
            # corner is above the roof: a ray up from it meets nothing. Only this exact test, ceiling only: distance
            # thresholds ("6 mm under the skin", "within the wall thickness") dropped 350-444 of 557 prisms, because the
            # wall thickness at the corners differs from the one measured at the panel centre, and the interior lit up.
            if n.z < -0.5 and any(TBC.ray_cast(q + Vector((0, 0, 0.001)), Vector((0, 0, 1)), 3.0)[0] is None for q in outer):
                nx += 1; continue
            res.append(hull(inner + outer)); nl += 1
    print('shadow liner prisms', nl, 'dropped (open gap under a roof plate / through the skin)', nx)
    return res


hulls['shadow'] = shadow_pieces()
print('hulls geo', [len(h['f']) for h in hulls['geo']], 'physx', [len(h['f']) for h in hulls['physx']])

# ---- glass hulls per group (Fire Geometry) ----
gp = {}
for poly in glass.data.polygons:
    gname = glass_group(poly.center)
    p = M.inverted() @ poly.center
    key = gname + ('_l' if (gname == 'glass1' and p.x > 0) else '_r' if gname == 'glass1' else '')
    for vi in poly.vertices: gp.setdefault(key, []).append(glass.data.vertices[vi].co.copy())
hulls['glass'] = {k: hull(v) for k, v in gp.items()}
print('glass hulls', {k: len(v['f']) for k, v in hulls['glass'].items()})

# ---- seats: proxy origins on the cushions ----
SEATS = [  # FBX x, y of the cushion centre, direction toward the backrest (FBX)
    ('driver', 0.19, -0.205, (0, 1)), ('cargo1', -0.19, -0.205, (0, 1)),
    ('cargo2', 0.19, 0.055, (0, 1)), ('cargo3', -0.19, 0.055, (0, 1)),
    ('cargo4', 0.16, 0.31, (1, 0)), ('cargo5', 0.16, 0.59, (1, 0)),
    ('cargo6', -0.15, 0.31, (-1, 0)), ('cargo7', -0.15, 0.59, (-1, 0))]
seats = []
for name, x, y, (bx, by) in SEATS:
    o = fbx(x, y, 0.45)
    h = TC.ray_cast(o, Vector((0, 0, -1)), 3)
    top = h[0].z if h[0] is not None else fbx(0, 0, 0.2).z
    org = fbx(x + bx * 0.035, y + by * 0.035, 0) ; org.z = top - 0.08
    seats.append(dict(name=name, origin=mlod(org), back=[bx, 0, by], cushion=round(top, 3)))
    print('seat', name, 'cushion top %.3f' % top, 'origin', mlod(org))

# ---- named points from raycasts ----
def hit_y(x, z, front=True):
    o = fbx(x, -2 if front else 2, z); d = Vector((0, 1 if front else -1, 0))
    h = TB.ray_cast(o, d, 20)
    return h[0] if h[0] is not None else None


pts = {}
for nm, x in (('L', 0.335), ('P', -0.335)):
    h = hit_y(x, 0.242, True)
    pts[nm + ' svetlo'] = mlod(h + Vector((0, -0.02, 0)))
    pts['konec ' + nm + ' svetla'] = mlod(h + Vector((0, -1.0, -0.06)))
for i, x in ((1, 0.37), (2, -0.37)):
    h = hit_y(x, 0.04, False)
    pts['reverse_light_%d_pos' % i] = mlod(h + Vector((0, 0.02, 0)))
    pts['reverse_light_%d_dir' % i] = mlod(h + Vector((0, 0.6, -0.05)))
for i, x in ((1, 0.36), (2, -0.36)):
    h = hit_y(x, 0.122, False)
    pts['tail_%d' % i] = mlod(h + Vector((0, 0.02, 0)))
bb0 = Vector([min(v.co[i] for o in (body, chassis, *W.values()) for v in o.data.vertices) for i in range(3)])
bb1 = Vector([max(v.co[i] for o in (body, chassis, *W.values()) for v in o.data.vertices) for i in range(3)])
pts['bbox_min'] = mlod(bb0); pts['bbox_max'] = mlod(bb1)
roof = TB.ray_cast(fbx(0, 0.2, 0.45), Vector((0, 0, 1)), 5)[0]
pts['roof_inner'] = mlod(roof)

json.dump(dict(xf=dict(S=S, cx=cx, cy=cy, z0=z0), lods=lods, hulls=hulls, seats=seats, points=pts, wheels=wheels),
          open(OUT, 'w'))
print('written', OUT)
