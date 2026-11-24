#!/usr/bin/env bash
set -euo pipefail
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
dotnet pack "${script_dir}/mapbox-ios.sln" -c Release --output "${script_dir}/nugets"
