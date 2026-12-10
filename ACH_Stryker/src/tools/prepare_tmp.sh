# Подготовить временную папку (Git Bash). Запуск: sh src/tools/prepare_tmp.sh <tmp>   (<tmp> — полный путь вида C:/...)
# Делает всё из HANDOFF.md: Python с Pillow, распаковка RHS, MLOD, корпус этапа 1, M2, PNG текстур RHS.
set -e
W="$1"; [ -n "$W" ] || { echo "sh prepare_tmp.sh <tmp>"; exit 1; }
cd "$(dirname "$0")/../.."
RHS="D:/SteamLibrary/steamapps/common/Arma 3/!Workshop/@RHSUSAF/addons"
A3="D:/SteamLibrary/steamapps/common/Arma 3"
PAA="D:/SteamLibrary/steamapps/common/Arma 3 Tools/ImageToPAA/ImageToPAA.exe"
PY="C:/Users/V1nsyara/AppData/Roaming/uv/python/cpython-3.14.6-windows-x86_64-none/python.exe"
DEP=T:/Arma3/Разбинаривание/Dep3d.exe
mkdir -p "$W/stage1/new" "$W/stage1/noant" "$W/stage3" "$W/stage4" "$W/stage5" "$W/m2" "$W/rhspng"
[ -x "$W/pilvenv/Scripts/python.exe" ] || { "$PY" -m venv "$W/pilvenv"; "$W/pilvenv/Scripts/python.exe" -m pip install -q --only-binary=:all: pillow numpy; }
[ -d "$W/pbo_stryker" ] || hemtt utils pbo unpack -r "$RHS/rhsusf_stryker.pbo" "$W/pbo_stryker" >/dev/null
[ -d "$W/ccfg/u" ] || hemtt utils pbo unpack -r "$RHS/rhsusf_c_stryker.pbo" "$W/ccfg/u" >/dev/null
"$DEP" "$W/pbo_stryker/rhsusf_m1126_m2.p3d" -o "$W/mlod" --rvmat >/dev/null
node src/tools/hull_build.js "$W/mlod/rhsusf_m1126_m2.p3d" "$W/stage1/hull.p3d" >/dev/null
node src/tools/mlod_obj.js "$W/stage1/hull.p3d" "res 1" "$W/stage1/new/res1.obj"
node src/tools/mlod_obj.js "$W/stage1/hull.p3d" "View Cargo" "$W/stage1/new/vc.obj"
node src/tools/clearance_copy.js "$W/stage1/hull.p3d" "$W/stage1/noant.p3d"
node src/tools/mlod_obj.js "$W/stage1/noant.p3d" "res 1" "$W/stage1/noant/res1.obj"
[ -f "$W/m2/M2_nobelt.p3d" ] || hemtt utils pbo extract "$RHS/rhsusf_m1a2.pbo" M2_nobelt.p3d "$W/m2/M2_nobelt.p3d" >/dev/null
"$DEP" "$W/m2/M2_nobelt.p3d" -o "$W/m2/mlod" >/dev/null
node src/tools/mlod_obj.js "$W/m2/mlod/M2_nobelt.p3d" "res 1" "$W/stage3/m2.obj" m2
for f in "$W"/pbo_stryker/data/*.paa; do
  b=$(basename "$f" .paa)
  case "$b" in
    rhsusf_m1126_hull*_co|rhsusf_m1126_slat*_co|rhsusf_m1126_parts*_co|rhsusf_m1126_acc*_co|rhsusf_m1126_wheels*_co|rhsusf_m1126_crows*_co|*_ca|rhsusf_m1126_hull_nohq|stryker_interior*)
      [ -f "$W/rhspng/$b.png" ] || "$PAA" "$f" "$W/rhspng/$b.png" >/dev/null ;;
  esac
done
[ -f "$W/m2_co.paa" ] || hemtt utils pbo extract "$A3/Addons/soft_f.pbo" "Offroad_01\\Data\\m2_co.paa" "$W/m2_co.paa" >/dev/null
"$PAA" "$W/m2_co.paa" "$W/rhspng/m2_co.png" >/dev/null
echo "временная папка готова: $W"
