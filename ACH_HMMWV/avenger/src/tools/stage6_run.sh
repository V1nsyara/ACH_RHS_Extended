#!/usr/bin/env bash
# Этап 6 целиком: корпус, дальние LOD/тени/тела, MLOD, model.cfg, пробная сборка PBO, декомпиляция, сверка, рендеры.
# stage6_run.sh <tmp>   (из ACH_HMMWV/avenger, Git Bash). В <tmp>: out_rhs/{m998_2dr.p3d,model.cfg} (как в STAGE1.md),
# venv/ с numpy и Pillow (или PY=<python>). Нужны Blender, node, Arma 3 Tools, hemtt, Dep3d.
# Перед этим должны быть свежие models/uv/turret.obj и data/ (stage4_run.sh).
# Пишет: models/mlod/ACH_HMMWV_Avenger.p3d и src/renders/stage6/. Аддон семейства и игру не трогает.
set -eo pipefail
W="$(cygpath -m "$1")"; HERE="$(pwd -W)"
BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
DEP="/t/Arma3/Разбинаривание/Dep3d.exe"
KIT="$HERE/../../_kit"
PY="${PY:-$W/venv/Scripts/python}"; export PYTHONIOENCODING=utf-8
S="$W/s6"; P="$S/proj/ACH_HMMWV"; MLOD="$HERE/models/mlod/ACH_HMMWV_Avenger.p3d"; R="$HERE/src/renders/stage6"
mkdir -p "$S" "$HERE/models/mlod" "$R"
blend() { local log="$S/blender.log"; "$BL" -b --factory-startup "$@" > "$log" 2>&1 || { tail -20 "$log"; exit 1; }
          if grep -q Traceback "$log"; then tail -20 "$log"; exit 1; fi; }

echo "== корпус и башня с малым числом граней"
node src/tools/hull_build.js "$W/out_rhs/m998_2dr.p3d" "$S/hull.p3d" | tail -3
ACH_LOWSEG=1 blend -P src/blender/turret/turret.py -- "$S/turret_low"
echo "== LOD, тени, тела"
blend -P src/blender/stage6_lods.py -- "$HERE/models/uv/turret.obj" "$S/turret_low/turret.obj" "$S/lods"
grep '^LODS' "$S/blender.log"
echo "== MLOD"
node src/tools/stage6_build.js "$S/hull.p3d" "$S/lods" "$W/out_rhs/m998_2dr.p3d" "$MLOD"
echo "== проект пробной сборки"
mkdir -p "$P/addons/ACH_HMMWV/data"
node src/tools/stage6_modelcfg.js "$W/out_rhs/model.cfg" "$MLOD" "$P/addons/ACH_HMMWV/model.cfg"
node src/tools/stage6_project.js "$P" "$MLOD" data
node "$KIT/vkit.js" check "$P" --work "$S/vk" | tail -30
node "$KIT/vkit.js" build "$P" --work "$S/vk" | tail -15
echo "== декомпиляция и сверка"
rm -rf "$S/dec"; mkdir -p "$S/dec"
"$DEP" "$(cygpath -w "$S/vk/pack/ACH_HMMWV/ACH_HMMWV_Avenger.p3d")" -o "$(cygpath -w "$S/dec")" > "$S/dec.log" 2>&1
node src/tools/stage6_check.js "$MLOD" "$S/dec/ACH_HMMWV_Avenger.p3d" "$S/dec/model.cfg" "$W/out_rhs/m998_2dr.p3d" --json "$R/check.json"
echo "== рендеры"
node src/tools/stage6_dump.js "$MLOD" "$S/dump.json"
rm -rf "$S/r"
blend -P src/blender/stage6_render.py -- "$S/dump.json" "$S/r"
"$PY" src/tools/stage6_sheets.py "$S/r" "$R"
