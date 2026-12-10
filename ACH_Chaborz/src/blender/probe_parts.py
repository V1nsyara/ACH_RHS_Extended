# Probe the source chassis: faces whose texture area has alpha < 0.5 (cut-outs), glass faces, wheel geometry.
# usage: blender -b 00_src.blend -P probe_parts.py -- <BaseColor.png>
import bpy, bmesh, sys, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
img = bpy.data.images.load(a[0]); W, H = img.size
px = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)
al = px[:, :, 3]
print('texture %dx%d, alpha<0.5: %.2f %%, alpha<0.99: %.2f %%' % (W, H, (al < 0.5).mean() * 100, (al < 0.99).mean() * 100))
o = next(x for x in bpy.data.objects if x.name.endswith('Chassis'))
me = o.data; uv = me.uv_layers.active.data
mats = [m.name for m in me.materials]
cut, glass = [], []
for p in me.polygons:
    if 'Glass' in mats[p.material_index]: glass.append(p); continue
    us = [uv[li].uv for li in p.loop_indices]
    c = sum(us, Vector((0, 0))) / len(us)
    pts = us + [c] + [(u + c) / 2 for u in us]
    vals = [al[min(H - 1, int((1 - (q.y % 1.0)) * H)) if False else min(H - 1, int((q.y % 1.0) * H)), min(W - 1, int((q.x % 1.0) * W))] for q in pts]
    if min(vals) < 0.5: cut.append((p, min(vals), sum(v < 0.5 for v in vals) / len(vals)))
print('cut-out faces', len(cut), 'of', len(me.polygons))
def bbox(ps):
    vs = [me.vertices[i].co for p in ps for i in p.vertices]
    return ' '.join('%.2f..%.2f' % (min(v[k] for v in vs), max(v[k] for v in vs)) for k in range(3))
# group cut-out faces by coarse location
groups = {}
for p, mn, fr in cut:
    c = p.center; key = (round(c.x / 0.5) * 0.5, round(c.y / 0.5) * 0.5, round(c.z / 0.5) * 0.5)
    groups.setdefault(key, []).append(p)
for k, ps in sorted(groups.items()): print('  cut group', k, len(ps), 'faces bbox', bbox(ps))
print('glass faces', len(glass), 'bbox', bbox(glass) if glass else '-')
gg = {}
for p in glass: c = p.center; gg.setdefault((round(c.x, 1), round(c.y, 1), round(c.z, 1)), []).append(p)
for k, ps in sorted(gg.items()): print('  glass', k, len(ps))
# UV-space alpha regions: bounding boxes of connected low-alpha areas (coarse 64x64 grid)
g = (al.reshape(64, H // 64, 64, W // 64) < 0.5).mean(axis=(1, 3))
print('alpha grid (rows = v from bottom, # = >30 % cut):')
for r in range(63, -1, -2): print('   ' + ''.join('#' if g[r, c] > 0.3 else ('+' if g[r, c] > 0.02 else '.') for c in range(0, 64)))
