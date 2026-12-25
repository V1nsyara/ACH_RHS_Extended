# Рендеры этапа 3: stage3_render.sh <tmp> (из avenger). <tmp>: ba/obj/, s1/new_res1.obj, venv/.
set -e
W="$1"; BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
mkdir -p "$W/s3"
"$W/venv/Scripts/python" src/tools/stage3_spec.py "$W"
"$BL" -b --factory-startup -P src/blender/view.py -- "$W/s3/r" "$W/s3/views.json" | grep -E '^done|Error|Trace' || true
"$W/venv/Scripts/python" src/tools/stage3_sheets.py "$W/s3/r" src/renders/stage3
