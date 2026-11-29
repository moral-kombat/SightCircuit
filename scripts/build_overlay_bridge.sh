#!/usr/bin/env bash
set -euo pipefail
bash "$(dirname -- "${BASH_SOURCE[0]}")/build_openvr_tool.sh" overlay-bridge
# The headset output goes only through camera_hud under a one-run scope record (docs/poc-scope.md, 2026-11-29).
echo "Validation check (no VR, nothing shown): artifacts/overlay-bridge/sightcircuit-overlay-bridge --validate-stdin < /dev/null"
