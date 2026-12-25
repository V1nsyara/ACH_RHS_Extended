# Этап 4 целиком: развёртка, запекание, текстуры, материалы, PSD, рендеры, листы, проверки.
# stage4_run.sh <tmp>   (из ACH_HMMWV/avenger, Git Bash). В <tmp>: out_rhs/m998_2dr.p3d (как в STAGE1.md),
# venv/ с numpy и Pillow (или PY=<python>). Нужны Blender, hemtt, node, Photoshop (NOPSD=1 — без него).
set -e
W="$(cygpath -m "$1")"; HERE="$(pwd -W)"; M="$HERE/models"
BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
TOPAA="/d/SteamLibrary/steamapps/common/Arma 3 Tools/ImageToPAA/ImageToPAA.exe"
PBO="D:/SteamLibrary/steamapps/common/Arma 3/!Workshop/@RHSUSAF/addons/rhsusf_hmmwv.pbo"
PY="${PY:-$W/venv/Scripts/python}"; export PYTHONIOENCODING=utf-8
quiet() { grep -E "$1|Error|Traceback" || true; }
blend() { local log="$W/s4/blender.log"; "$BL" -b --factory-startup "$@" > "$log" 2>&1 || { tail -20 "$log"; exit 1; }
          if grep -q Traceback "$log"; then tail -20 "$log"; exit 1; fi; }
mkdir -p "$W/rhstex" "$W/rvmat_txt" "$W/s1" "$W/s4"

# текстуры и материалы RHS: только читаются, в мод не идут
paa() { # <папка в PBO> <имя>
  [ -f "$W/rhstex/$2.png" ] && return 0
  hemtt utils pbo extract "$PBO" "$1"'\'"$2.paa" "$W/rhstex/$2.paa" > /dev/null
  "$TOPAA" "$W/rhstex/$2.paa" "$W/rhstex/$2.png" > /dev/null
}
for n in a2_parts_d_co A2_parts_WD_co wheel_wranglermt_d_co wheel_wranglermt_b_co gratting_d_co gratting_w_co tile_exmetal_d_co \
         m998_windows_ca m998_tarpwindows_ca m998_interior_decals_co m998_chassis_b_co m998_chassis_d_co \
         m998_exterior_d_co m998_exterior_w_co m998_interior_d_co m998_interior_w_co m998_interior_wood_d_co \
         m998_interior_wood_w_co m998_2drcargo_d_co m998_2drcargo_w_co \
         m998_exterior_nohq m998_exterior_smdi m998_exterior_as m998_exterior_ti_ca; do paa textures "$n"; done
for n in 'e25^_ca' 82ndab_505reg_1stbn_e25_d_ca; do paa unitdecals "$n"; done
for n in m998_exterior m998_exterior_half_d m998_exterior_full_d m998_windows m998_windows_half_d; do
  [ -f "$W/rhstex/$n.rvmat" ] || hemtt utils pbo extract "$PBO" 'textures\'"$n.rvmat" "$W/rhstex/$n.rvmat" > /dev/null
  [ -f "$W/rvmat_txt/$n.rvmat" ] || hemtt utils config derapify "$W/rhstex/$n.rvmat" "$W/rvmat_txt/$n.rvmat" > /dev/null
done

echo '== грани своих деталей корпуса'
node src/tools/hull_build.js "$W/out_rhs/m998_2dr.p3d" "$W/s1/hull_tmp.p3d" --dump "$W/hull_faces.json" | tail -3
echo '== развёртка'
blend -P src/blender/textures/unwrap.py -- "$M" "$W/hull_faces.json" "$W/atlas.blend"
grep -E '^тел|образцов|видимая|граней без' "$W/s4/blender.log"
echo '== запекание'
blend "$W/atlas.blend" -P src/blender/textures/bake.py -- "$M" "$W/maps"
echo '== замер краски RHS'
node ../../ACH_LAV/lav_ad/src/tools/lav_tex_obj.js "$W/out_rhs/m998_2dr.p3d" "res 1" "$W/rhs_tex.obj" | tail -2
"$PY" src/tools/rhs_paint.py "$W/rhs_tex.obj" "$W/rhstex" "$W/paint.json"
echo '== текстуры и материалы'
"$PY" src/tools/textures.py "$W/maps" "$M" "$W/paint.json" "$W/tex" "$HERE/data" --paa "--hull=$W/hull_faces.json"
"$PY" src/tools/materials.py "$W/rvmat_txt" "$M" "$HERE/data"
if [ -z "$NOPSD" ]; then
  echo '== PSD'
  pwsh -NoProfile -File src/tools/make_psd.ps1 "$W/tex" "$HERE/src/psd/ach_hmmwv_av.psd" "$W/psdcheck"
fi
echo '== корпус с атласом, рендеры, листы, проверки'
node src/tools/hull_build.js "$W/out_rhs/m998_2dr.p3d" "$W/s4/hull.p3d" | tail -4
node ../../ACH_LAV/lav_ad/src/tools/lav_tex_obj.js "$W/s4/hull.p3d" "res 1" "$W/s4/res1.obj" | tail -2
blend -P src/blender/stage4_render.py -- "$W" "$M" "$W/tex" "$W/s4/r"
"$PY" src/tools/stage4_sheets.py "$W/s4/r" "$W/tex" src/renders/stage4
"$PY" -I src/tools/stage4_check.py "$HERE" "$W"
