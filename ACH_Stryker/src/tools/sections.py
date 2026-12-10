# Сечения: корпус MGS из Broken Arrow (оранжевый) и салон RHS (синий), 200 пикс = 1 м.
# python sections.py <src/source> <rhs.obj[,rhs2.obj]> <выход> [сдвиг_Z сдвиг_Y]
# Координаты экспорта: X влево, Y вверх, Z вперёд.
import os, sys
import numpy as np
from PIL import Image, ImageDraw

SCALE = 200


def load(path, keep, shift=(0, 0, 0)):
    v, tris, on = [], [], False
    for line in open(path, encoding='utf-8'):
        if line.startswith('v '):
            v.append([float(a) for a in line.split()[1:4]])
        elif line.startswith('o '):
            on = keep(line[2:].strip())
        elif on and line.startswith('f '):
            idx = [int(c.split('/')[0]) - 1 for c in line.split()[1:]]
            tris += [(idx[0], idx[i], idx[i + 1]) for i in range(1, len(idx) - 1)]
    return np.array(v)[np.array(tris)] + shift


def cut(tris, axis, value):
    """Отрезки пересечения треугольников плоскостью axis = value."""
    d = tris[:, :, axis] - value
    out = []
    for t, s in zip(tris[(d.min(1) < 0) & (d.max(1) > 0)], d[(d.min(1) < 0) & (d.max(1) > 0)]):
        pts = [t[i] + (t[j] - t[i]) * (s[i] / (s[i] - s[j]))
               for i, j in ((0, 1), (1, 2), (2, 0)) if (s[i] < 0) != (s[j] < 0)]
        if len(pts) == 2:
            out.append(pts)
    return out


def main(source, rhs, out, dz=0.0, dy=0.0):
    ba_hull = lambda n: n.startswith('hull|01|') and '|Armor' not in n and 'BaseArmor' not in n
    ba = np.concatenate([load(os.path.join(source, 'obj', 'hull.obj'), ba_hull),
                         load(os.path.join(source, 'obj', 'turret_m2.obj'), lambda n: n.startswith('turret_m2|01|'))])
    ref = np.concatenate([load(p, lambda n: True, (0, float(dy), float(dz))) for p in rhs.split(',')])
    os.makedirs(out, exist_ok=True)
    cuts = [('long_driver', 0, 0.50), ('long_center', 0, 0.02), ('long_right', 0, -0.50),
            ('cross_driver', 2, 1.65), ('cross_mid', 2, 0.45), ('cross_turret', 2, -0.75), ('cross_rear', 2, -2.20)]
    for name, axis, value in cuts:
        h, (u0, u1) = (2, (-4.0, 4.0)) if axis == 0 else (0, (-1.8, 1.8))
        w, ht = int((u1 - u0) * SCALE), int(3.2 * SCALE)
        img = Image.new('RGB', (w, ht), (24, 24, 26))
        dr = ImageDraw.Draw(img)

        def xy(p):
            u = p[h]
            # продольные: нос слева; поперечные: вид спереди, левый борт справа
            px = (u1 - u) * SCALE if axis == 0 else (u - u0) * SCALE
            return px, ht - 20 - p[1] * SCALE

        for m in range(0, 4):                     # метровая сетка по высоте
            y = ht - 20 - m * SCALE
            dr.line([(0, y), (w, y)], fill=(55, 55, 60))
            dr.text((4, y - 14), '%d m' % m, fill=(150, 150, 150))
        for tris, color, width in ((ref, (70, 150, 255), 1), (ba, (255, 150, 30), 2)):
            for a, b in cut(tris, axis, value):
                dr.line([xy(a), xy(b)], fill=color, width=width)
        dr.text((8, 6), '%s  %s = %+.2f   orange: BA MGS, blue: RHS interior' % (name, 'xyz'[axis], value),
                fill=(255, 255, 255))
        img.save(os.path.join(out, name + '.png'))
        print(name)


if __name__ == '__main__':
    main(*sys.argv[1:])
