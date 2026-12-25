#!/bin/bash
# Этап 4 целиком с чистой папки: доноры RHS, модель этапа 3, замер краски, развёртка, запекание, текстуры, материалы,
# нанесение, PSD, проверки, рендеры, листы.
# bash stage4_render.sh <tmp>   Git Bash. <tmp> — любая папка (можно пустая). Нужны: RHSUSAF, hemtt, node, Blender,
# Arma 3 Tools (ImageToPAA, Binarize), Dep3d, Photoshop (NOPSD=1 — без него: PSD не пересобираются и не проверяются),
# python с numpy и Pillow: <tmp>/venv или PY=<python>. Пути: RHS, ARMA3TOOLS, DEP3D, BLENDER.
# Выход: ../../data (PAA и rvmat), ../psd, ../renders/stage4, <tmp>/s3 и <tmp>/s4 (модель с краской).
# addons/, config.cpp, общий model.cfg и сборка не трогаются; src/models только сверяется.
set -e
src="$(cd "$(dirname "$0")/.." && { pwd -W 2>/dev/null || pwd; })"
hk="$(dirname "$src")"
mkdir -p "$1"
tmp="$(cd "$1" && { pwd -W 2>/dev/null || pwd; })"
RHS="${RHS:-D:/SteamLibrary/steamapps/common/Arma 3/!Workshop/@RHSUSAF/addons}"
TOOLS="${ARMA3TOOLS:-D:/SteamLibrary/steamapps/common/Arma 3 Tools}"
TOPAA="$TOOLS/ImageToPAA/ImageToPAA.exe"
DEP3D="${DEP3D:-T:/Arma3/Разбинаривание/Dep3d.exe}"
BL="${BLENDER:-C:/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
PY="${PY:-$tmp/venv/Scripts/python.exe}"
"$PY" -c "import numpy, PIL" || { echo "нужен python с numpy и Pillow: $tmp/venv или PY=<python>"; exit 1; }
export PYTHONDONTWRITEBYTECODE=1
py() { "$PY" -X utf8 "$@"; }
s3="$tmp/s3"; s4="$tmp/s4"; rhstex="$tmp/rhstex"
if [ -d "$s4" ] && [ ! -f "$s4/.stage4" ]; then echo "$s4 создана не этим скриптом"; exit 1; fi
rm -rf "$s4"
mkdir -p "$tmp/pbo" "$tmp/out" "$tmp/rtm" "$tmp/obj" "$rhstex" "$tmp/rvmat_txt" "$s3" "$s4/prev" "$s4/check"
touch "$s4/.stage4"
# Blender возвращает 0 и при ошибке скрипта, поэтому смотрим в журнал
blend() { local log="$s4/$1.log"; shift; "$BL" -b --factory-startup "$@" > "$log" 2>&1 || { tail -20 "$log"; exit 1; }
          if grep -q Traceback "$log"; then tail -20 "$log"; exit 1; fi; }
x() { [ -f "$tmp/$3" ] || hemtt utils pbo extract "$RHS/$1.pbo" "$2" "$tmp/$3" > /dev/null; }   # <pbo> <путь в PBO> <куда>

echo '== доноры RHS (только читаются, в мод не идут)'
x rhsusf_m11xx 'rhsusf_m1152.p3d' pbo/m1152.p3d
x rhsusf_heavyweapons 'M119_Howitzer\m119.p3d' pbo/m119.p3d
x rhsusf_hmmwv 'anims\HMWVW_Cargo.rtm' rtm/HMWVW_Cargo.rtm
x rhsusf_heavyweapons 'anim\M119_Commander.rtm' rtm/M119_Commander.rtm
for n in m1152 m119; do [ -f "$tmp/out/$n/$n.p3d" ] || "$DEP3D" "$tmp/pbo/$n.p3d" -o "$tmp/out/$n" --rvmat --no-pause > "$s4/dep_$n.log" 2>&1; done
# <pbo> <папка в PBO> <имена>: PAA -> PNG
tex() { local pbo="$1" dir="$2" n; shift 2
  for n in "$@"; do
    [ -f "$rhstex/$n.png" ] && continue
    x "$pbo" "$dir"'\'"$n.paa" "rhstex/$n.paa"
    "$TOPAA" "$rhstex/$n.paa" "$rhstex/$n.png" > /dev/null
  done; }
tex rhsusf_m11xx data rhsusf_M1151_Ext_d_CO rhsusf_M1151_Ext_wd_CO rhsusf_M1151_Ext_NOHQ rhsusf_M1151_Ext_smdi rhsusf_M1151_Ext_AS \
    rhsusf_M1151_Ext_ti_ca rhsusf_M1152M1165_d_CO rhsusf_M1152M1165_wd_CO rhsusf_M1152M1165_AS rhsusf_M1152M1165_SMDI \
    rhsusf_M1151_Acc_D_CO rhsusf_M1151_Acc_WD_CO rhsusf_M1151_Int_CO rhsusf_M1151_Int_wd_CO rhsusf_M1151_Tire_d_CO rhsusf_M1151_Tire_wd_CO
tex rhsusf_m11xx 'data\tacmarks' rhsusf_m11xx_tacmark1_d_ca
tex rhsusf_heavyweapons 'M119_Howitzer\data' m119_co m119_nohq m119_smdi m119_ti_ca
tex rhsusf_hmmwv textures A2_parts_D_co A2_parts_WD_co A2_parts_nohq m998_2drcargo_d_co m998_2drcargo_w_co m998_exterior_d_co \
    m998_exterior_w_co tile_exmetal_d_co tile_exmetal_co
tex rhsusf_matv data rhsusf_matv_kamaz_glass_ca
tex rhsusf_commskit Data CommKit_CO
tex rhsusf_socomauv Data M1239_Accessory_co
rvmat() { # <pbo> <папка в PBO> <имя>: rvmat -> текст
  x "$1" "$2"'\'"$3.rvmat" "rhstex/$3.rvmat"
  [ -f "$tmp/rvmat_txt/$3.rvmat" ] || hemtt utils config derapify "$rhstex/$3.rvmat" "$tmp/rvmat_txt/$3.rvmat" > /dev/null 2>&1 \
    || cp "$rhstex/$3.rvmat" "$tmp/rvmat_txt/$3.rvmat"; }
for n in rhsusf_M1151_Ext rhsusf_M1151_Ext_dam rhsusf_m11xx_destruction; do rvmat rhsusf_m11xx data "$n"; done
rvmat rhsusf_heavyweapons 'M119_Howitzer\data' m119

echo '== модель этапа 3 (axes.json и model.cfg — в <tmp>, с src/models только сверяются)'
model="$s3/ACH_HMMWV_Hawkeye.p3d"; axes="$src/models/axes.json"; cfg="$src/models/model.cfg"
node "$src/tools/hull_build.js" "$tmp/out/m1152/m1152.p3d" "$s3/hull.p3d" > "$s3/hull.log"
node "$src/tools/gun_build.js" "$s3/hull.p3d" "$tmp/out/m119/m119.p3d" "$s3/gun.p3d" "$s3/axes.json" > /dev/null
node "$src/tools/deploy_cfg.js" "$s3/gun.p3d" "$tmp/out/m1152/model.cfg" "$model" "$s3/axes.json" "$s3/model.cfg" > /dev/null
cmp "$s3/axes.json" "$axes"; cmp "$s3/model.cfg" "$cfg"
mem="$s3/ACH_HMMWV_Hawkeye.memory.json"

echo '== замер краски RHS'
node "$src/../../../ACH_LAV/lav_ad/src/tools/lav_tex_obj.js" "$tmp/out/m1152/m1152.p3d" "res 1" "$s4/rhs_uv.obj" > /dev/null
py "$src/tools/rhs_paint.py" "$s4/rhs_uv.obj" "$rhstex" "$s4/paint.json"

echo '== развёртка и запекание'
bake="$src/../../avenger/src/blender/textures/bake.py"
node "$src/tools/paint_dump.js" "$model" "$tmp/out/m1152/m1152.p3d" "$s4/own.json" "$s4/m119.obj"
blend unwrap -P "$src/blender/stage4_unwrap.py" -- "$s4/own.json" "$s4/uv" "$s4/atlas.blend" 2048
blend bake "$s4/atlas.blend" -P "$bake" -- "$s4" "$s4/maps"
blend m119 -P "$src/blender/stage4_m119.py" -- "$s4/m119.obj" "$s4/m119" "$s4/m119.blend"
blend bake119 "$s4/m119.blend" -P "$bake" -- "$s4/m119" "$s4/m119/maps"

echo '== текстуры, материалы, нанесение'
data="$hk/data"
py "$src/tools/textures.py" "$s4" "$s4/paint.json" "$rhstex" "$s4/tex" "$data" --paa
py "$src/tools/materials.py" "$tmp/rvmat_txt" "$data"
node "$src/tools/paint_build.js" "$model" "$tmp/out/m1152/m1152.p3d" "$s4/uv/own_uv.json" "$s4/ACH_HMMWV_Hawkeye.p3d"
if [ -z "$NOPSD" ]; then
  echo '== PSD'
  psd() { pwsh -NoProfile -File "$src/../../avenger/src/tools/make_psd.ps1" "$s4/tex" "$src/psd/$1.psd" "$s4/psd_check" "$2"; }
  psd ach_hmmwv_hk '{name:"ach_hmmwv_hk",common:"Общее: металл, виниловые подушки",uv:"Развёртка (UV): свои детали"}'
  psd ach_hmmwv_hk_m119 '{name:"ach_hmmwv_hk_m119",prefix:"m119_",common:"Общее: прицел, штоки (краска донора)",uv:"Развёртка (UV) донора M119"}'
fi

echo '== проверки модели и этапов 2–3'
node "$src/tools/stage4_check.js" "$model" "$s4/ACH_HMMWV_Hawkeye.p3d" "$tmp/out/m1152/m1152.p3d" "$cfg" "$data" "$s4/check" | grep -E "^(PASS|FAIL)"
cat > "$tmp/obj/men_fit.json" <<EOF
[
 {"role":"gunner","proxy":[0.55,0.558,-2.85],"rtm":"$tmp/rtm/M119_Commander.rtm"},
 {"role":"loader","proxy":[-0.45,0.558,-3.15],"rtm":"$tmp/rtm/M119_Commander.rtm"},
 {"role":"gunner_travel","proxy":[0.75,1.485,-0.467],"yaw":-90,"rtm":"$tmp/rtm/HMWVW_Cargo.rtm"},
 {"role":"loader_travel","proxy":[-0.75,1.485,-0.467],"yaw":90,"rtm":"$tmp/rtm/HMWVW_Cargo.rtm"}
]
EOF
node "$src/tools/stage0_crew.js" "$tmp/obj/men_fit.json" "$tmp/obj/men_fit.obj" "$tmp/obj/men_fit.meta.json" > /dev/null
node "$src/tools/stage1_obj.js" "$s3/gun.p3d" "res 1" "$s4/prev/st2_before.obj" > /dev/null
node "$src/tools/stage1_obj.js" "$model" "res 1" "$s4/prev/st3_before.obj" > /dev/null
node "$src/tools/stage1_obj.js" "$s4/ACH_HMMWV_Hawkeye.p3d" "res 1" "$s4/prev/after.obj" > /dev/null
for w in before after; do
  o2="$s4/prev/st2_before.obj"; o3="$s4/prev/st3_before.obj"
  [ $w = after ] && o2="$s4/prev/after.obj" && o3="$o2"
  "$BL" -b --factory-startup -P "$src/blender/stage2_check.py" -- "$o2" "$axes" "$tmp/obj/men_fit.obj" "$s4/prev/st2_$w.json" > "$s4/prev/st2_$w.log" 2>&1 &
  "$BL" -b --factory-startup -P "$src/blender/stage3_check.py" -- "$o3" "$axes" "$cfg" "$mem" "$s4/prev/st3_$w.json" > "$s4/prev/st3_$w.log" 2>&1 &
done
wait
for f in "$s4"/prev/st[23]_*.log; do grep -q "CHECK done" "$f" || { tail -20 "$f"; exit 1; }; done
py "$src/blender/stage3_cmp.py" "$s4/prev/st3_before.obj" "$axes" "$cfg" "$mem" "$s4/check/odol"

echo '== проверки текстур'
node "$src/tools/paint_obj.js" "$tmp/out/m1152/m1152.p3d" "res 1" "$s4/rhs.obj" > /dev/null
node "$src/tools/paint_obj.js" "$s4/ACH_HMMWV_Hawkeye.p3d" "res 1" "$s4/hk.obj" > /dev/null
py "$src/tools/stage4_check.py" "$s4" "$s4/paint.json" "$data" "$s4/rhs.obj" "$rhstex" "$TOPAA" "$s4/check/check_images.json"

echo '== рендеры и листы'
blend render -P "$src/blender/stage4_render.py" -- "$s4/hk.obj" "$s4/rhs.obj" "$axes" "$s4/tex" "$rhstex" "$s4/r"
grep -q "RENDERS DONE" "$s4/render.log" || { tail -20 "$s4/render.log"; exit 1; }
grep "нет PNG" "$s4/render.log"
py "$src/tools/stage4_sheets.py" "$s4" "$rhstex" "$src/renders/stage4"
echo 'STAGE4 DONE'
