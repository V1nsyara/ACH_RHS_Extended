# Этап 5 целиком: донор и формы этапа 3 -> манекены в позах донора -> проверка, варианты, рендеры -> листы.
# Не трогает addons и data (stage4_run.sh НЕ запускать: он перезапишет принятые data).
# PY=<python с Pillow> bash stage5_run.sh <папка prepare.sh> <новая рабочая папка>
# Нужны RTM в <рабочая>/rtm: из папки донора (rhs_c_sprut/x/anims) и из PBO (см. ниже, команды hemtt).
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$HERE/.."
ROOT="$SRC/../.."                                   # ACH_RHS_Extended
W="$(cygpath -m "$1")"
R="$(cygpath -m "$2")"
PY="${PY:?задайте PY — python с пакетом Pillow}"
BLENDER="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
RHS="${RHS:-/d/SteamLibrary/steamapps/common/Arma 3/!Workshop/@RHSAFRF/addons}"
A3="${A3:-/d/SteamLibrary/steamapps/common/Arma 3}"
mkdir -p "$R/rtm" "$R/render"
blend() { "$BLENDER" -b --factory-startup --python-exit-code 1 -P "$(cygpath -w "$SRC/blender/$1")" -- "${@:2}" > "$R/$(basename "$1").log" || { tail -30 "$R/$(basename "$1").log"; exit 1; }; }

# RTM поз: донор (в люке и FFV), RHS (высунувшиеся с личным оружием), ванильные (высунувшиеся с оружием машины)
cp "$W"/rhs_c_sprut/x/anims/rhs_sprut_gunner.rtm "$W"/rhs_c_sprut/x/anims/rhs_sprut_commander.rtm "$R/rtm/"
hemtt utils pbo extract "$RHS/rhs_c_t72.pbo" 'anim\T72_driver.rtm' "$R/rtm/T72_driver.rtm" > /dev/null
hemtt utils pbo extract "$RHS/rhs_c_bmp3.pbo" 'anims\2s25_commander_out.rtm' "$R/rtm/2s25_commander_out.rtm" > /dev/null
hemtt utils pbo extract "$RHS/rhs_c_bmp3.pbo" 'anims\bmd4_commander_out.rtm' "$R/rtm/bmd4_commander_out.rtm" > /dev/null
for f in mbt2_slot2a mbt2_slot2b driver_apcwheeled2_out; do
  hemtt utils pbo extract "$A3/Addons/cargoposes_f.pbo" 'anim\'$f'.rtm' "$R/rtm/$f.rtm" > /dev/null
done

# формы этапа 3 (принятые; new.obj должен совпасть с src/models/own.obj)
node "$HERE/mortars.js" "$W" "$R/tubes.obj" "$R/tubes.json" > "$R/mortars.log"
node "$HERE/gun.js" "$W" "$R/gun.obj" "$R/gun.json" > "$R/gun.log"
node "$HERE/stage2_donor.js" "$R/donor.obj" "$R/donor.json" > "$R/donor.log"
blend shape/details.py "$R/donor.obj" "$R/tubes.json" "$R/new.obj" "$R/new.json" "$R/gun.json"
cmp "$R/new.obj" "$SRC/models/own.obj" && echo "new.obj = own.obj"

node "$HERE/crew5_obj.js" "$R/rtm" "$R/crew5.obj" "$R/crew5.json"
ARGS=("$R/donor.obj" "$R/donor.json" "$R/new.obj" "$R/new.json" "$R/tubes.obj,$R/gun.obj" "$R/crew5.obj" "$R/crew5.json")
blend stage5_check.py "${ARGS[@]}" "$R/check.json"
blend stage5_options.py "${ARGS[@]}" "$R/options.json"
blend stage5_modshift.py "${ARGS[@]}" "$R/modshift.json"
blend stage5_render.py "${ARGS[@]}" "$R/render"
mkdir -p "$SRC/renders/stage5"
"$PY" "$(cygpath -w "$HERE/stage5_sheets.py")" "$R/render" "$(cygpath -m "$SRC/renders/stage5")"
node "$HERE/stage5_trim.js" "$R" "$SRC/renders/stage5"
echo STAGE5 DONE
