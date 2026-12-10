# Навесные детали в префабах техники: меши LOD1 кроме шасси и гусениц, с пометкой «выключен», по корпусу и башням.
# python addons.py <выход.json> <папка CAB> [...]
import json, os, re, sys, collections
import UnityPy

out, res = sys.argv[1], {}
for d in sys.argv[2:]:
    env = UnityPy.load(*[os.path.join(d, f) for f in os.listdir(d)])
    byid = {o.path_id: o for o in env.objects}
    tt = lambda p: byid[p].read_typetree()
    cont = next(o for o in byid.values() if o.type.name == 'AssetBundle').read_typetree()['m_Container']
    cache = {}

    def mesh(ref):
        p = ref['m_PathID']
        if ref['m_FileID'] or p not in byid:
            return None
        if p not in cache:
            m = tt(p)
            cache[p] = (m['m_Name'], sum(s['indexCount'] for s in m['m_SubMeshes']) // 3)
        return cache[p]

    for path, info in cont:
        if not re.search(r'ModelPrefabs/(?!.*(Infantry|Weapon|Zombie|NonPlayable|Misc)).*\.prefab$', path):
            continue
        root = info['asset']['m_PathID']
        if root not in byid:
            continue
        found = []

        def walk(go, trail, off):
            g = tt(go)
            off = off or not g['m_IsActive']
            tr = None
            for c in g['m_Component']:
                p = c['component']['m_PathID']
                if p not in byid:
                    continue
                t = byid[p].type.name
                if t == 'Transform':
                    tr = tt(p)
                elif t in ('MeshFilter', 'SkinnedMeshRenderer'):
                    mi = mesh(tt(p)['m_Mesh'])
                    if mi and not re.match(r'0\d_', mi[0]):
                        found.append({'node': g['m_Name'], 'path': trail + '/' + g['m_Name'], 'mesh': mi[0], 'tris': mi[1], 'off': off})
            if tr:
                for ch in tr['m_Children']:
                    walk(tt(ch['m_PathID'])['m_GameObject']['m_PathID'], trail + '/' + g['m_Name'], off)

        walk(root, '', False)
        res[path.split('ModelPrefabs/')[1][:-7]] = found
    print(d, len(res), file=sys.stderr)
json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
