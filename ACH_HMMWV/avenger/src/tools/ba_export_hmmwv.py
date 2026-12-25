# Выгрузка образцов семейства HMMWV из Broken Arrow (только образец, в мод ничего не идёт).
# python ba_export_hmmwv.py <папка tools ACH_Stryker> <папка CAB-*> <выход>
# Нужны UnityPy numpy Pillow lz4.
import sys

sys.path.insert(0, sys.argv[1])
import ba_export

P = 'Assets/Resources_moved/ModelPrefabs/US/'
ba_export.PREFABS = {
    'hull_avenger': P + 'US_HMMWV_Avenger.prefab',
    'turret_avenger': P + 'Turrets/US_HMMWV_Avenger/US_HMMWV_Avenger_8.prefab',
    'hull_hawkeye': P + 'US_HMMWV_Hawkeye.prefab',
}
ba_export.EXTRA_MATERIALS = r'$^'
ba_export.main(sys.argv[2], sys.argv[3])
