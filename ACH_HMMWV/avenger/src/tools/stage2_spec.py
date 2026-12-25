# Список видов этапа 2 для blender/view.py. python stage2_spec.py <tmp>
import json, sys

W = sys.argv[1]
own, a2, ba = 'models/turret/turret.obj', W + '/obj/a2_res1.obj', W + '/ba/obj/turret_avenger.obj'
hull = W + '/s1/new_res1.obj'
BASE, GUN, GLASS = [0.56, 0.6, 0.47], [0.43, 0.52, 0.66], [0.3, 0.8, 0.66]
EL = [2.277, -1.924]
objs = []


def turret(group, el=0):
    k = {'el': EL + [el]} if el else {}
    objs.extend([dict(file=own, color=BASE, group=group, only=r'^otocvez', skip=r'glass'),
                 dict(file=own, color=GLASS, group=group, only=r'^otocvez\|glass'),
                 dict(file=own, color=GUN, group=group, only=r'^otochlaven', **k)])


turret('own')
turret('dn', -10)
turret('up', 70)
objs += [dict(file=a2, color=[0.72, 0.45, 0.36], group='a2', only=r'otocvez|otochlaven', offset=[0, 1.215, -0.324]),
         dict(file=W + '/s2/a2_glass.obj', color=GLASS, group='a2', offset=[0, 1.215, -0.324]),
         dict(file=ba, color=[0.66, 0.6, 0.45], group='ba', only=r'\|01\|Stinger_8\|', offset=[0, -0.029, -0.17]),
         dict(file=hull, color=[0.55, 0.57, 0.55], group='hull')]

c = [0, 2.05, -1.5]
V = {'left': dict(pos=[20, 2.05, -1.5], target=c, ortho=3.0), 'right': dict(pos=[-20, 2.05, -1.5], target=c, ortho=3.0),
     'front': dict(pos=[0, 2.05, 20], target=c, ortho=3.0), 'back': dict(pos=[0, 2.05, -20], target=c, ortho=3.0),
     'top': dict(pos=[0, 20, -1.5], target=c, ortho=3.0), 'qfl': dict(pos=[3.6, 3.9, 2.0], target=c, lens=62),
     'qfr': dict(pos=[-3.6, 3.9, 2.0], target=c, lens=62), 'qbl': dict(pos=[3.6, 3.5, -5.0], target=c, lens=62),
     'qbr': dict(pos=[-3.6, 3.5, -5.0], target=c, lens=62)}
shots = [dict(name=g + '_' + n, groups=[g], size=[800, 640], **v) for g in ('own', 'a2', 'ba') for n, v in V.items()]
h = dict(front=dict(pos=[6.5, 4.6, 7], target=[0, 1.5, -0.6], lens=62), rear=dict(pos=[-6, 4.6, -8.5], target=[0, 1.5, -0.8], lens=62),
         side=dict(pos=[20, 1.7, -0.3], target=[0, 1.7, -0.3], ortho=6.2), sideR=dict(pos=[-20, 1.7, -0.3], target=[0, 1.7, -0.3], ortho=6.2))
shots += [dict(name='hull_' + n, groups=['hull', 'own'], size=[1100, 800], **v) for n, v in h.items()]
for g in ('dn', 'own', 'up'):
    shots.append(dict(name='el_' + g, groups=['hull', g], size=[1100, 800], pos=[-20, 2.2, -1.0], target=[0, 2.2, -1.0], ortho=4.6))
    shots.append(dict(name='elq_' + g, groups=['hull', g], size=[1100, 800], pos=[-6, 4.0, 4.5], target=[0, 2.1, -1.2], lens=62))
json.dump({'objs': objs, 'shots': shots}, open(W + '/s2/views.json', 'w'))
