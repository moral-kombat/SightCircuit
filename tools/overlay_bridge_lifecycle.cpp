// Overlay bridge, lifecycle unit: the stop flag, the watchdog phases, the
// Background-then-Overlay connect and the overlay's retirement. The connect
// order and the retirement sequence themselves are the OpenVR-free helpers in
// overlay_lifecycle.hpp and overlay_frame.hpp; this unit binds them to the SDK.
#include "overlay_bridge.hpp"
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <stdexcept>
#include <string>
#include <thread>
#include <unistd.h>

namespace sightcircuit_bridge {
volatile std::sig_atomic_t stopping = 0;
void stop_signal(int) { stopping = 1; }
void watchdog(const std::string& mode, const char* phase, unsigned seconds) {
    if (!lifecycle::set_watchdog(watchdog_line(mode, phase, seconds), seconds))
        throw std::runtime_error("watchdog_arm_failed");
}
void Overlay::check(vr::EVROverlayError e, const char* op) {
    if (e != vr::VROverlayError_None)
        throw std::runtime_error(std::string(op)+":"+api->GetOverlayErrorNameFromEnum(e));
}
std::string Overlay::init_error(vr::EVRInitError error, const void* interface) {
    if (error != vr::VRInitError_None) return vr::VR_GetVRInitErrorAsSymbol(error);
    return interface ? std::string() : std::string("VRInitError_None_without_IVRSystem");
}
void Overlay::init(bool background_only, Json::Value& report) {
    // Background never starts a vrserver; only a running one is joined as Overlay.
    // With background_only (an opt-in device check) the probe itself owns the overlay.
    vr::IVRSystem* probe_system = nullptr;
    const char* wanted = std::getenv("SIGHTCIRCUIT_PICTURES");
    if (wanted && !std::strcmp(wanted, "vulkan")) {
        pictures = &vulkan_pictures;
        // The graphics driver keeps no shader cache on the disk, as in the camera helper (disable_driver_shader_caches
        // there). Before the runtime's library has threads of its own that may read the environment.
        ::setenv("MESA_SHADER_CACHE_DISABLE", "true", 1);
        ::setenv("MESA_GLSL_CACHE_DISABLE", "true", 1);
    }
    const auto result = lifecycle::connect_overlay(
        [&] {
            vr::EVRInitError error = vr::VRInitError_None;
            probe_system = vr::VR_Init(&error, vr::VRApplication_Background);
            probe_active = error == vr::VRInitError_None && probe_system;
            if (!probe_active) probe_system = nullptr;
            return init_error(error, probe_system);
        },
        [&] { if (probe_active) { vr::VR_Shutdown(); probe_active = false; } },
        [&] {
            vr::EVRInitError error = vr::VRInitError_None;
            system = vr::VR_Init(&error, vr::VRApplication_Overlay);
            active = error == vr::VRInitError_None && system;
            if (!active) system = nullptr;
            return init_error(error, system);
        },
        [&](unsigned ms) {
            const auto until = Clock::now()+std::chrono::milliseconds(ms);
            while (!stopping && Clock::now() < until) std::this_thread::sleep_for(std::chrono::milliseconds(10));
        },
        [&] { return stopping != 0; }, background_only);
    report["sequence"] = background_only ? "background_only_opt_in" : "background_probe_then_overlay";
    report["application_type"] = background_only ? "VRApplication_Background" : "VRApplication_Overlay";
    report["background_probes"] = result.background_probes;
    report["background_probe_result"] = result.background_probe_error;
    report["vrserver_running"] = result.server_running;
    report["overlay_connect_attempted"] = result.overlay_connect_attempted;
    report["overlay_connect_attempts"] = result.overlay_attempts;
    report["overlay_connect_attempt_limit"] = lifecycle::kOverlayConnectAttempts;
    report["overlay_connect_errors"] = Json::arrayValue;
    for (const auto& error : result.overlay_errors) report["overlay_connect_errors"].append(error);
    report["connected"] = result.connected;
    if (result.stopped) throw Stopped{};
    if (!result.connected) throw std::runtime_error(result.error);
    if (background_only) { system = probe_system; active = true; probe_active = false; }
    api = vr::VROverlay();
    if (!api) throw std::runtime_error("IVROverlay_028_unavailable");
    if (!system->IsTrackedDeviceConnected(vr::k_unTrackedDeviceIndex_Hmd))
        throw std::runtime_error("headset_not_connected");
    const auto key = std::string("sightcircuit.replay.")+std::to_string(getpid());
    const auto create = [&](Panel& one, const std::string& named) {
        check(api->CreateOverlay(named.c_str(), "SightCircuit replay", &one.handle), "CreateOverlay");
        check(api->SetOverlayInputMethod(one.handle, vr::VROverlayInputMethod_None), "SetOverlayInputMethod");
        check(api->SetOverlayTextureColorSpace(one.handle, vr::ColorSpace_Gamma), "SetOverlayTextureColorSpace");
    };
    create(panel, key);
    by_box = sightcircuit_overlay::a_panel_each;
    in_room = by_box || (wanted && !std::strcmp(wanted, kCopiesInRoom));
    turns_asked = in_room || (wanted && !std::strcmp(wanted, kCopiesInTurn));
    if (turns_asked) create(spare, key+".2");
    if (by_box) {
        others.resize(2*kStands-2);
        for (unsigned at = 0; at < others.size(); ++at) create(others[at], key+"."+std::to_string(at+3));
    }
    // Before anything is shown: the pictures' buffers or images, of the size this run is pinned to, if they are asked for. Without
    // them the pictures go as copies (SetOverlayRaw), and the report says so and why.
    if (picture_width && picture_height) {
        const auto began = monotonic_ns();
        pictures->open(picture_width, picture_height);
        picture_counts.made_ns = monotonic_ns() - began;
    }
    configure(config);
    if (in_turn()) clear_both();
    try_pictures();
}
namespace {
// Sleep until the monotonic time ``until``; a signal that lands meanwhile does not shorten the settle (the run is
// already ending, and the retirement must finish as paced). Returns when it ended.
std::uint64_t settle_until(std::uint64_t until) noexcept {
    for (auto now = monotonic_ns(); now < until; now = monotonic_ns())
        std::this_thread::sleep_for(std::chrono::nanoseconds(std::min<std::uint64_t>(until - now, 2000000ULL)));
    return monotonic_ns();
}
}  // namespace
bool Overlay::close() noexcept {
    // Every end of real output comes here (the bound, a stop packet, a signal, an error, the parent's death, the
    // presence stop): the stream loops have returned, so no upload or show can follow, and the last upload has
    // returned (the loop is one thread). retirement_attempted also refuses any later upload or show. Each step
    // re-arms the cleanup alarm for itself (kRetireStepAlarmSeconds), so the deliberate settles never eat into
    // a later step's allowance.
    bool ok = true;
    auto& times = retirement_times;
    std::uint64_t hide_seq = 0;  // The retirement hide, in the record of outstanding calls.
    const auto step_alarm = [] { lifecycle::rearm_watchdog(kRetireStepAlarmSeconds); };
    const auto answered = [&] {
        if (!hide_seq || !latest_hide_is(hide_seq)) return;
        if (!times.api_hidden_ns) times.api_hidden_ns = latest_hide(&Panel::latest_hide_api_ns);
        if (!times.hidden_event_ns) times.hidden_event_ns = latest_hide(&Panel::latest_hide_event_ns);
    };
    if (api && panel.handle != vr::k_ulOverlayHandleInvalid) {
        retirement_attempted = true;
        retirement = sightcircuit_overlay::retire_overlay(
            [&] {
                step_alarm();
                // What was already answered is counted first; only what belongs to this hide confirms it.
                poll_overlay_events_quietly();
                deferred_events.clear();  // The stream is over: nothing more is reported from these.
                times.already_not_visible = nothing_outstanding_and_hidden();
                const auto seq = note_hide_call();
                hide_seq = seq;
                times.hide_called_ns = monotonic_ns();
                bool hidden = true;  // Of two panels both are taken down, whatever the first one's call says.
                each([&](Panel& one) {
                    if (api->HideOverlay(one.handle) != vr::VROverlayError_None) { hidden = false; one.forget_hide(); }
                });
                times.hide_returned_ns = monotonic_ns();
                return hidden;
            },
            [&] {
                step_alarm();
                // The hide takes effect asynchronously on the Frame: both readings are awaited, for the whole bound
                // unless both come, and only one that belongs to this hide counts.
                const auto bound = times.hide_returned_ns + contract::kVisibilityEventBoundNs;
                for (auto now = monotonic_ns(); now < bound; now = monotonic_ns()) {
                    read_visible();
                    poll_overlay_events_quietly();
                    deferred_events.clear();
                    answered();
                    if (times.api_hidden_ns && times.hidden_event_ns) break;
                    std::this_thread::sleep_for(std::chrono::milliseconds(kWithdrawalPollMs));
                }
                // One reading and one event poll at or after the bound before judging (the loop's last look can
                // fall about one poll short of it).
                read_visible();
                poll_overlay_events_quietly();
                deferred_events.clear();
                answered();
                const auto first = std::min(times.api_hidden_ns ? times.api_hidden_ns : UINT64_MAX,
                                            times.hidden_event_ns ? times.hidden_event_ns : UINT64_MAX);
                times.hide_confirmed_by = first == UINT64_MAX ? (times.already_not_visible ? "already_not_visible" : nullptr)
                                        : first == times.api_hidden_ns ? "api_reading" : "hidden_event";
                times.hide_confirmed_ns = first == UINT64_MAX ? 0 : first;
                times.settled_after_hide_ns = settle_until(monotonic_ns() + kRetireSettleAfterHideMs * 1000000ULL);
                times.clear_called_ns = monotonic_ns();
                bool cleared = true;
                each([&](Panel& one) { cleared = api->ClearOverlayTexture(one.handle) == vr::VROverlayError_None && cleared; });
                times.clear_returned_ns = monotonic_ns();
                return cleared;
            },
            [&] {
                step_alarm();
                times.settled_after_clear_ns = settle_until(times.clear_returned_ns + kRetireSettleAfterClearMs * 1000000ULL);
                times.destroy_called_ns = monotonic_ns();
                bool destroyed = true;
                each([&](Panel& one) { destroyed = api->DestroyOverlay(one.handle) == vr::VROverlayError_None && destroyed; });
                times.destroy_returned_ns = monotonic_ns();
                return destroyed;
            });
        // A hide the runtime never confirmed is not a clean retirement, whatever its return code said: the panel
        // may still be up, and the wearer must be asked (the report says retirement_hide_confirmed false).
        ok = retirement.ok() && times.confirmed();
        panel.handle = spare.handle = vr::k_ulOverlayHandleInvalid;
        others.clear();
        step_alarm();
        times.settled_after_destroy_ns =
            settle_until(times.destroy_returned_ns + kRetireSettleAfterDestroyMs * 1000000ULL);
    }
    // The overlay that named them is destroyed, and settled. Shared buffers go while the runtime is still connected, Vulkan
    // images after it is not: "Be sure to call OpenVR_Shutdown before destroying these resources" (openvr.h).
    if (pictures->held() && !pictures->closed_after_runtime) {
        step_alarm();
        pictures->close();
    }
    if (active || probe_active) {
        if (times.destroy_called_ns) step_alarm();
        times.shutdown_called_ns = monotonic_ns();
        vr::VR_Shutdown();
        times.shutdown_returned_ns = monotonic_ns();
        active = probe_active = false; shutdown_returned = true;
    }
    if (pictures->held()) {
        step_alarm();
        pictures->close();
    }
    system = nullptr; api = nullptr;
    return ok;
}
} // namespace sightcircuit_bridge
