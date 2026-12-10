# Этап 4: материалы атласа своих деталей по образцу материалов башни RHS (rhs_sprut_turret, rhs_dam_, rhs_destr_):
# тот же свет (specular 1, power 100, fresnel(0.6,0.16)), белая detail-текстура, тот же приём повреждений и разрушения;
# заменены только карты. Свечения нет ни в одном.
# python sprut_materials.py <распакованные data донора> <src/models> <addons/ACH_Sprut/data>
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'blender', 'textures'))
import classes as CL

donor, models, data = sys.argv[1:4]
os.makedirs(data, exist_ok=True)
P = 'ACH_Sprut\\data\\'
OWN = P + 'ach_sprut_'
RHS = 'rhsafrf\\addons\\rhs_sprut\\data\\'


def read(name):
    return open(os.path.join(donor, name + '.derap.rvmat'), encoding='utf-8').read().replace('\r\n', '\n')


def sub(text, old, new, count=1):
    got = len(re.findall(re.escape(old), text, re.I))
    assert got == count, (old, got)
    return re.sub(re.escape(old), lambda m: new, text, flags=re.I)


def maps(text):
    """карты башни RHS -> свои; detail-текстура у донора белая — своя плоская, без зависимости от rhs_btr80."""
    text = sub(text, RHS + 'sprut_turret_nohq.tga', OWN + 'nohq.paa')
    text = sub(text, RHS + 'sprut_turret_smdi.tga', OWN + 'smdi.paa')
    text = sub(text, RHS + 'sprut_turret_ti_ca.tga', OWN + 'ti_ca.paa')
    return sub(text, '#(argb,8,8,3)color(1,1,1,1,AS)', OWN + 'as.paa')


def value(text, key, new):
    text, n = re.subn(r'(?m)^%s ?=.*$' % re.escape(key), lambda m: '%s = %s;' % (key, new), text)
    assert n == 1, key
    return text


main = sub(maps(read('rhs_sprut_turret')), 'rhsafrf\\addons\\rhs_btr80\\data\\detailtex_dt.paa', '#(argb,8,8,3)color(1,1,1,1,DT)')
damage = maps(read('rhs_dam_sprut_turret'))
destruct = read('rhs_destr_sprut_turret')
# стёкла оптики: тот же атлас, острый блик
glass = value(value(main, 'specularPower', '300'), 'specular[]', '{0.8, 0.85, 1, 1}')
glass = sub(glass, '#(ai,32,128,1)fresnel(0.6,0.16)', '#(ai,64,64,1)fresnelGlass(1.7)')
files = {'ach_sprut': main, 'ach_sprut_damage': damage, 'ach_sprut_destruct': destruct,
         'ach_sprut_glass': glass, 'ach_sprut_glass_damage': damage, 'ach_sprut_glass_destruct': destruct}
for name, text in files.items():
    assert not re.search(r'emmisive\[\] = \{(?!0, 0, 0)', text), name
    open(os.path.join(data, name + '.rvmat'), 'w', encoding='utf-8', newline='\r\n').write(text)

A = json.load(open(os.path.join(models, 'uv', 'atlas.json'), encoding='utf-8'))
body = {n: P + ('ach_sprut_glass.rvmat' if A['class'][n] == 'glass' else 'ach_sprut.rvmat') for n in A['parts']}
damage_list = {P + 'ach_sprut%s.rvmat' % g: [P + 'ach_sprut%s.rvmat' % g, P + 'ach_sprut%s_damage.rvmat' % g, P + 'ach_sprut%s_destruct.rvmat' % g]
               for g in ('', '_glass')}
json.dump({'note': 'каким материалом клеить каждое своё тело (этап 6); ПКТ, лента и трубы мортирок остаются на материалах RHS',
           'texture': OWN + 'co.paa', 'hiddenSelection': 'camo_ach',
           'turret_texture': {'hiddenSelection': 'camo2', 'replaces': RHS + 'sprut_turret_co.paa', 'with': OWN + 'turret_co.paa'},
           'damage': damage_list, 'body': body},
          open(os.path.join(models, 'uv', 'materials.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('материалов %d, тел на стекле %d' % (len(files), sum('glass' in m for m in body.values())))
