# Этап 7: картинки интерфейса в формат игры. python ui_pack.py <рендеры ui_render.py> <addons/ACH_Stryker/ui>
# превью редактора -> JPG 455x256; силуэт -> PAA 512x256 с альфой.
import os, subprocess, sys
from PIL import Image

src, out = sys.argv[1:3]
TOOL = r'D:\SteamLibrary\steamapps\common\Arma 3 Tools\ImageToPAA\ImageToPAA.exe'
os.makedirs(out, exist_ok=True)
for camo in ('wd', 'd', 'od'):
    im = Image.open(os.path.join(src, 'preview_%s.png' % camo)).convert('RGB').resize((455, 256), Image.LANCZOS)
    path = os.path.join(out, 'ach_stryker_m1128_m2_%s.jpg' % camo)
    im.save(path, quality=92)
    print(os.path.basename(path), im.size)
pic = Image.open(os.path.join(src, 'picture.png')).convert('RGBA').resize((512, 256), Image.LANCZOS)
alpha = pic.getchannel('A')
white = Image.new('RGBA', pic.size, (255, 255, 255, 0))
white.putalpha(alpha)
png = os.path.join(src, 'ach_stryker_m1128_ca.png')
white.save(png)
subprocess.run([TOOL, png, os.path.join(out, 'ach_stryker_m1128_ca.paa')], check=True, capture_output=True)
print('ach_stryker_m1128_ca.paa', pic.size)
