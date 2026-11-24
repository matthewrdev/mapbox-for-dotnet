#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
sdk="${SDK:-iphoneos$(xcrun --sdk iphoneos --show-sdk-version)}"
output_dir="${BINDINGS_OUTPUT_DIR:-${script_dir}/generated}"

# Generate separately so hand-maintained binding fixes survive.
frameworks=("$@")
if (( ${#frameworks[@]} == 0 )); then
  frameworks=(MapboxCommon MapboxCoreMaps MapboxMaps Turf MapboxMapsObjC)
fi

for binding in "${frameworks[@]}"; do
  framework="$binding"
  if [[ "$binding" == MapboxMapsObjC ]]; then
    framework=MapboxMapObjC
  fi
  headers="${script_dir}/artifacts/${framework}.xcframework/ios-arm64/${framework}.framework/Headers"
  inputs=("${headers}/${framework}.h")
  for suffix in Swift swift; do
    if [[ -f "${headers}/${framework}-${suffix}.h" ]]; then
      inputs+=("${headers}/${framework}-${suffix}.h")
    fi
  done
  mkdir -p "${output_dir}/${binding}.iOS"
  sharpie bind --sdk="$sdk" --output="${output_dir}/${binding}.iOS" \
    --namespace="$binding" --scope="$headers" "${inputs[@]}"
done
