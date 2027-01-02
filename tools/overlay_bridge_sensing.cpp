// Overlay bridge, sensing unit: everything the bridge reads. The monotonic
// clock every reported timestamp comes from, the stdin protocol (bounded
// reads, packet checks, the expiry poll, dispatch to the rendering unit), the
// runtime's events and visibility queries, and the read-only headset view
// record. Only GetHeadsetView* is ever called on IVRHeadsetView; the mirror's
// mode is never changed.
#include "overlay_bridge.hpp"
#include <array>
#include <cerrno>
#include <chrono>
#include <cmath>
#include <cstring>
#include <algorithm>
#include <functional>
#include <poll.h>
#include <stdexcept>
#include <thread>
#include <time.h>
#include <unistd.h>

namespace sightcircuit_bridge {
std::uint64_t monotonic_ns() {
    timespec value{};
    if (clock_gettime(CLOCK_MONOTONIC, &value)) throw std::runtime_error("monotonic_clock_failed");
    return std::uint64_t(value.tv_sec)*1000000000ULL + std::uint64_t(value.tv_nsec);
}
// Read-only headset view record (package M): Background only, never an
// Overlay connect and never a Set* call on IVRHeadsetView.
void Overlay::view_record(Json::Value& connect, Json::Value& record) {
    connect["sequence"] = "background_only";
    connect["overlay_connect_attempted"] = false;
    connect["background_probes"] = 1U;
    vr::EVRInitError error = vr::VRInitError_None;
    system = vr::VR_Init(&error, vr::VRApplication_Background);
    probe_active = error == vr::VRInitError_None && system;
    const auto symbol = init_error(error, system);
    connect["background_probe_result"] = symbol.empty() ? "VRInitError_None" : symbol;
    connect["vrserver_running"] = symbol.empty();
    if (!symbol.empty()) { system = nullptr; throw std::runtime_error("vrserver_not_running:"+symbol); }
    auto* view = vr::VRHeadsetView();
    if (!view) throw std::runtime_error("IVRHeadsetView_001_unavailable");
    const auto number = [](float value) { return std::isfinite(value) ? Json::Value(value) : Json::Value(); };
    record["report_kind"] = "sightcircuit_headset_view_record";
    record["schema_version"] = 1;
    record["scope"] = "read_only_runtime_query_not_mapping_evidence";
    record["interface"] = vr::IVRHeadsetView_Version;
    auto& headset = record["headset_view"];
    std::uint32_t width = 0, height = 0;
    view->GetHeadsetViewSize(&width, &height);
    headset["width"] = width; headset["height"] = height;
    const auto mode = view->GetHeadsetViewMode();
    headset["mode_value"] = static_cast<int>(mode);
    headset["mode"] = mode == vr::HeadsetViewMode_Left ? "left" : mode == vr::HeadsetViewMode_Right ? "right" :
                      mode == vr::HeadsetViewMode_Both ? "both" : "unknown";
    headset["cropped"] = view->GetHeadsetViewCropped();
    headset["aspect_ratio"] = number(view->GetHeadsetViewAspectRatio());
    float blend_start = 0, blend_end = 0;
    view->GetHeadsetViewBlendRange(&blend_start, &blend_end);
    headset["blend_range"].append(number(blend_start));
    headset["blend_range"].append(number(blend_end));
    for (const auto eye : {vr::Eye_Left, vr::Eye_Right}) {
        auto& entry = record["eyes"][eye == vr::Eye_Left ? "left" : "right"];
        const auto transform = system->GetEyeToHeadTransform(eye);
        for (unsigned row = 0; row < 3; ++row) {
            Json::Value values(Json::arrayValue);
            for (unsigned column = 0; column < 4; ++column) values.append(number(transform.m[row][column]));
            entry["eye_to_head"].append(values);
        }
        float left = 0, right = 0, top = 0, bottom = 0;
        system->GetProjectionRaw(eye, &left, &right, &top, &bottom);
        entry["projection_raw"]["left"] = number(left); entry["projection_raw"]["right"] = number(right);
        entry["projection_raw"]["top"] = number(top); entry["projection_raw"]["bottom"] = number(bottom);
    }
    record["set_calls_made"] = false;
    record["unknowns"]["mirror_carries_headset_view"] = "unknown: not established for /dev/video99";
}
void Panel::note_show(std::uint64_t seq) noexcept {
    // A show on an overlay answered visible, with nothing outstanding, changes nothing: no event or reading is
    // owed to it (a frame presented over a frame), so it is not outstanding.
    asked_ns = monotonic_ns();
    if (outstanding.empty() && known_visible) {  // Its event, if the runtime sends one, is owed (at most one).
        if (!owed_shown_events) owed_shown_events = 1;
        return;
    }
    last_show_seq = seq;
    outstanding.push_back({true, seq});
}
void Panel::note_hide(std::uint64_t seq) noexcept {
    asked_ns = monotonic_ns();
    latest_hide_seq = seq;
    latest_hide_api_ns = latest_hide_event_ns = 0;
    // A hide on an overlay answered hidden, with nothing outstanding, changes nothing: it is answered at once
    // (already not visible; the caller records that state), and no event or reading is awaited for it.
    latest_hide_answered = outstanding.empty() && !known_visible;
    if (!latest_hide_answered) outstanding.push_back({false, latest_hide_seq});
    else if (!owed_hidden_events) owed_hidden_events = 1;  // Its event, if the runtime sends one (at most one owed).
}
void Panel::forget_hide() noexcept {
    // The refused hide (only hides are forgotten): out of the record if it was entered, and no longer the latest.
    if (!outstanding.empty() && !outstanding.back().show && outstanding.back().seq == latest_hide_seq) outstanding.pop_back();
    latest_hide_seq = 0; latest_hide_answered = false;
}
void Panel::note_event(const vr::VREvent_t& e) noexcept {
    const bool shown = e.eventType == vr::VREvent_OverlayShown;
    if (!shown && e.eventType != vr::VREvent_OverlayHidden) return;
    // The latest hide's second answer: recorded beside its first while nothing has been called since.
    const auto second_answer = [&] {
        if (!shown && latest_hide_answered && outstanding.empty() && last_show_seq < latest_hide_seq && !latest_hide_event_ns)
            latest_hide_event_ns = monotonic_ns();
    };
    // Events arrive in call order: once one arrives, every event an earlier call of the other kind would send has
    // arrived, so nothing of that kind is owed any more (a no-op call may never send one).
    (shown ? owed_hidden_events : owed_shown_events) = 0;
    unsigned& owed = shown ? owed_shown_events : owed_hidden_events;
    if (owed) { --owed; second_answer(); return; }  // The event of a call already answered.
    if (outstanding.empty() || outstanding.front().show != shown) { second_answer(); return; }  // Answers no call.
    // The first outstanding call, and the calls of the same kind right after it: a hidden answer to a hide with no
    // show called since answers the later hides too (a take-down then the retirement's hide).
    while (!outstanding.empty() && outstanding.front().show == shown) {
        if (!shown && outstanding.front().seq == latest_hide_seq) { latest_hide_answered = true; latest_hide_event_ns = monotonic_ns(); }
        outstanding.pop_front();
    }
    known_visible = shown;
    readings_caught_up = false;  // The reading may lag this answer.
}
void Panel::note_reading(bool visible) noexcept {
    if (visible == known_visible) readings_caught_up = true;  // The reading shows the last answered state again.
    if (!readings_caught_up) return;  // A lagging reading answers nothing and changes nothing.
    // The reading answers the calls at the front that asked for this state; only their events are owed now (an
    // owed event of an earlier call is dropped, so no-op hides answered by readings cannot pile owed events up).
    unsigned answered = 0;
    while (!outstanding.empty() && outstanding.front().show == visible) {
        if (!visible && outstanding.front().seq == latest_hide_seq) { latest_hide_answered = true; latest_hide_api_ns = monotonic_ns(); }
        outstanding.pop_front();
        ++answered;
    }
    if (answered) {
        (visible ? owed_shown_events : owed_hidden_events) = answered;
        known_visible = visible;
    } else if (!visible && latest_hide_answered && outstanding.empty() && last_show_seq < latest_hide_seq && !latest_hide_api_ns) {
        latest_hide_api_ns = monotonic_ns();  // The latest hide's second answer.
    }
}
std::uint64_t Overlay::note_hide_call() noexcept {
    const auto seq = next_call_seq++;
    each([&](Panel& one) { one.note_hide(seq); });
    seen_up_ns = asked_up_ns = 0;
    return seq;
}
unsigned Overlay::read_panels() noexcept {
    unsigned up = 0;
    if (api && panel.handle != vr::k_ulOverlayHandleInvalid) each([&](Panel& one) {
        const bool visible = api->IsOverlayVisible(one.handle);
        one.note_reading(visible);
        up += visible;
    });
    return up;
}
bool Overlay::read_visible() noexcept { return read_panels() > 0; }
bool Overlay::read_all_visible() noexcept { return read_panels() == panels(); }
bool Overlay::next_event(Panel& from, vr::VREvent_t& e) noexcept {
    if (!api->PollNextOverlayEvent(from.handle,&e,sizeof(e))) return false;
    if (e.eventType == vr::VREvent_OverlayShown) overlay_shown_event_seen = true;
    if (e.eventType == vr::VREvent_OverlayHidden) overlay_hidden_event_seen = true;
    if (e.eventType == vr::VREvent_ImageLoaded) { says_loaded = true; silent = 0; }
    if (e.eventType == vr::VREvent_ImageLoaded && !from.loading.empty()) {  // Of the copies a panel was given, in order.
        const auto one = from.loading.front();
        from.loading.pop_front();
        if (!one.clear) {
            const auto took = monotonic_ns()-one.ns;
            ++picture_counts.loaded;
            picture_counts.load_ns += took;
            picture_counts.load_max_ns = std::max(picture_counts.load_max_ns,took);
        }
    }
    from.note_event(e);
    return true;
}
void Overlay::poll_overlay_events_quietly() noexcept {
    if (!api || panel.handle == vr::k_ulOverlayHandleInvalid) return;
    vr::VREvent_t e{};
    const auto now = monotonic_ns();
    each([&](Panel& one) {
        if (by_box && one.quiet(now) && now < one.polled_ns+kQuietPollMs*1000000ULL) return;  // Nothing is awaited of it.
        one.polled_ns = now;
        while (next_event(one,e)) deferred_events.push_back({e,one.handle});  // events() still sees it: the visibility lines, quit, closed, failed.
    });
}
vr::HmdMatrix34_t together(const vr::HmdMatrix34_t& first, const vr::HmdMatrix34_t& then) noexcept {
    vr::HmdMatrix34_t both{};
    for (unsigned row = 0; row < 3; ++row) for (unsigned column = 0; column < 4; ++column) {
        both.m[row][column] = column == 3 ? first.m[row][3] : 0;
        for (unsigned at = 0; at < 3; ++at) both.m[row][column] += first.m[row][at]*then.m[at][column];
    }
    return both;
}
void HeadPlaces::look(vr::IVRSystem* system) noexcept {
    const auto now = monotonic_ns();
    if (!system || (!looks.empty() && now < looks.back().ns+2000000ULL)) return;
    vr::TrackedDevicePose_t pose{};
    system->GetDeviceToAbsoluteTrackingPose(vr::TrackingUniverseStanding,0,&pose,1);  // The first device is the headset.
    while (!looks.empty() && now-looks.front().ns > kKeptNs) looks.pop_front();
    if (pose.bPoseIsValid) looks.push_back({now,pose.mDeviceToAbsoluteTracking});  // Else there is a gap (kApartNs).
}
bool HeadPlaces::at(std::uint64_t ns, vr::HmdMatrix34_t& place) const noexcept {
    const auto after = std::lower_bound(looks.begin(),looks.end(),ns,[](const Look& one, std::uint64_t when) { return one.ns < when; });
    if (after == looks.end()) return false;
    if (after->ns == ns) { place = after->place; return true; }
    if (after == looks.begin() || after->ns-std::prev(after)->ns > kApartNs) return false;
    const auto& before = *std::prev(after);
    const float much = float(double(ns-before.ns)/double(after->ns-before.ns));
    // A part of the way from one to the other, side by side; and the sides made square to each other again. Between two
    // looks the headset turns by a few degrees at most.
    for (unsigned row = 0; row < 3; ++row) for (unsigned column = 0; column < 4; ++column)
        place.m[row][column] = before.place.m[row][column]+much*(after->place.m[row][column]-before.place.m[row][column]);
    auto& m = place.m;
    for (unsigned side = 0; side < 3; ++side) {
        for (unsigned done = 0; done < side; ++done) {
            const float along = m[0][side]*m[0][done]+m[1][side]*m[1][done]+m[2][side]*m[2][done];
            for (unsigned row = 0; row < 3; ++row) m[row][side] -= along*m[row][done];
        }
        const float length = std::sqrt(m[0][side]*m[0][side]+m[1][side]*m[1][side]+m[2][side]*m[2][side]);
        if (!(length > 0.5F)) return false;  // Two places that have nothing to do with each other.
        for (unsigned row = 0; row < 3; ++row) m[row][side] /= length;
    }
    return true;
}
void Overlay::events() {
    if (!system) return;
    if (in_room) places.look(system);
    vr::VREvent_t e{};
    while (system->PollNextEvent(&e,sizeof(e))) {
        if (e.eventType == vr::VREvent_Quit) {
            system->AcknowledgeQuit_Exiting(); throw Stopped{};
        }
        if (e.eventType == vr::VREvent_ChaperoneUniverseHasChanged || e.eventType == vr::VREvent_StandingZeroPoseReset) {
            places.forget();
            each([](Panel& one) { one.told.at.room = false; });  // Nor is it known where a box stands by the new one.
        }
    }
    poll_overlay_events_quietly();  // What was read earlier is first in the list, then the queues'.
    std::vector<PanelEvent> queued;
    queued.swap(deferred_events);
    for (const auto& one : queued) {
        e = one.event;
        if (visibility_pending &&
                e.eventType == (visibility_pending_hide ? vr::VREvent_OverlayHidden : vr::VREvent_OverlayShown)) {
            // Of several panels all must have said so.
            if (std::find(visibility_said.begin(),visibility_said.end(),one.from) == visibility_said.end())
                visibility_said.push_back(one.from);
            if (visibility_said.size() < panels()) continue;
            // The event confirms the pending request; observed_ns is the poll time, on the same clock as
            // request_ns. Without a pending request an event is a flag only (the marker report).
            emit_visibility_event(visibility_pending_hide, visibility_cycle, monotonic_ns(), validation_only);
            visibility_pending = false;
        }
        if (e.eventType == vr::VREvent_Quit || e.eventType == vr::VREvent_OverlayClosed) throw Stopped{};
        if (e.eventType == vr::VREvent_ImageFailed) {
            // Of a named picture: the next ones go as copies, and what else it says of those before is nothing new. Of
            // a copy there is no other way left.
            if (pictures->ready()) copies_from_now("image_failed");
            else if (!sharing_stopped_ns || monotonic_ns() >= sharing_stopped_ns+kLateFailureMs*1000000ULL)
                throw std::runtime_error("overlay_image_failed");
        }
    }
}
void Overlay::await_visibility(std::uint32_t cycle, bool hide, std::uint64_t request_ns) {
    settle_api_turn(request_ns, "superseded");
    settle_visibility(request_ns, true);  // A still pending hide is reported missing: its event can no longer be told apart.
    visibility_pending = true; visibility_pending_hide = hide; visibility_said.clear();
    visibility_cycle = cycle; visibility_request_ns = request_ns;
    if (!validation_only && api) {  // In validation there is no runtime to read.
        api_turn_pending = true; api_turn_hide = hide; api_turn_cycle = cycle; api_turn_request_ns = request_ns;
        settle_api_turn(monotonic_ns());
    }
}
void Overlay::settle_api_turn(std::uint64_t now, const char* forced) {
    if (!api_turn_pending) return;
    // Of two panels a hide has turned both, and so has a show: one that is up alone may be the spare one.
    if (api && panel.handle != vr::k_ulOverlayHandleInvalid && (api_turn_hide ? !read_visible() : read_all_visible())) {
        api_turn_pending = false;
        emit_visibility_api_reading(api_turn_hide, api_turn_cycle, api_turn_request_ns, monotonic_ns(), "turned",
                                    validation_only);
    } else if (forced || now >= api_turn_request_ns + contract::kVisibilityEventBoundNs) {
        api_turn_pending = false;
        emit_visibility_api_reading(api_turn_hide, api_turn_cycle, api_turn_request_ns, 0,
                                    forced ? forced : "bound_passed", validation_only);
    }
}
void Overlay::settle_visibility(std::uint64_t now, bool force) {
    // Forced (input ended, or a new request): the API reading's watch ends too, so every request still gets its
    // visibility_api_reading line, whether or not its event was still pending (L23 review, item 12).
    settle_api_turn(now, force ? "run_ended" : nullptr);
    if (!visibility_pending) return;
    if (!force && now < visibility_request_ns + contract::kVisibilityEventBoundNs) return;
    if (in_turn()) {  // While a picture was waited for nobody looked: its event may have come long ago.
        events();
        if (!visibility_pending) return;
    }
    // Fail closed: a request without its matching event is reported once, so the Python side sees exactly one
    // terminal line per request; for a hide that means no admission window this cycle.
    emit_visibility_event_missing(visibility_cycle, now > visibility_request_ns ? now - visibility_request_ns : 0,
                                  validation_only);
    ++visibility_events_missing;
    visibility_pending = false;
}
bool Overlay::visibility_request(const std::vector<std::uint8_t>& payload, bool validate, Json::Value& report) {
    // One fallback cycle's show or hide, shared by the stream and marker loops: the request time before the
    // call, the return time after it (the error, if any, is reported on the line and then ends the run as
    // every other call error does), then the runtime's event is awaited by polling.
    const auto cycle = read_u32(payload.data()+contract::kVisibilityCycleOffset);
    const auto requested = read_u32(payload.data()+contract::kVisibilityVisibleOffset);
    if (requested > 1) throw std::runtime_error("invalid_visibility");
    const bool hide = requested == 0;
    report["visibility_requests_received"] = report["visibility_requests_received"].asUInt()+1;
    const auto request_ns = monotonic_ns();
    settle_api_turn(request_ns, "superseded");  // The previous request's API reading, before the new lines.
    settle_visibility(request_ns, true);  // A superseded request is settled before the new lines.
    emit_visibility_requested(hide, cycle, request_ns, validate);
    config.visible = !hide;
    // visibility() shows only while an image is presented and hides otherwise, so a show request with no
    // image (the frame expired during the hidden window, or validation, where nothing is ever presented)
    // makes a HideOverlay call: the return line says so and no shown event can follow.
    const bool can_show = !hide && has_image;
    const char* call = validate ? "none" : can_show ? "ShowOverlay" : "HideOverlay";
    const bool ok = hide || can_show;
    if (!validate) {
        try { visibility(); }
        catch (const std::exception& error) {
            emit_visibility_returned(hide, cycle, monotonic_ns(), false, call, error.what(), validate);
            throw;
        }
        if (hide && by_box) forget_boxes();
    }
    emit_visibility_returned(hide, cycle, monotonic_ns(), ok, call, ok ? "" : "no_image", validate);
    await_visibility(cycle, hide, request_ns);
    return !hide;
}
namespace {
bool read_exact(std::uint8_t* data, std::size_t size, bool eof_allowed, Overlay& overlay,
                const std::function<void()>& expire) {
    const auto deadline = Clock::now()+std::chrono::seconds(eof_allowed ? 10 : 3);
    std::size_t received = 0;
    while (received < size) {
        lifecycle::rearm_watchdog(kWatchdogStallSeconds);
        if (stopping) throw Stopped{};
        expire();
        if (overlay.by_box) overlay.turn_boxes();
        overlay.events();
        if (Clock::now() >= deadline) throw std::runtime_error("stdin_timeout");
        pollfd input{STDIN_FILENO,POLLIN,0};
        int available = 0;
        // A withdrawal awaiting its settling is looked at every 10 ms (kWithdrawalPollMs), so its times are
        // recorded finely; input is read as before in between, and nothing waits on it.
        if (!overlay.in_room) available = overlay.withdrawal_pending ? poll(&input,1,kWithdrawalPollMs) : poll(&input,1,20);
        // As long a wait, in which the headset's place is looked at more often.
        else for (int left = overlay.withdrawal_pending ? kWithdrawalPollMs : 20; left > 0 && !available; left -= kRoomPollMs) {
            available = poll(&input,1,kRoomPollMs);
            if (available) break;  // Also after an error: errno is poll's until it is read.
            overlay.places.look(overlay.system);
            if (overlay.by_box) overlay.turn_boxes();
        }
        if (available < 0) {
            if (errno == EINTR) continue;
            throw std::runtime_error("stdin_poll_failed");
        }
        if (!available) continue;
        const auto count = read(STDIN_FILENO,data+received,size-received);
        if (count < 0) {
            if (errno == EINTR) continue;
            throw std::runtime_error("stdin_read_failed");
        }
        if (!count) {
            if (eof_allowed && !received) return false;
            throw std::runtime_error("truncated_packet");
        }
        received += static_cast<std::size_t>(count);
    }
    return true;
}
} // namespace
void stream(Overlay& overlay, StreamMode mode, Json::Value& report) {
    using sightcircuit_overlay::Arrival;
    const bool validate = mode == StreamMode::Validation;
    std::array<std::uint8_t,contract::kPacketHeaderBytes> header{};
    sightcircuit_overlay::FrameDeadline deadline;
    bool current = false, visible = true;
    overlay.validation_only = validate;
    report["visibility_requests_received"] = 0U; report["visibility_events_missing"] = 0U;
    const auto count = [&](const char* name) { report[name] = report[name].asUInt()+1; };
    // One frame_expired line for a deadline that has passed. In real output the tile is first withdrawn
    // (hide, confirm, clear) unless its successor's pixels already replaced it; the line is written after
    // the hide returned and carries both times. A hide that failed, or an overlay the runtime still reports
    // visible, ends the run once the line is written, and cleanup then retires the overlay.
    // A withdrawal whose hide returned OK waits here, with its line, until it settles (or the bound passes, or the
    // next frame is presented): the frame_expired line is written then, with the instant reading and what settled
    // it. Input keeps being read meanwhile; a frame arriving is shown once the hide is answered or the bound nears.
    ExpiryRecord pending_record;
    Withdrawal pending;
    const auto conclude = [&](bool superseded) {
        overlay.withdrawal_pending = false;
        pending.concluded = true;
        pending.superseded = superseded && !pending.settled();
        pending_record.withdrawal = &pending;
        emit_frame_expired(pending_record);
        // Still visible after the bound: the run ends and cleanup retires the overlay, as before.
        if (!pending.ok()) throw std::runtime_error("overlay_visible_after_hide");
    };
    const auto settle = [&](std::uint64_t now, bool superseded = false) {
        if (!overlay.withdrawal_pending) return;
        if (overlay.settle_withdrawal(pending, now) || superseded) conclude(superseded);
    };
    const auto expired = [&](std::uint64_t passed, std::uint64_t now, const char* outcome, bool withdraw,
                             const sightcircuit_overlay::FrameView* frame = nullptr) {
        settle(now, true);  // An earlier withdrawal still pending is concluded first: lines stay in order.
        ExpiryRecord record;
        record.deadline_ns = passed; record.observed_ns = now; record.validate = validate; record.outcome = outcome;
        if (frame ? frame->observed : deadline.names(passed)) {
            record.identified = true;
            record.frame_id = frame ? frame->frame_id : deadline.frame_id;
            record.frame_observed_ns = frame ? frame->observed_ns : deadline.observed_ns;
        }
        current = false;
        count("expired_frames");
        if (validate) overlay.has_image = false;
        if (validate || !withdraw) { emit_frame_expired(record); return; }
        Withdrawal withdrawal = overlay.withdraw();
        if (!withdrawal.hide_ok) {  // A failed hide is fatal at once.
            record.withdrawal = &withdrawal;
            emit_frame_expired(record);
            throw std::runtime_error("HideOverlay:" + withdrawal.hide_error);
        }
        pending_record = record; pending = withdrawal; overlay.withdrawal_pending = true;
        settle(monotonic_ns());
    };
    // Polled on every input wait, so the stdin loop keeps reading while a hidden event is awaited: the
    // expiry of the presented frame, then the bound on a pending visibility request. Neither blocks.
    const auto expire = [&] {
        const auto now = monotonic_ns();
        if (const auto passed = deadline.due(now)) expired(passed, now, "hidden", true);
        settle(now);
        overlay.settle_visibility(now);
        report["visibility_events_missing"] = overlay.visibility_events_missing;
        report["content_current"] = current;
        report["presentation_visible"] = current && visible;
    };
    // A withdrawal still settling when the loop ends, however it ends (a stop packet, end of input, a signal, an
    // error): it is given the rest of its bound and judged, and its line is written. Returns whether the panel was
    // still visible at the bound, so the same state ends the run the same way, by stop or by signal.
    const auto finish_pending = [&] {
        bool visible = false;
        while (overlay.withdrawal_pending) {
            overlay.poll_overlay_events_quietly();
            try { settle(monotonic_ns()); }
            catch (const std::runtime_error&) { visible = true; }  // conclude() wrote the line first
            if (overlay.withdrawal_pending) std::this_thread::sleep_for(std::chrono::milliseconds(kWithdrawalPollMs));
        }
        return visible;
    };
    try {
    while (read_exact(header.data(),header.size(),true,overlay,expire)) {
        if (std::memcmp(header.data()+contract::kPacketHeaderMagicOffset, contract::kPacketMagic,
                        sizeof contract::kPacketMagic - 1))
            throw std::runtime_error("invalid_packet_magic");
        const auto kind = read_u32(header.data()+contract::kPacketHeaderOpcodeOffset);
        const auto size = read_u32(header.data()+contract::kPacketHeaderPayloadBytesOffset);
        // What this mode takes is decided on the header, before any payload is read (overlay_frame.hpp).
        if (const char* refusal = sightcircuit_overlay::packet_refusal(mode, kind, size))
            throw std::runtime_error(refusal);
        std::vector<std::uint8_t> payload(size);
        if (size) read_exact(payload.data(),size,false,overlay,expire);
        // No show over a hide still unanswered (a take-down, a no-image hide, a withdrawal): a frame on a panel
        // set visible, or a show request with an image, first awaits that hide's answer, at most the bound, and the
        // deadlines are judged again after the wait, so nothing is shown past its deadline after the wait. A pending
        // withdrawal's wait ends 25 ms before its own bound, more than a look was seen to run late on a loaded host
        // (up to 7 ms): a frame arriving within that bound still ends it as superseded when its hide is unanswered,
        // as before. The tile up keeps its deadline during the wait, a signal ends it, and a hide still unanswered
        // when a wait reaches its limit is marked waited out and not waited for again: the record fails closed on it
        // as before.
        const auto shows = [&] {
            if (validate || kind == contract::kOpcodeStop || kind == contract::kOpcodeSettings) return false;
            if (kind != contract::kOpcodeVisibility) return overlay.config.visible;
            return read_u32(payload.data()+contract::kVisibilityVisibleOffset) == 1 && overlay.has_image;
        };
        if (shows() && overlay.hide_outstanding()) {
            const auto until = monotonic_ns() + contract::kVisibilityEventBoundNs;
            for (;;) {
                if (overlay.in_room) overlay.places.look(overlay.system);
                overlay.read_visible();  // The reading first, then the events, as settle_withdrawal looks.
                overlay.poll_overlay_events_quietly();  // events() still reports them.
                if (!overlay.hide_outstanding()) break;
                if (stopping) throw Stopped{};  // A signal is not held back by the wait, and nothing is shown after it.
                const auto limit = overlay.withdrawal_pending ? std::min<std::uint64_t>(until,
                    pending.hide_returned_ns + contract::kVisibilityEventBoundNs - 25000000ULL) : until;
                if (monotonic_ns() >= limit) { overlay.hides_waited_out(); break; }
                expire();  // The tile up keeps its own deadline while the show waits: its hide is never held back.
                if (!shows()) break;  // Its expiry took the picture away: no show follows, nothing to wait for.
                // 1 ms, not kWithdrawalPollMs: a show waits behind it.
                std::this_thread::sleep_for(std::chrono::milliseconds(1));
            }
        }
        expire();
        if (kind == contract::kOpcodeStop) break;
        if (kind == contract::kOpcodeSettings) {
            const auto s = settings(payload);
            visible = s.visible;
            if (!validate) overlay.configure(s);
            count("settings_received");
        } else if (kind == contract::kOpcodeVisibility) {
            visible = overlay.visibility_request(payload, validate, report);
        } else {
            const bool boxes = kind == contract::kOpcodeObservedBoxes;
            const auto view = boxes ? sightcircuit_overlay::decode_boxes(payload) :
                                      sightcircuit_overlay::BoxesView{sightcircuit_overlay::decode_frame(kind, payload), {}};
            const auto& frame = view.frame;
            if (!boxes) sightcircuit_overlay::check_frame_size(mode, frame);
            const auto w = boxes ? overlay.picture_width : frame.width, h = boxes ? overlay.picture_height : frame.height;
            const bool expiring = kind != contract::kOpcodeFrame;
            // The frame is observed here. Anything but Present is refused before a pixel is uploaded, and the
            // frame already presented keeps its own deadline.
            const auto arrival = deadline.judge(frame, expiring, monotonic_ns());
            const auto judged_ns = monotonic_ns();
            if (expiring) count("expiring_frames_received");
            if (frame.observed) count("observed_frames_received");
            // An observed frame that is not presented is answered with the reason, so its sender never has to
            // assume what became of it.
            const auto refused = [&](const char* reason, std::uint64_t at) {
                overlay.boxes_missed = boxes;
                if (frame.observed) emit_frame_refused(frame.frame_id, frame.observed_ns, reason, at, validate);
            };
            if (arrival == Arrival::Retransmission) {
                count("frames_retransmitted"); refused("retransmission", judged_ns); continue;
            }
            if (arrival != Arrival::Present) {
                count("stale_frames_dropped");
                refused(arrival == Arrival::Stale ? "stale" : "expired_on_arrival", judged_ns);
                continue;
            }
            if (boxes && !overlay.have_pictures(view.boxes)) {  // Before anything is changed.
                count("boxes_without_a_picture"); refused("box_without_picture", monotonic_ns());
                continue;
            }
            count("frames_received");
            if (validate) {
                deadline.commit(frame, expiring);
                current = true;
                if (frame.observed) {
                    // Validation presents nothing, but keeps the state a show request is answered from, as the
                    // expiry already clears it: an observed frame within its deadline can be shown.
                    overlay.has_image = true;
                    emit_frame_presented(frame.frame_id, frame.observed_ns, frame.expiry, monotonic_ns(), visible,
                                         validate);
                }
            } else if (!expiring) {
                settle(monotonic_ns(), true);  // Its pixels take the old tile's place: the wait ends here.
                sightcircuit_overlay::dispatch_frame(overlay, frame);
                deadline.commit(frame, expiring);
                current = true;
            } else {
                // SetOverlayRaw is synchronous and may return late. Nothing can be hidden while it runs (the
                // loop is one thread; the step watchdog bounds it), so both deadlines are re-read when it
                // returns, before any show: the old tile's, which is recorded under its own deadline, and the
                // new frame's, which is committed only if it has not passed.
                settle(monotonic_ns(), true);  // Its pixels take the old tile's place: the wait ends here.
                overlay.up_until_ns = overlay.has_image ? deadline.expiry : 0;
                overlay.taken_ns = frame.observed ? frame.observed_ns : 0;
                if (boxes) overlay.arrange(view.boxes, frame.expiry);
                else overlay.upload(w, h, frame.rgba);
                const auto now = monotonic_ns();
                const bool late = frame.expiry <= now;
                if (const auto passed = deadline.due(now)) expired(passed, now, "replaced", false);
                if (late) {
                    // Its pixels are in the overlay and may be visible if the old tile was up: take them down.
                    deadline.expiry = 0;
                    count("frames_expired_in_upload");
                    expired(frame.expiry, now, "expired_before_show", true, &frame);
                    refused("expired_before_show", monotonic_ns());
                } else {
                    deadline.commit(frame, expiring);
                    overlay.present();
                    current = true;
                    if (frame.observed)
                        emit_frame_presented(frame.frame_id, frame.observed_ns, frame.expiry, monotonic_ns(), visible,
                                             validate);
                }
            }
            if (!validate) report["frames_submitted"] = report["frames_received"];
            if (report["frames_received"].asUInt() == 1) emit_first_frame(validate, w, h);
        }
        expire();
    }
    } catch (...) {
        if (finish_pending()) throw std::runtime_error("overlay_visible_after_hide");
        // A signal or an error with a request still pending: its lines are written before the run ends.
        try { overlay.settle_visibility(monotonic_ns(), true); } catch (...) {}
        throw;
    }
    if (finish_pending()) throw std::runtime_error("overlay_visible_after_hide");
    // Input ended (stop or EOF) with a request still pending: it is reported missing, fail closed.
    overlay.settle_visibility(monotonic_ns(), true);
    report["visibility_events_missing"] = overlay.visibility_events_missing;
}
// Marker mode's input (fallback item F3a): the marker's display timer stays the authority, and stdin is only
// polled beside it, so a run that receives nothing behaves exactly as before. The only packet accepted is
// the visibility request of a fallback cycle; a frame, settings or stop packet, or any malformed header, ends
// the run through the invalid-packet path of the stream loop. End of input (the observer closes stdin as its
// stop request, which the timer ignores) and an unreadable descriptor only end the polling.
void MarkerInput::poll_input(Overlay& overlay, bool validate, Json::Value& report) {
    if (!open) { std::this_thread::sleep_for(std::chrono::milliseconds(kMarkerPollMs)); return; }
    pollfd input{STDIN_FILENO,POLLIN,0};
    const auto available = ::poll(&input,1,kMarkerPollMs);
    if (available < 0) {
        if (errno == EINTR) return;
        throw std::runtime_error("stdin_poll_failed");
    }
    if (!available) return;
    if (input.revents & POLLNVAL) { open = false; return; }
    const auto wanted = contract::kPacketHeaderBytes + (size_known ? payload_bytes : 0);
    std::uint8_t chunk[contract::kPacketHeaderBytes + contract::kVisibilityBytes];
    const auto count = ::read(STDIN_FILENO, chunk, std::min<std::size_t>(wanted - buffer.size(), sizeof chunk));
    if (count < 0) {
        if (errno == EINTR) return;
        throw std::runtime_error("stdin_read_failed");
    }
    if (!count) {
        if (!buffer.empty()) throw std::runtime_error("truncated_packet");
        open = false;
        return;
    }
    buffer.insert(buffer.end(), chunk, chunk + count);
    if (!size_known && buffer.size() == contract::kPacketHeaderBytes) {
        if (std::memcmp(buffer.data()+contract::kPacketHeaderMagicOffset, contract::kPacketMagic,
                        sizeof contract::kPacketMagic - 1))
            throw std::runtime_error("invalid_packet_magic");
        const auto kind = read_u32(buffer.data()+contract::kPacketHeaderOpcodeOffset);
        payload_bytes = read_u32(buffer.data()+contract::kPacketHeaderPayloadBytesOffset);
        if (kind != contract::kOpcodeVisibility) throw std::runtime_error("marker_accepts_visibility_only");
        if (payload_bytes != contract::kVisibilityBytes) throw std::runtime_error("invalid_packet_size");
        size_known = true;
    }
    if (size_known && buffer.size() == contract::kPacketHeaderBytes + payload_bytes) {
        const std::vector<std::uint8_t> payload(buffer.begin()+contract::kPacketHeaderBytes, buffer.end());
        buffer.clear(); size_known = false;
        overlay.visibility_request(payload, validate, report);
    }
}
} // namespace sightcircuit_bridge
