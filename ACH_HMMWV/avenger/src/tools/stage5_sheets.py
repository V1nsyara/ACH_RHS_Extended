# Листы этапа 5. python stage5_sheets.py <папка рендеров> <выход>
import os, sys
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
BG, FG, ACC = (52, 56, 54), (235, 235, 235), (255, 205, 60)
font = lambda s: ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', s)


def sheet(name, title, rows, w=640, note=''):
    cells = []
    for r in rows:
        line = []
        for n, cap in r:
            im = Image.open(os.path.join(src, n + '.png')).convert('RGBA')
            bg = Image.new('RGBA', im.size, BG + (255,))
            bg.alpha_composite(im)
            line.append((bg.convert('RGB').resize((w, round(im.height * w / im.width)), Image.LANCZOS), cap))
        cells.append(line)
    S = Image.new('RGB', (max(len(r) for r in cells) * w, 84 + sum(max(i.height for i, _ in r) + 34 for r in cells)), BG)
    d = ImageDraw.Draw(S)
    d.text((16, 8), title, font=font(26), fill=FG)
    d.text((16, 48), note, font=font(18), fill=(190, 195, 192))
    y = 84
    for r in cells:
        for k, (im, cap) in enumerate(r):
            S.paste(im, (k * w, y + 34))
            d.text((k * w + 14, y + 4), cap, font=font(20), fill=ACC)
        y += max(i.height for i, _ in r) + 34
    S.save(os.path.join(out, name), quality=90)
    print(name, S.size)


note = 'Оранжевый — наводчик (поза RHS_Stryker_M1126_Gunner_in). Окраска пустынная (в лесной салон не читается); рендер Blender, не игра.'
sheet('01_gunner.jpg', 'Avenger, этап 5: наводчик в кабине', [[('g_side', 'разрез сбоку'), ('g_front', 'разрез спереди'), ('g_top', 'разрез сверху')],
                                                           [('g_out', 'сквозь остекление'), ('g_cut34', 'вырез левой стенки'), ('g_kia', 'поза убитого')]],
      note=note)
sheet('02_interior.jpg', 'Avenger, этап 5: салон наводчика', [[('i_fwd', 'из глаз: вперёд'), ('i_left', 'из глаз: пульт'), ('i_right', 'из глаз: ручка наведения')],
                                                           [('i_seat', 'кресло, вид слева'), ('i_console', 'пульт из-за спины'), ('i_plan', 'сверху')]],
      note='Без манекена; пустынная окраска; фонарь и крыша на части видов сняты. Задние грани прозрачны, как в игре.')
sheet('03_crew.jpg', 'Avenger, этап 5: экипаж в машине', [[('c_vehicle', 'машина с экипажем'), ('c_plan', 'разрез сверху: водитель, командир, наводчик')],
                                                        [('c_commander', 'разрез по правому борту'), ('c_driver', 'разрез по левому борту')],
                                                        [('c_cab', 'кабина: командир и задняя стенка'), ('c_front', 'спереди сквозь стёкла')]],
      w=900, note='Синий — водитель, красный — командир: позы и места RHS; командир сдвинут на 8 см вперёд.')
sheet('04_sight.jpg', 'Avenger, этап 5: камера прицела (точка gunnerview впереди носа кабины)', [[('s_-10', 'возвышение −10°'), ('s_0', '0°')], [('s_35', '35°'), ('s_70', '70°')]],
      w=900, note='Поле 73° по горизонтали (шире, чем будет в игре): видно всё, что вообще может попасть в кадр.')
