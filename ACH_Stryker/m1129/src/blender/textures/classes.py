# Этап 4: класс материала каждого тела по имени. Общий для развёртки (крепёж делит острова только внутри класса),
# текстур и проверок. Решения пользователя (2026-12-04): ствол, раструб, казённик и прицел — тёмный оружейный металл;
# лафет, люлька, откатники, опора, приводы, круг, створки, кронштейн M240B и дымы — краска машины; стойки боеукладки
# и тубусы — серая краска салона RHS; мины — все осколочно-фугасные.
import re

# класс -> зависит ли цвет от окраски машины
PAINTED = ('paint', 'tread')
ORDER = ('paint', 'tread', 'salon', 'gun', 'black', 'steel', 'brass', 'grenade',
         'mine_body', 'mine_band', 'mine_fuze', 'mine_fin', 'mine_charge', 'mine_primer',
         'glass', 'screen', 'vial', 'lamp')

MORTAR = [
    (r'glass_sight_screen', 'screen'),
    (r'glass_vial', 'vial'),
    (r'glass_lamp', 'lamp'),
    (r'glass_', 'glass'),
    (r'sight_(eyecup|wire|plug|cable|diopter.*|button\d|knob.*|clamp_ball)', 'black'),
    (r'(wheel_\w+_knob_grip|\w+_lock_ball|canister_cap)', 'black'),
    (r'(strut_rod|strut_thread\d|recoil_rod_tube\d|gear_shaft_front|wheel_\w+_knob_pin|strut_pin|strut_eye_pin)', 'steel'),
    (r'(barrel_|muzzle_bell|breech|box_(lid|rear|hinge)|collar|band_(screw|ear)|sight|dovetail)', 'gun'),
    (r'(step_)?deck_tread', 'tread'),
]
ROOF = [
    (r'wire_', 'black'),
    (r'\w*(lever_ball|lock_ball)', 'black'),
    (r'clamp_knob', 'black'),
    (r'(yoke_pin|clamp_rod|spindle)', 'steel'),
    (r'launcher_contact_', 'brass'),
    (r'launcher_grenade_', 'grenade'),
]
STOWAGE = [
    (r'round_\w+?_(body)$', 'mine_body'),
    (r'round_\w+?_band$', 'mine_band'),
    (r'round_\w+?_fuze$', 'mine_fuze'),
    (r'round_\w+?_(fin\d|boom)$', 'mine_fin'),
    (r'round_\w+?_charge$', 'mine_charge'),
    (r'round_\w+?_primer$', 'mine_primer'),
    (r'corner_buckle', 'steel'),
]


def bare(name):
    """имя тела без приставок крепежа и походной копии."""
    body = name.split('|')[1]
    body = re.sub(r'^bolt_(washer_)?', '', body)
    return re.sub(r'^st_', '', body)


def of(file, name):
    body = bare(name)
    rules, default = {'mortar': (MORTAR, 'paint'), 'roof': (ROOF, 'paint'), 'stowage': (STOWAGE, 'salon')}[file]
    for pattern, cls in rules:
        if re.match(pattern, body):
            return cls
    return default
