# Этап 6 одной командой (Git Bash, из папки проекта): sh src/tools/stage6_run.sh <tmp> [lods]
# Нужна временная папка prepare_tmp.sh. lods — заново построить дальние виды и тени (Blender, около минуты).
# Результат: ../addons/ACH_Stryker/ACH_Stryker_M1129.p3d, src/models/model.cfg (и общий ../addons/ACH_Stryker/model.cfg), листы src/renders/stage6; проверочная сборка и декомпиляция — в <tmp>/s6.
# Весь прогон — около 10 минут.
set -e
W="$1"; [ -n "$W" ] || { echo "sh stage6_run.sh <tmp> [lods]"; exit 1; }
cd "$(dirname "$0")/../.."
BLENDER="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
DEP=T:/Arma3/Разбинаривание/Dep3d.exe
A=../addons/ACH_Stryker
C=src/models/model.cfg
if [ "$2" = lods ]; then
  "$BLENDER" -b --factory-startup --python-exit-code 1 -P src/blender/lods/lods.py -- "$(pwd -W)/src/models" | grep "^lods"
fi
mkdir -p "$W/s6"
node src/tools/hull_build.js "$W/mlod/rhsusf_m1126_m2.p3d" "$W/s1/hull.p3d" > "$W/s1/build.log"
node src/tools/stage6_build.js "$W" "$A/ACH_Stryker_M1129.p3d"
node src/tools/stage6_modelcfg.js "$W/mlod/model.cfg" "$A/ACH_Stryker_M1129.p3d" "$C"
node ../src/tools/merge_modelcfg.js
# проверочная сборка: копия мода (с этапа 7 — с настоящим config.cpp), PBO никуда не ставится
S="$W/s6/machine"
rm -rf "$S" "$W/s6/work" "$W/s6/odol" "$W/s6/dep"
mkdir -p "$S/addons/ACH_Stryker"
cp ../vehicle.json "$S/"
cp -r "$A/." "$S/addons/ACH_Stryker/"
node ../../_kit/vkit.js build "$(cd "$S" && pwd -W)" --work "$W/s6/work" --all
mkdir -p "$W/s6/odol"
hemtt utils pbo extract "$W/s6/work/pbo/ACH_Stryker.pbo" ACH_Stryker_M1129.p3d "$W/s6/odol/ACH_Stryker_M1129.p3d" > /dev/null
"$DEP" "$W/s6/odol/ACH_Stryker_M1129.p3d" -o "$W/s6/dep" > "$W/s6/dep.log"
node src/tools/stage6_check.js "$W" "$A/ACH_Stryker_M1129.p3d" "$W/s6/dep/ACH_Stryker_M1129.p3d"
# пятый номер с настоящим местом прокси (RTM этапа 5 пишутся во временную папку, мод не меняется), рендеры и листы
export PYTHONIOENCODING=utf-8
mkdir -p "$W/s6/rtm"
node src/tools/crew/write_rtm.js "$W/ccfg/stryker/anims" src/models/crew/poses.json "$W/s6/rtm" "$W/s6/crew_out.json" "$W/s5/dump.json" > /dev/null
"$BLENDER" -b --factory-startup --python-exit-code 1 -P src/blender/stage6/fifth_check.py -- "$W/s5/data.json" src/models/crew/poses.json "$W/s5/dump.json" "$W" src/renders/stage6/check.json | grep -c "^FIFTH"
rm -rf "$W/s6/r"
"$BLENDER" -b --factory-startup --python-exit-code 1 -P src/blender/stage6/render.py -- "$W/s6/poses" "$W/s6/r" > "$W/s6/render.log"
"$W/venv/Scripts/python" src/tools/stage6_sheets.py "$W/s6/r" src/renders/stage6/check.json src/renders/stage6
