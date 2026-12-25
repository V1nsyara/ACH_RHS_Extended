# Рендеры этапа 1: stage1_render.sh <tmp> (из avenger/src). <tmp> содержит obj/ и s1/new_res1.obj.
set -e
W="$1"; BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
python_() { "$W/venv/Scripts/python" "$@"; }
TUR="\"offset\":[0,1.215,-0.324],\"only\":\"otocvez|otochlaven|stinger\""
python_ - "$W" <<'P'
import json, sys
W = sys.argv[1]
old = W + '/obj/rhs_res1.obj'; new = W + '/s1/new_res1.obj'; a2 = W + '/obj/a2_res1.obj'
grey, hi, red = [0.56, 0.58, 0.56], [0.9, 0.68, 0.18], [0.72, 0.33, 0.25]
def o(f, c, g, **k): return dict(file=f, color=c, group=g, **k)
objs = [o(old, grey, 'old'), o(new, grey, 'new', skip='ach_hull'), o(new, hi, 'new', only='ach_hull'),
        o(a2, red, 'tur', only='otocvez|otochlaven|stinger', offset=[0, 1.215, -0.324])]
def shot(name, pos, target, groups, **k): return dict(name=name, pos=pos, target=target, groups=groups, **k)
S = []
views = {'front': dict(pos=[6.5, 5, 8], target=[0, 1.2, -0.2], lens=62), 'rear': dict(pos=[-6, 5, -8.5], target=[0, 1.2, -0.5], lens=62),
         'side': dict(pos=[20, 1.5, -0.3], target=[0, 1.5, -0.3], ortho=6.2), 'top': dict(pos=[0, 20, -0.3], target=[0, 1.5, -0.3], ortho=6.2)}
for n, v in views.items():
    for tag, g in (('old', ['old']), ('new', ['new']), ('tur', ['new', 'tur'])):
        S.append(shot(tag + '_' + n, groups=g, **v))
S += [shot('d_cabrear', [2.4, 2.7, -2.9], [0, 1.35, -0.6], ['new'], lens=45),
      shot('d_box', [-2.4, 2.0, -4.6], [0, 1.0, -2.4], ['new'], lens=55),
      shot('d_bed', [0.2, 4.2, -3.6], [0, 1.0, -1.3], ['new'], lens=45),
      shot('d_under', [3.0, 1.0, -3.6], [0, 1.15, -1.8], ['new'], lens=45),
      shot('d_cab_in', [0.15, 1.55, 0.55], [-0.35, 1.45, -0.4], ['new'], lens=16),
      shot('d_cab_in2', [-0.3, 1.5, -0.05], [0.3, 1.65, 0.8], ['new'], lens=16)]
json.dump({'objs': objs, 'shots': S}, open(W + '/s1/views.json', 'w'))
P
"$BL" -b --factory-startup -P blender/view.py -- "$W/s1/r" "$W/s1/views.json" | grep -E '^done|Error|Trace' || true
python_ tools/stage1_sheets.py "$W/s1/r" renders/stage1
