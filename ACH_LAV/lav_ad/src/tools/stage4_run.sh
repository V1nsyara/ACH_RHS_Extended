#!/bin/sh
# Этап 4 целиком (без рендеров): текстуры донора -> PNG, развёртка, запекание, корпус, краска, материалы, PAA, PSD, проверки.
# Из папки lav_ad:  sh src/tools/stage4_run.sh <tmp> <python с numpy и Pillow>      (пути полные, через /)
set -e
T="$1"; PY="$2"
ROOT="$(pwd -W 2>/dev/null || pwd)"
BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
I2P="D:/SteamLibrary/steamapps/common/Arma 3 Tools/ImageToPAA/ImageToPAA.exe"
LAV="$ROOT/../addons/ACH_LAV"
M="$ROOT/models"
export PYTHONIOENCODING=utf-8
mkdir -p "$T/lavpng" "$T/paaback"

# PNG донора (наш LAV-25)
for f in "$LAV"/data/*_co.paa "$LAV"/data/*_ca.paa "$LAV"/data/lavbody*.paa "$LAV"/equipment/*_co.paa "$LAV"/equipment/*_ca.paa; do
  [ -f "$f" ] || continue
  n=$(basename "$f" .paa)
  [ -f "$T/lavpng/$n.png" ] || "$I2P" "$(cygpath -w "$f")" "$(cygpath -w "$T/lavpng/$n.png")" >/dev/null 2>&1
done
node src/tools/lav_tex_obj.js "$LAV/ACH_LAV_25.p3d" "res 1" "$T/lav25/res1.obj" >/dev/null
node src/tools/lav_tex_obj.js "$LAV/ACH_LAV_25.p3d" "View Cargo" "$T/lav25/vc.obj" >/dev/null
"$PY" src/tools/lav_paint.py "$T/lavpng" "$T/lav25/res1.obj" "$T/paint.json"

# развёртка и запекание
node src/tools/hull_build.js "$LAV/ACH_LAV_25.p3d" "$T/s4/dump.p3d" --dump "$T/hull_extra.json" | head -1
"$BL" -b --factory-startup -P src/blender/textures/unwrap.py -- "$M" "$T/hull_extra.json" | grep -E "тел|образцов|площадь|граней|DONE|Error"
"$BL" -b --factory-startup "$T/atlas.blend" -P src/blender/textures/bake.py -- "$M" "$T/maps" | grep -E "атлас|DONE|Error"

# корпус с раскладкой и корпус без своего атласа (для сверки)
node src/tools/hull_build.js "$LAV/ACH_LAV_25.p3d" "$T/s4/hull.p3d" | head -2
node src/tools/hull_build.js "$LAV/ACH_LAV_25.p3d" "$T/base3/hull.p3d" --no-own | head -1
node src/tools/lav_tex_obj.js "$T/s4/hull.p3d" "res 1" "$T/s4/res1.obj" >/dev/null
node src/tools/lav_tex_obj.js "$T/s4/hull.p3d" "View Gunner" "$T/s4/vg.obj" >/dev/null

# краска, материалы, PAA
"$PY" src/tools/ad_textures.py "$T/maps" "$M" "$T/lavpng" "$T/lav25/res1.obj" "$T/lav25/vc.obj" "$T/paint.json" "$T/tex" "$ROOT/data"
"$PY" src/tools/ad_materials.py "$LAV/data" "$M" "$T/tex" "$ROOT/data"
for f in data/*.paa; do n=$(basename "$f" .paa); "$I2P" "$(cygpath -w "$ROOT/$f")" "$(cygpath -w "$T/paaback/$n.png")" >/dev/null 2>&1; done

# PSD и проверки
pwsh -NoProfile -File src/tools/make_psd.ps1 "$T/tex" "$ROOT/src/psd/ach_lav_ad.psd" "$T/psdcheck"
mkdir -p src/renders/stage4
"$PY" src/tools/stage4_check.py "$ROOT" "$T" "$ROOT/src/renders/stage4/check.json"
echo STAGE4 DONE
