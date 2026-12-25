# Этап 5 целиком: манекены экипажа, проверки, рендеры, листы. stage5_run.sh <tmp>   (из ACH_HMMWV/avenger, Git Bash).
# <tmp> — после stage4_run.sh (s4/res1.obj, tex/, rhstex/, venv/). Позы RHS достаются из PBO в <tmp>/rtm.
set -e
W="$(cygpath -m "$1")"
BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
USA="D:/SteamLibrary/steamapps/common/Arma 3/!Workshop/@RHSUSAF/addons"
PY="${PY:-$W/venv/Scripts/python}"; export PYTHONIOENCODING=utf-8
mkdir -p "$W/rtm" "$W/s5"

[ -d "$W/rtm/hmmwv/anims" ] || rm -rf "$W/rtm/hmmwv"
[ -d "$W/rtm/hmmwv/anims" ] || hemtt utils pbo unpack -r "$USA/rhsusf_hmmwv.pbo" "$W/rtm/hmmwv" > /dev/null
[ -d "$W/rtm/stryker/anims" ] || rm -rf "$W/rtm/stryker"
[ -d "$W/rtm/stryker/anims" ] || hemtt utils pbo unpack -r "$USA/rhsusf_c_stryker.pbo" "$W/rtm/stryker" > /dev/null

echo '== манекены'
node src/tools/crew_obj.js "$W/rtm/hmmwv/anims" "$W/rtm/stryker/anims" models/turret/axes.json "$W/s5/men.obj" "$W/s5/men.json"
echo '== проверки'
# корпус с разбивкой по узлам (s4/res1.obj — для рендеров, без узлов)
node src/tools/donor_obj.js rhs "$W/s4/hull.p3d" "res 1" "$W/s5/hull_res1.obj" > /dev/null
"$BL" -b --factory-startup -P src/blender/turret_check.py -- models/turret/turret.obj "$W/s5/hull_res1.obj" "$W/s5/turret_check.json" | grep -E '^CHK|Error|Traceback'
"$BL" -b --factory-startup -P src/blender/stage5_check.py -- models/turret/turret.obj "$W/s5/hull_res1.obj" "$W/s5/men.obj" "$W/s5/men.json" "$W/s5/check.json" | grep -E '^CHK|Error|Traceback'
echo '== рендеры и листы'
rm -rf "$W/s5/r"
"$BL" -b --factory-startup -P src/blender/stage5_render.py -- "$W" models "$W/tex" "$W/s5/r" | grep -E '^RENDERS|Error|Traceback'
"$PY" src/tools/stage5_sheets.py "$W/s5/r" src/renders/stage5
cp "$W/s5/check.json" src/renders/stage5/check.json
