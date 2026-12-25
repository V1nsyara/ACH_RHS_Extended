# Карты атласа от bake.py по занятым текселям: общее для textures.py (этап 4) и ammo_tex.py (этап 5).
import json, os
import numpy as np
from PIL import Image


def load_atlas(folder, height):
    """-> словарь по занятым текселям атласа (height строк: у M119 квадрат запекания сжимается вдвое)."""
    A = json.load(open(os.path.join(folder, 'uv', 'atlas.json'), encoding='utf-8'))
    maps = os.path.join(folder, 'maps')
    names = json.load(open(os.path.join(maps, 'names.json')))
    size = A['size']
    fy = size // height
    half = lambda a: a[::fy] if fy > 1 else a
    pos = half(np.load(os.path.join(maps, 'pos.npy')))
    nrm = half(np.load(os.path.join(maps, 'nrm.npy'))).astype(np.float32)
    oid = half(np.load(os.path.join(maps, 'oid.npy'))).astype(np.int64)
    up = lambda a: half(np.asarray(Image.fromarray(a.astype(np.float32), mode='F').resize((size, size), Image.BILINEAR), np.float32))
    edge = up(np.load(os.path.join(maps, 'edge.npy'))[..., 0])
    ao = np.clip(up(np.load(os.path.join(maps, 'ao.npy'))[..., 0]), 0, 1)
    tan = half(np.load(os.path.join(maps, 'tan.npy'))).astype(np.float32)
    used = np.linalg.norm(nrm, axis=2) > 0.5
    # на полях островов номера соседей усредняются и дают чужой номер: берём номер ближайшего верного текселя
    unique = np.array([n not in A['copy'] for n in names])
    good = used & (oid >= 0) & (oid < len(names))
    good &= unique[np.clip(oid, 0, len(names) - 1)]
    fixed = np.where(good, oid, -1)
    for _ in range(24):
        todo = used & (fixed < 0)
        if not todo.any():
            break
        for axis, step in ((0, 1), (0, -1), (1, 1), (1, -1)):
            near = np.roll(fixed, step, axis)
            take = todo & (near >= 0) & (fixed < 0)
            fixed[take] = near[take]
    used &= fixed >= 0
    bp, bn = pos[used], nrm[used]
    p = np.stack([bp[:, 0], bp[:, 2], -bp[:, 1]], 1).astype(np.float64)       # замеры: X влево, Y вверх, Z вперёд
    n = np.stack([bn[:, 0], bn[:, 2], -bn[:, 1]], 1)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
    iy, ix = np.nonzero(used)
    return {'A': A, 'names': names, 'shape': (height, size), 'used': used, 'iy': iy, 'ix': ix, 'p': p, 'n': n,
            'ao': ao[used], 'edge': edge[used], 'tan': tan[used], 'oid': fixed[used]}
