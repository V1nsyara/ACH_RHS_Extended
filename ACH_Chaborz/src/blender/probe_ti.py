# Channel stats of vanilla _ti_ca textures (what R/G/B/A hold) + a split preview (R, G, B, A side by side).
import bpy, sys, numpy as np, os
for f in sys.argv[sys.argv.index('--') + 1:]:
    img = bpy.data.images.load(f); img.colorspace_settings.name = 'Non-Color'; W, H = img.size
    a = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)
    print('TI', os.path.basename(f), W, H)
    for c, n in enumerate('RGBA'):
        ch = a[:, :, c]; print('   %s min %.2f max %.2f mean %.3f  >0.5: %.1f %%  >0.1: %.1f %%' % (n, ch.min(), ch.max(), ch.mean(), (ch > 0.5).mean() * 100, (ch > 0.1).mean() * 100))
    out = np.ones((H, W * 4, 4), dtype=np.float32)
    for c in range(4): out[:, c * W:(c + 1) * W, 0:3] = a[:, :, c:c + 1]
    im = bpy.data.images.new('p', W * 4, H); im.pixels = out.ravel(); im.filepath_raw = f.replace('.png', '_split.png'); im.file_format = 'PNG'; im.save()
