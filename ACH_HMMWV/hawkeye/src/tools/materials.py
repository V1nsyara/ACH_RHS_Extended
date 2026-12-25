# Этап 4: материалы своих деталей и орудия Hawkeye по краске RHS M1152. Берутся только параметры материалов донора
# (M1151_Ext, его повреждённый вариант и общий разрушенный); карты — свои, у орудия нормали — донора M119.
# python materials.py <rvmat RHS в тексте (hemtt utils config derapify)> <data> [ammo]
# ammo — только боеукладка этапа 5: её карты появляются позже остальных.
import os, re, sys

donor, data = sys.argv[1:3]
os.makedirs(data, exist_ok=True)
OWN = 'ach_hmmwv\\data\\ach_hmmwv_hk'
RHS = 'rhsusf\\addons\\rhsusf_m11xx\\data\\rhsusf_M1151_Ext'
M119_NOHQ = 'rhsusf\\addons\\rhsusf_heavyweapons\\M119_Howitzer\\data\\m119_nohq.paa'


def read(name):
    return open(os.path.join(donor, name + '.rvmat'), encoding='utf-8-sig').read().replace('\r\n', '\n')


def write(name, text):
    low = text.lower()
    assert (RHS + '_').lower() not in low, ('остались карты RHS', name)
    open(os.path.join(data, name + '.rvmat'), 'w', encoding='utf-8', newline='\r\n').write(text.rstrip() + '\n')


def retex(text, maps):
    """карты M1151_Ext -> заданные. maps: {вид: путь}."""
    for kind, path in maps.items():
        rx = re.escape(RHS + '_' + kind) + r'\.(paa|tga)'
        text, n = re.subn(rx, lambda m: path, text, flags=re.I)
        assert n <= 1, kind
    return text


own = {k: '%s_%s.paa' % (OWN, k) for k in ('nohq', 'as', 'smdi', 'ti_ca')}
ammo = {k: '%s_ammo_%s.paa' % (OWN, k) for k in ('nohq', 'as', 'smdi', 'ti_ca')}      # боеукладка этапа 5
gun = {'nohq': M119_NOHQ, **{k: '%s_m119_%s.paa' % (OWN, k) for k in ('as', 'smdi', 'ti_ca')}}
# разрушенный — общий материал M11xx с ржавчиной: своих карт в нём нет, ссылки остаются на игру
SETS = (('_ammo', ammo),) if 'ammo' in sys.argv[3:] else (('', own), ('_m119', gun))
for tag, maps in SETS:
    for suffix, source in (('', 'rhsusf_M1151_Ext'), ('_damage', 'rhsusf_M1151_Ext_dam'), ('_destruct', 'rhsusf_m11xx_destruction')):
        write('ach_hmmwv_hk' + tag + suffix, retex(read(source), maps))
print('материалов', 3 * len(SETS))
