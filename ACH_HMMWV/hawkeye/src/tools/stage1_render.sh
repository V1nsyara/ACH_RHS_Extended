#!/bin/bash
# Этап 1 целиком: корпус, OBJ всех LOD донора и результата, проверки, замкнутость, рендеры, листы.
# bash stage1_render.sh <tmp>      <tmp> как в ../../MEASURE.md: out/m1152, obj/m119.obj, obj/men_fit.obj, venv с Pillow.
# Путь к Blender — переменная BLENDER. Выход: <tmp>/s1 и ../renders/stage1/.
set -e
src="$(cd "$(dirname "$0")/.." && { pwd -W 2>/dev/null || pwd; })"
tmp="$(cd "$1" && { pwd -W 2>/dev/null || pwd; })"
blender="${BLENDER:-C:/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
donor="$tmp/out/m1152/m1152.p3d"
s1="$tmp/s1"
measure="$src/renders/stage0/measure.json"
mkdir -p "$s1"

node "$src/tools/hull_build.js" "$donor" "$s1/hull.p3d"
for l in "res 0:res0" "res 1:res1" "res 2:res2" "res 3:res3" "View Pilot:pilot" "View Cargo:cargo" "Shadow 10000:shadow" \
         "Fire Geometry:fire" "View Geometry:viewg" "Geometry:geo" "Geometry PhysX:physx"; do
    node "$src/tools/stage1_obj.js" "$s1/hull.p3d" "${l%%:*}" "$s1/new_${l##*:}.obj"
    node "$src/tools/stage1_obj.js" "$donor" "${l%%:*}" "$s1/old_${l##*:}.obj"
done > /dev/null

# Blender возвращает 0 и при ошибке скрипта, поэтому ждём его последнюю строку
"$blender" -b --factory-startup -P "$src/blender/stage1_check.py" -- "$tmp/obj" "$s1" "$measure" "$s1/check.json" > "$s1/check.log" 2>&1
grep -q "CHECK done" "$s1/check.log" || { tail -20 "$s1/check.log"; exit 1; }
grep -E "^(sweep|travel|seated|floating)" "$s1/check.log"
node "$src/../../avenger/src/tools/closed.js" "$donor" "$s1/hull.p3d"
rm -rf "$s1/r"
"$blender" -b --factory-startup -P "$src/blender/stage1_render.py" -- "$s1" "$s1/r" "$tmp/obj" "$measure" > "$s1/render.log" 2>&1
grep -q "renders done" "$s1/render.log" || { tail -20 "$s1/render.log"; exit 1; }
"$tmp/venv/Scripts/python.exe" -B "$src/tools/stage1_sheets.py" "$s1/r" "$s1/check.json" "$src/renders/stage1"
