# Этап 0 целиком: донор -> подбор совмещения -> рендеры -> листы в src/renders/stage0.
# PY=<python с Pillow> bash stage0_run.sh <новая рабочая папка>
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$HERE/.."
W="$1"
PY="${PY:?задайте PY — python с пакетом Pillow}"
BLENDER="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
bash "$HERE/prepare.sh" "$W"
node "$HERE/hull_fit.js" "$W/rhs_obj/rhs_res1.obj" "$SRC/source/obj/hull.obj"
win() { cygpath -w "$1"; }
blend() { "$BLENDER" -b --factory-startup --python-exit-code 1 -P "$(win "$SRC/blender/$1")" -- "${@:2}" > "$W/$1.log"; }
blend stage0_render.py "$(win "$SRC/source")" "$(win "$W/rhs_obj/rhs_res1.obj")" "$(win "$W/render/body")" 0.32 -0.04
blend stage0_wheels.py "$(win "$W")" "$(win "$SRC/source")" "$(win "$W/render/wheels")"
blend stage0_turret.py "$(win "$W")" "$(win "$SRC/source")" "$(win "$W/render/turret")"
"$PY" "$(win "$HERE/stage0_sheets.py")" "$(win "$W/render")" "$(win "$SRC/renders/stage0")"
