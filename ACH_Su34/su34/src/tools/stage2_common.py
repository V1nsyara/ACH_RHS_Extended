# Этап 2: общее для покраски — пути, растеризация развёртки в карты «тексель -> точка самолёта».
import json, os
import numpy as np
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ADDON = os.path.normpath(os.path.join(HERE, '../../../addons/ACH_Su34'))
DATA = os.path.join(ADDON, 'data')
SIZE = 2048


def raster(lods, tex, names=('res 1',), size=SIZE):
    """Карты по текстуре tex: pos (h,w,3), nrm (h,w,3), mask, overlap (тексель покрыт разными местами самолёта), face."""
    pos = np.zeros((size, size, 3), np.float32)
    nrm = np.zeros((size, size, 3), np.float32)
    mask = np.zeros((size, size), bool)
    overlap = np.zeros((size, size), bool)
    face_id = np.full((size, size), -1, np.int32)
    for name in names:
        L = lods[name]
        P = np.array(L['points'], np.float64)
        for fi, f in enumerate(L['faces']):
            if f['t'] != tex or f['num']:
                continue
            for k in range(2, len(f['p'])):
                idx = (0, k - 1, k)
                uv = np.array([f['uv'][i] for i in idx], np.float64)
                uv = (uv - np.floor(uv.mean(0))) * size - 0.5          # у body2 развёртка сдвинута на целый тайл
                p3 = P[[f['p'][i] for i in idx]]
                n3 = np.array([f['n'][i] for i in idx], np.float64)
                lo = np.floor(uv.min(0)).astype(int) - 1
                hi = np.ceil(uv.max(0)).astype(int) + 1
                lo = np.clip(lo, 0, size - 1); hi = np.clip(hi, 0, size - 1)
                a, b, c = uv
                d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                if abs(d) < 1e-9:
                    continue
                xs, ys = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1))
                w0 = ((b[1] - c[1]) * (xs - c[0]) + (c[0] - b[0]) * (ys - c[1])) / d
                w1 = ((c[1] - a[1]) * (xs - c[0]) + (a[0] - c[0]) * (ys - c[1])) / d
                w2 = 1 - w0 - w1
                inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
                if not inside.any():
                    continue
                x, y = xs[inside], ys[inside]
                w = np.stack([w0[inside], w1[inside], w2[inside]], 1)
                q = (w @ p3).astype(np.float32)
                old = mask[y, x]
                far = old & (np.linalg.norm(pos[y, x] - q, axis=1) > 0.15)
                overlap[y[far], x[far]] = True
                new = ~old
                pos[y[new], x[new]] = q[new]
                nn = w @ n3
                nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
                nrm[y[new], x[new]] = nn[new]
                face_id[y[new], x[new]] = fi
                mask[y, x] = True
    return {'pos': pos, 'nrm': nrm, 'mask': mask, 'overlap': overlap, 'face': face_id}


def dilate_maps(m, px):
    """Продлить карты на px текселей за края островов (поля под мип-уровни)."""
    dist, (iy, ix) = ndimage.distance_transform_edt(~m['mask'], return_indices=True)
    grow = dist <= px
    out = dict(m)
    for k in ('pos', 'nrm', 'face'):
        out[k] = m[k][iy, ix]
    out['mask'] = grow
    return out


def load_lods(work):
    with open(os.path.join(work, 'uv.json'), encoding='utf-8') as f:
        return json.load(f)
