#!/bin/sh
# Этап 6: собрать MLOD обоих наборов LAV-AD, model.cfg семейства (только в песочнице), прогнать проверки и Binarize, сверить декомпиляцию.
# sh src/tools/stage6_run.sh <tmp> [--no-binarize]
# В аддон ACH_LAV и в пак НИЧЕГО не пишется: проект для vkit — копия аддона в <tmp>/proj. MLOD-результат кладётся в models/mlod.
# Не путать со stage4_run.sh: тот перезаписывает принятые data/.
set -e
T="$1"; [ -n "$T" ] || { echo "sh stage6_run.sh <tmp> [--no-binarize]"; exit 1; }
HERE="$(cd "$(dirname "$0")/../.." && pwd)"             # lav_ad
FAM="$HERE/.."                                          # ACH_LAV
KIT="$FAM/../_kit"
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
mkdir -p "$T/s6"
echo "== корпус (hull_build)"
node "$HERE/src/tools/hull_build.js" "$FAM/addons/ACH_LAV/ACH_LAV_25.p3d" "$T/s6/hull.p3d" | head -3
echo "== LOD'ы башни и тела геометрии (Blender)"
"$B" -b --factory-startup -P "$HERE/src/blender/stage6_lods.py" -- "$HERE/models/uv/turret.obj" "$HERE/models/uv/atlas.json" "$HERE/models/turret/axes.json" "$T/s6/lods" | head -1
echo "== MLOD"
mkdir -p "$HERE/models/mlod"
node "$HERE/src/tools/stage6_build.js" "$T/s6/hull.p3d" "$T/s6/lods" stinger "$HERE/models/mlod/ACH_LAV_AD_Stinger.p3d"
node "$HERE/src/tools/stage6_build.js" "$T/s6/hull.p3d" "$T/s6/lods" hydra "$HERE/models/mlod/ACH_LAV_AD_Hydra.p3d" | tail -4
echo "== model.cfg семейства + скелет и классы AD (в песочницу)"
P="$T/proj/ACH_LAV"
rm -rf "$T/proj"; mkdir -p "$P/addons"
cp -r "$FAM/addons/ACH_LAV" "$P/addons/"
node "$HERE/src/tools/stage6_modelcfg.js" "$FAM/addons/ACH_LAV/model.cfg" "$P/addons/ACH_LAV/model.cfg"
cp "$HERE/models/mlod/ACH_LAV_AD_Stinger.p3d" "$HERE/models/mlod/ACH_LAV_AD_Hydra.p3d" "$P/addons/ACH_LAV/"
cp "$HERE"/data/* "$P/addons/ACH_LAV/data/"
node "$HERE/src/tools/stage6_project.js" "$FAM/vehicle.json" "$P/vehicle.json" "$FAM/src/source/mlod"
echo "== vkit check"
node "$KIT/vkit.js" check "$P" --work "$T/vk" | tail -40
[ "$2" = "--no-binarize" ] && exit 0
echo "== vkit build (Binarize, без установки)"
node "$KIT/vkit.js" build "$P" --work "$T/vk" | tail -30
echo "== сверка ODOL LAV-25 и HQ с оригиналом"
node "$FAM/src/tools/compare_odol.js" "$T/vk/pack/ACH_LAV" | tail -25
