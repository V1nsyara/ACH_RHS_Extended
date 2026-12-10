# Этап 5: пересобрать салон и проверить. Запуск из папки проекта:
#   sh src/tools/stage5_run.sh <tmp>       (<tmp> подготовлена по HANDOFF.md; пути полные)
set -e
W="$1"; P="$(cd "$(dirname "$0")/../.." && pwd -W 2>/dev/null || pwd)"
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
bl() { "$B" -b --factory-startup -P "$@" 2>&1 | grep -E "^(turret|interior) |Error|Traceback|File \"" || true; }
bl "$P/src/blender/turret/turret.py" -- "$P/src/models/turret"
bl "$P/src/blender/interior/interior.py" -- "$P/src/models/interior"
node "$P/src/tools/interior_cut.js" "$W/stage1/hull.p3d" "$W/stage5/hull_int.p3d"
node "$P/src/tools/mlod_obj.js" "$W/stage5/hull_int.p3d" "View Cargo" "$W/stage5/vc.obj"
node "$P/src/tools/mlod_obj.js" "$W/stage5/hull_int.p3d" "res 1" "$W/stage5/res1.obj"
node "$P/src/tools/crew.js" "$W/ccfg/u/anims" "$W/stage5/men" "$P/src/models/interior/crew.json"
"$B" -b --factory-startup -P "$P/src/blender/stage5_check.py" -- "$P/src/models/turret/turret.obj" "$P/src/models/turret/pivots.json" \
  "$P/src/models/interior/interior.obj" "$W/stage5/vc.obj" "$W/stage5/men/men_in.obj" "$W/stage5/men/men_out.obj" "$W/stage3/m2.obj" "$W/stage5/check.json" \
  2>&1 | grep -v "^$" | grep -v "^Blender "
