# Этап 8: текстуры интерьера MDE под нашими именами; атласы intN крупнее MAX уменьшаются (LANCZOS), мелкие grain_*_dt копируются как есть.
# uv run --no-project --with pillow python -P stage8_textures.py <texlist.json> <data MDE> <data аддона> <временная папка> [MAX = 2048]
# ImageToPAA (Arma 3 Tools) сам выбирает формат по суффиксу имени (_co, _nohq, _smdi, _as, _dt).
import json, os, shutil, subprocess, sys
from PIL import Image

lst, src, dst, tmp = sys.argv[1:5]
MAX = int(sys.argv[5]) if len(sys.argv) > 5 else 2048
TOOL = r'D:\SteamLibrary\steamapps\common\Arma 3 Tools\ImageToPAA\ImageToPAA.exe'
os.makedirs(tmp, exist_ok=True)
total_before = total_after = 0
for e in json.load(open(lst)):
    a, b = os.path.join(src, e['from']), os.path.join(dst, e['to'])
    total_before += os.path.getsize(a)
    if '_grain_' in e['to']:
        shutil.copyfile(a, b)
        total_after += os.path.getsize(b)
        continue
    png = os.path.join(tmp, e['to'].replace('.paa', '.png'))
    subprocess.run([TOOL, a, png], check=True, capture_output=True)
    im = Image.open(png)
    w, h = im.size
    if max(w, h) > MAX:
        k = MAX / max(w, h)
        im = im.resize((max(4, int(w * k)), max(4, int(h * k))), Image.LANCZOS)
        im.save(png)
    subprocess.run([TOOL, png, b], check=True, capture_output=True)
    total_after += os.path.getsize(b)
    print('%-34s %5dx%-5d -> %5dx%-5d %6.1f -> %5.1f МБ' % (e['to'], w, h, im.size[0], im.size[1], os.path.getsize(a) / 1e6, os.path.getsize(b) / 1e6))
print('всего %.1f -> %.1f МБ' % (total_before / 1e6, total_after / 1e6))
