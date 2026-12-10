# Выгрузка образца «Спрут» из распакованного бандла Broken Arrow (units) через ACH_Stryker/src/tools/ba_export.py.
# python -I ba_export_sprut.py <папка CAB units> <выход, обычно ACH_Sprut/src/source>
# Бандл распаковывается ACH_Stryker/src/tools/ba_unpack.py во временную папку (≈5 ГБ). Нужны UnityPy numpy Pillow lz4.
import os, sys

cab, out = sys.argv[1:3]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'ACH_Stryker', 'src', 'tools'))
import ba_export

base = 'Assets/Resources_moved/ModelPrefabs/RU/'
ba_export.PREFABS = {'hull': base + 'RU_SPRUT.prefab',
                     'turret_sdm': base + 'Turrets/RU_SprutSD/RU_SPRUT_SDM.prefab',
                     'turret_sd': base + 'Turrets/RU_SprutSD/RU_SPRUT_SD.prefab'}
ba_export.EXTRA_MATERIALS = r'$^'          # камуфляжные материалы образца не нужны
ba_export.main(cab, out)
