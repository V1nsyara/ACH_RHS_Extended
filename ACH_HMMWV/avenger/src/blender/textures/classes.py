# Этап 4: класс материала каждого тела башни Avenger по имени и кости. Общий для развёртки (копии делят острова только
# внутри класса), текстур, материалов и рендеров. Правило то же, что у LAV-AD: «как на настоящей» (пулемёт — тёмный
# оружейный металл, пусковые — краска машины, крышки труб и головки Stinger тёмные, салон кабины — краска салона RHS).
import re

PAINTED = ('paint',)                 # цвет зависит от окраски машины
# 'hullin' и 'salon' — внутренние стороны корпуса и кабины наводчика; назначаются по текселям, а не по имени
ORDER = ('paint', 'salon', 'hullin', 'black', 'gun', 'steel', 'missile', 'seeker', 'glass', 'thermal', 'bore')
# классы, чьи одинаковые тела делят один участок атласа (краска машины не делится: на копиях сбился бы камуфляж)
SHARE = ('black', 'gun', 'steel', 'missile', 'seeker')
GLASS = ('glass', 'thermal', 'seeker')
WINDOW = r'glass_(canopy|combiner)'  # фонарь кабины и прицельное стекло: текстура и материал окон RHS, в атлас не идут

RULES = [
    (r'glass_seeker_.*', 'seeker'),
    (r'glass_(flir|sensor)', 'thermal'),
    (r'glass_.*', 'glass'),
    # салон наводчика: мягкое, ручки, провода, панели
    (r'int_(seat_cushion|seat_back|pad|belt|knob|switch|grip|trigger|button|wire|boot|bezel|face|tread|footrest|hood)(_.*)?', 'black'),
    (r'(handle_int_.*)', 'black'),
    (r'(int_rod_.*|bolt_int_.*)', 'steel'),
    # содержимое труб
    (r'(missile_body|cap|cap_boss|cap_web)_.*', 'missile'),
    (r'missile_sabot_.*', 'black'),
    # провода, резина, стеклоочиститель, антенны
    (r'wire_(wiper_arm|wiper_blade|right|conn_\d|box_l|mg|optic)', 'black'),
    (r'(aerial_\d_.*|wiper_pivot|plug_right|pod_plug_\w|mg_solenoid_plug)', 'black'),
    # оружие
    (r'(mg_(barrel|muzzle|jacket|collar|housing|low|cover|port|sight_rib|slot|charger_pin|charger_knob|eject|eject_lip|solenoid))', 'gun'),
    (r'(jacket_flange|jacket_band|chute|latch_mg_.*|tube_hinge_mg_.*|bolt_mg_.*)', 'gun'),
    # голая сталь: оси, пальцы, гайки разъёмов
    (r'(axle|strut_pin_\w|strut_top_\w|rear_gear|rear_gear_hub|bolt_gear.*|plug_right_cap|conn_\d|conn_nut_\d|optic_conn|antenna_nut_.*)', 'steel'),
]


def bare(name):
    return name.split('|')[1]


def of(name):
    if name.startswith('hull|'):
        return 'paint'
    body = bare(name)
    for pattern, cls in RULES:
        if re.fullmatch(pattern, body):
            return cls
    return 'paint'


def window(name):
    return bool(re.fullmatch(WINDOW, bare(name)))
