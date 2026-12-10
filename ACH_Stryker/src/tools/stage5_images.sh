# Этап 5: рендеры и листы src/renders/stage5. Нужны stage5_run.sh и stage5_tex.sh.
#   sh src/tools/stage5_images.sh <tmp> [имена кадров через запятую]
set -e
W="$1"; P="$(cd "$(dirname "$0")/../.." && pwd -W 2>/dev/null || pwd)"
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
PY="$W/pilvenv/Scripts/python.exe"
cat > "$W/stage5/scene.json" <<EOF
{"hull": "$W/stage5/vc.obj", "hull_out": "$W/stage5/res1.obj", "turret": "$P/src/models/turret/turret.obj",
 "interior": "$P/src/models/interior/interior.obj", "m2": "$W/stage3/m2.obj", "pivots": "$P/src/models/turret/pivots.json",
 "men_in": "$W/stage5/men/men_in.obj", "men_out": "$W/stage5/men/men_out.obj", "rhs_png": "$W/rhspng",
 "turret_png": "$W/stage4/tex", "interior_png": "$W/stage5/tex"}
EOF
"$B" -b --factory-startup -P "$P/src/blender/stage5_render.py" -- "$W/stage5/scene.json" "$W/stage5/renders" ${2:+"$2"} 2>&1 | grep -E "Error|Traceback|File \"" || true
"$PY" "$P/src/tools/stage5_sheets.py" "$W/stage5/renders" "$P/src/renders/stage5"
