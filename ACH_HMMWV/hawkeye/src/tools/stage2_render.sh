#!/bin/bash
# Этап 2 целиком: корпус этапа 1, орудие и опоры, OBJ res 1, проверки, рендеры, листы.
# bash stage2_render.sh <tmp>   <tmp> как в ../../MEASURE.md: out/m1152, out/m119, obj/men_fit.obj, venv с numpy и Pillow.
# Путь к Blender — переменная BLENDER. Выход: <tmp>/s2, ../models/axes.json и ../renders/stage2/.
set -e
src="$(cd "$(dirname "$0")/.." && { pwd -W 2>/dev/null || pwd; })"
tmp="$(cd "$1" && { pwd -W 2>/dev/null || pwd; })"
blender="${BLENDER:-C:/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
s2="$tmp/s2"
axes="$src/models/axes.json"
mkdir -p "$s2"

node "$src/tools/hull_build.js" "$tmp/out/m1152/m1152.p3d" "$s2/hull.p3d" > "$s2/hull.log"
node "$src/tools/gun_build.js" "$s2/hull.p3d" "$tmp/out/m119/m119.p3d" "$s2/gun.p3d" "$axes"
node "$src/tools/stage1_obj.js" "$s2/gun.p3d" "res 1" "$s2/gun_res1.obj" > /dev/null

# Blender возвращает 0 и при ошибке скрипта, поэтому ждём его последнюю строку
"$blender" -b --factory-startup -P "$src/blender/stage2_check.py" -- "$s2/gun_res1.obj" "$axes" "$tmp/obj/men_fit.obj" "$s2/check.json" > "$s2/check.log" 2>&1
grep -q "CHECK done" "$s2/check.log" || { tail -20 "$s2/check.log"; exit 1; }
grep -E "^(sweep|own|cylinder|support|ground|wheels|seated|standing|ammo|floating)" "$s2/check.log"
rm -rf "$s2/r"
"$blender" -b --factory-startup -P "$src/blender/stage2_render.py" -- "$s2/gun_res1.obj" "$axes" "$tmp/obj/men_fit.obj" "$s2/r" > "$s2/render.log" 2>&1
grep -q "renders done" "$s2/render.log" || { tail -20 "$s2/render.log"; exit 1; }
"$tmp/venv/Scripts/python.exe" -B "$src/tools/stage2_sheets.py" "$s2/r" "$s2/check.json" "$axes" "$src/renders/stage2"
