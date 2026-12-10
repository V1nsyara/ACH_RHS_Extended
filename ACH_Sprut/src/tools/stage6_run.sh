#!/bin/sh
# Этап 6: MLOD «Спрута-СДМ» целиком: упрощённые LOD'ы и тени -> model.cfg -> сборка MLOD в addons -> проверки (vkit, Binarize,
# декомпиляция Dep3d, сверка осей и точек) -> рендеры и листы -> пересечения этапа 2 на собранной модели.
# PY=<python с Pillow> sh src/tools/stage6_run.sh <папка prepare.sh> <новая рабочая папка> [--no-binarize] [--no-intersections]
# stage4_run.sh НЕ запускать: он перезапишет принятые data/. В пак ничего не ставится (vkit build без --install).
set -e
W="$1"; T="$2"
[ -n "$T" ] || { echo "sh stage6_run.sh <папка prepare.sh> <новая рабочая папка> [--no-binarize] [--no-intersections]"; exit 1; }
PY="${PY:?задайте PY — python с пакетом Pillow}"
HERE="$(cd "$(dirname "$0")/../.." && pwd)"               # ACH_Sprut
KIT="$HERE/../_kit"
B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
DEP3D="${DEP3D:-/t/Arma3/Разбинаривание/Dep3d.exe}"
FIRE="${FIRE:-sections7}"                                 # решение пользователя 2026-12-06: листы + решётки секциями, 7 мм
mkdir -p "$T"
[ -f "$HERE/_backup_stage1/ACH_Sprut_SDM.p3d" ] || { echo "нет _backup_stage1: модель этапа 1"; exit 1; }
echo "== упрощённые LOD'ы и тени"
node "$HERE/src/tools/stage6_lods.js" "$HERE/src/models/uv/own.obj" "$T/lods"
echo "== model.cfg и MLOD в addons"
node "$HERE/src/tools/stage6_modelcfg.js" "$HERE/_backup_stage1/model.cfg" "$HERE/addons/ACH_Sprut/model.cfg"
node "$HERE/src/tools/stage6_build.js" --base "$HERE/_backup_stage1/ACH_Sprut_SDM.p3d" --work "$W" --lods "$T/lods" --own "$HERE/src/models/uv/own.obj" \
  --out "$HERE/addons/ACH_Sprut/ACH_Sprut_SDM.p3d" --report "$T/report.json" --fire "$FIRE"
echo "== числа по экранам (открытый вопрос)"
node "$HERE/src/tools/stage6_screens.js" "$HERE/src/models/uv/own.obj" "$T/screens.json" | tail -24
echo "== vkit check"
node "$KIT/vkit.js" check "$HERE" --work "$T/vk" | tail -25
if ! echo "$*" | grep -q -- --no-binarize; then
  echo "== vkit build (Binarize, без установки)"
  node "$KIT/vkit.js" build "$HERE" --work "$T/vkb" | tail -14
  echo "== декомпиляция ODOL и сверка"
  mkdir -p "$T/dec"
  (cd "$T/dec" && "$DEP3D" "$(cygpath -w "$T/vkb/pack/ACH_Sprut")" -o "$(cygpath -w "$T/dec")" > dep.log 2>&1)
  node "$HERE/src/tools/stage6_check.js" "$HERE/addons/ACH_Sprut/ACH_Sprut_SDM.p3d" "$T/dec/ACH_Sprut_SDM.p3d" "$T/dec/model.cfg" "$W/mlod/rhs_sprut.p3d" --json "$T/check.json"
fi
echo "== выгрузка и рендеры"
node "$HERE/src/tools/stage6_dump.js" "$HERE/addons/ACH_Sprut/ACH_Sprut_SDM.p3d" "$T/dump.json" --base "$HERE/_backup_stage1/ACH_Sprut_SDM.p3d"
node "$HERE/src/tools/stage6_dump.js" "$HERE/_backup_stage1/ACH_Sprut_SDM.p3d" "$T/base_dump.json" > /dev/null
mkdir -p "$T/r6"
"$B" -b --factory-startup --python-exit-code 1 -P "$HERE/src/blender/stage6_render.py" -- "$T/dump.json" "$T/r6" > "$T/render.log" 2>&1 || { tail -20 "$T/render.log"; exit 1; }
"$PY" -I "$HERE/src/tools/stage6_sheets.py" "$T/r6" "$HERE/src/renders/stage6" "$T/report.json" "$T/base_dump.json"
echo "== висящие тела и пересечения на собранной модели"
node "$HERE/src/tools/stage6_export.js" "$HERE/addons/ACH_Sprut/ACH_Sprut_SDM.p3d" "$HERE/addons/ACH_Sprut/model.cfg" "$HERE/src/models/uv/own.obj" "$T/exp"
"$B" -b --factory-startup --python-exit-code 1 -P "$HERE/src/blender/stage3_float.py" -- "$T/exp/donor.obj" "$T/exp/new.obj" "$T/exp/tubes.obj" "$T/exp/gun.obj" "$T/float.json" > "$T/float.log" 2>&1
grep -E "== (висящих|скрытых)" "$T/float.log" || tail -5 "$T/float.log"
# список путей через запятую Git Bash сам не переводит — cygpath -m
if ! echo "$*" | grep -q -- --no-intersections; then
  "$B" -b --factory-startup --python-exit-code 1 -P "$HERE/src/blender/stage2_check.py" -- "$T/exp/donor.obj" "$T/exp/donor.json" "$T/exp/new.obj" "$T/exp/new.json" "$(cygpath -m "$T/exp/tubes.obj"),$(cygpath -m "$T/exp/gun.obj")" "$T/check2.json" > "$T/check2.log" 2>&1
  tail -40 "$T/check2.log"
fi
echo "готово: листы в $HERE/src/renders/stage6"
