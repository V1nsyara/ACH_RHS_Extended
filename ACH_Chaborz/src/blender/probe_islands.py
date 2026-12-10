# Print connected mesh islands (after welding by position, 0.5 mm) of objects in the open .blend, sorted by y.
# usage: blender -b <file.blend> -P probe_islands.py -- <object name suffix> [...] <min faces>
import bpy, bmesh, sys
a = sys.argv[sys.argv.index('--') + 1:]
MIN = int(a[-1])
for name in a[:-1]:
    o = next(x for x in bpy.data.objects if x.name.endswith(name))
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005); bm.faces.ensure_lookup_table()
    seen = set(); isl = []
    for f in bm.faces:
        if f.index in seen: continue
        st = [f]; seen.add(f.index); fs = []
        while st:
            g = st.pop(); fs.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen: seen.add(h.index); st.append(h)
        vs = [v.co for g in fs for v in g.verts]
        isl.append((len(fs), [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]))
    isl.sort(key=lambda x: x[1][1])
    print('==', name, len(isl), 'islands')
    for n, mn, mx in isl:
        if n >= MIN: print('%5d  x %.3f..%.3f  y %.3f..%.3f  z %.3f..%.3f' % (n, mn[0], mx[0], mn[1], mx[1], mn[2], mx[2]))
