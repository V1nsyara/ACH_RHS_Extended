#!/bin/bash
# Этап 5: расчёт и боеукладка. Из папки после stage4_render.sh (нужны <tmp>/s3, s4, out, rhstex, rvmat_txt).
#   bash stage5_render.sh <tmp>          модель, краска боеукладки, RTM, проверки, рендеры, листы (позы — готовые src/models/crew/poses.json)
#   bash stage5_render.sh <tmp> poses    сначала заново подобрать позы (около двух минут, 6 процессов) и ЗАМЕНИТЬ ими poses.json:
#                                         поза выйдет годная, но не та же, что принята
#   bash stage5_render.sh <tmp> check    то же без рендеров
# NOPSD=1 — без Photoshop.
# Нужны как на этапе 4: RHSUSAF, hemtt, node, Blender, Arma 3 Tools, Dep3d; python с numpy, Pillow и scipy в <tmp>/venv.
# Выход: ../models/{axes.json,model.cfg} (сверяются), ../models/crew/anim, ../../data/ach_hmmwv_hk_ammo*, ../psd/ach_hmmwv_hk_ammo.psd, ../renders/stage5, <tmp>/s5.
# addons/, config.cpp, общий model.cfg и сборка не трогаются.
set -e
src="$(cd "$(dirname "$0")/.." && { pwd -W 2>/dev/null || pwd; })"
hk="$(dirname "$src")"
tmp="$(cd "$1" && { pwd -W 2>/dev/null || pwd; })"; mode="$2"
GAME="${ARMA3:-D:/SteamLibrary/steamapps/common/Arma 3}"
RHS="${RHS:-$GAME/!Workshop/@RHSUSAF/addons}"
HELI="${HELI:-$(ls "$GAME"/*/[Aa]ddons/cargoposes_f_heli.pbo 2>/dev/null | head -1)}"
TOOLS="${ARMA3TOOLS:-D:/SteamLibrary/steamapps/common/Arma 3 Tools}"
BL="${BLENDER:-C:/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
PY="${PY:-$tmp/venv/Scripts/python.exe}"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
py() { "$PY" -X utf8 "$@"; }
s4="$tmp/s4"; s5="$tmp/s5"; T="$src/tools"; axes="$src/models/axes.json"; cfg="$src/models/model.cfg"
mkdir -p "$s5/ammo" "$s5/check" "$s5/tex" "$tmp/rtm/stryker" "$tmp/rtm/van"
blend() { local log="$s5/$1.log"; shift; "$BL" -b --factory-startup "$@" > "$log" 2>&1 || { tail -20 "$log"; exit 1; }
          if grep -q Traceback "$log"; then tail -20 "$log"; exit 1; fi; }

echo '== позы доноров (только читаются, в мод не идут)'
x() { [ -f "$tmp/$3" ] || hemtt utils pbo extract "$1" "$2" "$tmp/$3" > /dev/null; }
for n in HMWVW_Cargo HMWVW_KIA_Cargo HMWVW_Driver HMWVW_KIA_Driver HMMWV_Cargo_V1 HMMWV_Cargo_V2 HMMWV_Cargo_V3 HMMWV_Cargo_V4 HMMWV_Cargo_V5; do
  x "$RHS/rhsusf_hmmwv.pbo" 'anims\'"$n.rtm" "rtm/$n.rtm"; done
x "$RHS/rhsusf_c_m11xx.pbo" 'anims\rhs_M11XX_CoDriver.rtm' rtm/rhs_M11XX_CoDriver.rtm
x "$GAME/Addons/cargoposes_f.pbo" 'Anim\passenger_flatground_KIA.rtm' rtm/passenger_flatground_kia.rtm
for n in gunner_in gunner_in_kia driver_in tc_in tc_in_kia tc_turnin tc_turnout; do x "$RHS/rhsusf_c_stryker.pbo" 'anims\stryker_m1126_'"$n.rtm" "rtm/stryker/stryker_m1126_$n.rtm"; done
x "$RHS/rhsusf_c_stryker.pbo" 'anims\stryker_m1134_m240_gunner.rtm' rtm/stryker/stryker_m1134_m240_gunner.rtm
for n in Idle Aim; do x "$HELI" 'Anim\vehicle_turnout_2'"$n.rtm" "rtm/van/vt2${n,,}.rtm"; done
data="$s5/data.json"
node "$T/crew/refs.js" "$tmp/rtm" "$tmp"/rtm/*.rtm -- "$data"
if [ ! -f "$tmp/rhstex/rhs_m14b2_catridge_co.png" ]; then
  x "$RHS/rhsusf_c_heavyweapons.pbo" 'data\rhs_m14b2_catridge_co.paa' rhstex/rhs_m14b2_catridge_co.paa
  "$TOOLS/ImageToPAA/ImageToPAA.exe" "$tmp/rhstex/rhs_m14b2_catridge_co.paa" "$tmp/rhstex/rhs_m14b2_catridge_co.png" > /dev/null
fi

echo '== боеукладка и прокси поверх модели этапа 4'
cmp "$tmp/s3/axes.json" "$axes"; cmp "$tmp/s3/model.cfg" "$cfg"
mem="$tmp/s3/ACH_HMMWV_Hawkeye.memory.json"; donor="$tmp/out/m1152/m1152.p3d"; model="$s5/ACH_HMMWV_Hawkeye.p3d"
node "$T/ammo_build.js" dump "$s4/ACH_HMMWV_Hawkeye.p3d" "$s5/ammo/own.json"
blend unwrap -P "$src/blender/stage4_unwrap.py" -- "$s5/ammo/own.json" "$s5/ammo/uv" "$s5/ammo/atlas.blend" 1024
node "$T/ammo_build.js" build "$s4/ACH_HMMWV_Hawkeye.p3d" "$donor" "$s5/ammo/uv/own_uv.json" "$axes" "$model"
node "$T/paint_obj.js" "$model" "res 1" "$s5/hk.obj" > /dev/null
[ -f "$s4/rhs.obj" ] && cp "$s4/rhs.obj" "$s5/rhs.obj" && cp "$s4/rhs.textures.json" "$s5/" || node "$T/paint_obj.js" "$donor" "res 1" "$s5/rhs.obj" > /dev/null
(
  blend bake "$s5/ammo/atlas.blend" -P "$src/../../avenger/src/blender/textures/bake.py" -- "$s5/ammo" "$s5/ammo/maps"
  py "$T/ammo_tex.py" "$s5/ammo" "$s4/paint.json" "$tmp/rhstex" "$s5/tex" "$hk/data" --paa
  py "$T/materials.py" "$tmp/rvmat_txt" "$hk/data" ammo
) & paint=$!

if [ "$mode" = poses ]; then
  echo '== подбор поз'
  for w in gunner loader; do py "$T/crew/hk_poses.py" "$data" "$s5/hk.obj" "$axes" "$s5/$w.json" $w 6; done
  py -c "import json,sys; json.dump({w: json.load(open(sys.argv[1] + '/%s.json' % w, encoding='utf-8')) for w in ('gunner', 'loader')}, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))" "$s5" "$src/models/crew/poses.json"
fi
echo '== RTM'
node "$T/crew/write_rtm.js" "$tmp/rtm/stryker/stryker_m1126_gunner_in.rtm" "$axes" "$src/models/crew/poses.json" "$src/models/crew/anim" "$s5/dump.json"

echo '== проверки'
rm -f "$s5"/check/*.json; jobs_=()
check() { # <имя результата> <model.cfg> <memory.json> <часть>
  "$BL" -b --factory-startup -P "$src/blender/stage5_check.py" -- "$s5/hk.obj" "$axes" "$2" "$3" "$data" "$s5/dump.json" "$s5/rhs.obj" "$s5/check/$1.json" $4 > "$s5/check/$1.log" 2>&1; }
for p in stand seat move ammo; do check $p "$cfg" "$mem" $p & jobs_+=($!); done
wait $paint                                                      # проверке модели нужны готовые PAA
{ node "$T/stage5_check.js" "$s4/ACH_HMMWV_Hawkeye.p3d" "$model" "$donor" "$cfg" "$axes" "$hk/data" "$s5/check" > "$s5/check/model.log" 2>&1 || true
  check move_odol "$s5/check/odol/deb/model.cfg" "$s5/check/odol/deb/memory.json" move; } & jobs_+=($!)
wait "${jobs_[@]}" || true
for p in stand seat move ammo move_odol; do grep -q "CHECK done" "$s5/check/$p.log" || { tail -20 "$s5/check/$p.log"; exit 1; }; done
failed=0; py "$T/stage5_table.py" "$s5" || failed=1
[ "$mode" = check ] && { echo "STAGE5 CHECK DONE, провалов: $failed"; exit $failed; }

if [ -z "$NOPSD" ]; then
  echo '== PSD боеукладки'
  pwsh -NoProfile -File "$src/../../avenger/src/tools/make_psd.ps1" "$s5/tex" "$src/psd/ach_hmmwv_hk_ammo.psd" "$s5/psd_check" \
    '{name:"ach_hmmwv_hk_ammo",prefix:"ammo_",common:"Общее: выстрелы",uv:"Развёртка (UV): боеукладка"}'
fi
echo '== рендеры и листы'
rm -rf "$s5/r"
for part in flat wdl des; do blend "render_$part" -P "$src/blender/stage5_render.py" -- "$s5" "$s4/tex" "$tmp/rhstex" "$axes" "$s5/r" $part & done; wait
for part in flat wdl des; do grep -q "RENDERS DONE" "$s5/render_$part.log" || { tail -20 "$s5/render_$part.log"; exit 1; }; done
py "$T/stage5_sheets.py" "$s5" "$src/renders/stage5"
echo "STAGE5 DONE, провалов: $failed"; exit $failed
