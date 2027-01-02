#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
case "${1:-}" in
    camera-probe) sightcircuit_tool_sources=(camera_probe.cpp); sightcircuit_name=sightcircuit-camera-probe ;;
    overlay-bridge)
        # The bridge's translation units: the entry point and its seven units
        # (docs/reference/overlay.md#source-layout); the checkpoint manifest pins
        # the same list (sightcircuit/runtime/manifest.py NATIVE_SOURCES).
        sightcircuit_tool_sources=(overlay_bridge.cpp overlay_bridge_boxes.cpp overlay_bridge_lifecycle.cpp
                                   overlay_bridge_pictures.cpp overlay_bridge_rendering.cpp overlay_bridge_reporting.cpp
                                   overlay_bridge_sensing.cpp overlay_bridge_vulkan.cpp)
        sightcircuit_name=sightcircuit-overlay-bridge
        sightcircuit_needs_vulkan_headers=1 ;;
    presence-watcher)
        # Presence signals only (tools/presence_signals.hpp): IVRSystem events, no overlay, no camera interface.
        # Its own unit is also checked under -Werror below.
        sightcircuit_tool_sources=(presence_watcher.cpp); sightcircuit_name=sightcircuit-presence-watcher
        sightcircuit_strict=1 ;;
    *) echo "Usage: build_openvr_tool.sh camera-probe|overlay-bridge|presence-watcher" >&2; exit 64 ;;
esac
OPENVR_REVISION=0924064316de3effbcd1acf1e309182a2deb1c05
VULKAN_HEADERS_REVISION=952f776f6573aafbb62ea717d871cd1d6816c387  # As in build_capture_gpu_check.sh.
sightcircuit_sdk="$PROJECT_ROOT/.cache/openvr"
sightcircuit_build="$PROJECT_ROOT/artifacts/$1"
sightcircuit_compiler="${CXX:-g++}"
sightcircuit_temporary_sdk=""
sightcircuit_vulkan_headers="$PROJECT_ROOT/.cache/vulkan-headers"
sightcircuit_temporary_headers=""

cleanup() {
    if [ -n "$sightcircuit_temporary_headers" ] && [ -d "$sightcircuit_temporary_headers" ]; then
        rm -rf -- "$sightcircuit_temporary_headers"
    fi
    if [ -n "$sightcircuit_temporary_sdk" ] && [ -d "$sightcircuit_temporary_sdk" ]; then
        rm -rf -- "$sightcircuit_temporary_sdk"
    fi
    rm -f -- "$sightcircuit_build/$sightcircuit_name.tmp"
}
trap cleanup EXIT

if [ "$(uname -s)" != Linux ]; then
    echo "Native OpenVR tools currently build on Linux only." >&2
    exit 1
fi
case "$(uname -m)" in
    aarch64|arm64) sightcircuit_arch_define=LINUXARM64 ;;
    x86_64) sightcircuit_arch_define=LINUX64 ;;
    *) echo "Unsupported native architecture: $(uname -m)" >&2; exit 1 ;;
esac
command -v git >/dev/null
command -v "$sightcircuit_compiler" >/dev/null
mkdir -p "$PROJECT_ROOT/.cache" "$sightcircuit_build"

if [ ! -e "$sightcircuit_sdk" ]; then
    sightcircuit_temporary_sdk="$(mktemp -d "$PROJECT_ROOT/.cache/openvr-fetch.XXXXXX")"
    git clone --quiet --filter=blob:none --depth 1 --no-checkout \
        https://github.com/ValveSoftware/openvr.git "$sightcircuit_temporary_sdk"
    if ! git -C "$sightcircuit_temporary_sdk" cat-file -e "$OPENVR_REVISION^{commit}" 2>/dev/null; then
        git -C "$sightcircuit_temporary_sdk" fetch --quiet --depth 1 origin "$OPENVR_REVISION"
    fi
    # Keep only headers, portable loader sources and root notices in the cache.
    git -C "$sightcircuit_temporary_sdk" sparse-checkout set headers src
    git -C "$sightcircuit_temporary_sdk" checkout --quiet --detach "$OPENVR_REVISION"
    mv -- "$sightcircuit_temporary_sdk" "$sightcircuit_sdk"
    sightcircuit_temporary_sdk=""
fi

if [ ! -d "$sightcircuit_sdk/.git" ] || \
    [ "$(git -C "$sightcircuit_sdk" rev-parse HEAD)" != "$OPENVR_REVISION" ] || \
    [ -n "$(git -C "$sightcircuit_sdk" status --porcelain --untracked-files=all)" ]; then
    echo "The cached OpenVR SDK differs from the pinned clean checkout; retained for inspection." >&2
    exit 1
fi

# Vulkan's headers alone (the bridge loads libvulkan itself when it is asked to, and never links it): the system's, or
# the pinned checkout that the camera helper and the capability query use too.
sightcircuit_includes=()
if [ "${sightcircuit_needs_vulkan_headers:-0}" = 1 ] && \
    ! printf '#include <vulkan/vulkan.h>\n' | "$sightcircuit_compiler" -std=c++17 -x c++ -fsyntax-only - >/dev/null 2>&1; then
    if [ ! -e "$sightcircuit_vulkan_headers" ]; then
        sightcircuit_temporary_headers="$(mktemp -d "$PROJECT_ROOT/.cache/gpu-headers.XXXXXX")"
        git -C "$sightcircuit_temporary_headers" init --quiet
        git -C "$sightcircuit_temporary_headers" remote add origin https://github.com/KhronosGroup/Vulkan-Headers.git
        git -C "$sightcircuit_temporary_headers" fetch --quiet --filter=blob:none --depth 1 origin "$VULKAN_HEADERS_REVISION"
        git -C "$sightcircuit_temporary_headers" sparse-checkout set include LICENSES
        git -C "$sightcircuit_temporary_headers" checkout --quiet --detach "$VULKAN_HEADERS_REVISION"
        mv -T -- "$sightcircuit_temporary_headers" "$sightcircuit_vulkan_headers"
        sightcircuit_temporary_headers=""
    fi
    if [ ! -d "$sightcircuit_vulkan_headers/.git" ] || \
        [ "$(git -C "$sightcircuit_vulkan_headers" rev-parse HEAD)" != "$VULKAN_HEADERS_REVISION" ] || \
        [ -n "$(git -C "$sightcircuit_vulkan_headers" status --porcelain --untracked-files=all)" ]; then
        echo "The cached Vulkan headers differ from the pinned clean checkout; retained for inspection." >&2
        exit 1
    fi
    sightcircuit_includes=("-I$sightcircuit_vulkan_headers/include")
fi

sightcircuit_sources=()
for sightcircuit_source in "${sightcircuit_tool_sources[@]}"; do
    sightcircuit_sources+=("$PROJECT_ROOT/tools/$sightcircuit_source")
done
sightcircuit_sources+=(
    "$sightcircuit_sdk/src/openvr_api_public.cpp"
    "$sightcircuit_sdk/src/jsoncpp.cpp"
)
for sightcircuit_source in dirtools envvartools pathtools sharedlibtools hmderrors vrpathregistry strtools; do
    sightcircuit_sources+=("$sightcircuit_sdk/src/vrcore/${sightcircuit_source}_public.cpp")
done

if [ "${sightcircuit_strict:-0}" = 1 ]; then
    for sightcircuit_source in "${sightcircuit_tool_sources[@]}"; do
        "$sightcircuit_compiler" -std=c++17 -Wall -Wextra -Wpedantic -Werror -DLINUX -DPOSIX \
            "-D$sightcircuit_arch_define" -I"$sightcircuit_sdk/headers" -I"$sightcircuit_sdk/src" \
            -fsyntax-only "$PROJECT_ROOT/tools/$sightcircuit_source"
    done
fi

echo "Building $sightcircuit_name against OpenVR $OPENVR_REVISION."
"$sightcircuit_compiler" -std=c++17 -O2 -pthread \
    -DLINUX -DPOSIX "-D$sightcircuit_arch_define" \
    -DVR_API_PUBLIC -DVRCORE_NO_PLATFORM -DOPENVR_BUILD_STATIC \
    -I"$sightcircuit_sdk/headers" -I"$sightcircuit_sdk/src" -I"$sightcircuit_sdk/src/vrcore" "${sightcircuit_includes[@]}" \
    "${sightcircuit_sources[@]}" -ldl \
    -o "$sightcircuit_build/$sightcircuit_name.tmp"
mv -- "$sightcircuit_build/$sightcircuit_name.tmp" "$sightcircuit_build/$sightcircuit_name"
echo "Built: $sightcircuit_build/$sightcircuit_name"
