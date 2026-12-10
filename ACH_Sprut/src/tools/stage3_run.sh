# Этап 3 целиком: трубы и ПКТ RHS -> донор по костям -> формы этапов 2 и 3 -> опоры тел, пересечения, тень ->
# рендеры и листы. PY=<python с Pillow> bash stage3_run.sh <папка prepare.sh> <новая рабочая папка>
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$HERE/.."
W="$(cygpath -m "$1")"
R="$(cygpath -m "$2")"
PY="${PY:?задайте PY — python с пакетом Pillow}"
BLENDER="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
mkdir -p "$R/png"
blend() { "$BLENDER" -b --factory-startup --python-exit-code 1 -P "$(cygpath -w "$SRC/blender/$1")" -- "${@:2}" > "$R/$(basename "$1").log"; }

node "$HERE/mortars.js" "$W" "$R/tubes.obj" "$R/tubes.json"
node "$HERE/gun.js" "$W" "$R/gun.obj" "$R/gun.json"
node "$HERE/stage2_donor.js" "$R/donor.obj" "$R/donor.json" > "$R/donor.log"
blend shape/new_parts.py "$R/donor.obj" "$R/tubes.json" "$R/old.obj" "$R/old.json"          # этап 2 — для сравнения
blend shape/details.py "$R/donor.obj" "$R/tubes.json" "$R/new.obj" "$R/new.json" "$R/gun.json"
grep -E "тел|костям|незамк" "$R/details.py.log"
blend stage3_float.py "$R/donor.obj" "$R/new.obj" "$R/tubes.obj" "$R/gun.obj" "$R/float.json"
grep -E "== (висящих|скрытых)" "$R/stage3_float.py.log"
blend stage2_check.py "$R/donor.obj" "$R/donor.json" "$R/new.obj" "$R/new.json" "$R/tubes.obj,$R/gun.obj" "$R/check.json"
sed -n '/== помехи/,$p' "$R/stage2_check.py.log" | grep -v "^Blender"
node "$HERE/stage3_shadow.js" "$R/new.obj" "$R/shadow.json"
blend stage3_render.py "$R/donor.obj" "$R/old.obj" "$R/new.obj" "$R/tubes.obj" "$R/gun.obj" "$(cygpath -w "$SRC/source")" "$R/render"
# пулемёт с развёрткой RHS: общая сцена, текстуры только у него
for f in "$W/rhs_guns/mg/rhs_pkt_co.paa" "$W/rhs_guns/pkm/PKM_co.paa" "$W/rhs_guns/pkm/7.62x54r_co.paa"; do
  hemtt utils paa convert "$f" "$R/png/$(basename "$f" .paa).png" > /dev/null
done
node "$HERE/gun_scene.js" "$R" "$R/donor.obj" "$R/new.obj" "$R/tubes.obj" "$R/gun.obj"
blend gear_render.py "$R/gunjob.json"
"$PY" "$(cygpath -w "$HERE/stage3_sheets.py")" "$R/render" "$R/gunr" "$(cygpath -m "$SRC/renders/stage3")"
