# Этап 4 целиком: формы этапа 3 -> тени донора и заплатки краски башни -> развёртка и запекание атласа своих деталей ->
# краска, PAA, материалы, PSD (в установленном Photoshop) -> рендеры, проверки, листы.
# PY=<python с numpy, Pillow, scipy> bash stage4_run.sh <папка prepare.sh> <новая рабочая папка>
set -e
HERE="$(cd "$(dirname "$0")" && pwd -W)"
ROOT="$(cd "$HERE/../.." && pwd -W)"
SRC="$ROOT/src"
W="$(cygpath -m "$1")"
R="$(cygpath -m "$2")"
PY="${PY:?задайте PY — python с пакетами numpy, Pillow, scipy}"
BLENDER="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
I2P="D:/SteamLibrary/steamapps/common/Arma 3 Tools/ImageToPAA/ImageToPAA.exe"
DATA="$ROOT/addons/ACH_Sprut/data"
export PYTHONIOENCODING=utf-8
mkdir -p "$R/rhs" "$R/tex" "$SRC/models/uv" "$DATA"
blend() { local log="$R/$(basename "$1" .py).log"; "$BLENDER" -b --factory-startup --python-exit-code 1 "${@:2:1}" -P "$(cygpath -w "$SRC/blender/$1")" -- "${@:3}" > "$log" || { tail -30 "$log"; exit 1; }; }

echo "== формы этапа 3"
node "$HERE/mortars.js" "$W" "$R/tubes.obj" "$R/tubes.json" > "$R/mortars.log"
node "$HERE/gun.js" "$W" "$R/gun.obj" "$R/gun.json" > "$R/gun.log"
node "$HERE/stage2_donor.js" "$R/donor.obj" "$R/donor.json" > "$R/donor.log"
blend shape/details.py --python-use-system-env "$R/donor.obj" "$R/tubes.json" "$R/new.obj" "$R/new.json" "$R/gun.json"
cp "$R/new.obj" "$SRC/models/own.obj"

echo "== PNG донора"
X="$W/rhs_sprut/x/data"
for f in "$X"/sprut_{hull,turret}_{co,nohq,smdi,ti_ca}.paa "$X"/bmd34track_{co,nohq,smdi}.paa "$W/rhs_bmd_34/x/data"/rhs_bmd4m_w_{co,nohq,smdi}.paa \
         "$W/rhs_guns/mg/rhs_pkt_co.paa" "$W/rhs_guns/pkm/PKM_co.paa" "$W/rhs_guns/pkm/7.62x54r_co.paa"; do
  n=$(basename "$f" .paa | tr 'A-Z.' 'a-z_')
  "$I2P" "$(cygpath -w "$f")" "$(cygpath -w "$R/rhs/$n.png")" > /dev/null 2>&1 || { echo "не переведена: $f"; exit 1; }
done

echo "== тени донора и краска башни"
node "$HERE/shadow_obj.js" "$W" "$R/shadow.obj"
blend textures/shadow_bake.py --python-use-system-env "$R/shadow.obj" "$R/maps"
"$PY" "$HERE/turret_clean.py" "$R/rhs" "$R/tex" "$R/maps"

echo "== развёртка и запекание"
blend textures/unwrap.py --python-use-system-env "$SRC/models" "$R/work"
grep -E "образцов|площадь|граней" "$R/unwrap.log"
"$BLENDER" -b --factory-startup --python-exit-code 1 "$R/work/atlas.blend" -P "$(cygpath -w "$SRC/blender/textures/bake.py")" -- \
  "$SRC/models" "$R/donor.obj" "$R/tubes.obj" "$R/gun.obj" "$R/maps" > "$R/bake.log" || { tail -30 "$R/bake.log"; exit 1; }

echo "== краска, PAA, материалы, PSD"
"$PY" "$HERE/sprut_textures.py" "$R/maps" "$SRC/models" "$R/rhs" "$R/shadow.obj" "$R/tex" "$DATA" --paa
"$PY" "$HERE/sprut_materials.py" "$X" "$SRC/models" "$DATA"
pwsh -NoProfile -File "$HERE/make_psd.ps1" "$R/rhs" "$R/tex" "$SRC/psd" "$R/psdcheck"

echo "== рендеры, проверки, листы"
node "$HERE/tex_obj.js" "$R/donor_tex.obj"
blend stage4_render.py --python-use-system-env "$R" "$SRC/models" "$R/render"
mkdir -p "$SRC/renders/stage4"
"$PY" "$HERE/stage4_check.py" "$ROOT" "$R" "$SRC/renders/stage4/check.json"
"$PY" "$HERE/stage4_sheets.py" "$R" "$SRC/renders/stage4"
node "$ROOT/../_kit/vkit.js" check ACH_Sprut > "$R/vkit.log" 2>&1 || { tail -30 "$R/vkit.log"; exit 1; }
tail -4 "$R/vkit.log"
echo STAGE4 DONE
