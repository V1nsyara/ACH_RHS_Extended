# Этап 4: материалы атласа Avenger по образцу краски RHS M998 (m998_exterior и его half_d/full_d), чтобы своя краска
# блестела и повреждалась так же, как корпус донора. Берутся только параметры материала; карты — свои.
# python materials.py <rvmat RHS в тексте (hemtt utils config derapify)> <avenger/models> <data>
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'blender', 'textures'))
import classes as CL

donor, models, data = sys.argv[1:4]
os.makedirs(data, exist_ok=True)
OWN = 'ach_hmmwv\\data\\ach_hmmwv_av_'
RHS = 'rhsusf\\addons\\rhsusf_hmmwv\\textures\\'


def read(name):
    return open(os.path.join(donor, name + '.rvmat'), encoding='utf-8-sig').read().replace('\r\n', '\n')


def write(name, text):
    assert RHS + 'm998_exterior' not in text.lower(), ('остались карты RHS', name)
    open(os.path.join(data, name + '.rvmat'), 'w', encoding='utf-8', newline='\r\n').write(text.rstrip() + '\n')


def retex(text):
    """карты m998_exterior -> свои."""
    for kind in ('nohq', 'as', 'smdi', 'ti_ca'):
        rx = re.escape(RHS + 'm998_exterior_' + kind) + r'\.(paa|tga)'
        text, n = re.subn(rx, lambda m: OWN + kind + '.paa', text, flags=re.I)
        assert n == 1, kind
    return text


def set_value(text, key, value):
    text, n = re.subn(r'(?m)^%s\s*=.*$' % re.escape(key), lambda m: '%s = %s;' % (key, value), text)
    assert n == 1, key
    return text


main = retex(read('m998_exterior'))
damage = retex(read('m998_exterior_half_d'))
destruct = retex(read('m998_exterior_full_d'))
write('ach_hmmwv_av', main)
write('ach_hmmwv_av_damage', damage)
write('ach_hmmwv_av_destruct', destruct)
# стёкла оптики и головки Stinger: тот же атлас, острый блик
glass = set_value(set_value(main, 'specular[]', '{0.55, 0.6, 0.65, 1}'), 'specularPower', '90')
glass, n = re.subn(r'fresnel\(7\.53,5\.44\)', 'fresnel(1.5,7)', glass)
assert n == 1
write('ach_hmmwv_av_glass', glass)
write('ach_hmmwv_av_glass_damage', set_value(set_value(damage, 'specular[]', '{0.3, 0.32, 0.34, 1}'), 'specularPower', '40'))
write('ach_hmmwv_av_glass_destruct', destruct)
# фонарь и коллиматорное стекло: параметры и карты окон RHS, но своим файлом. С самим m998_windows.rvmat Binarize
# ставит стёкла в секцию окон RHS — раньше краски башни, и она белела бы сквозь стекло (этап 6)
write('ach_hmmwv_av_window', read('m998_windows'))
write('ach_hmmwv_av_window_damage', read('m998_windows_half_d'))

A = json.load(open(os.path.join(models, 'uv', 'atlas.json'), encoding='utf-8'))
table = {name: 'ach_hmmwv_av_glass' if A['class'][name] in CL.GLASS else 'ach_hmmwv_av' for name in A['parts']}
table.update({name: 'rhs:m998_windows' for name in A['window']})
json.dump({'note': 'каким материалом клеить каждое тело башни (этап 6); свои грани корпуса — ach_hmmwv_av (их назначает '
                   'hull_build.js); rhs:m998_windows — фонарь кабины: текстура окон RHS, свой rvmat с её параметрами',
           'selection': 'camo_av', 'default_texture': OWN + 'wdl_co.paa',
           'schemes': {'wdl': OWN + 'wdl_co.paa', 'des': OWN + 'des_co.paa'},
           'rvmat': {n: OWN + n[len('ach_hmmwv_av_'):] + '.rvmat' if n != 'ach_hmmwv_av' else 'ach_hmmwv\\data\\ach_hmmwv_av.rvmat'
                     for n in ('ach_hmmwv_av', 'ach_hmmwv_av_glass')},
           'rhs:m998_windows': {'texture': RHS + 'm998_windows_ca.paa', 'material': OWN + 'window.rvmat'},
           'body': table},
          open(os.path.join(models, 'uv', 'materials.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('материалов 8; тел: на краске %d, на стекле %d, на окне RHS %d'
      % tuple(sum(v == k for v in table.values()) for k in ('ach_hmmwv_av', 'ach_hmmwv_av_glass', 'rhs:m998_windows')))
