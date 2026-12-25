#!/bin/bash
# Этап 3 целиком: корпус, орудие и опоры, кости и анимации, проверки, бинаризация, рендеры, листы.
# bash stage3_render.sh <tmp>   <tmp> как в ../../MEASURE.md: out/m1152 (с model.cfg), out/m119, venv с numpy и Pillow.
# Путь к Blender — переменная BLENDER. Выход: <tmp>/s3, ../models/{axes.json,model.cfg} и ../renders/stage3/.
# Binarize и Dep3d берутся из окружения _kit; идут в отдельной папке <tmp>/s3/odol, диск P: и мод не трогаются.
set -e
src="$(cd "$(dirname "$0")/.." && { pwd -W 2>/dev/null || pwd; })"
tmp="$(cd "$1" && { pwd -W 2>/dev/null || pwd; })"
blender="${BLENDER:-C:/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
py="$tmp/venv/Scripts/python.exe"
s3="$tmp/s3"
axes="$src/models/axes.json"
cfg="$src/models/model.cfg"
model="$s3/ACH_HMMWV_Hawkeye.p3d"
mkdir -p "$s3"

node "$src/tools/hull_build.js" "$tmp/out/m1152/m1152.p3d" "$s3/hull.p3d" > "$s3/hull.log"
node "$src/tools/gun_build.js" "$s3/hull.p3d" "$tmp/out/m119/m119.p3d" "$s3/gun.p3d" "$axes"
node "$src/tools/deploy_cfg.js" "$s3/gun.p3d" "$tmp/out/m1152/model.cfg" "$model" "$axes" "$cfg"
node "$src/tools/stage1_obj.js" "$model" "res 1" "$s3/gun_res1.obj" > /dev/null
mem="$s3/ACH_HMMWV_Hawkeye.memory.json"

# Blender возвращает 0 и при ошибке скрипта, поэтому ждём его последнюю строку
"$blender" -b --factory-startup -P "$src/blender/stage3_check.py" -- "$s3/gun_res1.obj" "$axes" "$cfg" "$mem" "$s3/check.json" > "$s3/check.log" 2>&1
grep -q "CHECK done" "$s3/check.log" || { tail -20 "$s3/check.log"; exit 1; }
grep -E "^(engine|body|own|gun|wheels|pin|overlap|floating)" "$s3/check.log"
node "$src/tools/stage3_odol.js" "$model" "$cfg" "$s3/odol"
"$py" -B "$src/blender/stage3_cmp.py" "$s3/gun_res1.obj" "$axes" "$cfg" "$mem" "$s3/odol"
rm -rf "$s3/r"
"$blender" -b --factory-startup -P "$src/blender/stage3_render.py" -- "$s3/gun_res1.obj" "$axes" "$cfg" "$mem" "$s3/r" > "$s3/render.log" 2>&1
grep -q "renders done" "$s3/render.log" || { tail -20 "$s3/render.log"; exit 1; }
"$py" -B "$src/tools/stage3_sheets.py" "$s3/r" "$s3/check.json" "$axes" "$s3/odol/odol.json" "$src/renders/stage3"
