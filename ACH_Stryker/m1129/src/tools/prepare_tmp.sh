# Восстановить временную папку (Git Bash). Запуск: sh src/tools/prepare_tmp.sh <tmp>   (<tmp> — полный путь вида C:/...)
# Делает: Python с пакетами, распаковку RHS, MLOD, PNG текстур RHS, образец Broken Arrow, замеры этапа 0, корпус этапа 1.
# Уже распакованный бандл BA можно переиспользовать: CAB=<папка> sh src/tools/prepare_tmp.sh <tmp>
# Без образца BA (сборка и проверки): NOBA=1 sh src/tools/prepare_tmp.sh <tmp>
set -e
W="$1"; [ -n "$W" ] || { echo "sh prepare_tmp.sh <tmp>"; exit 1; }
cd "$(dirname "$0")/../.."
RHS="D:/SteamLibrary/steamapps/common/Arma 3/!Workshop/@RHSUSAF/addons"
PAA="D:/SteamLibrary/steamapps/common/Arma 3 Tools/ImageToPAA/ImageToPAA.exe"
PY="C:/Users/V1nsyara/AppData/Roaming/uv/python/cpython-3.14.6-windows-x86_64-none/python.exe"
BA="G:/SteamLibrary/steamapps/common/broken_arrow/BrokenArrow_Data/StreamingAssets/aa/PC"
BLENDER="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
DEP=T:/Arma3/Разбинаривание/Dep3d.exe
ST=../src/tools
CAB="${CAB:-$W/cab}"
mkdir -p "$W/rhspng" "$W/s1/rhs" "$W/s1/new" "$W/s1/r"
[ -x "$W/venv/Scripts/python.exe" ] || { "$PY" -m venv "$W/venv"; "$W/venv/Scripts/python.exe" -m pip install -q --only-binary=:all: UnityPy numpy Pillow lz4; }
V="$W/venv/Scripts/python.exe"

echo "== RHS"
[ -d "$W/pbo_stryker" ] || hemtt utils pbo unpack -r "$RHS/rhsusf_stryker.pbo" "$W/pbo_stryker" >/dev/null
[ -d "$W/ccfg/stryker" ] || hemtt utils pbo unpack -r "$RHS/rhsusf_c_stryker.pbo" "$W/ccfg/stryker" >/dev/null
[ -f "$W/mlod/rhsusf_m1126_m2.p3d" ] || "$DEP" "$W/pbo_stryker/rhsusf_m1126_m2.p3d" -o "$W/mlod" --rvmat >/dev/null
M="$W/mlod/rhsusf_m1126_m2.p3d"
node $ST/mlod_obj.js "$M" "res 1" "$W/m1126_res1.obj" >/dev/null
node $ST/mlod_obj.js "$M" "res 1" "$W/s1/rhs/res1.obj" >/dev/null
node $ST/mlod_obj.js "$M" "View Cargo" "$W/s1/rhs/vc.obj" >/dev/null
for f in "$W"/pbo_stryker/data/*.paa; do
  b=$(basename "$f" .paa)
  case "$b" in
    rhsusf_m1126_hull*_co|rhsusf_m1126_slat*_co|rhsusf_m1126_parts*_co|rhsusf_m1126_acc*_co|rhsusf_m1126_wheels*_co|*_ca|rhsusf_m1126_hull_nohq|stryker_interior*)
      [ -f "$W/rhspng/$b.png" ] || "$PAA" "$f" "$W/rhspng/$b.png" >/dev/null 2>&1 || echo "не переведена: $b" ;;
  esac
done

if [ -z "$NOBA" ]; then          # NOBA=1 — без образца BA: для сборки (этапы 5–7) он не нужен
echo "== образец Broken Arrow (долго, около 7 ГБ)"
[ -d "$CAB" ] || "$V" $ST/ba_unpack.py "$(ls "$BA"/units_assets_all_*.bundle | head -1)" "$CAB" >/dev/null
[ -f "$W/ba_mc/obj/hull.obj" ] || "$V" src/tools/ba_export_mc.py "$(cd $ST && pwd -W)" "$CAB" "$W/ba_mc"
"$BLENDER" -b --factory-startup -P src/blender/stage0_measure.py -- "$W/ba_mc/obj/hull.obj" "$W/m1126_res1.obj" "$W/stage0" 2>&1 | grep -E "measure|renders|Error|Traceback" || true

fi
echo "== корпус этапа 1"
node src/tools/hull_build.js "$M" "$W/s1/hull.p3d" > "$W/s1/build.log"
node src/tools/opening_check.js "$W/s1/hull.p3d"
node $ST/mlod_obj.js "$W/s1/hull.p3d" "res 1" "$W/s1/new/res1.obj" >/dev/null
node $ST/mlod_obj.js "$W/s1/hull.p3d" "View Cargo" "$W/s1/new/vc.obj" >/dev/null
node src/tools/lid_obj.js "$W/s1/hull.p3d" "$W/s1/lids.obj" "$W/s1/hull_nolid.obj"

echo "== пулемёт M240B из RHS (этап 3)"
mkdir -p "$W/m240/pbo" "$W/m240/mlod"
[ -f "$W/m240/pbo/m240B_vehiclepintle.p3d" ] || hemtt utils pbo extract "$RHS/rhsusf_weapons2.pbo" 'M240\m240B_vehiclepintle.p3d' "$W/m240/pbo/m240B_vehiclepintle.p3d" >/dev/null
[ -f "$W/m240/mlod/m240B_vehiclepintle.p3d" ] || "$DEP" "$W/m240/pbo/m240B_vehiclepintle.p3d" -o "$W/m240/mlod" --rvmat >/dev/null
node $ST/mlod_obj.js "$W/m240/mlod/m240B_vehiclepintle.p3d" "res 0" "$W/m240/pintle.obj" >/dev/null
mkdir -p "$W/m240/tex"                                  # текстуры M240B нужны рендерам этапа 4
for f in m240_co M240B_2K_co; do
  v='M240\data\'"$f.paa"
  [ -f "$W/m240/tex/$f.paa" ] || hemtt utils pbo extract "$RHS/rhsusf_weapons2.pbo" "$v" "$W/m240/tex/$f.paa" >/dev/null
  l=$(echo "$f" | tr A-Z a-z)
  [ -f "$W/rhspng/$l.png" ] || "$PAA" "$W/m240/tex/$f.paa" "$W/rhspng/$l.png" >/dev/null
done
echo "== этап 5: ванильные позы FFV и манекен"
mkdir -p "$W/van" "$W/s5"
HELI="D:/SteamLibrary/steamapps/common/Arma 3/Heli/Addons/cargoposes_f_heli.pbo"
[ -f "$W/van/vt2idle.rtm" ] || hemtt utils pbo extract "$HELI" 'anim\Vehicle_TurnOut_2idle.rtm' "$W/van/vt2idle.rtm" >/dev/null
[ -f "$W/van/vt2aim.rtm" ] || hemtt utils pbo extract "$HELI" 'anim\Vehicle_TurnOut_2aim.rtm' "$W/van/vt2aim.rtm" >/dev/null
"$V" -c "import scipy" 2>/dev/null || "$V" -m pip install -q --only-binary=:all: scipy
node src/tools/crew/export.js "$W/ccfg/stryker/anims" "$W/van" "$W/s5/data.json"
echo "временная папка готова: $W"
