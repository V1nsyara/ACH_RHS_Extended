# Этап 2 целиком: донорские трубы на скулы -> донор по костям -> свои формы -> пересечения -> рендеры и листы.
# PY=<python с Pillow> bash stage2_run.sh <папка prepare.sh> <новая рабочая папка>
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$HERE/.."
W="$(cygpath -m "$1")"
R="$(cygpath -m "$2")"
PY="${PY:?задайте PY — python с пакетом Pillow}"
BLENDER="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
mkdir -p "$R"
blend() { "$BLENDER" -b --factory-startup --python-exit-code 1 -P "$(cygpath -w "$SRC/blender/$1")" -- "${@:2}" > "$R/$(basename "$1").log"; }

node "$HERE/mortars.js" "$W" "$R/tubes.obj" "$R/tubes.json"
node "$HERE/stage2_donor.js" "$R/donor.obj" "$R/donor.json" > "$R/donor.log"
blend shape/new_parts.py "$R/donor.obj" "$R/tubes.json" "$R/new.obj" "$R/new.json"
grep -E "тел|костям|незамк" "$R/new_parts.py.log"
blend stage2_check.py "$R/donor.obj" "$R/donor.json" "$R/new.obj" "$R/new.json" "$R/tubes.obj" "$R/check.json"
sed -n '/== помехи/,$p' "$R/stage2_check.py.log" | grep -v "^Blender"
blend stage2_render.py "$R/donor.obj" "$R/new.obj" "$R/tubes.obj" "$(cygpath -w "$SRC/source")" "$R/render"
"$PY" "$(cygpath -w "$HERE/stage2_sheets.py")" "$R/render" "$(cygpath -m "$SRC/renders/stage2")"
