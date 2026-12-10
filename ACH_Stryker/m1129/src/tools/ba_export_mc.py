# export BA M1129 prefabs with ACH_Stryker's exporter
import os, sys
sys.path.insert(0, sys.argv[1])
import ba_export
P = 'Assets/Resources_moved/ModelPrefabs/US/'
ba_export.PREFABS = {'hull': P + 'US_stryker_mc.prefab'}
ba_export.EXTRA_MATERIALS = r'US_STRYKER_MC.*'
ba_export.main(sys.argv[2], sys.argv[3])
