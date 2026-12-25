# Список видов этапа 3 для blender/view.py. python stage3_spec.py <tmp>
import json, sys

W = sys.argv[1]
own, ba, hull = 'models/turret/turret.obj', W + '/ba/obj/turret_avenger.obj', W + '/s1/new_res1.obj'
BASE, GUN, GLASS, MIS = [0.56, 0.6, 0.47], [0.45, 0.53, 0.66], [0.3, 0.8, 0.66], [0.72, 0.5, 0.36]
EL = [2.277, -1.924]
objs = []


def turret(group, el=0, loaded=True):
    k = {'el': EL + [el]} if el else {}
    objs.extend([dict(file=own, color=BASE, group=group, smooth=True, only=r'^(otocvez|aerial)', skip=r'\|glass'),
                 dict(file=own, color=GLASS, group=group, smooth=True, only=r'^otocvez\|glass'),
                 dict(file=own, color=GUN, group=group, smooth=True, only=r'^otochlaven', skip=r'\|glass', **k),
                 dict(file=own, color=GLASS, group=group, smooth=True, only=r'^otochlaven\|glass', **k)])
    if loaded:
        objs.append(dict(file=own, color=MIS, group=group, smooth=True, only=r'^av_stg', **k))


turret('own')
turret('empty', 0, False)
turret('up', 35)
objs += [dict(file=ba, color=[0.66, 0.6, 0.45], group='ba', only=r'\|01\|Stinger_8\|', offset=[0, -0.029, -0.17]),
         dict(file=hull, color=[0.55, 0.57, 0.55], group='hull', smooth=True, skip=r'ach_hull$'),
         dict(file=hull, color=[0.66, 0.62, 0.45], group='hull', smooth=True, only=r'ach_hull$')]

c = [0, 2.1, -1.5]
shots = []


def shot(name, groups, pos, target, size=(1000, 760), **k):
    shots.append(dict(name=name, groups=groups, pos=pos, target=target, size=list(size), **k))


shot('v_front', ['hull', 'own'], [6.5, 4.8, 7], [0, 1.8, -0.7], lens=62)
shot('v_rear', ['hull', 'own'], [-6, 4.8, -8.5], [0, 1.8, -0.9], lens=62)
shot('v_rearl', ['hull', 'own'], [6, 4.6, -8.5], [0, 1.8, -0.9], lens=62)
shot('v_up', ['hull', 'up'], [-6.5, 4.5, 6], [0, 2.2, -1.0], lens=58)
for n, p in (('qfl', [3.6, 3.9, 2.0]), ('qfr', [-3.6, 3.9, 2.0]), ('qbl', [3.6, 3.5, -5.0]), ('qbr', [-3.6, 3.5, -5.0])):
    shot('own_' + n, ['own'], p, c, lens=62)
    shot('ba_' + n, ['ba'], p, c, lens=62)
shot('d_canopy', ['own'], [1.9, 3.7, 0.7], [0.1, 2.35, -0.8], lens=55)
shot('d_door', ['own'], [3.4, 1.9, -0.2], [0.5, 1.8, -1.0], lens=62)
shot('d_nose', ['own'], [1.1, 2.5, 2.2], [0, 1.85, -0.5], lens=55)
shot('d_top', ['own'], [1.2, 4.3, -0.6], [0, 2.7, -1.85], lens=60)
shot('d_rear', ['own'], [-1.0, 2.7, -5.0], [-0.02, 2.0, -2.4], lens=60)
shot('d_rearside', ['own'], [2.6, 2.3, -4.2], [0.2, 1.9, -2.3], lens=65)
shot('d_ammo', ['own'], [-3.2, 1.8, 0.0], [-0.6, 1.65, -1.25], lens=65)
shot('d_mg', ['own'], [-2.9, 2.9, 0.5], [-0.9, 2.1, -1.4], lens=62)
shot('d_optics', ['own'], [2.3, 2.6, 0.5], [0.85, 2.05, -1.5], lens=65)
shot('d_podf', ['own'], [2.1, 3.0, 1.1], [0.88, 2.53, -0.8], lens=65)
shot('d_pode', ['empty'], [2.1, 3.0, 1.1], [0.88, 2.53, -0.8], lens=65)
shot('d_podr', ['own'], [2.3, 3.1, -3.9], [0.88, 2.53, -2.3], lens=65)
shot('h_wall', ['hull'], [1.6, 2.8, -3.4], [0, 1.45, -0.3], lens=45)
shot('h_box', ['hull'], [-2.1, 2.2, -4.6], [0, 1.02, -2.7], lens=65)
shot('h_roof', ['hull'], [2.3, 3.2, 1.7], [0.2, 1.85, 0.3], lens=55)
json.dump({'objs': objs, 'shots': shots}, open(W + '/s3/views.json', 'w'))
