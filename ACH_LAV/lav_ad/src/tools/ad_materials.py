# Этап 4: материалы атласа LAV-AD по образцу материалов нашего LAV-25 (краска, повреждения, разрушение — тот же
# приём, что lavbody*.rvmat) и PAA из PNG. Пути внутри rvmat — будущие (data аддона ACH_LAV, этап 6-7).
# python ad_materials.py <addons/ACH_LAV/data> <lav_ad/models> <PNG текстур> <lav_ad/data> [--no-paa]
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'blender', 'textures'))
import classes as CL

donor, models, png, data = sys.argv[1:5]
os.makedirs(data, exist_ok=True)
TOOL = r'D:\SteamLibrary\steamapps\common\Arma 3 Tools\ImageToPAA\ImageToPAA.exe'
PAA = ['des_co', 'wdl_co', 'mdc_co', 'oli_co', 'nohq', 'smdi', 'as', 'ti_ca']
OWN = 'ACH_LAV\\data\\ach_lav_ad_'


def read(name):
    return open(os.path.join(donor, name + '.rvmat'), encoding='utf-8-sig').read()


def write(name, text):
    open(os.path.join(data, name + '.rvmat'), 'w', encoding='utf-8', newline='\r\n').write(text)


def retex(text):
    """карты lavbody -> свои карты."""
    for donor_name, own in (('lavbody_NOHQ', 'nohq'), ('lavbody_AS', 'as'), ('lavbody_SMDI', 'smdi')):
        text, n = re.subn(re.escape('ACH_LAV\\data\\' + donor_name + '.paa'), lambda m: OWN + own + '.paa', text, flags=re.I)
        assert n == 1, donor_name
    return text


def thermal(text):
    return text.rstrip() + '\nclass StageTI\n{\n\ttexture="%sti_ca.paa";\n};\n' % OWN


def set_value(text, key, value):
    text, n = re.subn(r'(?m)^%s=.*$' % re.escape(key), lambda m: '%s=%s;' % (key, value), text)
    assert n == 1, key
    return text


main = thermal(retex(read('lavbody')))
damage = thermal(retex(read('lavbody_damage')))
destruct = read('lavbody_destruct')
write('ach_lav_ad', main)
write('ach_lav_ad_damage', damage)
write('ach_lav_ad_destruct', destruct)
# стёкла оптики, экраны, лампы и головки Stinger: тот же атлас, острый блик
glass = set_value(set_value(main, 'specular[]', '{0.55,0.6,0.65,1}'), 'specularPower', '90')
glass, n = re.subn(r'fresnel\(0\.45,0\.35\)', 'fresnel(1.5,7)', glass)
assert n == 1
write('ach_lav_ad_glass', glass)
broken = set_value(set_value(damage, 'specular[]', '{0.3,0.32,0.34,1}'), 'specularPower', '40')
write('ach_lav_ad_glass_damage', broken)
write('ach_lav_ad_glass_destruct', destruct)

A = json.load(open(os.path.join(models, 'uv', 'atlas.json'), encoding='utf-8'))
table = {name: 'ach_lav_ad_glass' if A['class'][name] in CL.GLASS else 'ach_lav_ad' for name in A['parts']}
json.dump({'note': 'каким материалом клеить каждое тело башни (этап 6); добавленные грани корпуса — ach_lav_ad',
           'default_texture': 'ach_lav_ad_wdl_co.paa', 'selection': 'camo_ad', 'body': table},
          open(os.path.join(models, 'uv', 'materials.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('материалов 6, тел на стекле', sum(v == 'ach_lav_ad_glass' for v in table.values()))

if '--no-paa' not in sys.argv:
    for suffix in PAA:
        name = 'ach_lav_ad_' + suffix
        out = os.path.join(data, name + '.paa')
        subprocess.run([TOOL, os.path.join(png, name + '.png'), out], check=True, capture_output=True)
        print(name, os.path.getsize(out) // 1024, 'КБ')
