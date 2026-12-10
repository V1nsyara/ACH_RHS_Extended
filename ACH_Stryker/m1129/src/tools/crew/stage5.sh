# Этап 5 целиком: подбор поз, переходы, RTM и crew.json, проверки, рендеры, листы. Из папки ACH_Stryker/m1129 (Git Bash):
#   sh src/tools/crew/stage5.sh <tmp>          (<tmp> — папка после prepare_tmp.sh, путь вида C:/...)
#   sh src/tools/crew/stage5.sh <tmp> check    только RTM из готовых поз, проверки и листы (без подбора)
set -e
W="$1"; [ -n "$W" ] || { echo "sh stage5.sh <tmp> [check]"; exit 1; }
V="$W/venv/Scripts/python.exe"
BL="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
P=src/models/crew/poses.json
A="$W/ccfg/stryker/anims"
export PYTHONIOENCODING=utf-8
if [ "$2" != check ]; then
  "$V" src/tools/crew/poses.py "$W/s5/data.json" "$W" "$P"
  "$V" -W error::RuntimeWarning src/tools/crew/transitions.py "$W/s5/data.json" "$P"
fi
node src/tools/crew/write_rtm.js "$A" "$P" ../addons/ACH_Stryker/anim src/models/crew/crew.json "$W/s5/dump.json"
rm -f "$W/s5/check.json"
"$BL" -b --factory-startup -P src/blender/crew/stage5_check.py -- "$W/s5/data.json" "$P" "$W/s5/dump.json" "$W" "$W/s5/check.json" | grep -E "^---|CHECK|Error|Traceback"
rm -rf "$W/s5/r"
"$BL" -b --factory-startup -P src/blender/crew/stage5_render.py -- "$W/s5/data.json" "$P" "$W/s5/dump.json" "$W" "$W/s5/r" | grep -E "RENDERS|Error|Traceback"
mkdir -p src/renders/stage5
cp "$W/s5/check.json" src/renders/stage5/check.json
"$V" src/tools/stage5_sheets.py "$W/s5/r" src/renders/stage5/check.json src/renders/stage5
