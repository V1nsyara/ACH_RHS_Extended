#!/bin/bash
W="D:/SteamLibrary/steamapps/common/Arma 3/!Workshop"
CC="D:/SteamLibrary/steamapps/common/Arma 3 Tools/CfgConvert/CfgConvert.exe"
SP="$1"
for pbo in "$W/@CUP Vehicles/addons/"cup_*vehicles_*.pbo "$W/@CUP Vehicle Extension/addons/"*.pbo "$W/@RHSUSAF/addons/"rhsusf_c_*.pbo "$W/@RHSAFRF/addons/"rhs_c_*.pbo "$W/@RHSGREF/addons/"*.pbo "$W/@RHSSAF/addons/"*.pbo; do
  n=$(basename "$pbo" .pbo)
  case "$n" in *_loadorder|*_cfggroups|*_manual|*_proxies|*_sounds|*fastrope|*towing) continue;; esac
  hemtt utils pbo extract "$pbo" config.bin "$SP/cfg/$n" >/dev/null 2>&1
  f=$(find "$SP/cfg/$n" -name config.bin 2>/dev/null | head -1)
  [ -z "$f" ] && { echo "NOCFG $n"; continue; }
  "$CC" -txt -dst "$SP/cfg/$n.cpp" "$f" >/dev/null 2>&1 || echo "FAIL $n"
done
echo done
