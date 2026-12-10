# Выгрузка образцов семейства LAV из Broken Arrow (только образец, в мод ничего не идёт).
# python ba_export_lav.py <папка tools ACH_Stryker> <папка CAB-*> <выход>
# Нужны UnityPy numpy Pillow lz4.
import sys

sys.path.insert(0, sys.argv[1])
import ba_export

P = 'Assets/Resources_moved/ModelPrefabs/US/'
ba_export.PREFABS = {
    'hull_ad': P + 'US_LAV_AD.prefab',
    'hull_25': P + 'US_LAV25.prefab',                      # для совмещения с нашим LAV-25
    'turret_stinger': P + 'Turrets/US_LAV_AD/US_LAV_AD_Stinger.prefab',
    'turret_hydra': P + 'Turrets/US_LAV_AD/US_LAV_AD_Hydra.prefab',
}
ba_export.EXTRA_MATERIALS = r'$^'
ba_export.main(sys.argv[2], sys.argv[3])
