# Выгрузка образца Су-34 из Broken Arrow (только образец, в мод ничего не идёт).
# python ba_export_su34.py <папка tools ACH_Stryker> <папка CAB-*> <выход>
# Нужны UnityPy numpy Pillow lz4.
import sys

sys.path.insert(0, sys.argv[1])
import ba_export

ba_export.PREFABS = {'su34': 'Assets/Resources_moved/ModelPrefabs/Aircraft/RU_SU34.prefab'}
ba_export.EXTRA_MATERIALS = r'$^'
ba_export.main(sys.argv[2], sys.argv[3])
