# Сцена с краской для рендеров этапов 4 и 5: чтение OBJ от paint_obj.js, материалы по текстурам, свет и камера.
# Это рендер Blender, а не игра: карты _as и _smdi не учитываются; задние грани прозрачны, как в игре.
import json, math, ntpath, os
import bpy
import numpy as np
from mathutils import Vector

# лесные замены пустынных текстур RHS (textureSources M1152)
WOOD = {'rhsusf_m1151_ext_d_co': 'rhsusf_m1151_ext_wd_co', 'rhsusf_m1151_tire_d_co': 'rhsusf_m1151_tire_wd_co',
        'rhsusf_m1151_int_co': 'rhsusf_m1151_int_wd_co', 'rhsusf_m1151_acc_d_co': 'rhsusf_m1151_acc_wd_co',
        'rhsusf_m1152m1165_d_co': 'rhsusf_m1152m1165_wd_co', 'a2_parts_d_co': 'a2_parts_wd_co',
        'm998_exterior_d_co': 'm998_exterior_w_co', 'tile_exmetal_d_co': 'tile_exmetal_co', 'm998_2drcargo_d_co': 'm998_2drcargo_w_co'}
NOHQ = {'rhsusf_m1151_ext_d_co': 'rhsusf_m1151_ext_nohq', 'rhsusf_m1151_ext_wd_co': 'rhsusf_m1151_ext_nohq'}
FILES = {}                                                     # имя без расширения -> PNG


def use(*folders):
    """папки с PNG: текстуры RHS и свои."""
    for folder in folders:
        FILES.update({os.path.splitext(f)[0].lower(): os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith('.png')})


def read(path):
    """OBJ -> v, vt, vn, {узел: [(материал, [[v, vt, vn]])]}, {материал: текстура}."""
    v, vt, vn, groups, name, mtl = [], [], [], {}, '', ''
    for line in open(path, encoding='utf-8'):
        k = line[:2]
        if k == 'v ':
            v.append([float(x) for x in line.split()[1:4]])
        elif k == 'vt':
            vt.append([float(x) for x in line.split()[1:3]])
        elif k == 'vn':
            vn.append([float(x) for x in line.split()[1:4]])
        elif k == 'o ':
            name = line.split('|')[1].strip()
        elif line.startswith('usemtl '):
            mtl = line[7:].strip()
        elif line.startswith('f '):
            groups.setdefault(name, []).append((mtl, [[int(i) - 1 for i in s.split('/')] for s in line.split()[1:]]))
    return np.array(v), vt, np.array(vn), groups, json.load(open(path[:-4] + '.textures.json', encoding='utf-8'))


MISSING = set()


def material(cache, tex=None, nohq=None, rough=0.55, alpha=None, color=None, spec=0.25):
    key = (tex, nohq, rough, alpha, color, spec)
    if key in cache:
        return cache[key]
    m = bpy.data.materials.new('m%d' % len(cache))
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    out_node = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    if color:
        b.inputs['Base Color'].default_value = (*color, 1)
    if tex:
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = bpy.data.images.load(tex, check_existing=True)
        nt.links.new(n.outputs['Color'], b.inputs['Base Color'])
        if alpha == 'tex':
            nt.links.new(n.outputs['Alpha'], b.inputs['Alpha'])
    if isinstance(alpha, float):
        b.inputs['Alpha'].default_value = alpha
    if nohq:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(nohq, check_existing=True)
        t.image.colorspace_settings.name = 'Non-Color'
        sep = nt.nodes.new('ShaderNodeSeparateColor')
        inv = nt.nodes.new('ShaderNodeMath')
        inv.operation = 'SUBTRACT'
        inv.inputs[0].default_value = 1.0
        com = nt.nodes.new('ShaderNodeCombineColor')
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nm.inputs['Strength'].default_value = 0.8
        nt.links.new(t.outputs['Color'], sep.inputs['Color'])
        nt.links.new(sep.outputs['Green'], inv.inputs[1])          # DirectX -> OpenGL
        nt.links.new(sep.outputs['Red'], com.inputs['Red'])
        nt.links.new(inv.outputs['Value'], com.inputs['Green'])
        nt.links.new(sep.outputs['Blue'], com.inputs['Blue'])
        nt.links.new(com.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    geo = nt.nodes.new('ShaderNodeNewGeometry')                    # задние грани прозрачны, как в игре
    clear = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(geo.outputs['Backfacing'], mix.inputs['Fac'])
    nt.links.new(b.outputs['BSDF'], mix.inputs[1])
    nt.links.new(clear.outputs['BSDF'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], out_node.inputs['Surface'])
    cache[key] = m
    return m


def pick(cache, texture, scheme):
    base = ntpath.splitext(ntpath.basename(texture))[0].lower()
    if texture.startswith('#') or not base:
        return material(cache, color=(0.02, 0.02, 0.02), alpha=0.35)
    if base.startswith('ach_hmmwv_hk'):
        tag = next((t for t in ('m119_', 'ammo_') if '_' + t in base), '')
        nohq = FILES['m119_nohq' if tag == 'm119_' else 'ach_hmmwv_hk_%snohq' % tag]
        return material(cache, tex=FILES['ach_hmmwv_hk_%s%s_co' % (tag, scheme)], nohq=nohq)
    if scheme == 'wdl':
        base = WOOD.get(base, base)
    if base not in FILES:
        MISSING.add(base)
        return material(cache, color=(0.0, 0.0, 0.0), alpha=0.0)
    nohq = FILES.get(NOHQ.get(base, ''))
    return material(cache, tex=FILES[base], nohq=nohq, alpha='tex' if base.endswith('_ca') else None)


def posed(kin, data, az, elev, deploy):
    """-> (точки, данные с повёрнутыми нормалями) своей модели в позе; kin — stage2_kin.Model."""
    verts = kin.pose(az, elev, 0.0, deploy, deploy > 0)
    M = kin.matrices(az, elev, 0.0, deploy)
    if deploy > 0 and 'rest' in kin.ids:
        M['rest'] = kin.local('gun_rest', 1.0)
    v, vt, vn, groups, textures = data
    vn2 = vn.copy()
    for node, faces in groups.items():
        if node in M:
            ids = sorted({c[2] for _, f in faces for c in f})
            vn2[ids] = vn[ids] @ M[node][:3, :3].T
    return verts, (v, vt, vn2, groups, textures)


def build(data, scheme, cache, verts, shift=0.0):
    """по объекту на материал; verts — положения точек в данной позе, нормали поворачиваются вместе с узлом."""
    v, vt, vn, groups, textures = data
    by_mat, made = {}, []
    for node, faces in groups.items():
        for mtl, f in faces:
            if len({c[0] for c in f}) == len(f):
                by_mat.setdefault(pick(cache, textures[mtl], scheme), []).append((node, f))
    for mat, faces in by_mat.items():
        points, normals, polys, uvs, at = [], [], [], [], {}
        for node, f in faces:
            idx = []
            for c in f:
                if c[0] not in at:
                    q = verts[c[0]]
                    at[c[0]] = len(points)
                    points.append((q[0] + shift, -q[2], q[1]))
                idx.append(at[c[0]])
                uvs.append(vt[c[1]])
                m = vn[c[2]]
                normals.append((m[0], -m[2], m[1]))
            polys.append(idx)
        me = bpy.data.meshes.new('p')
        me.from_pydata(points, [], polys)
        assert len(me.loops) == len(uvs)
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', [x for c in uvs for x in c])
        me.shade_smooth()
        me.normals_split_custom_set(normals)
        me.materials.append(mat)
        o = bpy.data.objects.new('p', me)
        bpy.context.scene.collection.objects.link(o)
        made.append(o)
    return made


def studio(scene, cache, samples=32):
    """небо, солнце, земля, камера и Cycles -> (солнце, камера)."""
    world = bpy.data.worlds.new('w')
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.62, 0.67, 0.75, 1)
    bg.inputs['Strength'].default_value = 0.85
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sun.data.energy = 3.4
    sun.data.angle = math.radians(2)
    scene.collection.objects.link(sun)
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -0.14))
    floor = bpy.context.object
    floor.data.materials.append(material(cache, color=(0.17, 0.15, 0.12), rough=0.95))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type = 'OPTIX'
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == 'OPTIX'
        scene.cycles.device = 'GPU'
    except Exception:
        pass
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.transparent_max_bounces = 32
    scene.render.use_persistent_data = True
    scene.view_settings.view_transform = 'Standard'
    return sun, cam


def aim(scene, sun, cam, pos, target, lens, size, sunrot, path):
    """один кадр; pos и target — замеры."""
    sun.rotation_euler = tuple(math.radians(x) for x in sunrot)
    a, b = Vector((pos[0], -pos[2], pos[1])), Vector((target[0], -target[2], target[1]))
    cam.location = a
    cam.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    cam.data.clip_start = 0.02
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
