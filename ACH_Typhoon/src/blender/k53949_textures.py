# KamAZ-53949 textures: repaint the camo body albedo into the K4386 schemes (Green / Tan, clean and dirty) + nohq.
#   Colours come from the K4386 textures themselves (src/renders/tex): the "paint" pixels are the ones that change
#   between K4386 green and tan; their mean colour and relative spread become the target of each scheme.
#   Camo pixels of the K-53949 (olive / beige / dark grey / white V) are classified, their local shading relative to
#   their own camo colour is kept, and they are repainted. Interior blue-grey, black and orange parts are kept.
#   Dirt: mask baked in Blender from the body's height + 3D noise (object space), mud colour from K4386 dirt textures.
#   v2 (2026-11-13, after the in-game test): interior blue panels painted too; nohq without camo borders / V marks;
#   wheels recoloured to dark rubber; seat cushions / trims darkened; AO baked into _as maps (body, chassis).
# usage: blender -b --factory-startup -P k53949_textures.py -- <fbx> <src textures dir> <K4386 png dir> <out dir> [size=4096]
import bpy, sys, os, math, numpy as np

argv = sys.argv[sys.argv.index('--') + 1:]
FBX, SRC, REF, OUT = argv[:4]
N = int(argv[4]) if len(argv) > 4 else 4096
os.makedirs(OUT, exist_ok=True)


def load(path, n=None):
    im = bpy.data.images.load(path)
    if n and tuple(im.size) != (n, n): im.scale(n, n)
    a = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)  # raw sRGB bytes / 255
    bpy.data.images.remove(im)
    return a


def save(a, path):
    h, w = a.shape[:2]
    if a.shape[2] == 3: a = np.concatenate([a, np.ones((h, w, 1), np.float32)], 2)
    im = bpy.data.images.new(os.path.basename(path), w, h, alpha=True)
    im.pixels[:] = np.clip(a, 0, 1).ravel()
    im.filepath_raw = path; im.file_format = 'PNG'; im.save()
    bpy.data.images.remove(im)
    print('saved', path)


def lum(a): return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def box(a, r):  # separable box blur, edge clamp, works on (h,w) or (h,w,c)
    for ax in (0, 1):
        pad = [(0, 0)] * a.ndim; pad[ax] = (r + 1, r)
        p = np.pad(a, pad, mode='edge'); c = np.cumsum(p, axis=ax, dtype=np.float64)
        sl_hi = [slice(None)] * a.ndim; sl_lo = [slice(None)] * a.ndim
        sl_hi[ax] = slice(2 * r + 1, None); sl_lo[ax] = slice(0, -2 * r - 1)
        a = ((c[tuple(sl_hi)] - c[tuple(sl_lo)]) / (2 * r + 1)).astype(np.float32)
    return a


# ---------- 1. reference schemes from K4386 ----------
RN = 1024
g = load(os.path.join(REF, 'ACH_Typhoon_K4386_body_co.png'), RN)[..., :3]
t = load(os.path.join(REF, 'ACH_Typhoon_K4386_body_tan_co.png'), RN)[..., :3]
gd = load(os.path.join(REF, 'ACH_Typhoon_K4386_body_dirt_co.png'), RN)[..., :3]
td = load(os.path.join(REF, 'ACH_Typhoon_K4386_body_tan_dirt_co.png'), RN)[..., :3]
paint = (lum(t) - lum(g)) > 25 / 255  # repainted between green and tan
print('K4386 paint pixels: %.1f %%' % (paint.mean() * 100))
SCHEME = {}
for name, img in (('green', g), ('tan', t)):
    px = img[paint]; L = lum(px)
    SCHEME[name] = dict(mean=px.mean(0), rel=float(L.std() / L.mean()))
    print('scheme %-5s mean %s  rel.std %.3f' % (name, np.round(px.mean(0) * 255, 1), SCHEME[name]['rel']))
for name, clean, dirty in (('green', g, gd), ('tan', t, td)):
    d = np.abs(dirty - clean).sum(-1) > 40 / 255
    m = d & paint
    SCHEME[name]['mud'] = dirty[m].mean(0)
    SCHEME[name]['mud_cover'] = float(m.sum() / max(paint.sum(), 1))
    print('mud %-5s %s cover %.2f' % (name, np.round(SCHEME[name]['mud'] * 255, 1), SCHEME[name]['mud_cover']))

# ---------- 2. classify K-53949 camo ----------
src = load(os.path.join(SRC, 'body_albedo.png'), N)[..., :3]
r, gg, b = src[..., 0] * 255, src[..., 1] * 255, src[..., 2] * 255
L = lum(src) * 255
mx = np.maximum(np.maximum(r, gg), b); mn = np.minimum(np.minimum(r, gg), b); sat = mx - mn
CENTRES = {  # sRGB bytes of the camo clusters (k-means of body_albedo)
    'olive': (66, 66, 46), 'beige': (150, 142, 127), 'dark': (53, 52, 50), 'white': (225, 222, 215)}
blue = (b > r + 6) & (b >= gg)                      # interior blue-grey panels ...
blue = blue & (box(blue.astype(np.float32), 4) > 0.6)  # ... only large areas (thin bluish lines are camo borders)
orange = (r > gg + 35) & (r > b + 60)                # reflectors
black = L < 38
olive = (gg >= b + 9) & (sat < 60) & (L >= 38) & (L < 110) & ~blue
beige = (r >= b + 6) & (L >= 95) & (L < 205) & (sat < 55) & ~blue & ~olive
dark = (sat < 9) & (L >= 38) & (L < 72) & ~blue & ~olive
white = (L >= 190) & (sat < 30) & ~blue
labels = np.zeros(L.shape, np.uint8)  # 0 keep
for k, m in enumerate((olive, beige, dark, white), 1): labels[m & (labels == 0)] = k
labels[blue & (labels == 0) & ~black] = 5  # interior blue-grey panels: painted like K4386 (its interior is body paint)
labels[orange] = 0
# fill thin unlabeled seams between camo patches (antialiased borders): a pixel surrounded by paint becomes paint
paintm = (labels > 0).astype(np.float32)
around = box(paintm, 3)
seam = (labels == 0) & (around > 0.55) & ~black & ~orange
# v3: every other unlabeled pixel except black (rubber, openings) and orange (reflectors) is paint too: neutral grey
# blotches inside the interior panels (L ~90-100, not blue enough) stayed as light spots on the walls in game
light = (labels == 0) & ~black & ~orange & ~seam
print('leftovers painted: %.2f%%' % (light.mean() * 100))
seam |= light
print('labels: olive %.1f%% beige %.1f%% dark %.1f%% white %.1f%% interior %.1f%% seam %.1f%% kept %.1f%%' % tuple(
    [(labels == k).mean() * 100 for k in (1, 2, 3, 4, 5)] + [seam.mean() * 100, ((labels == 0) & ~seam).mean() * 100]))
# shading detail: luminance relative to the LOCAL mean of the same class (box radius R), so whole camo patches
# lose their level and only panel lines / grime / baked shading stay
R = max(8, N // 160)
detail = np.ones(L.shape, np.float32)
frac = []
for k in (1, 2, 3, 4, 5):
    # v7: radius 6 (was 2): the camo edges of the source are blurred over 4-8 px; transition pixels outside a 2 px band
    # kept a high detail (L / class mean ~1.5) -> light wavy lines along the old patch borders, doubled by the white DT
    m = (labels == k).astype(np.float32); frac.append(box(m, 6))
    if not m.any(): continue
    M = box(L * m, R) / np.maximum(box(m, R), 1e-4)
    sel = m > 0; detail[sel] = L[sel] / np.maximum(M[sel], 1.0)
# borders between camo classes (antialiased mixes) and the white V marks: flat paint
border = (np.max(np.stack(frac), 0) < 0.995) & (labels > 0)
detail[border | (labels == 4)] = 1.0
mask = ((labels > 0) | seam).astype(np.float32)
detail[seam] = 1.0
detail = np.clip(detail, 0.6, 1.35)  # v7: was 0.4..1.8 (outliers = remaining camo traces)
# detail spread of the source, to rescale to the K4386 spread (gain capped: the K4386 spread is mostly baked AO)
src_rel = float(np.std(detail[(labels > 0) & ~border]))
print('source rel.std %.3f, border %.1f%%' % (src_rel, border.mean() * 100))
# soften the border between classes: the paint mask edge is feathered by 1 px
maskf = box(mask, 1)
save(np.dstack([labels == 1, labels == 2, labels == 3]).astype(np.float32) * 0.8 + white[..., None] * 0.2,
     os.path.join(OUT, 'debug_labels.png'))


def repaint(scheme):
    S = SCHEME[scheme]
    k = min(2.0, S['rel'] / max(src_rel, 1e-3))
    d = 1.0 + (detail - 1.0) * k
    col = S['mean'][None, None, :] * np.clip(d, 0.35, 2.2)[..., None]
    return src * (1 - maskf[..., None]) + col * maskf[..., None]


green = repaint('green'); tan = repaint('tan')  # saved in section 9, after the weathering (v15)

# ---------- 3. dirt mask baked from the model ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=FBX)
body = bpy.data.objects['model_1']
zs = [(body.matrix_world @ v.co).z for v in body.data.vertices]; z0, z1 = min(zs), max(zs)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 1
mat = bpy.data.materials.new('dirt'); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
o = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(geo.outputs['Position'], sep.inputs[0])
# h = (z - z0)/(z1 - z0); base = 1 - smoothstep(0.05, 0.6, h)
mr = nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'
mr.inputs['From Min'].default_value = z0 + 0.62 * (z1 - z0); mr.inputs['From Max'].default_value = z0 + 0.05 * (z1 - z0)
mr.inputs['To Min'].default_value = 0; mr.inputs['To Max'].default_value = 1
nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 7.0; nz.inputs['Detail'].default_value = 10.0
nz.inputs['Roughness'].default_value = 0.62
nt.links.new(geo.outputs['Position'], nz.inputs['Vector'])
ramp = nt.nodes.new('ShaderNodeMapRange'); ramp.inputs['From Min'].default_value = 0.38; ramp.inputs['From Max'].default_value = 0.68
nt.links.new(nz.outputs['Fac'], ramp.inputs['Value'])
mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
nt.links.new(mr.outputs['Result'], mul.inputs[0]); nt.links.new(ramp.outputs['Result'], mul.inputs[1])
# a light dust everywhere (0.12 * noise)
dust = nt.nodes.new('ShaderNodeMath'); dust.operation = 'MULTIPLY_ADD'
nt.links.new(ramp.outputs['Result'], dust.inputs[0]); dust.inputs[1].default_value = 0.12
nt.links.new(mul.outputs[0], dust.inputs[2])
nt.links.new(dust.outputs[0], em.inputs['Color']); nt.links.new(em.outputs[0], o.inputs['Surface'])
body.data.materials.clear(); body.data.materials.append(mat)
BN = 2048
img = bpy.data.images.new('dirtmask', BN, BN, float_buffer=True)
tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = img; nt.nodes.active = tn
for ob in bpy.context.scene.objects: ob.select_set(ob == body)
bpy.context.view_layer.objects.active = body
bpy.ops.object.bake(type='EMIT', margin=8, use_clear=True)
dm = np.array(img.pixels[:], dtype=np.float32).reshape(BN, BN, 4)[..., 0]
# upscale to N (nearest-ish via repeat, then blur)
f = N // BN; dm = np.repeat(np.repeat(dm, f, 0), f, 1); dm = box(dm, f)
dm = np.clip(dm, 0, 1)
save(np.dstack([dm, dm, dm]), os.path.join(OUT, 'debug_dirtmask.png'))

# v15 (2026-11-17, user: the paint looks "toy-like", too matte): weathering inputs, baked like the dirt mask (object
# space, so the chaotic UV islands get continuous patterns). R = large paint mottling (noise ~1.5 m), G = up-facing
# (normal z, 0.5 = vertical), B = vertical rain streaks (noise stretched 7x along z).
nt.nodes.clear()
o = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
geo = nt.nodes.new('ShaderNodeNewGeometry'); sepn = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(geo.outputs['Normal'], sepn.inputs[0])
upm = nt.nodes.new('ShaderNodeMath'); upm.operation = 'MULTIPLY_ADD'; upm.inputs[1].default_value = 0.5; upm.inputs[2].default_value = 0.5
nt.links.new(sepn.outputs['Z'], upm.inputs[0])
mot = nt.nodes.new('ShaderNodeTexNoise'); mot.inputs['Scale'].default_value = 4.0; mot.inputs['Detail'].default_value = 4.0
mot.inputs['Roughness'].default_value = 0.55
nt.links.new(geo.outputs['Position'], mot.inputs['Vector'])
vsc = nt.nodes.new('ShaderNodeVectorMath'); vsc.operation = 'MULTIPLY'; vsc.inputs[1].default_value = (1.0, 1.0, 0.14)
nt.links.new(geo.outputs['Position'], vsc.inputs[0])
stk = nt.nodes.new('ShaderNodeTexNoise'); stk.inputs['Scale'].default_value = 38.0; stk.inputs['Detail'].default_value = 3.0
stk.inputs['Roughness'].default_value = 0.5
nt.links.new(vsc.outputs[0], stk.inputs['Vector'])
cmb = nt.nodes.new('ShaderNodeCombineColor')
nt.links.new(mot.outputs['Fac'], cmb.inputs[0]); nt.links.new(upm.outputs[0], cmb.inputs[1]); nt.links.new(stk.outputs['Fac'], cmb.inputs[2])
nt.links.new(cmb.outputs[0], em.inputs['Color']); nt.links.new(em.outputs[0], o.inputs['Surface'])
wimg = bpy.data.images.new('weather', BN, BN, float_buffer=True)
tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = wimg; nt.nodes.active = tn
bpy.ops.object.bake(type='EMIT', margin=8, use_clear=True)
wx = np.array(wimg.pixels[:], dtype=np.float32).reshape(BN, BN, 4)[..., :3]
wx = box(np.repeat(np.repeat(wx, f, 0), f, 1), f)
save(wx, os.path.join(OUT, 'debug_weather.png'))

inside = box((labels == 5).astype(np.float32), 2)  # interior panels get little mud


def dirty(scheme, clean):
    S = SCHEME[scheme]
    a = np.clip(dm * 0.9, 0, 0.85)[..., None] * (0.35 + 0.65 * maskf[..., None]) * (1 - 0.6 * inside[..., None])  # less mud on kept parts
    mud = S['mud'][None, None, :] * (0.85 + 0.3 * box(lum(src), 3)[..., None] / max(float(lum(src).mean()), 1e-3) * 0.5)
    return clean * (1 - a) + mud * a

# ---------- 4. nohq: relief from the panel detail only ----------
# (v1 used the raw albedo luminance: camo patch borders and the V marks became grooves = dark lines in game)
painted = mask > 0
h = box(np.where(painted, detail * 0.35, lum(src)).astype(np.float32), 1)  # detail ~1 -> same scale as source luminance
gx = np.zeros_like(h); gy = np.zeros_like(h)
gx[:, 1:-1] = h[:, 2:] - h[:, :-2]; gy[1:-1, :] = h[2:, :] - h[:-2, :]
flat = box((border | (labels == 4) | seam).astype(np.float32), 2) > 0.01  # camo borders, V marks, seams: no relief
gx[flat] = 0; gy[flat] = 0
strength = 2.5
nx = -gx * strength; ny = gy * strength  # image rows go down; DirectX-style green
nz_ = np.ones_like(h)
ln = np.sqrt(nx * nx + ny * ny + nz_ * nz_)
nrm = np.dstack([nx / ln * 0.5 + 0.5, ny / ln * 0.5 + 0.5, nz_ / ln * 0.5 + 0.5])
save(nrm, os.path.join(OUT, 'ACH_Typhoon_K53949_body_nohq.png'))
# ---------- 5. glass (the FBX references a glass_albedo.png that was not supplied) + chassis / wheel copies ----------
GN = 512
yy, xx = np.mgrid[0:GN, 0:GN].astype(np.float32) / GN
rng = np.random.default_rng(7)
smudge = box(rng.random((GN, GN)).astype(np.float32), 12); smudge = (smudge - smudge.min()) / (smudge.max() - smudge.min())
edge = np.clip(1 - np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy)) * 12, 0, 1)  # dust toward the frame
col = np.dstack([np.full((GN, GN), 0.13), np.full((GN, GN), 0.155), np.full((GN, GN), 0.15)]).astype(np.float32)
col += (0.10 * smudge + 0.12 * edge)[..., None] * np.array([0.9, 0.85, 0.75], np.float32)
alpha = np.clip(0.42 + 0.18 * smudge + 0.3 * edge, 0, 0.9)
save(np.dstack([col, alpha]), os.path.join(OUT, 'ACH_Typhoon_K53949_glass_ca.png'))
# ---------- 6. wheels: the source is brown-pink "dusty" rubber -> dark grey rubber / steel like the K4386 wheels ----------
# v18 (2026-11-17): moved to k53949_wheel.py (lighter rubber like the K4386 wheel, dust, tread _nohq)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import k53949_wheel
k53949_wheel.wheel(SRC, OUT, load, save)

# ---------- 7. chassis + interior: bright olive seat cushions and blue-grey trims -> dark K4386-like interior ----------
c = load(os.path.join(SRC, 'shassi_albedo.png'))[..., :3]
cr, cg, cb = c[..., 0] * 255, c[..., 1] * 255, c[..., 2] * 255
Lc = lum(c) * 255
Rc = max(8, c.shape[0] // 160)
for msk, col in (((cg > cb + 30) & (cr > cb + 20) & (Lc > 60), (50, 53, 43)),   # seat cushions: dark olive fabric
                 ((cb > cr + 6) & (cb >= cg) & (Lc > 50), (64, 67, 62))):       # blue-grey trims: dark grey
    mm = msk.astype(np.float32)
    M = box(Lc * mm, Rc) / np.maximum(box(mm, Rc), 1e-4)
    d = np.clip(Lc / np.maximum(M, 1.0), 0.6, 1.5)
    c[msk] = (np.array(col, np.float32) / 255)[None, :] * d[msk][:, None]
    print('chassis recolour %.1f%%' % (msk.mean() * 100), col)
save(c, os.path.join(OUT, 'ACH_Typhoon_K53949_chassis_co.png'))

# ---------- 8. ambient occlusion (AS maps, like the K4386 _as): body and chassis, local (0.6 m) ----------
# body UVs do not overlap; chassis UVs overlap 27 % (identical seats etc. share texels: acceptable). Glass hidden.
sc.cycles.samples = 64
if sc.world is None: sc.world = bpy.data.worlds.new('W')
wy = [(o.matrix_world @ v.co).y for o in sc.objects if o.type == 'MESH' for v in o.data.vertices]
sc.world.light_settings.distance = 0.6 * (max(wy) - min(wy)) / 6.374  # 0.6 m in scene units
for o in sc.objects:
    if o.type == 'MESH' and o.name == 'model_3': o.hide_render = True
AN = 2048
for oname, tname in (('model_1', 'body'), ('model_2', 'chassis')):
    ob = bpy.data.objects[oname]
    img = bpy.data.images.new('ao_' + tname, AN, AN, float_buffer=True)
    if not ob.data.materials: ob.data.materials.append(bpy.data.materials.new('m_' + tname))
    for mt in ob.data.materials:
        mt.use_nodes = True; tn = mt.node_tree.nodes.new('ShaderNodeTexImage'); tn.image = img; mt.node_tree.nodes.active = tn
    for o2 in sc.objects: o2.select_set(o2 == ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.bake(type='AO', margin=8, use_clear=True)
    ao = np.array(img.pixels[:], dtype=np.float32).reshape(AN, AN, 4)[..., 0]
    ao = np.clip(box(ao, 1), 0, 1)
    if tname == 'body': ao_body = ao.copy()
    ao = 0.12 + 0.88 * ao
    print('AO %s mean %.3f p10 %.3f' % (tname, ao.mean(), np.percentile(ao, 10)))
    one = np.ones_like(ao)
    save(np.dstack([one, ao, one]), os.path.join(OUT, 'ACH_Typhoon_K53949_%s_as.png' % tname))

# ---------- 9. v15 weathering of the body albedo + SMDI (2026-11-17) ----------
# In game the repainted body looked flat and "toy-like": its paint varied only 29..33 of 255 (p5..p95), while the
# K4386 albedo has its shading painted in (panel AO, cavities). AS maps only darken AMBIENT light, so under direct
# sun the K-53949 had no visible relief. Now, like the K4386: AO baked into the albedo (0.6 m panels + 0.12 m cavities),
# plus faint mottling, sun-bleached up-facing surfaces and vertical streaks on the walls (exterior paint only).
# SMDI was a constant (0.057, gloss 1 = pin-point highlight -> matte look): now a map, satin gloss ~0.55 like the
# vanilla Ifrit (MRAP_02_ext_01_smdi: G p50 0.06 / p95 0.2, B p50 0.56), lower in cavities and mud.
ob = bpy.data.objects['model_1']
sc.world.light_settings.distance = 0.12 * (max(wy) - min(wy)) / 6.374
img = bpy.data.images.new('ao_fine', AN, AN, float_buffer=True)
for mt in ob.data.materials:
    tn = mt.node_tree.nodes.new('ShaderNodeTexImage'); tn.image = img; mt.node_tree.nodes.active = tn
for o2 in sc.objects: o2.select_set(o2 == ob)
bpy.context.view_layer.objects.active = ob
bpy.ops.object.bake(type='AO', margin=8, use_clear=True)
ao_fine = np.clip(box(np.array(img.pixels[:], dtype=np.float32).reshape(AN, AN, 4)[..., 0], 1), 0, 1)


def up(a):  # 2048 -> N
    k = N // a.shape[0]
    return np.clip(box(np.repeat(np.repeat(a, k, 0), k, 1), k), 0, 1)


aoP, aoC = up(ao_body), up(ao_fine)
print('AO body p10/p50 %.3f/%.3f, fine %.3f/%.3f' % (np.percentile(aoP, 10), np.median(aoP), np.percentile(aoC, 10), np.median(aoC)))
ext = maskf * (1 - inside)  # exterior paint (interior panels: AO only)


def nz(v):  # noise -> zero mean, unit spread, clipped
    s = v[ext > 0.5]; return np.clip((v - s.mean()) / max(s.std(), 1e-4), -2.5, 2.5)


mott, upf, strk = nz(wx[..., 0]), wx[..., 1] * 2 - 1, nz(wx[..., 2])
topf = np.clip((upf - 0.55) / 0.35, 0, 1)                # roof, hood, steps
side = np.clip(1 - np.abs(upf) / 0.45, 0, 1)             # walls
shade = (1 - 0.35 * (1 - aoP)) * (1 - 0.45 * (1 - aoC))   # all body texels, like the K4386 painted shading
# keep the open panels as bright as before (K4386 green paint: p50 35, p90 41, shaded parts ~19): the shading only
# darkens cavities and corners. Normalised on outer-skin-like texels (open 0.6 m AO; skin faces sampled: AO p50 0.79)
skin = (ext > 0.5) & (aoP > 0.55)
shade = shade / max(float(np.median(shade[skin])), 0.5) * 1.13
var = 1 + ext * (0.035 * mott - 0.045 * side * np.clip(strk, 0, 2.5) / 2.5)


def weather(img):
    L_ = lum(img)[..., None]
    faded = img + (L_ - img) * 0.2 * (topf * ext)[..., None]   # bleached: less saturated ...
    faded = faded * (1 + 0.08 * topf * ext)[..., None]         # ... and lighter
    return faded * (shade * var)[..., None]


for scheme, clean in (('green', green), ('tan', tan)):
    w = weather(clean); sfx = '' if scheme == 'green' else 'tan_'
    pm = ext > 0.5
    print('%s paint p5/p50/p95 before %s after %s' % (scheme, np.round(np.percentile(lum(clean)[pm], [5, 50, 95]) * 255, 1),
                                                      np.round(np.percentile(lum(w)[pm], [5, 50, 95]) * 255, 1)))
    save(w, os.path.join(OUT, 'ACH_Typhoon_K53949_body_%sco.png' % sfx))
    save(dirty(scheme, w), os.path.join(OUT, 'ACH_Typhoon_K53949_body_%sdirt_co.png' % sfx))
# SMDI: R unused (1), G specular, B glossiness
paintm = maskf
spec = (0.085 * (1 + 0.15 * mott) * aoC ** 1.5 * (1 - 0.55 * dm)) * paintm + 0.03 * (1 - paintm)
gloss = (0.56 - 0.2 * dm - 0.12 * (1 - aoC)) * paintm + 0.35 * (1 - paintm)
print('SMDI G p5/p50/p95 %s  B %s' % (np.round(np.percentile(spec, [5, 50, 95]), 3), np.round(np.percentile(gloss, [5, 50, 95]), 3)))
save(np.dstack([np.ones_like(spec), spec, gloss]), os.path.join(OUT, 'ACH_Typhoon_K53949_body_smdi.png'))
print('done')
