# Этап 4: класс материала каждого своего тела по имени. Решения пользователя (2026-12-06): модуль и панорама — краска
# машины; тёмные только кабели, рукав ленты, штыри антенны, рукоятки, оправы и стёкла оптики.
import re

ORDER = ('paint', 'cable', 'chute', 'whip', 'grip', 'optic', 'glass')
PAINTED = ('paint',)

RULES = [
    (r'glass_', 'glass'),
    (r'wire_(module_post_cable|pano_cable|mask_cable|mortar_cable)', 'cable'),
    (r'mod_chute_', 'chute'),
    (r'antenna_whip_', 'whip'),
    (r'mod_grip_handle', 'grip'),
    (r'(mod_optic_(day_tube|range_tube|thermal_frame_)|mask_lens_tube|pano_window_frame_|muzzle_sensor_window_frame_)', 'optic'),
]


def body(name):
    return name.split('|')[-1]


def of(name):
    b = body(name)
    for pattern, cls in RULES:
        if re.match(pattern, b):
            return cls
    return 'paint'


# повторяющиеся мелкие детали: одинаковые фигуры на одной высоте делят участок атласа. Крупные листы (экраны борта,
# носовой и накладной лист, накладки и экраны башни, корпуса панорамы и модуля) — каждый на своём участке
SHARE = (r'bolt_|slat_(bar|mid_bar|post|arm|front_arm|front_bar|front_post_bar|joint_)|skirt_(arm|rear_slat_bar)|'
         r'nose_(ear_link|eye_link|pad_foot|post_bar|stay_arm|side_)|glacis_(stud|tab)|side_(bar|post_bar|strut)|fence_|'
         r'cheek_(bar|rib_bar|arm)|mod_chute_rib|mortar\d_(seat|leg|clamp)|wire_|muzzle_band_lug|pano_roof_lug')
