# Исходники донора в рабочей папке: PBO RHS -> распаковка -> Dep3d (MLOD) -> OBJ основного вида.
# bash prepare.sh <новая рабочая папка>
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$HERE/../../.."                                        # ACH_RHS_Extended
W="$1"
RHS="${RHS:-/d/SteamLibrary/steamapps/common/Arma 3/!Workshop/@RHSAFRF/addons}"
DEP3D="${DEP3D:-/t/Arma3/Разбинаривание/Dep3d.exe}"
[ -n "$W" ] || { echo "нужна рабочая папка"; exit 1; }
[ ! -e "$W" ] || { echo "папка уже есть: $W"; exit 1; }
mkdir -p "$W/rhs_obj"
for p in rhs_sprut rhs_c_sprut rhs_bmd_34; do
  hemtt utils pbo unpack -r "$RHS/$p.pbo" "$W/$p/x" > /dev/null
done
dep() {                                                      # <p3d> <папка выхода>
  mkdir -p "$2"
  (cd "$2" && "$DEP3D" "$(cygpath -w "$1")" -o "$(cygpath -w "$2")" --rvmat > dep3d.log)
}
# пулемёт модуля (этап 3): только нужные файлы — rhs_weapons большой
one() {                                                      # <pbo> <файл в pbo> <выход>
  mkdir -p "$(dirname "$3")"
  hemtt utils pbo extract "$RHS/$1.pbo" "$2" "$3" > /dev/null
}
one rhs_heavyweapons 'mg\rhs_pkt.p3d' "$W/rhs_guns/mg/rhs_pkt.p3d"
one rhs_heavyweapons 'mg\data\rhs_pkt_co.paa' "$W/rhs_guns/mg/rhs_pkt_co.paa"
one rhs_weapons 'pkm\pkm.p3d' "$W/rhs_guns/pkm/pkm.p3d"
one rhs_weapons 'pkm\PKM_co.paa' "$W/rhs_guns/pkm/PKM_co.paa"
one rhs_weapons 'pkm\7.62x54r_co.paa' "$W/rhs_guns/pkm/7.62x54r_co.paa"
dep "$W/rhs_sprut/x/rhs_sprut.p3d" "$W/mlod"
dep "$W/rhs_bmd_34/x/rhs_bmd_4m.p3d" "$W/mlod_bmd4m"
dep "$W/rhs_guns/mg/rhs_pkt.p3d" "$W/mlod_pkt"
dep "$W/rhs_guns/pkm/pkm.p3d" "$W/mlod_pkm"
node "$ROOT/ACH_Stryker/src/tools/mlod_obj.js" "$W/mlod/rhs_sprut.p3d" "res 1" "$W/rhs_obj/rhs_res1.obj" rhs
node "$ROOT/ACH_Stryker/src/tools/mlod_obj.js" "$W/mlod_bmd4m/rhs_bmd_4m.p3d" "res 1" "$W/rhs_obj/bmd4m_res1.obj" bmd
