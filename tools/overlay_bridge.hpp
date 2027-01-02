// Internal interface of the overlay bridge: the state and declarations its
// units share. overlay_bridge.cpp holds main() (argument parsing and the
// connect, run, cleanup, report sequence); the seven units are
//   overlay_bridge_boxes.cpp      a panel for each box: which panel gets its next picture, where it stands, and when the two change places
//   overlay_bridge_lifecycle.cpp  the stop flag, the watchdog phases, connect and close
//   overlay_bridge_pictures.cpp   the shared pictures: buffers made once, given to the runtime once and written in turn
//   overlay_bridge_rendering.cpp  settings decoding, the marker image, upload, show and hide
//   overlay_bridge_reporting.cpp  every protocol line: events, the watchdog message, the final report
//   overlay_bridge_sensing.cpp    the clock, the stdin protocol, runtime events and visibility queries
//   overlay_bridge_vulkan.cpp     the pictures as Vulkan images, read by the runtime's own library on our queue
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
#include <algorithm>
#include <array>
#include <chrono>
#include <csignal>
#include <cstdint>
#include <string>
#include <deque>
#include <memory>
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
// The input poll while a withdrawal awaits its settling (the usual one is 20 ms), and the retirement's own poll: each
// look is a call over the pipe to vrcompositor, and 10 ms resolves a 250 ms bound finely enough.
constexpr int kWithdrawalPollMs = 10;
// How long the trial of the shared or Vulkan pictures, before anything is shown, waits for the runtime to say that it cannot read one.
constexpr std::uint64_t kPictureTrialMs = 100;
// Copies on two panels in turn (Overlay::spare): how long after a copy's return the runtime may take to say that its picture
// is loaded (VREvent_ImageLoaded); then the panels change places all the same. A runtime that has never said so of any is
// given the second time. After kLoadsAsked pictures in a row of which it has said nothing it is given the third, also one
// that used to say it, until it says so again. The words come in the order of the copies. So a copy that has not been called
// loaded in the whole of the first time is given up when its panel gets the next one: a word that never comes would else be
// missing for every later copy of that panel.
constexpr std::uint64_t kLoadBoundMs = 250, kLoadAskedMs = 60, kLoadPauseMs = 25;
constexpr unsigned kLoadsAsked = 5;
constexpr const char* kCopiesInTurn = "copies-in-turn";  // What asks for it in SIGHTCIRCUIT_PICTURES.
// The same, and each panel stands in the room where the headset was when its picture's camera frame was taken.
constexpr const char* kCopiesInRoom = "copies-in-room";
// The same, and each box has two panels of its own (Overlay::stands).
constexpr const char* kCopiesByBox = "copies-by-box";
constexpr unsigned kStands = sightcircuit_overlay::kMostBoxes;
// Of two boxes that cover a part of the same, the one in front stands nearer by this part of the distance, and is smaller by as
// much: so it looks as large. That is three centimetres, which move it by a tenth of a pixel for each eye. Of two of which
// one stands there from before, a tenth of it is enough.
constexpr float kNearer = 0.015f, kInFront = 0.0015f;
// A box whose thing is lost goes as many times as far away, or as near, as that order asks for; but less than so many.
constexpr float kAsFar = 2.0f;
// A box whose thing rests is left where it stands while that is right within so many of the panel's pixels (a quarter of a
// degree): put there anew with every look it would tremble by as much as the looks differ.
constexpr float kRestsPx = 2.0f;
// Ten panels are not all listened to and looked at every time: one of which nothing is awaited, so often.
constexpr std::uint64_t kQuietPollMs = 200;
// How long before a frame is observed (our helper is given it) the cameras took it. Of this delay only the changes can be
// read on the headset, not the whole: a guess, to be tried there.
constexpr std::uint64_t kCameraDelayMs = 30;
// How far away such a panel stands, in metres; it is larger by as much, and so looks as large as where the layout has it. A
// box is then about as far away as the things of a room are: a step to the side moves both alike, and both eyes see it at
// the same place beside its thing (at 0.75 m, before a thing at 3 m, they see it 3.6 degrees apart).
constexpr float kRoomDistanceM = 2.0f;
constexpr int kRoomPollMs = 5;  // How often the headset's place is looked at when panels stand in the room. The events are not.
// How long after the change to copies a "could not read an image" is still taken for one of the shared pictures named
// before it: a runtime may say it once for each. A copy that cannot be read is then noticed that much later.
constexpr std::uint64_t kLateFailureMs = 2000;
// The cleanup alarm is re-armed for each step of the paced retirement (its settle and its call), so a slow call
// costs its own step only; the retirement's worst case before the alarm ends the bridge is 4 steps of this.
constexpr unsigned kRetireStepAlarmSeconds = 3;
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
    std::uint64_t api_hidden_ns = 0, hidden_event_ns = 0;  // Both readings, each the first time it said hidden.
    bool already_not_visible = false;  // Hidden and confirmed before the hide: its own state, not a confirmation.
    // "api_reading" or "hidden_event" (the first of the two), "already_not_visible", or null: not confirmed.
    const char* hide_confirmed_by = nullptr;
    bool confirmed() const { return api_hidden_ns || hidden_event_ns || already_not_visible; }
};

struct Settings {
    float width = contract::kPanelDefaultWidth, distance = contract::kPanelDefaultDistance,
          x = contract::kPanelDefaultX, y = contract::kPanelDefaultY, alpha = contract::kPanelDefaultOpacity;
    bool visible = contract::kPanelDefaultVisible;
};

// Where the headset was during the last moments, by the runtime's own tracking (sensing unit): only for placing a panel
// where the headset was when a camera frame was taken. It is kept in this process's memory for a little over a second (no
// frame is older when it is shown) and is never written anywhere: no line, no report and no file has a pose or anything made
// from one.
class HeadPlaces {
public:
    void look(vr::IVRSystem* system) noexcept;  // Where it is now, at most once in two milliseconds.
    // Where it was at ns, between the looks before and after it. False when it was not known then.
    bool at(std::uint64_t ns, vr::HmdMatrix34_t& place) const noexcept;
    void forget() noexcept { looks.clear(); }  // The runtime measures from another origin now.
private:
    static constexpr std::uint64_t kKeptNs = contract::kMaxDisplayAgeNs+kCameraDelayMs*1000000ULL;
    static constexpr std::uint64_t kApartNs = 100000000ULL;  // Two looks further apart say nothing of what lies between.
    struct Look { std::uint64_t ns; vr::HmdMatrix34_t place; };
    std::deque<Look> looks;
};
vr::HmdMatrix34_t together(const vr::HmdMatrix34_t& first, const vr::HmdMatrix34_t& then) noexcept;  // then, as seen from first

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
    // The runtime had confirmed the overlay hidden, with no show or hide outstanding, before this hide was called:
    // its own state, never a confirmation (a hide that changes nothing has nothing to confirm).
    bool already_not_visible = false;
    std::uint64_t hide_seq = 0;  // Which hide this is, in the overlay's record of outstanding calls.
    bool concluded = false, superseded = false;
    std::string hide_error;
    bool settled() const { return api_hidden_ns != 0 || hidden_event_ns != 0; }
    const char* settled_by() const {
        if (!settled()) return superseded ? "next_frame" : already_not_visible ? "already_not_visible" : nullptr;
        if (!hidden_event_ns || (api_hidden_ns && api_hidden_ns <= hidden_event_ns)) return "api_reading";
        return "hidden_event";
    }
    bool ok() const { return hide_ok && (settled() || superseded || already_not_visible); }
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

// A way to name a picture to the runtime (SetOverlayTexture) in place of handing it a copy (SetOverlayRaw). A few buffers
// or images of the panel's size are made once and written in turn. It is used only when asked for, and whatever fails
// leaves the run with copies.
class NamedPictures {
public:
    static constexpr unsigned kCount = 3;
    virtual ~NamedPictures() = default;
    // Makes everything, before anything is shown: false with the step that failed in reason (never throws).
    virtual bool open(std::uint32_t width, std::uint32_t height) noexcept = 0;
    bool ready() const noexcept { return is_ready; }
    // Writes the picture and fills in what SetOverlayTexture is to be given; false, with the step that failed in reason,
    // when that cannot be done within its bound (a few milliseconds a buffer, 50 for an upload).
    virtual bool write(const void* rgba, vr::Texture_t& texture) noexcept = 0;
    // No picture goes this way any more, and why. What was made stays until close(): the runtime may still show one.
    void stop(const std::string& why) { is_ready = false; reason = why; }
    virtual bool held() const noexcept = 0;
    // Lets go of everything, after the overlay is destroyed.
    virtual void close() noexcept = 0;
    const char* const way;           // Its name in the ready line and the report: "shared" or "vulkan".
    const bool closed_after_runtime; // close() comes after VR_Shutdown, not before it.
    std::string reason;              // Why it is not used; empty when it is.
    std::string device;              // The kind of graphics driver, where the way knows it.
    const char* asked = nullptr;     // What SIGHTCIRCUIT_PICTURES said; null when it asked for no way of these.
    bool show_each = false;          // Every picture is named and shown, also one that is up already, as copies are.
    unsigned busy = 0;               // Buffers passed over because they were still in use after the wait.
protected:
    NamedPictures(const char* name, bool after_runtime) : way(name), closed_after_runtime(after_runtime) {}
    std::uint32_t width = 0, height = 0;
    unsigned next = 0;
    bool is_ready = false;
};
// The shared pictures (item L42; pictures unit). SetOverlayRaw hands the runtime a copy and, by public
// reports, a new texture each time: overlays updated so flicker, and on the Frame free memory fell through a run of
// 10,050 pictures and came back when the compositor was replaced. So a few buffers of the panel's size are made once
// (linear, through libgbm, which is loaded and not linked), imported once (ImportDmabuf) and written in turn, and
// SetOverlayTexture names the one just written. The next one written is the one named longest ago: nothing says that the
// runtime has done with it, but it has been named two others since. On the Frame the wearer saw old pictures this way
// (E122), so it is used only when asked for (open()).
class SharedPictures final : public NamedPictures {
public:
    SharedPictures() : NamedPictures("shared", false) {}
    ~SharedPictures() override { close(); }
    bool open(std::uint32_t width, std::uint32_t height) noexcept override;  // Imports every buffer, or none.
    // Into a buffer that no fence marks as read; "buffers_busy" when none became free.
    bool write(const void* rgba, vr::Texture_t& texture) noexcept override;
    bool held() const noexcept override { return buffer_device != nullptr; }
    void close() noexcept override;  // The runtime's handles, then the buffers.
private:
    struct Buffer {
        void* object = nullptr; int fd = -1;
        vr::SharedTextureHandle_t shared = INVALID_SHARED_TEXTURE_HANDLE;
    };
    bool make(Buffer& buffer);
    Buffer* free_buffer() noexcept;
    Buffer buffers[kCount];
    void* buffer_device = nullptr; int node = -1;
    std::uint32_t stride = 0;  // A row's bytes in the buffers.
};
// The pictures as ordinary Vulkan images (vulkan unit), the way the header names for overlays drawn with Vulkan. Each is
// uploaded to an image of this process and named (TextureType_Vulkan); the runtime's library in this process works on
// the same queue: by common description it copies the image into one it shares with the compositor. That is its own affair.
class VulkanPictures final : public NamedPictures {
public:
    VulkanPictures();
    ~VulkanPictures() override;
    bool open(std::uint32_t width, std::uint32_t height) noexcept override;
    // The picture is in its image, by the upload's fence, when this returns true.
    bool write(const void* rgba, vr::Texture_t& texture) noexcept override;
    bool held() const noexcept override { return gpu != nullptr; }
    // The header has VR_Shutdown called before the images go. What the GPU has not finished within a bound is left for
    // the end of the process.
    void close() noexcept override;
private:
    struct Gpu;  // Everything of Vulkan's, so that no other unit needs its header.
    bool make();
    bool did(const char* call, int result);
    std::unique_ptr<Gpu> gpu;
};
// How this run's pictures went to the runtime: the final report's "pictures" block.
struct PictureCounts {
    std::uint64_t named = 0, copied = 0, unchanged = 0;   // SetOverlayTexture, SetOverlayRaw, and neither.
    std::uint64_t call_ns = 0, call_max_ns = 0;           // Writing the picture and the runtime's call together.
    std::uint64_t made_ns = 0;                            // Making the buffers or images, or finding that it cannot be done.
    // Of copies in turn, the clear ones aside: how many the runtime said it had loaded, also later than it was waited for; how
    // many were shown before it had said so; and how long it took from the copy's return until that was read.
    std::uint64_t loaded = 0, not_loaded = 0, load_ns = 0, load_max_ns = 0;
    // Of panels that stand in the room: pictures that got their place there, and those that went with the head.
    std::uint64_t in_room = 0, with_head = 0;
    std::uint64_t pixels = 0;  // Of all copies.
    std::uint64_t boxes = 0;   // A panel for each box: so many places were given to boxes, with a new picture or without.
    // What the runtime says the overlay's picture is, "WIDTHxHEIGHT" or an error's name, after the trial and at the end:
    // a reading for the report, judged by nothing. (That a call succeeded does not say that the picture is there.)
    std::string size_after_trial, size_at_end;
};

// Where a panel stands, in the room or as seen from the headset, and how large it is, in metres.
struct Placing { vr::HmdMatrix34_t matrix{}; bool room = false; float wide = 0, high = 0; };

// One panel (an overlay of the runtime's) and the record of what was asked of it and what was answered (sensing unit).
struct Panel {
    vr::VROverlayHandle_t handle = vr::k_ulOverlayHandleInvalid;
    // In turn: the copies of which the runtime has not said that they are loaded, when each was handed over, and whether it was
    // one of the clear ones from before the run.
    struct Load { std::uint64_t ns; bool clear; };
    std::deque<Load> loading;
    // A panel for each box: the size of the picture it was given last, and what the runtime was last told of it, so that
    // nothing is said twice. Below 0: nothing yet. It is ``in_view`` from when it is put there until it is put behind the head.
    std::uint32_t wide = 0, high = 0;
    struct Told { float width = -1, aspect = -1, alpha = -1, green = -1; Placing at; bool in_view = false; } told;
    std::uint64_t polled_ns = 0, asked_ns = 0;  // When its events were last asked for; and when it was last shown or hidden.
    // Whether nothing is awaited of it. The event of a call that changed nothing may never come: it is awaited as long as any.
    bool quiet(std::uint64_t now) const noexcept {
        return loading.empty() && outstanding.empty() &&
               ((!owed_shown_events && !owed_hidden_events) || now >= asked_ns+contract::kVisibilityEventBoundNs);
    }
    // What the runtime has answered, so that a reading or an event is counted only for the call it belongs to (L23
    // native review). Every show and hide is outstanding, in call order, until answered: a true reading answers
    // the shows at the front, a false reading the hides at the front, an event the calls of its kind at the front
    // only when the front is of its kind (otherwise it answers no call: nothing is taken as passed). So a hide that
    // nothing answers stays at the front for good, and the stream never calls a show over a hide still unanswered
    // (the stream's wait, overlay_bridge_sensing.cpp) before the wait's limit: one still unanswered when a wait
    // reaches its limit is marked waited out (hides_waited_out_through) and not waited for again; a runtime may
    // drop a hide that a show overtakes. A reading that answers a call leaves that call's event still to come: it
    // is owed, and consumed when it arrives, never counted for a later call. known_visible is the last answered
    // state. The latest hide's own answers, by reading and by event, are kept with their times; the other one is
    // still recorded after the first while nothing is outstanding.
    struct Call { bool show; std::uint64_t seq; };
    std::deque<Call> outstanding;
    std::uint64_t latest_hide_seq = 0, latest_hide_api_ns = 0, latest_hide_event_ns = 0;
    std::uint64_t last_show_seq = 0;
    // A later hide with no show called since answers an earlier one too (a no-image keepalive hides again).
    bool answers_hide(std::uint64_t seq) const noexcept { return seq && seq <= latest_hide_seq && last_show_seq < seq; }
    bool latest_hide_answered = false, known_visible = false;
    // Whether the readings have caught up with the last answer: an event answers a call while IsOverlayVisible may
    // lag it by hundreds of ms on the Frame, so until a reading shows the answered state again, readings answer
    // nothing. A reading that answers no call changes no state.
    bool readings_caught_up = true;
    unsigned owed_shown_events = 0, owed_hidden_events = 0;
    bool nothing_outstanding_and_hidden() const noexcept { return outstanding.empty() && !known_visible; }
    // A hide still outstanding that no show's wait has yet reached its limit for. One that has (unanswered at the
    // limit, and the show then made over it) is not waited for again: the record already fails closed on it, and
    // waiting before every later show would only hold frames, stops and take-downs back.
    std::uint64_t hides_waited_out_through = 0;
    bool hide_outstanding() const noexcept {
        for (const auto& call : outstanding) if (!call.show && call.seq > hides_waited_out_through) return true;
        return false;
    }
    void hides_waited_out() noexcept {
        for (const auto& call : outstanding) if (!call.show) hides_waited_out_through = std::max(hides_waited_out_through, call.seq);
    }
    void note_show(std::uint64_t seq) noexcept;
    void note_hide(std::uint64_t seq) noexcept;
    void forget_hide() noexcept;                   // one the runtime refused: nothing will answer it
    void note_event(const vr::VREvent_t& event) noexcept;
    void note_reading(bool visible) noexcept;      // what IsOverlayVisible said just now
};
// An event that was read for the record, before events() reports it, and the panel it came from.
struct PanelEvent { vr::VREvent_t event; vr::VROverlayHandle_t from; };

// The one overlay and its connection. The state is shared; the member
// functions are defined in the unit named beside each group.
class Overlay {
public:
    vr::IVRSystem* system = nullptr;
    vr::IVROverlay* api = nullptr;
    Panel panel;  // The one there is, or of two the one that shows.
    // Copies on two panels in turn (work-order item L49), when SIGHTCIRCUIT_PICTURES is "copies-in-turn". The
    // wearer saw the boxes flicker with copies and with no other way (E121, E123, E124), and by public reports a panel that
    // is given copies (SetOverlayRaw) is gone between them: it seems to be empty until the next one is loaded. So there are
    // two panels, alike and up at the same time. The spare one stands behind the wearer's head and goes along with it: it is
    // given the next picture, and when that is loaded the two change places. For the stream they are one panel: a show or a
    // hide is of both, and a hide is answered when both have answered it the same way, by a reading or by an event.
    // It is not in the same place and nearly clear, as it was at first: by a public report (ValveSoftware/SteamVR-for-Linux,
    // number 1039) SteamVR on the Frame lets panels hide each other by how near they are, whatever order it is asked for.
    // Then one that is not to be seen can hide the one that is. Out of the view it cannot, however the runtime draws.
    Panel spare;
    std::uint64_t next_call_seq = 1;  // Of the next show or hide, the same for both panels.
    std::uint64_t up_until_ns = 0;  // The deadline of the picture that is up while the next one is handed over; 0: none.
    // Panels that stand in the room: each is put where the headset was when its picture's camera frame was taken, and stays
    // there until the next picture is seen. So a box stays on its thing when the head turns. Where the headset was is not
    // always known; such a picture goes with the head, as every picture does otherwise.
    bool in_room = false;
    HeadPlaces places;
    std::uint64_t taken_ns = 0;  // When the camera frame of the picture that is handed over was observed; 0: it has none.
    void place(Panel& one);  // Into the view: in the room, or before the eyes.
    void with_head(Panel& one, const vr::HmdMatrix34_t& matrix);  // There as seen from the headset, and it goes along with it.
    float farther() const noexcept { return in_room ? std::max(1.0f,kRoomDistanceM/config.distance) : 1.0f; }
    bool fresh_on_spare = false;  // The spare panel has been given a picture that has not been shown.
    // A panel for each box (work-order item L51), when SIGHTCIRCUIT_PICTURES is "copies-by-box". The display driver's errors
    // seem to go with the copies handed over (E124), and most pictures differ from the one before only in where a box is, or
    // in how much of it is there. That a runtime can change without a new picture. So each box has two panels of its own, in
    // the room as above. A new picture, no larger than the box and its name, goes to the one that is not seen; nobody waits
    // for it: until it is loaded the old one stays where it stands. Then the two change places. For the stream all of them
    // are one panel, as the two in turn are. The first two are ``panel`` and ``spare``, the others are in ``others``.
    bool by_box = false;
    std::vector<Panel> others;
    struct Stand {
        bool used = false;   // It has a box of the last frame.
        bool shown = false;  // A picture of it is seen, on the panel ``on`` of its two.
        unsigned on = 0;
        std::uint64_t since_ns = 0;  // Since when a picture on the other one is waited for; 0: none is.
        std::uint64_t until_ns = 0;  // So long the picture that is seen may be: the last deadline it was named with as the newest.
        Placing at;                  // Where the box belongs, how much of it is there, and how much of its green.
        float alpha = 1, green = 1;
    };
    std::array<Stand,kStands> stands;
    std::uint64_t boxes_until_ns = 0;  // The last frame's deadline.
    // A frame of boxes was refused. Its sender takes its pictures for handed over until it hears of that. So until a frame
    // has a picture for every box none without is taken: the name on a panel could be another's.
    bool boxes_missed = false;
    std::uint64_t seen_up_ns = 0;  // When all panels were last read to be up; and when they were last asked to come up: 0
    std::uint64_t asked_up_ns = 0;  // once they were asked to go.
    Panel& of_stand(unsigned slot, unsigned which) noexcept {
        const auto at = 2*slot+which;
        return at == 0 ? panel : at == 1 ? spare : others[at-2];
    }
    unsigned panels() const noexcept { return 1U+(in_turn() ? 1U : 0U)+unsigned(others.size()); }
    bool turns_asked = false, says_loaded = false;  // Copies in turn were asked for; and the runtime has said of one that it is loaded.
    unsigned silent = 0;  // So many pictures in a row were waited for, and it has said nothing of any copy since.
    bool in_turn() const noexcept { return spare.handle != vr::k_ulOverlayHandleInvalid; }
    // Whether a picture that is up is not handed over, and a panel that is up is not shown, a second time.
    bool given_once() const noexcept { return in_turn() || (pictures->ready() && !pictures->show_each); }
    template <class Do> void each(Do&& what) { what(panel); if (in_turn()) what(spare); for (auto& one : others) what(one); }
    template <class Is> bool all(Is&& is) const { return is(panel) && (!in_turn() || is(spare)) && std::all_of(others.begin(),others.end(),is); }
    bool known_up() const noexcept { return all([](const Panel& one) { return one.outstanding.empty() && one.known_visible; }); }
    bool nothing_outstanding_and_hidden() const noexcept { return all([](const Panel& one) { return one.nothing_outstanding_and_hidden(); }); }
    bool hide_outstanding() const noexcept { return !all([](const Panel& one) { return !one.hide_outstanding(); }); }
    void hides_waited_out() noexcept { each([](Panel& one) { one.hides_waited_out(); }); }
    bool answers_hide(std::uint64_t seq) const noexcept { return all([&](const Panel& one) { return one.answers_hide(seq); }); }
    bool latest_hide_is(std::uint64_t seq) const noexcept { return all([&](const Panel& one) { return one.latest_hide_seq == seq; }); }
    // When the latest hide was answered by a reading and by an event: 0 until every panel has answered it so, then the last one's.
    std::uint64_t latest_hide(std::uint64_t Panel::*answered) const noexcept {
        std::uint64_t last = 0;
        return all([&](const Panel& one) { last = std::max(last,one.*answered); return one.*answered != 0; }) ? last : 0;
    }
    bool active = false, probe_active = false, has_image = false;
    bool retirement_attempted = false, shutdown_returned = false;
    sightcircuit_overlay::Retirement retirement;
    RetirementTimes retirement_times;
    bool overlay_shown_event_seen = false, overlay_hidden_event_seen = false;
    std::vector<PanelEvent> deferred_events;  // Read for the record, before events() reports them.
    bool withdrawal_pending = false;    // The input loop polls faster while a withdrawal awaits its settling.
    std::uint64_t calibration_show_deadline_ns = 0;
    Settings config;
    std::uint32_t picture_width = 0, picture_height = 0;  // The size every picture of this run has.
    SharedPictures shared_pictures;
    VulkanPictures vulkan_pictures;
    NamedPictures* pictures = &shared_pictures;  // The way in question; init() chooses.
    PictureCounts picture_counts;
    std::uint64_t sharing_stopped_ns = 0;  // When the runtime stopped taking named pictures; 0 when it never took any.
    std::vector<std::uint8_t> last_picture;  // The last picture named, or copied in turn: the same again is not given again.
    // The one visibility request (opcode visibility, stream or marker mode) whose runtime event is awaited, and
    // whether this run is validation-only (reported on every visibility line). Fallback item F1.
    bool validation_only = false;
    bool visibility_pending = false, visibility_pending_hide = false;
    std::uint32_t visibility_cycle = 0;
    std::uint64_t visibility_request_ns = 0;
    std::vector<vr::VROverlayHandle_t> visibility_said;  // Of several panels those that have answered it.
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
    void init(bool background_only, Json::Value& report);  // --fixed-hud, the one runtime mode (L24)
    bool close() noexcept;
    // Rendering: placement, show and hide, upload.
    void configure(const Settings& s);
    void visibility();
    void frame(std::uint32_t w, std::uint32_t h, const void* rgba);
    // The two halves of frame(), for a frame with a deadline: the stream loop re-checks the deadline between
    // them, so an upload that returns late never leads to a ShowOverlay. upload() gives the runtime the
    // picture, and nothing more: a texture named, or a copy (SetOverlayRaw) where that is not asked for or failed.
    void upload(std::uint32_t w, std::uint32_t h, const void* rgba);
    void present();
    // In turn. Before anything is shown both panels get a picture that is clear all over: a runtime may not call a panel up that
    // has none, and it says then already whether it tells of loading.
    void clear_both();
    void expect_loaded(Panel& one, bool clear = false);  // It was given a copy just now.
    // Until the runtime says that the spare panel's picture is loaded, or the bound passes. A signal ends the run here.
    void await_loaded();
    // A panel for each box. Whether every box of a frame has a picture, in the frame or from before.
    bool have_pictures(const std::vector<sightcircuit_overlay::BoxPlace>& boxes) noexcept;
    // Every box of a frame gets its place and, if it has one, its next picture. The list is complete, so a box that is not in
    // it goes; and it goes from back to front.
    void arrange(const std::vector<sightcircuit_overlay::BoxPlace>& boxes, std::uint64_t until_ns);
    // The panels whose pictures are loaded, or were waited for long enough, change places with those that are seen.
    void turn_boxes();
    void put(Panel& one, const Stand& stand);    // Where the box belongs, and as it is to look.
    void light(Panel& one, const Stand& stand);  // As much of it as is there, and nothing more.
    void away(Panel& one);                       // Behind the wearer's head, if it is in view.
    void leave(unsigned slot);                   // The box is gone: nothing of it is seen.
    void put_away();                             // Every panel in view that none of the last frame's boxes is seen on.
    void forget_boxes() noexcept;  // After a hide: no box has a picture. The panels that are in view still are not seen.
    std::uint64_t load_bound() const noexcept;  // How long the next loading is waited for, in nanoseconds.
    // Before anything is shown: every buffer or image named twice with a picture that is clear all over, so that a runtime that
    // does not take them says so while copies can still be chosen, and the ready line can say which way it is.
    void try_pictures();
    std::string runtime_size() noexcept;
    // The runtime took a named picture no more, or it could not be written: from now on copies. In a run the pictures_copied line says why.
    void stop_sharing(const std::string& why);
    void copies_from_now(const std::string& why);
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
    std::uint64_t note_hide_call() noexcept;  // its sequence number
    unsigned read_panels() noexcept;  // IsOverlayVisible, into the record: how many panels are up
    bool read_visible() noexcept;      // the same: whether any is
    bool read_all_visible() noexcept;  // the same: whether all are
    bool next_event(Panel& from, vr::VREvent_t& event) noexcept;  // the panel's next one, into the record; false: there is none
    void poll_overlay_events_quietly() noexcept;  // the panels' events into the record; never throws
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
// Where a panel stands that is not to be seen: as far behind the head as the settings say, or so many times as far.
vr::HmdMatrix34_t behind_the_head(const Settings& s, float farther);
Settings settings(const std::vector<std::uint8_t>& b);
Settings hud_settings();
// The placement of a named fixed layout, from the generated contract alone (item B3).
Settings layout_settings(const sightcircuit_overlay::FixedLayout& layout);
Settings marker_settings();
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
// The pictures block: how the pictures reach the runtime and, at the end, how many went which way.
void describe_pictures(Json::Value& report, const Overlay& overlay);
// layout is the layout named at launch, or null; the ready line then carries its name as layout_id. pictures is how
// they reach the runtime ("shared", "vulkan" or "copied"), or null in validation, where none does; copied_reason says why
// they go as copies though another way was asked for, and is empty otherwise; in_turn, whether copies go to two panels,
// in_room, whether these stand in the room, and by_box, whether each box has two of its own.
void emit_ready(const std::string& mode, bool validate, bool marker, std::uint64_t marker_deadline_ns,
                const sightcircuit_overlay::FixedLayout* layout = nullptr, const char* pictures = nullptr,
                const std::string& copied_reason = {}, bool in_turn = false, bool in_room = false, bool by_box = false);
void emit_frame_expired(const ExpiryRecord& record);
// The pictures go as copies from now on, though the ready line named another way; the client shortens the run for it.
void emit_pictures_copied(const std::string& reason);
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
