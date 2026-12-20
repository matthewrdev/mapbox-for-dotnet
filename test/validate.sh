#!/usr/bin/env bash

set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root_dir="$(cd "${script_dir}/.." && pwd)"
configuration="${1:-Release}"
export NUGET_PACKAGES="${root_dir}/test/.packages"

if [[ -n "${MAPBOX_DOWNLOADS_TOKEN:-}" && -z "${ORG_GRADLE_PROJECT_MAPBOX_DOWNLOADS_TOKEN:-}" ]]; then
  export ORG_GRADLE_PROJECT_MAPBOX_DOWNLOADS_TOKEN="${MAPBOX_DOWNLOADS_TOKEN}"
fi

if [[ -z "${ORG_GRADLE_PROJECT_MAPBOX_DOWNLOADS_TOKEN:-}" ]] && ! grep -q '^[[:space:]]*MAPBOX_DOWNLOADS_TOKEN=' "${HOME}/.gradle/gradle.properties" 2>/dev/null; then
  echo "Missing Mapbox downloads token. Set MAPBOX_DOWNLOADS_TOKEN, ORG_GRADLE_PROJECT_MAPBOX_DOWNLOADS_TOKEN, or ~/.gradle/gradle.properties." >&2
  exit 1
fi

echo "Packing Android bindings..."
dotnet pack "${root_dir}/android/Mapbox.Android.csproj" -c "$configuration" -p:PackageOutputPath="${root_dir}/android/nugets"

echo "Packing iOS bindings..."
dotnet pack "${root_dir}/ios/mapbox-ios.sln" -c "$configuration" -p:PackageOutputPath="${root_dir}/ios/nugets"

echo "Refreshing the validation cache for locally packed Mapbox packages..."
if [[ -d "$NUGET_PACKAGES" ]]; then
  find "$NUGET_PACKAGES" -mindepth 1 -maxdepth 1 -type d -name 'bindings.mapbox.*' -exec rm -rf {} +
fi

echo "Building Android harness..."
dotnet build "${script_dir}/MapboxBindings.AndroidHarness/MapboxBindings.AndroidHarness.csproj" -c "$configuration" -f net11.0-android

echo "Building iOS harness..."
if [[ -n "${MAPBOX_TESTHARNESS_TOKEN:-}" ]]; then
  dotnet build "${script_dir}/MapboxBindings.iOSHarness/MapboxBindings.iOSHarness.csproj" -c "$configuration" -f net11.0-ios -p:RuntimeIdentifier=iossimulator-arm64 -p:CodesignKey= -p:CodesignProvision= "-p:MapboxAccessToken=${MAPBOX_TESTHARNESS_TOKEN}"
else
  dotnet build "${script_dir}/MapboxBindings.iOSHarness/MapboxBindings.iOSHarness.csproj" -c "$configuration" -f net11.0-ios -p:RuntimeIdentifier=iossimulator-arm64 -p:CodesignKey= -p:CodesignProvision=
fi

echo "Building MAUI Android harness..."
dotnet build "${script_dir}/MapboxBindings.MauiHarness/MapboxBindings.MauiHarness.csproj" -c "$configuration" -f net11.0-android

echo "Building MAUI iOS harness..."
if [[ -n "${MAPBOX_TESTHARNESS_TOKEN:-}" ]]; then
  dotnet build "${script_dir}/MapboxBindings.MauiHarness/MapboxBindings.MauiHarness.csproj" -c "$configuration" -f net11.0-ios -p:RuntimeIdentifier=iossimulator-arm64 -p:CodesignKey= -p:CodesignProvision= "-p:MapboxAccessToken=${MAPBOX_TESTHARNESS_TOKEN}"
else
  dotnet build "${script_dir}/MapboxBindings.MauiHarness/MapboxBindings.MauiHarness.csproj" -c "$configuration" -f net11.0-ios -p:RuntimeIdentifier=iossimulator-arm64 -p:CodesignKey= -p:CodesignProvision=
fi

echo "Validation complete."
