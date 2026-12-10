# Этап 6: рендеры из декомпиляции и листы. Нужен stage6_run.sh.
#   sh src/tools/stage6_images.sh <tmp>
set -e
W="$1"; P="$(cd "$(dirname "$0")/../.." && pwd -W 2>/dev/null || pwd)"
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
D="$W/stage6/dec/ACH_Stryker_M1128_M2.p3d"; O="$W/stage6/obj"
lod() { node "$P/src/tools/mlod_obj.js" "$D" "$1" "$O/$2.obj" >/dev/null; }
lod "res 1" res1; lod "res 2" res2; lod "res 3" res3; lod "View Gunner" vgunner
lod "Shadow 10000" shadow; lod "Geometry" geometry; lod "Fire Geometry" fire; lod "Geometry PhysX" geophys
"$B" -b --factory-startup -P "$P/src/blender/stage6_render.py" -- "$O" "$W/rhspng" "$W/stage4/tex" "$W/stage5/tex" "$W/stage6/renders" 2>&1 | grep -E "Error|Traceback|File \"" || true
"$W/pilvenv/Scripts/python.exe" "$P/src/tools/stage6_sheets.py" "$W/stage6/renders" "$P/src/renders/stage6"
