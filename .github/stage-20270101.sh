#!/usr/bin/env bash
# One-time transfer from staged Git objects to the six original Release assets.
# After publication, always prefer the Release. Never refresh from the live CDN.
set -euo pipefail
mkdir raw
if gh release view "$TAG" --json isDraft --jq '.isDraft' | grep -qx false; then
    gh release download "$TAG" --pattern '*.csv.gz' --dir raw
else
    while read -r oid filename; do
        gh api -H 'Accept: application/vnd.github.raw+json' \
            "repos/$GITHUB_REPOSITORY/git/blobs/$oid" >> "raw/$filename"
    done <<'OBJECTS'
5946fa2addecfe2c9a0435201d0725d7dac951d1 colors.csv.gz
cfb544acd0d5d22fbfee1fcd2a1bb2209a953a49 elements.csv.gz
66258eaa709fc9bc83a3c21957f8c3336a6115c0 inventories.csv.gz
c32b65306b0e025279870580e9993b8f17f4cacd inventory_parts.csv.gz
9a356082d9da50ca54c2d7f1c8b904e4a0d06ae6 inventory_parts.csv.gz
7ffd1db844462cd7ffae85a348aa98acaf94dccb inventory_parts.csv.gz
434df1ced03d57930f1cc2684ba918b55a0787ff inventory_parts.csv.gz
847cc00b64e20739acccabf52faac7fac99a44e2 inventory_parts.csv.gz
011ebf7470ea19968cb76fac7a8079bc97bc3b51 inventory_parts.csv.gz
8899f239be74e4e1f9f40916bf175ee8e1af5ef5 inventory_parts.csv.gz
a83b63b739e90855801cfed31cd6795d91057b1c inventory_parts.csv.gz
7260031af429691f57f06077f15d33ea1ac985da inventory_parts.csv.gz
451e4734f2dd4d5c2ab9a9162c8b271b8acab9de parts.csv.gz
055db3243291a025c1e03c248223cb9d101cf287 sets.csv.gz
OBJECTS
fi
echo 'f48bf4fbcb3a054efef0d12c95517a21e7e114473bbc396a5ab2a87aa8af5dcf  catalog/rebrickable.sha256' | sha256sum -c -
(cd raw && sha256sum -c ../catalog/rebrickable.sha256)
python3 catalog/recheck.py raw --verify
