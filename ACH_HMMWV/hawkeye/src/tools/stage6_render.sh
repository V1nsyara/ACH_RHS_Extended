#!/bin/bash
# Этап 6: полная модель (все LOD, коллизии, точки), пробная сборка вместе с Avenger, декомпиляция ODOL, проверки, рендеры, листы.
#   bash stage6_render.sh <tmp>          из папки после stage4_render.sh и stage5_render.sh (нужны <tmp>/out, s3, s4/tex, s5, rhstex, venv)
#   bash stage6_render.sh <tmp> check    то же без рендеров
# Нужны ещё Arma 3 Tools и P:\ — как для любой сборки (_kit/README.md).
# Выход: <tmp>/s6/ACH_HMMWV_Hawkeye.p3d (готовый MLOD для этапа 7), ../renders/stage6, <tmp>/s6/model.json и kin.json.
# В ACH_HMMWV/addons ничего не пишется: сборка идёт в песочнице <tmp>/s6/proj, игра и мод не трогаются.
set -e
src="$(cd "$(dirname "$0")/.." && { pwd -W 2>/dev/null || pwd; })"
family="$(cd "$src/../.." && { pwd -W 2>/dev/null || pwd; })"
tmp="$(cd "$1" && { pwd -W 2>/dev/null || pwd; })"; mode="$2"
DEP3D="${DEP3D:-T:/Arma3/Разбинаривание/Dep3d.exe}"
BL="${BLENDER:-C:/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
PY="${PY:-$tmp/venv/Scripts/python.exe}"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
py() { "$PY" -X utf8 "$@"; }
T="$src/tools"; kit="$family/../_kit/vkit.js"; axes="$src/models/axes.json"; s6="$tmp/s6"; N=ACH_HMMWV_Hawkeye
if [ -d "$s6" ] && [ ! -f "$s6/.stage6" ]; then echo "$s6 создана не этим скриптом"; exit 1; fi
rm -rf "$s6"; mkdir -p "$s6/dec" "$s6/obj"; touch "$s6/.stage6"
cmp "$tmp/s3/axes.json" "$axes"; cmp "$tmp/s3/model.cfg" "$src/models/model.cfg"

echo '== модель'
model="$s6/$N.p3d"; donor="$tmp/out/m1152/m1152.p3d"
node "$T/mlod_build.js" "$tmp/s5/$N.p3d" "$donor" "$tmp/out/m119/m119.p3d" "$model" "$axes"
node "$T/stage6_project.js" "$s6/proj" "$model" "$src/models/model.cfg"

echo '== проверки vkit и пробная сборка вместе с Avenger'
# Avenger из нынешнего аддона собирается отдельно один раз: с ним сверяется Avenger из общей сборки
base="$tmp/base"; real="$family/addons/ACH_HMMWV"
key="$(sha1sum "$real/ACH_HMMWV_Avenger.p3d" "$real/model.cfg" | cut -c1-40 | tr -d '\n')"
( if [ "$(cat "$base/.key" 2>/dev/null)" != "$key" ]; then
    rm -f "$base/.key"; mkdir -p "$base"
    node "$kit" build "$family" --work "$base/vk" > "$base/log.txt" 2>&1 && echo -n "$key" > "$base/.key"
  fi ) & pb=$!
node "$kit" check "$s6/proj" --all --work "$s6/vkc" > "$s6/vkcheck.log" 2>&1 & pc=$!
node "$kit" build "$s6/proj" --work "$s6/vk" > "$s6/build.log" 2>&1 || { tail -20 "$s6/build.log"; exit 1; }
wait $pc || true
wait $pb || { tail -20 "$base/log.txt"; exit 1; }
tail -1 "$s6/vkcheck.log"; grep "ACH_HMMWV.pbo:" "$s6/build.log"

echo '== ODOL обратно в MLOD'
"$DEP3D" "$s6/vk/out/ACH_HMMWV/$N.p3d" -o "$s6/dec" --no-pause > "$s6/dec/dep3d.log" 2>&1
jobs_=()
for l in 'res 0' 'res 1' 'res 2' 'res 3' 'View Gunner' 'View Pilot' 'View Cargo' 'Shadow 10000' Geometry 'Geometry PhysX' 'View Geometry' 'Fire Geometry'; do
  node "$T/paint_obj.js" "$s6/dec/$N.p3d" "$l" "$s6/obj/${l// /_}.obj" > /dev/null & jobs_+=($!)
  if [ ${#jobs_[@]} -ge 6 ]; then for p in "${jobs_[@]}"; do wait $p; done; jobs_=(); fi
done
for p in "${jobs_[@]}"; do wait $p; done

echo '== проверки'
failed=0
node "$T/stage6_check.js" "$model" "$tmp/s5/$N.p3d" "$donor" "$s6/dec" "$s6/vkcheck.log" "$axes" "$s6/model.json" || failed=1
if cmp "$base/vk/out/ACH_HMMWV/ACH_HMMWV_Avenger.p3d" "$s6/vk/out/ACH_HMMWV/ACH_HMMWV_Avenger.p3d"; then a=true; else a=false; failed=1; fi
echo "{\"avenger_same\": $a}" > "$s6/avenger.json"; echo "Avenger из общей сборки побайтно прежний: $a"
py "$src/blender/stage6_kin_check.py" "$s6/obj" "$axes" "$s6/dec/model.cfg" "$s6/dec/memory.json" "$s6/kin.json" > "$s6/kin.log" & pk=$!

if [ "$mode" != check ]; then
  echo '== рендеры'
  jobs_=()
  for part in flat lods views; do
    "$BL" -b --factory-startup -P "$src/blender/stage6_render.py" -- "$s6" "$tmp/s5" "$tmp/s4/tex" "$tmp/rhstex" "$axes" "$s6/r" $part > "$s6/render_$part.log" 2>&1 & jobs_+=($!)
  done
  wait "${jobs_[@]}" || true                                     # Blender возвращает 0 и при ошибке: смотрим в журнал
  for part in flat lods views; do grep -q "RENDERS DONE" "$s6/render_$part.log" || { tail -20 "$s6/render_$part.log"; exit 1; }; done
fi
wait $pk || { cat "$s6/kin.log"; exit 1; }
tail -1 "$s6/kin.log"
py "$T/stage6_sheets.py" "$s6" "$src/renders/stage6" $mode || failed=1
echo "STAGE6 DONE, провалов: $failed"; exit $failed
