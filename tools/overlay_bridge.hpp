// Internal interface of the overlay bridge: the state and declarations its
// units share. overlay_bridge.cpp holds main() (argument parsing and the
// connect, run, cleanup, report sequence); the four units are
//   overlay_bridge_lifecycle.cpp  the stop flag, the watchdog phases, connect and close
//   overlay_bridge_rendering.cpp  settings decoding, the test and marker images, upload, show and hide
//   overlay_bridge_reporting.cpp  every protocol line: events, the watchdog message, the final report
//   overlay_bridge_sensing.cpp    the clock, the stdin protocol, runtime events and visibility queries
// Each Overlay member below names the unit that defines it. Shared helpers with
// no OpenVR dependency stay in overlay_lifecycle.hpp and overlay_frame.hpp;
// every value of the HUD contract comes from the generated hud_contract.hpp.
// Never requests a tracked-camera interface.
#pragma once
#include <openvr.h>
#include "json/json.h"
#include "hud_contract.hpp"
#include "overlay_frame.hpp"
#include "overlay_lifecycle.hpp"
#include <chrono>
#include <csignal>
#include <cstdint>
#include <string>
#include <vector>

namespace sightcircuit_bridge {
namespace contract = sightcircuit_contract;
namespace lifecycle = sightcircuit_lifecycle;
using sightcircuit_overlay::read_u32;
using sightcircuit_overlay::StreamMode;
using Clock = std::chrono::steady_clock;
constexpr std::uint32_t kMaxPayload = sightcircuit_overlay::kMaxPayloadBytes;
static_assert(sizeof contract::kPacketMagic - 1 ==
              contract::kPacketHeaderOpcodeOffset - contract::kPacketHeaderMagicOffset);
constexpr bool kCalibrationVisibleInDashboard = true;
extern volatile std::sig_atomic_t stopping;
void stop_signal(int);
struct Stopped {};
// Watchdog budgets beside sightcircuit/runtime/guard.py, which still owns
// escalation. The connect budget comes from the generated contract header, and
// the Python clients derive their ready wait from the same value, so the two
// move together (BRIDGE_READY_WAIT_SECONDS in sightcircuit/hud/contract.py).
constexpr unsigned kWatchdogConnectSeconds = contract::kBridgeConnectBudgetSeconds;
constexpr unsigned kWatchdogStallSeconds = 5;  // any one loop step, re-armed per step
constexpr unsigned kWatchdogCleanupSeconds = 5;
constexpr int kWithdrawalPollMs = 2;  // The input poll while a withdrawal awaits its settling (the usual one is 20 ms).
// The paced retirement (item L23, after the Frame's compositor crashed with SIGBUS about 100 ms after a close that
// hid, cleared, destroyed and disconnected within 43 microseconds): nothing is cleared, destroyed or disconnected
// until the runtime has said the overlay is hidden (IsOverlayVisible false or VREvent_OverlayHidden, awaited up to
// kVisibilityEventBoundNs) and a settle has passed, and each later step waits its own settle. Cloud choices, on the
// generous side the owner allowed (about a second in all at the end of a run): the worst case from the start of
// the retirement to VR_Shutdown is 250 ms + 3 x 250 ms = 1 s plus the calls themselves, well inside the cleanup
// watchdog's kWatchdogCleanupSeconds.
constexpr std::uint64_t kRetireSettleAfterHideMs = 250, kRetireSettleAfterClearMs = 250, kRetireSettleAfterDestroyMs = 250;
// When each step of the retirement was called and returned (0 when it did not run), how the hide was confirmed,
// and the settles actually waited: the final report's retirement_times.
struct RetirementTimes {
    std::uint64_t hide_called_ns = 0, hide_returned_ns = 0, hide_confirmed_ns = 0;
    std::uint64_t clear_called_ns = 0, clear_returned_ns = 0, destroy_called_ns = 0, destroy_returned_ns = 0;
    std::uint64_t shutdown_called_ns = 0, shutdown_returned_ns = 0;
    std::uint64_t settled_after_hide_ns = 0, settled_after_clear_ns = 0, settled_after_destroy_ns = 0;
    const char* hide_confirmed_by = nullptr;  // "api_reading", "hidden_event", or null when the bound passed
};

struct Settings {
    float width = contract::kPanelDefaultWidth, distance = contract::kPanelDefaultDistance,
          x = contract::kPanelDefaultX, y = contract::kPanelDefaultY, alpha = contract::kPanelDefaultOpacity;
    bool visible = contract::kPanelDefaultVisible;
};

// What withdraw() did and when (rendering unit); written on the frame_expired line.
// One withdrawal of an expired tile. visible_after is the runtime's answer in the same instant the hide returned;
// on the Frame the hide takes effect asynchronously, so that answer settles nothing. The withdrawal is settled
// when IsOverlayVisible reads false or VREvent_OverlayHidden is polled, within kVisibilityEventBoundNs after the
// hide returned (both are watched for the whole bound, so a run records each); superseded when the next frame is
// presented first (its pixels take the tile's place, so the readings no longer say anything about the old one).
struct Withdrawal {
    bool hide_ok = false, visible_after = false, texture_cleared = false;
    std::uint64_t hide_called_ns = 0, hide_returned_ns = 0;
    std::uint64_t api_hidden_ns = 0, hidden_event_ns = 0;  // When each first said hidden; 0 when it did not.
    bool concluded = false, superseded = false;
    std::string hide_error;
    bool settled() const { return api_hidden_ns != 0 || hidden_event_ns != 0; }
    const char* settled_by() const {
        if (!settled()) return superseded ? "next_frame" : nullptr;
        if (!hidden_event_ns || (api_hidden_ns && api_hidden_ns <= hidden_event_ns)) return "api_reading";
        return "hidden_event";
    }
    bool ok() const { return hide_ok && (settled() || superseded); }
};
// One frame_expired line (reporting unit). outcome says what became of the tile: "hidden" (withdrawn at its
// deadline), "replaced" (its successor's pixels took its place while an upload overran its deadline; no hide
// of its own) or "expired_before_show" (its own upload returned after its deadline; never shown by a show
// call). withdrawal is null in validation and for "replaced".
struct ExpiryRecord {
    std::uint64_t deadline_ns = 0, observed_ns = 0;
    bool validate = false, identified = false;
    std::uint64_t frame_id = 0, frame_observed_ns = 0;
    const char* outcome = "hidden";
    const Withdrawal* withdrawal = nullptr;
};

// The one overlay and its connection. The state is shared; the member
// functions are defined in the unit named beside each group.
class Overlay {
public:
    vr::IVRSystem* system = nullptr;
    vr::IVROverlay* api = nullptr;
    vr::VROverlayHandle_t handle = vr::k_ulOverlayHandleInvalid;
    bool active = false, probe_active = false, has_image = false;
    bool retirement_attempted = false, shutdown_returned = false;
    sightcircuit_overlay::Retirement retirement;
    RetirementTimes retirement_times;
    bool overlay_shown_event_seen = false, overlay_hidden_event_seen = false;
    std::uint64_t hidden_event_ns = 0;  // When VREvent_OverlayHidden was last polled; withdraw() clears it first.
    bool withdrawal_pending = false;    // The input loop polls faster while a withdrawal awaits its settling.
    std::uint64_t calibration_show_deadline_ns = 0;
    Settings config;
    // The one visibility request (opcode visibility, stream or marker mode) whose runtime event is awaited, and
    // whether this run is validation-only (reported on every visibility line). Fallback item F1.
    bool validation_only = false;
    bool visibility_pending = false, visibility_pending_hide = false;
    std::uint32_t visibility_cycle = 0;
    std::uint64_t visibility_request_ns = 0;
    std::uint32_t visibility_events_missing = 0;
    // The API reading after a visibility request (item L23): IsOverlayVisible is read on every poll until it
    // answers the requested state, the bound passes, the next request supersedes it or the run ends; one
    // visibility_api_reading line says which, and when it turned.
    bool api_turn_pending = false, api_turn_hide = false;
    std::uint32_t api_turn_cycle = 0;
    std::uint64_t api_turn_request_ns = 0;
    ~Overlay() { close(); }
    // Lifecycle: connect, error names and close.
    void check(vr::EVROverlayError e, const char* op);
    static std::string init_error(vr::EVRInitError error, const void* interface);
    void init(bool calibration, bool background_only, Json::Value& report);
    bool close() noexcept;
    // Rendering: placement, show and hide, upload.
    void configure(const Settings& s);
    void visibility();
    void frame(std::uint32_t w, std::uint32_t h, const void* rgba);
    // The two halves of frame(), for a frame with a deadline: the stream loop re-checks the deadline between
    // them, so an upload that returns late never leads to a ShowOverlay. upload() is SetOverlayRaw alone.
    void upload(std::uint32_t w, std::uint32_t h, const void* rgba);
    void present();
    // Take the tile down at its deadline: HideOverlay, then IsOverlayVisible at once (recorded, not judged), then
    // ClearOverlayTexture so the expired pixels are gone from the overlay. Never throws; the caller settles the
    // withdrawal (settle_withdrawal) and ends the run when the hide failed or the overlay is still visible after
    // the bound.
    Withdrawal withdraw() noexcept;
    // One look at a pending withdrawal: the API reading and the hidden event, each recorded the first time it
    // says hidden. Returns whether the withdrawal is concluded: both seen, or the bound passed.
    bool settle_withdrawal(Withdrawal& withdrawal, std::uint64_t now) noexcept;
    // Sensing: runtime events, visibility queries and the read-only view record.
    void events();
    void calibration_visibility(Json::Value& sample);
    void view_record(Json::Value& connect, Json::Value& record);
    // Sensing: the awaited visibility event of a cycle. await_visibility() settles a still pending request
    // first; settle_visibility() reports a request (hide or show) whose matching event has not been polled
    // within the bound (or at all, with force) as visibility_event_missing, once. Every request therefore
    // ends in exactly one terminal line: overlay_hidden, overlay_shown or visibility_event_missing.
    void await_visibility(std::uint32_t cycle, bool hide, std::uint64_t request_ns);
    void settle_visibility(std::uint64_t now, bool force = false);
    void settle_api_turn(std::uint64_t now, const char* forced = nullptr);
    // Sensing: one decoded visibility request (opcode visibility), shared by the stream and marker loops: the
    // request, returned and awaited-event lines, and the report counter. Returns the requested visibility.
    bool visibility_request(const std::vector<std::uint8_t>& payload, bool validate, Json::Value& report);
};

// Sensing (overlay_bridge_sensing.cpp): marker mode's stdin, polled beside the display timer (fallback item
// F3a). Only the visibility request is accepted; end of input ends the polling, never the run.
constexpr int kMarkerPollMs = 10;
struct MarkerInput {
    bool open = true, size_known = false;
    std::uint32_t payload_bytes = 0;
    std::vector<std::uint8_t> buffer;
    void poll_input(Overlay& overlay, bool validate, Json::Value& report);
};

// Lifecycle (overlay_bridge_lifecycle.cpp): arm a watchdog phase with its
// prepared report line.
void watchdog(const std::string& mode, const char* phase, unsigned seconds);

// Rendering (overlay_bridge_rendering.cpp).
Settings settings(const std::vector<std::uint8_t>& b);
Settings hud_settings();
// The placement of a named fixed layout, from the generated contract alone (item B3).
Settings layout_settings(const sightcircuit_overlay::FixedLayout& layout);
Settings marker_settings();
std::vector<std::uint8_t> pattern();
std::vector<std::uint8_t> calibration_marker(Json::Value& description, const Settings& applied);
int render_marker(int argc, char* argv[]);

// Reporting (overlay_bridge_reporting.cpp): the protocol lines and the report
// fields of each phase. Only emit() writes a JSON line.
void emit(Json::Value value);
std::string watchdog_line(const std::string& mode, const char* phase, unsigned seconds);
std::string usage_text();
Json::Value closed_report(const std::string& mode);
void describe_marker_run(Json::Value& report, int seconds, std::uint64_t start_ns, std::uint64_t deadline_ns);
void describe_connect(Json::Value& report, bool view_record, bool validate, bool background_only);
// The fixed_hud block: the layout the run is pinned to (its name, digest and tile size) and the placement applied.
void describe_fixed_hud(Json::Value& report, const sightcircuit_overlay::FixedLayout& layout, const Settings& applied);
// The validation_layout block of a validation run that named a layout: the name, digest and tile size alone,
// since validation places nothing.
void describe_validation_layout(Json::Value& report, const sightcircuit_overlay::FixedLayout& layout);
// layout is the layout named at launch, or null; the ready line then carries its name as layout_id.
void emit_ready(const std::string& mode, bool validate, bool marker, std::uint64_t marker_deadline_ns,
                const sightcircuit_overlay::FixedLayout* layout = nullptr);
void emit_test_panel_submitted(int seconds, bool api_visible);
void emit_frame_expired(const ExpiryRecord& record);
void emit_first_frame(bool validate, std::uint32_t width, std::uint32_t height);
// One line per observed frame (work-order item L8): frame_presented once its pixels are presented (in real
// output after the upload and the show-or-hide call returned; presented_ns is that return, never a display
// time), or frame_refused with the reason it was not (stale, expired_on_arrival, retransmission,
// expired_before_show). Frames without an identity (opcodes 1 and 4) get neither line.
void emit_frame_presented(std::uint64_t frame_id, std::uint64_t frame_observed_ns, std::uint64_t deadline_ns,
                          std::uint64_t presented_ns, bool visible, bool validate);
void emit_frame_refused(std::uint64_t frame_id, std::uint64_t frame_observed_ns, const char* reason,
                        std::uint64_t refused_ns, bool validate);
// The visibility lines of one fallback cycle (hud-fallback.md "Bridge events"): hide_requested or
// show_requested, hide_returned or show_returned, overlay_hidden or overlay_shown, visibility_event_missing.
void emit_visibility_requested(bool hide, std::uint32_t cycle, std::uint64_t request_ns, bool validate);
void emit_visibility_returned(bool hide, std::uint32_t cycle, std::uint64_t returned_ns, bool ok, const char* call,
                              const std::string& reason, bool validate);
void emit_visibility_event(bool hide, std::uint32_t cycle, std::uint64_t observed_ns, bool validate);
void emit_visibility_event_missing(std::uint32_t cycle, std::uint64_t waited_ns, bool validate);
void emit_visibility_api_reading(bool hide, std::uint32_t cycle, std::uint64_t request_ns, std::uint64_t turned_ns,
                                 const char* outcome, bool validate);
void record_run_end(Json::Value& report, const Overlay& overlay, bool marker, std::uint64_t marker_deadline_ns);
int record_cleanup(Json::Value& report, const Overlay& overlay, bool marker, bool watchdog_armed, bool ok,
                   int exit_code);

// Sensing (overlay_bridge_sensing.cpp): the clock every reported timestamp
// reads, and the stdin protocol loop.
std::uint64_t monotonic_ns();
void stream(Overlay& overlay, StreamMode mode, Json::Value& report);
} // namespace sightcircuit_bridge
