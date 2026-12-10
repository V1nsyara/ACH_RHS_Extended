# Этап 6: собрать P3D, model.cfg, прогнать Binarize и сверить декомпиляцию. Нужны stage5_run.sh и stage5_tex.sh.
#   sh src/tools/stage6_run.sh <tmp>
set -e
W="$1"; P="$(cd "$(dirname "$0")/../.." && pwd -W 2>/dev/null || pwd)"
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
DEP=T:/Arma3/Разбинаривание/Dep3d.exe
NAME=ACH_Stryker_M1128_M2
OUT="$P/addons/ACH_Stryker/$NAME.p3d"
CFG="$P/src/models/model.cfg"                  # фрагмент M1128; общий addons/ACH_Stryker/model.cfg — merge_modelcfg.js
mkdir -p "$W/stage6"
"$B" -b --factory-startup -P "$P/src/blender/turret/lods.py" -- "$P/src/models/turret" 2>&1 | grep -E "^lods|Error|Traceback|File \""
node "$P/src/tools/stage6_build.js" "$W" "$OUT"
node "$P/src/tools/stage6_order.js" "$OUT" "$W/mlod/rhsusf_m1126_m2.p3d"      # порядок граней как у RHS (иначе окна водителя чёрные)
node "$P/src/tools/closed_check.js" "$W/stage5/hull_int.p3d" "$OUT"
node "$P/src/tools/stage6_modelcfg.js" "$W/mlod/model.cfg" "$OUT" "$CFG"
node "$P/src/tools/merge_modelcfg.js"
node "$P/src/tools/sandbox.js" "$W/stage6/bin" "$OUT" "$CFG"
rm -rf "$W/stage6/dec"
"$DEP" "$W/stage6/bin/out/ACH_Stryker/$NAME.p3d" --info
"$DEP" "$W/stage6/bin/out/ACH_Stryker/$NAME.p3d" -o "$W/stage6/dec" --rvmat >/dev/null
node "$P/src/tools/stage6_check.js" "$OUT" "$W/stage6/dec/$NAME.p3d" "$CFG"
