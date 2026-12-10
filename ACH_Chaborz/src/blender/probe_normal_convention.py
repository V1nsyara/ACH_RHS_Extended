# Normal map convention test: for a consistent map, d(nx)/dx and d(ny)/dy_up correlate positively (bumps and dents alike);
# a green channel stored the other way round gives a negative correlation. "up" = towards the top row of the image.
# usage: blender -b -P probe_normal_convention.py -- <png> [...]
import bpy, sys, numpy as np
for f in sys.argv[sys.argv.index('--') + 1:]:
    img = bpy.data.images.load(f); W, H = img.size
    a = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)   # row 0 = bottom of the image (Blender)
    nx = a[:, :, 0] * 2 - 1; ny = a[:, :, 1] * 2 - 1
    dx = nx[:, 2:] - nx[:, :-2]; dy = ny[2:, :] - ny[:-2, :]           # rows increase upwards in Blender pixels
    dx = dx[1:-1, :]; dy = dy[:, 1:-1]
    m = (np.abs(dx) + np.abs(dy)) > 0.02
    c = np.corrcoef(dx[m], dy[m])[0, 1] if m.sum() > 100 else float('nan')
    print('CONVENTION %-60s corr %.3f -> %s' % (f.replace(chr(92), "/").split("/")[-1], c, 'green = up (OpenGL)' if c > 0 else 'green = down (DirectX)'))
