# Список машин для превью-листов (Broken Arrow, только для просмотра; в мод ничего не идёт).
# python kit_spec.py <prefabs_all.txt> <spec.json>   -- проверяет имена префабов по выгрузке контейнеров и пишет spec.json
# Формат машины: id, bundle (units|dlc2|dlc3), prefabs (корпус, башня...), title, variants [[подпись, show, hide]]
import json, sys

STOCK = [['stock', None, None]]
ARM = [['stock', None, None], ['Armored', '(?i)armor|cabin_1', '(?i)^base_?armor|cabin_0']]


def V(id, bundle, prefabs, title, variants=STOCK):
    return {'id': id, 'bundle': bundle, 'prefabs': prefabs, 'title': title, 'variants': variants}


U, D2, D3 = 'units', 'dlc2', 'dlc3'
SHEETS = {
    # --- обвесы на технике RHS: как у существующих kits_*.jpg, по одной машине в строке
    'kits_ru_light.jpg': [
        V('btr80', U, ['RU/RU_BTR80', 'RU/Turrets/RU_BTR80/RU_BTR80A'], 'BTR-80A', ARM),
        V('bmp1', U, ['RU/RU_BMP1', 'RU/Turrets/RU_BMP1/RU_BMP1'], 'BMP-1', ARM),
        V('brdm', U, ['RU/RU_BRDM', 'RU/Turrets/RU_BRDM/RU_BRDM_KPVT'], 'BRDM-2', ARM),
        V('sprut', U, ['RU/RU_SPRUT', 'RU/Turrets/RU_SprutSD/RU_SPRUT_SDM'], 'Sprut', [['stock', None, None], ['Armored (SDM)', '(?i)armor', '(?i)^sprutsd$']]),
        V('bmd4', U, ['RU/RU_BMD4'], 'BMD-4', ARM),
        V('ural', U, ['RU/RU_URAL4320_Federal'], 'Ural-4320', ARM),
        V('tigr', D3, ['DLC3/DLC3_Tigr', 'DLC3/Turrets/DLC3_TIGR/DLC3_Tigr_Arbalet'], 'Tigr', ARM),
    ],
    'kits_us_light.jpg': [
        V('m113', U, ['US/US_M113A3', 'US/Turrets/US_M113A3/US_M113A3_M2'], 'M113A3', ARM),
        V('hmmwv', U, ['US/US_HMMWV_BASE', 'US/Turrets/US_HMMWV_New/US_HMMWV_M2'], 'HMMWV', ARM),
        V('matv', U, ['US/US_MATV', 'US/Turrets/US_MATV/US_MATV_M2'], 'M-ATV', ARM),
        V('lmtv', U, ['US/US_LMTV', 'US/Turrets/US_LMTV/US_LMTV_M2'], 'LMTV (FMTV)', ARM),
        V('hemtt', U, ['US/US_HEMTT', 'US/Turrets/US_HEMTT/US_HEMTT_M2'], 'HEMTT', ARM),
        V('himars', U, ['US/US_HIMARS'], 'HIMARS', ARM),
        V('m1a1', U, ['US/US_M1A1FEP'], 'M1A1 FEP', [['stock', None, None], ['Armored', '(?i)^armored', '(?i)^basearmor'],
                                                    ['Armored+Trophy', '(?i)^(armored|trophy|an/vlq)', '(?i)^basearmor']]),
        V('m3a3', U, ['US/US_M3A3', 'US/Turrets/US_M3A3/US_M3A3_APS'], 'M3A3', [['stock', None, None], ['BUSK1', '(?i)^(BUSK1)', '(?i)^basearmor'],
                                                                              ['BUSK3+APS', '(?i)^(BUSK3|APS)', '(?i)^basearmor']]),
    ],
    # --- машины, которых нет в RHS: «новая машина на доноре RHS»
    'ports_us.jpg': [
        V('stryker_mc', U, ['US/US_stryker_mc'], 'Stryker M1129 MC'),
        V('stryker_sph', U, ['US/US_STRYKER_SPH'], 'Stryker SPH'),
        V('hmmwv_hawkeye', U, ['US/US_HMMWV_Hawkeye'], 'HMMWV Hawkeye'),
        V('hmmwv_avenger', U, ['US/US_HMMWV_Avenger', 'US/Turrets/US_HMMWV_Avenger/US_HMMWV_Avenger_8'], 'HMMWV Avenger'),
        V('lav_ad', U, ['US/US_LAV_AD', 'US/Turrets/US_LAV_AD/US_LAV_AD_Stinger'], 'LAV-AD'),
        V('lav_at', U, ['US/US_LAV_AT', 'US/Turrets/US_LAV_AT/US_LAV_ATM'], 'LAV-AT'),
        V('lav_m', U, ['US/US_LAV_M', 'US/Turrets/US_LAV_M/US_LAV_M_120'], 'LAV-M'),
        V('lav_l', U, ['US/US_LAV_L', 'US/Turrets/US_LavL/US_LAV_L_M2'], 'LAV-L'),
        V('m3a3_cfv', U, ['US/US_M3A3', 'US/Turrets/US_M3A3/US_M3A3_ERA'], 'M3A3 CFV'),
        V('m2a3_bev', U, ['US/US_M2A3_BEV', 'US/Turrets/US_M2A3_New/US_M2A3_BEV_ERA'], 'M2A3 BEV'),
        V('m901', U, ['US/US_M901A3', 'US/Turrets/US_M901A3_turret/US_M901A3'], 'M901 ITV'),
        V('m981', U, ['US/US_m981_fist', 'US/Turrets/US_M981_fist_turret/US_m981_fist_turret'], 'M981 FIST'),
        V('m1064', U, ['US/US_M1064A3', 'US/Turrets/US_M1064A3/US_M1064A3_M2'], 'M1064 (mortar)'),
        V('m548', U, ['US/US_M548A3', 'US/Turrets/US_M548A3/M548A3_m2'], 'M548A3'),
        V('m163', U, ['US/US_M163_PIVADS'], 'M163 PIVADS'),
        V('m109a6', U, ['US/US_M109A6'], 'M109A6 (A5 / A7 family)'),
        V('m1_abv', U, ['US/US_M1_ABV', 'US/Turrets/US_M1_ABV/US_M1_ABV_M2'], 'M1 ABV'),
        V('abrams_tua', U, ['US/US_AbramsTUA'], 'Abrams TUA'),
        V('jltv', U, ['US/US_m1288_base'], 'JLTV'),
        V('slamraam', U, ['US/US_LMTV_SLAMRAAM', 'US/Turrets/US_LMTV_SLAMRAAM/US_LMTV_SLAMRAAM_6'], 'LMTV SLAMRAAM'),
        V('mml', U, ['US/US_LMTV_MML'], 'LMTV MML'),
        V('warpig', U, ['US/US_LMTV_Warpig', 'US/Turrets/US_LMTV_WARPIG/US_LMTV_Warpig_TOW'], 'LMTV Warpig'),
        V('m1117_m1200', U, ['US/US_M1117_M1200', 'US/Turrets/US_m1117/US_M1200_M2'], 'M1117 M1200'),
        V('lvsr', U, ['US/US_LVSR'], 'LVSR'),
        V('rsov', U, ['US/US_RSOV'], 'RSOV'),
    ],
    'ports_ru.jpg': [
        V('tigr_kornet', D3, ['DLC3/DLC3_Tigr_Kornet', 'DLC3/Turrets/DLC3_Tigr_Kornet/DLC3_Tigr_Kornet_8'], 'Tigr Kornet'),
        V('tigr_gibka', D3, ['DLC3/DLC3_Tigr_Gibka'], 'Tigr Gibka'),
        V('tigr_brshm', D3, ['DLC3/DLC3_TIGR_BRShM', 'DLC3/Turrets/DLC3_TIGR_BRShM/DLC3_TIGR_BRShM'], 'Tigr BRShM'),
        V('tigr_arbalet', D3, ['DLC3/DLC3_Tigr', 'DLC3/Turrets/DLC3_TIGR/DLC3_Tigr_Arbalet'], 'Tigr Arbalet'),
        V('btr_d', U, ['RU/RU_BTR_D', 'RU/Turrets/RU_BTR_D_New/RU_BTR_D_PKT'], 'BTR-D'),
        V('btr_mdm', U, ['RU/RU_BTR_MDM', 'RU/Turrets/RU_BTR_MDM/RU_BTR_MDM_ZU23M'], 'BTR-MDM'),
        V('bmd_kornet', U, ['RU/RU_BMD_KornetD', 'RU/Turrets/RU_BMD_KORNET/RU_BMD_KornetD_4'], 'BMD Kornet-D'),
        V('bt3f', U, ['RU/RU_BT3F', 'RU/Turrets/RU_BT3F/BT3_23'], 'BT-3F'),
        V('brm3k', U, ['RU/RU_BRM3K', 'RU/Turrets/RU_BRM3K/RU_BRM3KBase'], 'BRM-3K'),
        V('prp4a', U, ['RU/RU_PRP4A', 'RU/Turrets/RU_PRP4/RU_PRP4'], 'PRP-4A'),
        V('bmo1', U, ['RU/RU_BMO1'], 'BMO-1'),
        V('bmot', U, ['RU/RU_BMOT'], 'BMO-T'),
        V('brdm3', U, ['RU/RU_BRDM3', 'RU/Turrets/RU_BRDM3/RU_BRDM3_82A'], 'BRDM-3'),
        V('bpm97', D3, ['DLC3/DLC3_BPM97', 'DLC3/Turrets/DLC3_BPM97/DLC3_BPM97_2A72'], 'BPM-97'),
        V('floks', D3, ['DLC3/DLC3_2S40_Floks'], '2S40 Floks'),
        V('malva', D3, ['DLC3/DLC3_2S43_Malva'], '2S43 Malva'),
        V('nona_s', U, ['RU/RU_NonaS', 'RU/Turrets/RU_NonaS/RU_NonaS'], '2S9 Nona-S'),
        V('nona_svk', U, ['RU/RU_NonaSVK'], '2S9 Nona-SVK'),
        V('vena', U, ['RU/RU_2S31_Vena'], '2S31 Vena'),
        V('msta', U, ['RU/RU_MSTA', 'RU/Turrets/RU_MSTA/RU_MSTA_M2'], '2S19 Msta'),
        V('koalitsiya', U, ['RU/RU_Koalitsiya'], '2S35 Koalitsiya'),
        V('giatsint', D3, ['DLC3/DLC3_2S44_GiatsintK'], '2S44 Giatsint-K'),
        V('malka', U, ['RU/RU_2S7M_Malka'], '2S7M Malka'),
        V('tyulpan', U, ['RU/RU_2s4'], '2S4 Tyulpan'),
        V('bereg', U, ['RU/RU_A222_Bereg'], 'A-222 Bereg'),
        V('tos1', U, ['RU/RU_TOS', 'RU/Turrets/RU_TOS1/RU_TOS1A'], 'TOS-1A'),
        V('tos2', D3, ['DLC3/DLC3_TOS2'], 'TOS-2'),
        V('smerch', U, ['RU/RU_9K58_Smerch'], '9K58 Smerch'),
        V('uragan', D3, ['DLC3/DLC3_UraganM1', 'DLC3/Turrets/DLC3_UraganM1/DLC3_UraganM1_220_220'], 'Uragan-1M'),
        V('kamaz6560', D3, ['DLC3/DLC3_KamAZ6560'], 'KamAZ-6560'),
        V('ur77', U, ['RU/RU_UR77'], 'UR-77'),
        V('iskander', U, ['RU/RU_Iskander', 'RU/Turrets/RU_ISKANDER/Iskander_tube'], 'Iskander'),
    ],
    'ports_helis.jpg': [
        V('ah1w', U, ['Helicopters/US_AH-1W Super_Cobra'], 'AH-1W'),
        V('ah64e', U, ['Helicopters/US_AH64E'], 'AH-64E'),
        V('mh60m', U, ['Helicopters/US_MH60M_SOAR'], 'MH-60M SOAR'),
        V('mh60x', U, ['Helicopters/US_MH60X'], 'MH-60X'),
        V('mh47', U, ['Helicopters/US_MH47'], 'MH-47'),
        V('mh6', U, ['Helicopters/US_MH6'], 'MH-6'),
        V('ch53k', U, ['Helicopters/US_CH53K'], 'CH-53K'),
        V('ka52k', U, ['Helicopters/RU_KA52K'], 'Ka-52K'),
        V('ka50', D3, ['DLC3/DLC3_KA50'], 'Ka-50'),
        V('mi28mn', U, ['Helicopters/RU_MI28MN'], 'Mi-28MN'),
        V('mi24pn', U, ['Helicopters/RU_Mi24PN'], 'Mi-24PN'),
        V('mi8mtv5', U, ['Helicopters/RU_MI8_MTV5'], 'Mi-8 MTV-5'),
        V('mi38t', U, ['Helicopters/RU_MI38T'], 'Mi-38T'),
        V('ka29', U, ['Helicopters/RU_KA29'], 'Ka-29'),
        V('ka226', D3, ['DLC3/DLC3_KA226T'], 'Ka-226T'),
        V('mi26', U, ['Helicopters/RU_MI26'], 'Mi-26'),
        V('rah66', U, ['Helicopters/US_RAH66'], 'RAH-66'),
        V('oh58', U, ['Helicopters/US_OH58Kiowa'], 'OH-58'),
    ],
    # --- без донора в RHS: раздел 9 PORT_LIST.md
    'ports_nodonor.jpg': [
        V('leo2a7', U, ['BALT/BALT_Leopard2A7'], 'Leopard 2A7'),
        V('leo2a8', D2, ['DLC2/DLC2_Leopard2A8', 'DLC2/Turrets/DLC2_Leopard2A8/DLC2_Leopard2A8_HMG'], 'Leopard 2A8'),
        V('cv9035', D2, ['DLC2/DLC2_CV9035', 'DLC2/Turrets/DLC2_CV9035/DLC2_CV9035_MK3'], 'CV9035'),
        V('fv107', D2, ['DLC2/DLC2_FV107_body', 'DLC2/Turrets/DLC2_FV107/DLC2_FV107_scimitar'], 'FV107 Scimitar'),
        V('vilkas', U, ['BALT/BALT_Vilkas'], 'Boxer Vilkas'),
        V('xa180', D2, ['DLC2/DLC2_XA180EST', 'DLC2/Turrets/DLC2_XA180EST/DLC2_XA180EST_M2'], 'XA-180 Pasi'),
        V('pzh2000', U, ['BALT/BALT_PZH2000'], 'PzH 2000'),
        V('k9', D2, ['DLC2/DLC2_K9EST_Kou'], 'K9'),
        V('m8', U, ['US/US_M8Thunderbolt', 'US/Turrets/US_M8Thunderbolt/US_M8XM35'], 'M8 Thunderbolt'),
        V('m551', U, ['US/US_M551A1'], 'M551 Sheridan'),
        V('isv', U, ['US/US_M1301_ISV'], 'ISV'),
        V('acv', U, ['US/US_ACV'], 'ACV'),
        V('toros', U, ['RU/RU_Toros', 'RU/Turrets/RU_Toros/RU_Toros_2A72'], 'Toros'),
        V('pt76', U, ['RU/RU_PT76B', 'RU/Turrets/RU_PT76B/RU_PT76_57'], 'PT-76B'),
        V('dt30', U, ['RU/RU_DT30PM'], 'DT-30'),
        V('uran9', D3, ['DLC3/DLC3_Uran9'], 'Uran-9'),
        V('termit', D3, ['DLC3/DLC3_MDP01_Termit'], 'MDP-01 Termit'),
        V('osa', U, ['RU/RU_AKM_OSA'], 'Osa'),
        V('buk', U, ['RU/RU_BUKM3'], 'Buk-M3'),
        V('s300', U, ['RU/RU_S300PM', 'RU/Turrets/RU_S300PM/RU_S300PM_4'], 'S-300PM'),
        V('patriot', U, ['US/US_PATRIOT_PAC3', 'US/Turrets/US_PATRIOT/US_PATRIOT_PAC3_8'], 'Patriot PAC-3'),
        V('nasams', D2, ['DLC2/DLC2_NASAMS', 'DLC2/Turrets/DLC2_NASAMS/DLC2_NASAMS_AMRAAM'], 'NASAMS'),
    ],
    # --- префабы, пропущенные в первом проходе (разобраны 2026-12-05)
    'ports_extra.jpg': [
        V('kamaz43501', U, ['RU/RU_KamAZ43501'], 'RU_KamAZ43501'),
        V('pts4', U, ['RU/RU_PTS4'], 'RU_PTS4'),
        V('t90razv', U, ['RU/RU_T90Razv', 'RU/Turrets/RU_T90Razv/RU_T90Razv_Kord'], 'RU_T90Razv (Kord)'),
        V('t90m', U, ['RU/RU_T90M', 'RU/Turrets/RU_T90M/RU_T90M_Kord'], 'RU_T90M (Kord)'),
        V('t72a', D3, ['DLC3/DLC3_T72A', 'DLC3/Turrets/DLC3_T72A/DLC3_T72A'], 'DLC3_T72A'),
        V('t72a_gad', D3, ['DLC3/DLC3_T72A', 'DLC3/Turrets/DLC3_T72A/DLC3_T72A_Gadyuka'], 'DLC3_T72A (Gadyuka)'),
        V('mi8vn', D3, ['DLC3/DLC3_Mi8_AMTSh_VN'], 'DLC3_Mi8_AMTSh_VN'),
        V('mi8', U, ['Helicopters/RU_Mi8_AMTSh'], 'RU_Mi8_AMTSh (compare)'),
        V('typex', D2, ['DLC2/DLC2_TypeX', 'DLC2/Turrets/DLC2_TypeX/DLC2_TypeX_M230'], 'DLC2_TypeX (M230)'),
        V('pzm120', D2, ['DLC2/DLC2_PzM120', 'DLC2/Turrets/DLC2_M113PzM120/DLC2_PzM120_M2'], 'DLC2_PzM120 (M2)'),
        V('u5000', D2, ['DLC2/DLC2_U5000'], 'DLC2_U5000'),
        V('u5000aa', D2, ['DLC2/DLC2_U5000_AA', 'DLC2/Turrets/DLC2_Unimog_AA/DLC2_U5000_AA_Mistral'], 'DLC2_U5000_AA (Mistral)'),
        V('u5000zu', D2, ['DLC2/DLC2_U5000_AA', 'DLC2/Turrets/DLC2_Unimog_AA/DLC2_U5000_AA_ZU23'], 'DLC2_U5000_AA (ZU-23)'),
    ],
}

if __name__ == '__main__':
    have = set()
    for l in open(sys.argv[1], encoding='utf-8'):
        b, p = l.rstrip('\n').split(' ', 1)
        have.add((b.replace('cab_', ''), p))
    bad = 0
    for sheet, items in SHEETS.items():
        for v in items:
            for p in v['prefabs']:
                if (v['bundle'].replace('units', 'units'), p) not in have:
                    print('НЕТ', sheet, v['id'], v['bundle'], p)
                    bad += 1
    json.dump(SHEETS, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('машин', sum(len(x) for x in SHEETS.values()), 'не найдено', bad)
