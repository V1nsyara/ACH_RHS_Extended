# PNG-копии цветовых текстур донора и БМД-4М для рендеров (только в рабочую папку, в проект не идут).
# bash textures_png.sh <папка prepare.sh>
set -e
W="$1"
[ -d "$W/rhs_sprut/x/data" ] || { echo "нет распакованного донора в $W"; exit 1; }
mkdir -p "$W/png"
for f in "$W/rhs_sprut/x/data/"*_co.paa "$W/rhs_sprut/x/data/"*_ca.paa "$W/rhs_bmd_34/x/data/"*_co.paa; do
  [ -f "$f" ] || continue
  out="$W/png/$(basename "$f" .paa).png"
  [ -f "$out" ] || hemtt utils paa convert "$f" "$out" > /dev/null
done
ls "$W/png"
