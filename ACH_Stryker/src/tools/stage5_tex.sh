# Этап 5: развёртка, запекание, текстуры и материалы башни и салона. Запускать ПОСЛЕ stage5_run.sh
# (turret.py и interior.py пишут OBJ без развёртки). Долго: несколько минут, запускать в фоне.
#   sh src/tools/stage5_tex.sh <tmp>
set -e
W="$1"; P="$(cd "$(dirname "$0")/../.." && pwd -W 2>/dev/null || pwd)"
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
PY="$W/pilvenv/Scripts/python.exe"
mkdir -p "$W/stage4/maps" "$W/stage4/tex" "$W/stage5/maps" "$W/stage5/tex"
bake() { "$B" -b --factory-startup -P "$P/src/blender/turret/unwrap_bake.py" -- "$@" 2>&1 | grep -E "площадь|готово|Error|Traceback|File \"" ; }
bake "$P/src/models/turret/turret.blend" "$P/src/models/turret" "$W/stage4/maps" 4096 turret
"$PY" "$P/src/tools/turret_textures.py" "$W/stage4/maps" "$W/rhspng" "$W/stage1/new/res1.obj" "$W/stage4/tex" "$P/addons/ACH_Stryker/data" --paa
bake "$P/src/models/interior/interior.blend" "$P/src/models/interior" "$W/stage5/maps" 2048 interior
"$PY" "$P/src/tools/interior_textures.py" "$W/stage5/maps" "$W/rhspng" "$W/stage5/vc.obj" "$W/stage5/tex" "$P/addons/ACH_Stryker/data" --paa
node "$P/src/tools/turret_materials.js" "$P/addons/ACH_Stryker/data"
echo "STAGE5_TEX готово"
