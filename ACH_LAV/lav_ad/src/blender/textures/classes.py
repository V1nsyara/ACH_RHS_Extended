# Этап 4: класс материала каждого тела башни LAV-AD по имени и кости. Общий для развёртки (копии делят острова только
# внутри класса), текстур, рендеров и проверок. Решения пользователя (2026-12-05): вооружение «как на настоящей» (пушка —
# тёмный оружейный металл; кожухи пусковых и блок НАР — краска машины; крышки труб и головки Stinger тёмные; носы НАР
# оливковые с жёлтым пояском), салон башни и отделение — серо-зелёный салон LAV-25.
import re

PAINTED = ('paint',)                 # цвет зависит от окраски машины
ORDER = ('paint', 'salon', 'hullin', 'seat', 'black', 'button', 'radio', 'red', 'gun', 'steel',
         'missile', 'seeker', 'rocket', 'screen', 'glass', 'thermal', 'lamp', 'bore')
# классы, чьи одинаковые тела делят один участок атласа (краска машины не делится: на копиях сбился бы камуфляж)
SHARE = ('salon', 'seat', 'black', 'button', 'radio', 'gun', 'steel', 'missile', 'seeker', 'rocket', 'glass', 'lamp')
GLASS = ('glass', 'thermal', 'seeker', 'screen', 'lamp')

RULES = [
    # стёкла, экраны, лампы
    (r'glass_screen_\w', 'screen'),
    (r'(side_|st_)glass_seeker_\d', 'seeker'),
    (r'glass_optic_ti', 'thermal'),
    (r'glass_dome_\w+', 'lamp'),
    (r'glass_.*', 'glass'),
    # содержимое труб
    (r'(side_|st_)(missile_body|cap|cap_boss|cap_web)_.*', 'missile'),
    (r'hy_rocket_\d+', 'rocket'),
    # крепёж по узлу, на котором стоит
    (r'bolt_(receiver|breech|motor|rotor|clamp|drive)(_.*)?', 'gun'),
    (r'bolt_(seat|wall_hatch|ammo|switch|radio)(_.*)?', 'salon'),
    # сиденья и мягкое
    (r'(seat_[gc]|seat_back_\w|seat_pad_\w|lid_pad_\w|hatch_padding_\w+|eyepiece_pad_\w+)', 'seat'),
    # пластик, резина, провода, ручки
    (r'wire(_.*)?|smoke_wire_.*', 'black'),
    (r'aerial_\d_(wire|wire_low|wire_tip|spring)', 'black'),
    (r'(handle_[gc]_\d|handle_cap_.*|handle_trigger_.*|handle_lid_\w_in|handle_seat_\w|handle_ammo|handle_wall_hatch_\w)', 'black'),
    (r'(knob_.*|panel_hood_\w|screen_frame_\w|radio_face_c|switch_face_g|extinguisher_grip|eyepiece_(left|right))', 'black'),
    (r'(seat_wire_.*|lid_knob_\w|lid_latch_\w|optic_gland|optic_lens_ring|strut_gas_\d)', 'black'),
    (r'button_.*', 'button'),
    (r'(radio_c|intercom_g)', 'radio'),
    (r'extinguisher', 'red'),
    # оружие
    (r'(barrel_.*|muzzle_\d|clamp_(front|mid)|rotor_.*|breech_.*|receiver.*|motor|motor_cap|motor_band|motor_port)', 'gun'),
    (r'(drive_box|drive_lid|feed_chute|chute_rib_.*|eject_duct.*|sight_(r|l|lip_.*|band_.*|knob_.*))', 'gun'),
    # голая сталь
    (r'(pivot_trunnion|rod_[rl]|pivot_rod_pin|pivot_rod_end_\w|strut_gas_rod_\d|strut_pin_.*|lock_pin|lock_pin_head)', 'steel'),
    (r'(rear_wedge_pin_.*|box_latch_pin_.*|antenna_nut_.*|antenna_can_nut|extinguisher_band_.*)', 'steel'),
    # салон башни
    (r'(floor_[gc]|lip_[gc]|wall_.*|strut_(arm_)?[gc](_\d)?|seat_(post|bar|rail|collar|foot)_\w|panel_(post_|arm_)?[gc])', 'salon'),
    (r'(handle_arm_.*|box_wall_\w|ammo_.*|junction_\w+|dome_base_\w+|extinguisher_arm_.*)', 'salon'),
]


def bare(name):
    return name.split('|')[1]


def of(name):
    if name.startswith('hull|'):
        return 'paint' if name == 'hull|collar' else 'hullin'
    body = bare(name)
    for pattern, cls in RULES:
        if re.fullmatch(pattern, body):
            return cls
    return 'paint'


def variant(name):
    """'stinger' | 'hydra' | None — тело только одного набора (как rig.in_variant)."""
    part = bare(name)
    if re.search(r'(^|_)st_', part):
        return 'stinger'
    if re.search(r'(^|_)hy_|hydra', part):
        return 'hydra'
    return None
