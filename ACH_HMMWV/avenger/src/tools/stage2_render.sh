# Рендеры этапа 2: stage2_render.sh <tmp> (из avenger). <tmp>: obj/, ba/obj/, s1/new_res1.obj, venv/.
set -e
W="$1"; BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
mkdir -p "$W/s2"
"$W/venv/Scripts/python" src/tools/stage2_spec.py "$W"
"$BL" -b --factory-startup -P src/blender/view.py -- "$W/s2/r" "$W/s2/views.json" | grep -E '^done|Error|Trace' || true
"$W/venv/Scripts/python" src/tools/stage2_sheets.py "$W/s2/r" src/renders/stage2
