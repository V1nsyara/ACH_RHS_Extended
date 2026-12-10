# Листы этапа 1 «было / стало» в src/renders/stage1.
# PY=<python с Pillow> bash stage1_images.sh <папка prepare.sh> <новая папка рендеров>
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$HERE/.."
W="$(cygpath -m "$1")"
R="$(cygpath -m "$2")"
PY="${PY:?задайте PY — python с пакетом Pillow}"
BLENDER="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
OUT="$SRC/renders/stage1"
OURS="$SRC/../addons/ACH_Sprut/ACH_Sprut_SDM.p3d"
mkdir -p "$R" "$OUT"
bash "$HERE/textures_png.sh" "$1" > /dev/null
node "$HERE/stage1_build.js" "$W" --horns "$R/horns.p3d" > "$R/horns.log"

obj() { node "$HERE/gear_obj.js" "$1" "$2" "$R/$3.obj" "$4" > /dev/null; }
obj "$W/mlod/rhs_sprut.p3d" "res 1" before before
obj "$OURS" "res 1" after after
obj "$R/horns.p3d" "res 1" horns after
for n in 2 4 8; do obj "$W/mlod/rhs_sprut.p3d" "res $n" "before$n" before; obj "$OURS" "res $n" "after$n" after; done

render() {  # <имя задания> <модель было> <модель стало> <shots.json>
  printf '{"png":"%s/png","out":"%s/%s","models":{"before":"%s/%s.obj","after":"%s/%s.obj"},"shots":%s}' \
    "$W" "$R" "$1" "$R" "$2" "$R" "$3" "$4" > "$R/$1.json"
  "$BLENDER" -b --factory-startup --python-exit-code 1 -P "$(cygpath -w "$SRC/blender/gear_render.py")" -- "$R/$1.json" > "$R/$1.log"
}
sheet() { "$PY" "$(cygpath -w "$HERE/pair_sheet.py")" "$R/$1" "$(cygpath -m "$OUT/$2")" "${@:3}" > /dev/null; }

FULL='[{"name":"fl","w":900,"h":560,"lens":60,"pos":[9.5,4.6,10.5],"target":[0,1.2,0.4]},
{"name":"rr","w":900,"h":560,"lens":60,"pos":[-8.8,5.2,-10.2],"target":[0,1.3,-0.2]}]'
SIDE='[{"name":"side","w":1500,"h":560,"ortho":10.4,"pos":[20,1.45,1.6],"target":[0,1.45,1.6]},
{"name":"gear","w":1500,"h":330,"ortho":7.0,"pos":[20,0.62,0.2],"target":[0,0.62,0.2]}]'
CLOSE='[{"name":"gf","w":900,"h":560,"lens":70,"pos":[5.2,1.5,6.0],"target":[1.35,0.6,2.0]},
{"name":"gr","w":900,"h":560,"lens":70,"pos":[5.2,1.7,-5.6],"target":[1.35,0.6,-1.5]}]'
TURRET='[{"name":"tr","w":900,"h":600,"lens":65,"pos":[-3.4,4.5,-4.6],"target":[-0.25,2.15,-0.8]},
{"name":"tb","w":900,"h":600,"lens":80,"pos":[0,4.0,-6.6],"target":[0,2.15,-0.9]},
{"name":"mk","w":900,"h":600,"lens":75,"pos":[-2.5,3.2,4.7],"target":[-0.3,2.0,1.4]},
{"name":"tp","w":900,"h":600,"ortho":4.4,"pos":[0,20,0.2],"target":[0,0,0.2]}]'
GREY='[{"name":"tr","w":900,"h":600,"lens":65,"pos":[-3.4,4.5,-4.6],"target":[-0.25,2.15,-0.8],"flat":true},
{"name":"mk","w":900,"h":600,"lens":75,"pos":[-2.5,3.2,4.7],"target":[-0.3,2.0,1.4],"flat":true}]'
HORN='[{"name":"low","w":900,"h":520,"lens":85,"pos":[5.6,0.75,2.1],"target":[1.35,0.3,0.2]},
{"name":"end","w":900,"h":520,"ortho":1.0,"pos":[1.357,0.35,3.0],"target":[1.357,0.35,0.147],"only":"kolol4|pasoffsetl","clip":2.85},
{"name":"top","w":900,"h":520,"lens":70,"pos":[3.4,3.0,-6.4],"target":[1.35,0.8,-2.4],"only":"pasoffsetl|kol.*"}]'
LODS='[{"name":"l","w":760,"h":470,"lens":60,"pos":[9.5,4.6,10.5],"target":[0,1.2,0.4]},
{"name":"r","w":760,"h":470,"lens":60,"pos":[-8.8,5.2,-10.2],"target":[0,1.3,-0.2]}]'

render full before after "$FULL"
render side before after "$SIDE"
render close before after "$CLOSE"
render turret before after "$TURRET"
render grey before after "$GREY"
render horn after horns "$HORN"
for n in 2 4 8; do render "lod$n" "before$n" "after$n" "$LODS"; done

sheet side 01_side.jpg "side:сбоку" "gear:ходовая"
sheet full 02_views.jpg "fl:спереди слева" "rr:сзади справа"
sheet close 03_running_gear.jpg "gf:ходовая, перёд" "gr:ходовая, корма"
sheet turret 04_turret.jpg "tr:корма башни справа" "tb:корма башни" "mk:маска орудия" "tp:сверху"
sheet grey 05_removed_grey.jpg "tr:корма башни без текстур" "mk:маска без текстур"
# вариант гребней: слева — модель этапа (гребни донора), справа — центральный гребень
"$PY" "$(cygpath -w "$HERE/pair_sheet.py")" "$R/horn" "$(cygpath -m "$OUT/06_horns_option.jpg")" "low:катки" "end:разрез" "top:ролики и ведущее" --left "боковые (донор)" --right "центральный" > /dev/null
for n in 2 4 8; do sheet "lod$n" "07_lod$n.jpg" "l:res $n спереди" "r:res $n сзади"; done
echo "листы: $OUT"
