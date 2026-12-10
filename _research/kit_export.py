# Экспорт выбранных префабов (через ACH_Stryker/src/tools/ba_export.py) для листа комплектаций.
# python kit_export.py <папка tools проекта> <выход>
import os, sys
sys.path.insert(0, sys.argv[1])
import ba_export

base = 'Assets/Resources_moved/ModelPrefabs/'
SETS = {
    'cab': {
        't72b3': ['RU/RU_T72B3'],
        't80bvm': ['RU/RU_T80'],
        't90m': ['RU/RU_T90M', 'RU/Turrets/RU_T90M/RU_T90M_Kord'],
        'm1a2c': ['US/US_M1A2C'],
        'm2a3': ['US/US_M2A3', 'US/Turrets/US_M2A3_New/US_M2A3_ERA'],
        'btr82a': ['RU/RU_BTR82A', 'RU/Turrets/RU_BTR82/RU_BTR82AT'],
        'bmp3': ['RU/RU_BMP3_base', 'RU/Turrets/RU_BMP3/RU_BMP3'],
    },
    'dlc3': {'t62m': ['DLC3/DLC3_T62M', 'DLC3/Turrets/DLC3_T62M/DLC3_T62M']},
}
ba_export.EXTRA_MATERIALS = r'$^'
for cab, vehicles in SETS.items():
    for name, prefabs in vehicles.items():
        ba_export.PREFABS = {'p%d' % i: base + p + '.prefab' for i, p in enumerate(prefabs)}
        print('==', name)
        ba_export.main(cab, os.path.join(sys.argv[2], name))
