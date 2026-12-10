# Экспорт префабов Broken Arrow из распакованного бандла в OBJ + JSON + PNG.
# python ba_export.py <папка CAB-*> <выход>
#
# OBJ: метры, Y вверх, правая система (X Unity инвертирован, обход граней развёрнут).
# Объект OBJ = "<префаб>|<лод>|<меш>|<кость>": грани разложены по главной кости,
# чтобы колёса, башня и орудие отделялись без ручной разметки.
# JSON: дерево узлов с мировыми позициями (оси колёс, башни, точки памяти).
import json, os, re, sys
import numpy as np
import UnityPy
from UnityPy.helpers.MeshHelper import MeshHandler
from ba_vt import unpack_normal

P ='Assets/Resources_moved/ModelPrefabs/US/'
PREFABS = {                                      # ключ -> путь префаба
    'hull': P + 'US_stryker_mgs.prefab',
    'turret_m2': P + 'Turrets/US_Stryker_MGS/US_STRYKER_MGS_M2.prefab',
    'turret_mk19': P + 'Turrets/US_Stryker_MGS/US_STRYKER_MGS_MK19.prefab',
}
# материалы, которых нет в префабах (камуфляжи подставляются игрой)
EXTRA_MATERIALS = r'US_STRYKER_MGS( \d+| \d+ \d+|_Glass)?|US_STRYKER _Armor( \d+| \d+ \d+)?|US_STRYKER2_Glass'


def main(cab_dir, out):
    files = [os.path.join(cab_dir, f) for f in os.listdir(cab_dir)]
    env = UnityPy.load(*files)
    byid = {o.path_id: o for o in env.objects}
    tt = lambda p: byid[p].read_typetree()
    cont = next(o for o in byid.values() if o.type.name == 'AssetBundle').read_typetree()['m_Container']
    roots = {p: i['asset']['m_PathID'] for p, i in cont}
    os.makedirs(os.path.join(out, 'obj'), exist_ok=True)
    os.makedirs(os.path.join(out, 'textures'), exist_ok=True)
    materials = {}                               # path_id -> имя

    def trs(t):
        p, r, s = t['m_LocalPosition'], t['m_LocalRotation'], t['m_LocalScale']
        x, y, z, w = r['x'], r['y'], r['z'], r['w']
        m = np.identity(4)
        m[:3, :3] = np.array([
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) \
            @ np.diag([s['x'], s['y'], s['z']])
        m[:3, 3] = p['x'], p['y'], p['z']
        return m

    def chain(tid):                              # мировая матрица по цепочке родителей
        t = tt(tid)
        f = t['m_Father']['m_PathID']
        return (chain(f) if f in byid else np.identity(4)) @ trs(t)

    def mirror(v):                               # Unity (левая) -> OBJ (правая)
        return v * np.array([-1.0, 1.0, 1.0])

    for key, path in PREFABS.items():
        nodes, world, names, renderers = [], {}, {}, []

        def walk(go, parent_m, parent_path, active):
            g = tt(go)
            comps = [c['component']['m_PathID'] for c in g['m_Component']]
            comps = [c for c in comps if c in byid]
            tid = next(c for c in comps if byid[c].type.name == 'Transform')
            t = tt(tid)
            m = parent_m @ trs(t)
            full = (parent_path + '/' if parent_path else '') + g['m_Name']
            on = active and bool(g['m_IsActive'])
            world[tid], names[tid] = m, g['m_Name']
            nodes.append({'path': full, 'active': on,
                          'pos': [round(float(a), 5) for a in mirror(m[:3, 3])],
                          'forward': [round(float(a), 5) for a in mirror(m[:3, 2])],
                          'up': [round(float(a), 5) for a in mirror(m[:3, 1])]})
            kinds = {byid[c].type.name: c for c in comps}
            if 'SkinnedMeshRenderer' in kinds:
                k = tt(kinds['SkinnedMeshRenderer'])
                renderers.append((full, tid, k['m_Mesh'], k['m_Materials'], k['m_Bones'], on))
            if 'MeshFilter' in kinds:
                mats = tt(kinds['MeshRenderer'])['m_Materials'] if 'MeshRenderer' in kinds else []
                renderers.append((full, tid, tt(kinds['MeshFilter'])['m_Mesh'], mats, None, on))
            for ch in t['m_Children']:
                walk(tt(ch['m_PathID'])['m_GameObject']['m_PathID'], m, full, on)

        walk(roots[path], np.identity(4), '', True)
        used, report = [], []
        lines, nv = ['mtllib ../materials.mtl'], 0
        for full, tid, ref, mats, bones, on in renderers:
            if ref['m_FileID']:                  # встроенный кубик Unity (заглушка LOD)
                report.append({'node': full, 'skipped': 'external'})
                continue
            if not ref['m_PathID']:
                continue
            mesh = byid[ref['m_PathID']].read()
            h = MeshHandler(mesh)
            h.process()
            v = np.array(h.m_Vertices, float).reshape(len(h.m_Vertices), -1)[:, :3]
            n = np.array(h.m_Normals, float).reshape(len(v), -1)[:, :3]
            uv = np.array(h.m_UV0, float).reshape(len(v), -1)[:, :2]
            vbone = [''] * len(v)
            if bones:
                bind = []
                for b in mesh.m_BindPose:
                    bind.append(np.array([[getattr(b, 'e%d%d' % (r, c)) for c in range(4)] for r in range(4)]))
                bid = [b['m_PathID'] for b in bones]
                bi = np.array(h.m_BoneIndices, int).reshape(len(v), -1)
                bw = np.array(h.m_BoneWeights, float).reshape(len(v), -1) if h.m_BoneWeights else np.ones_like(bi, float)
                # пустые и чужие (вне префаба) кости: матрица считается по цепочке родителей
                lost = [i for i, p in enumerate(bid) if p not in world]
                for i in lost:
                    if bid[i] in byid:
                        world[bid[i]], names[bid[i]] = chain(bid[i]), tt(tt(bid[i])['m_GameObject']['m_PathID'])['m_Name']
                    elif ((bi == i) & (bw > 0)).any():
                        report.append({'node': full, 'null_bone': i, 'verts': int(((bi == i) & (bw > 0)).any(1).sum())})
                skin = np.array([world.get(bid[i], np.identity(4)) @ bind[i] if bid[i] in world else np.identity(4)
                                 for i in range(len(bid))])
                m = np.einsum('vk,vkij->vij', bw, skin[bi])
                m /= bw.sum(1)[:, None, None]
                v = np.einsum('vij,vj->vi', m[:, :3, :3], v) + m[:, :3, 3]
                n = np.einsum('vij,vj->vi', m[:, :3, :3], n)
                main_bone = bi[np.arange(len(v)), bw.argmax(1)]
                vbone = [names.get(bid[i], 'bone%d' % i) for i in main_bone]
            else:
                m = world[tid]
                v = v @ m[:3, :3].T + m[:3, 3]
                n = n @ np.linalg.inv(m[:3, :3])
            v, n = mirror(v), mirror(n)
            n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
            lod = mesh.m_Name[:2] if re.match(r'0\d_', mesh.m_Name) else '01'
            subs = h.get_triangles()
            groups = {}                          # кость -> [(материал, треугольник)]
            for si, tris in enumerate(subs):
                mid = mats[min(si, len(mats) - 1)]['m_PathID'] if mats else 0
                mname = tt(mid)['m_Name'] if mid in byid else 'none'
                if mid in byid:
                    materials[mid] = mname
                for a, b, c in tris:
                    bn = max((vbone[a], vbone[b], vbone[c]), key=[vbone[a], vbone[b], vbone[c]].count)
                    groups.setdefault(bn, []).append((mname, (a, c, b)))
            lines += ['v %.6f %.6f %.6f' % tuple(a) for a in v]
            lines += ['vt %.6f %.6f' % tuple(a) for a in uv]
            lines += ['vn %.5f %.5f %.5f' % tuple(a) for a in n]
            for bn, faces in sorted(groups.items()):
                lines.append('o %s|%s|%s|%s%s' % (key, lod, mesh.m_Name, bn or full.rsplit('/', 1)[-1],
                                                   '' if on else '|off'))
                cur = None
                for mname, tri in faces:
                    if mname != cur:
                        cur = mname
                        lines.append('usemtl ' + mname.replace(' ', '_'))
                    lines.append('f ' + ' '.join('{0}/{0}/{0}'.format(i + nv + 1) for i in tri))
            nv += len(v)
            used.append({'node': full, 'mesh': mesh.m_Name, 'active': on, 'verts': len(v),
                         'tris': sum(len(s) for s in subs),
                         'bones': sorted(set(vbone) - {''}),
                         'min': [round(float(a), 3) for a in v.min(0)],
                         'max': [round(float(a), 3) for a in v.max(0)]})
        with open(os.path.join(out, 'obj', key + '.obj'), 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines) + '\n')
        with open(os.path.join(out, 'obj', key + '.json'), 'w', encoding='utf-8') as f:
            json.dump({'prefab': path, 'nodes': nodes, 'meshes': used, 'skipped': report}, f,
                      ensure_ascii=False, indent=1)
        print(key, len(used), 'meshes', nv, 'verts', 'skipped', len(report))

    for o in byid.values():
        if o.type.name == 'Material' and re.fullmatch(EXTRA_MATERIALS, o.peek_name()):
            materials[o.path_id] = o.peek_name()

    saved, table, mtl = {}, {}, []
    for mid, name in sorted(materials.items(), key=lambda x: x[1]):
        tree = tt(mid)
        sp = tree['m_SavedProperties']
        slots = {}
        for slot, env_ in sp['m_TexEnvs']:
            ref = env_['m_Texture']
            p = ref['m_PathID']
            if ref['m_FileID'] or p not in byid or byid[p].type.name != 'Texture2D':
                continue
            if p not in saved:
                tex = byid[p].read()
                fn = re.sub(r'[^\w.+ -]', '_', tex.m_Name)
                if fn + '.png' in saved.values():
                    fn += '_%d' % (p & 0xffff)
                saved[p] = fn + '.png'
                img = tex.image
                if slot == '_NormalMap' and img.convert('RGB').getchannel('R').getextrema()[0] >= 250:
                    img = unpack_normal(img.convert('RGBA'))       # DXT5nm -> обычная RGB-карта
                img.save(os.path.join(out, 'textures', saved[p]))
            slots[slot] = saved[p]
        table[name] = {'textures': slots,
                       'stacks': tree.get('m_BuildTextureStacks', []),   # виртуальные текстуры -> ba_vt.py
                       'floats': {k: v for k, v in sp['m_Floats']},
                       'colors': {k: [v['r'], v['g'], v['b'], v['a']] for k, v in sp['m_Colors']}}
        mtl.append('newmtl ' + name.replace(' ', '_'))
        base = slots.get('_BaseMap') or slots.get('_MainTex')
        if base:
            mtl.append('map_Kd textures/' + base)
    with open(os.path.join(out, 'materials.json'), 'w', encoding='utf-8') as f:
        json.dump(table, f, ensure_ascii=False, indent=1)
    with open(os.path.join(out, 'materials.mtl'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(mtl) + '\n')
    print('materials', len(table), 'textures', len(saved))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
