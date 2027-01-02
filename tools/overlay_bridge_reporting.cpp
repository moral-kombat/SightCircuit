// Overlay bridge, reporting unit: every protocol line the bridge writes (the
// ready, frame and watchdog lines and the final report) and the report fields
// each phase records. Field names and values are the bridge's contract with
// sightcircuit/overlay.py, sightcircuit/hud/marker.py and the evidence
// records; a change here is a protocol change. emit() is the only writer of
// JSON lines, through the saved real stdout of overlay_lifecycle.hpp.
#include "overlay_bridge.hpp"
#include <sstream>
#include <string>

namespace sightcircuit_bridge {
void emit(Json::Value value) {
    value["report_kind"] = "sightcircuit_overlay_bridge";
    value["schema_version"] = 1;
    // Only the saved real stdout carries the protocol; fd 1 points at stderr.
    lifecycle::write_protocol(Json::FastWriter().write(value));
}
std::string watchdog_line(const std::string& mode, const char* phase, unsigned seconds) {
    Json::Value value;
    value["event"] = "error"; value["status"] = "error";
    value["error"] = std::string("watchdog_expired:") + phase;
    value["mode"] = mode; value["watchdog_phase"] = phase; value["watchdog_seconds"] = seconds;
    value["exit_code"] = lifecycle::kWatchdogExitCode;
    value["cleanup_ok"] = false; value["cleanup_skipped_by_watchdog"] = true;
    value["runtime_initialized"] = Json::Value();
    value["physical_display_recovery_verified"] = false;
    value["report_kind"] = "sightcircuit_overlay_bridge";
    value["schema_version"] = 1;
    return Json::FastWriter().write(value);
}
std::string usage_text() {
    const auto marker_seconds=std::to_string(contract::kMarkerMinSeconds)+".."+
                              std::to_string(contract::kMarkerMaxSeconds);
    std::ostringstream usage;
    usage << "Usage: sightcircuit-overlay-bridge --fixed-hud (observed, expiring HUD tiles only; fixed placement)\n"
                 "       sightcircuit-overlay-bridge --validate-stdin (no OpenVR calls)\n"
                 "       sightcircuit-overlay-bridge --validate-calibration-marker --seconds " << marker_seconds <<
                 " (no OpenVR calls)\n"
                 "       sightcircuit-overlay-bridge --render-calibration-marker NEW_RGBA_FILE (no OpenVR calls)\n"
                 "       sightcircuit-overlay-bridge --headset-view-record --allow-runtime-query (read-only, Background only)\n"
                 "--fixed-hud is the one mode that shows anything; it joins an already running SteamVR only: a\n"
                 "Background probe comes first and never starts a vrserver. A SIGALRM watchdog ends a stalled step\n"
                 "with one JSON error. Python starts it only under a one-run scope record (camera_hud).\n"
                 "--fixed-hud may end with --connect-as overlay (default) or --connect-as background,\n"
                 "which keeps the Background client and never connects as Overlay (device check, opt-in).\n"
                 "--fixed-hud takes 320x128 observed frames (opcode 6), visibility requests and stop; it hides the tile\n"
                 "itself at each frame's deadline and refuses settings and every other frame. With a panel for each box\n"
                 "(SIGHTCIRCUIT_PICTURES=copies-by-box, box panel only) it takes observed boxes (opcode 7) in their place.\n"
                 "--fixed-hud and --validate-stdin may be followed by --layout ID, one of:";
    for (const auto& layout : sightcircuit_overlay::kFixedLayouts)
        usage << " " << layout.id << " (" << layout.width << "x" << layout.height << ")";
    usage << ".\n"
                 "A named layout takes frames of exactly its size; --fixed-hud places the overlay as the layout says\n"
                 "and without the argument is the first. A frame's four bytes per pixel reach the overlay unchanged.\n"
                 "The marker modes accept only the visibility request (opcode 5) on stdin, beside their display\n"
                 "timer, which end of input never ends; the stream modes take the whole pipe protocol.\n";
    return usage.str();
}
Json::Value closed_report(const std::string& mode) {
    Json::Value report;
    report["event"]="closed"; report["runtime_initialized"]=false;
    report["frames_received"]=0U; report["frames_submitted"]=0U; report["settings_received"]=0U;
    report["expired_frames"]=0U; report["stale_frames_dropped"]=0U;
    report["expiring_frames_received"]=0U;
    report["observed_frames_received"]=0U; report["frames_retransmitted"]=0U; report["frames_expired_in_upload"]=0U;
    report["presentation_state_scope"]="software_state_before_close_not_headset_evidence";
    report["mode"]=mode;
    return report;
}
void describe_marker_run(Json::Value& report, int seconds, std::uint64_t start_ns, std::uint64_t deadline_ns) {
    report["calibration_only"]=true; report["seconds_requested"]=seconds;
    report["native_started_ns"]=Json::UInt64(start_ns);
    report["display_deadline_ns"]=Json::UInt64(deadline_ns);
    report["deadline_scope"]="best_effort_software_checks_around_synchronous_vr_calls";
    report["physical_display_recovery_verified"]=false;
    report["capture_started"]=false; report["inference_started"]=false;
    report["images_saved"]=false; report["input_frames_accepted"]=false;
    // Fallback item F3a: marker mode accepts visibility requests on stdin and counts them as the stream
    // report does; both stay zero in a run that receives nothing.
    report["visibility_requests_received"]=0U; report["visibility_events_missing"]=0U;
    auto& visibility=report["visibility_after_submit"];
    visibility["scope"]="runtime_queries_not_physical_visibility";
    visibility["sampled"]=false;
    visibility["api_visible"]=Json::Value();
    visibility["dashboard_visible"]=Json::Value();
    visibility["visible_in_dashboard"]=Json::Value();
}
void describe_connect(Json::Value& report, bool view_record, bool validate, bool background_only) {
    if (view_record) {
        report["view_record"]=Json::Value();
        report["set_calls_made"]=false;
    } else if (!validate) {
        auto& connect=report["connect"];
        connect["sequence"]="background_probe_then_overlay";
        connect["background_probes"]=0U; connect["overlay_connect_attempted"]=false;
        connect["overlay_connect_attempts"]=0U; connect["connected"]=false;
        connect["background_only_requested"]=background_only;
    }
}
void describe_fixed_hud(Json::Value& report, const sightcircuit_overlay::FixedLayout& layout, const Settings& applied) {
    // The layout, placement and tile size this run is pinned to; no packet can change any of them.
    auto& hud=report["fixed_hud"];
    hud["config_id"]=layout.id; hud["config_digest"]=layout.digest;
    hud["width"]=layout.width; hud["height"]=layout.height;
    hud["panel_width_m"]=applied.width; hud["distance_m"]=applied.distance;
    hud["x_m"]=applied.x; hud["y_m"]=applied.y; hud["opacity"]=applied.alpha;
    hud["max_display_age_ns"]=Json::UInt64(contract::kMaxDisplayAgeNs);
    hud["observation_future_tolerance_ns"]=Json::UInt64(contract::kObservationFutureToleranceNs);
    hud["settings_accepted"]=false; hud["frames_without_deadline_accepted"]=false;
    hud["frames_without_observation_accepted"]=false;
}
void describe_validation_layout(Json::Value& report, const sightcircuit_overlay::FixedLayout& layout) {
    auto& block=report["validation_layout"];
    block["config_id"]=layout.id; block["config_digest"]=layout.digest;
    block["width"]=layout.width; block["height"]=layout.height;
}
void describe_pictures(Json::Value& report, const Overlay& overlay) {
    const auto& counts=overlay.picture_counts;
    const auto given=counts.named+counts.copied;  // Pictures; the clear ones of the trial before it are not counted.
    auto& block=report["pictures"];
    const auto said=[](const std::string& text) { return text.empty() ? Json::Value() : Json::Value(text); };
    const auto& pictures=*overlay.pictures;
    const bool vulkan=&pictures==&overlay.vulkan_pictures;
    block["way"]=pictures.ready() ? pictures.way : "copied";
    block["shared_buffers"]=pictures.ready() && !vulkan ? NamedPictures::kCount : 0U;
    block["not_shared_reason"]=said(pictures.reason);  // Of either way: why the pictures went as copies.
    block["shared"]=Json::UInt64(vulkan ? 0 : counts.named); block["vulkan"]=Json::UInt64(vulkan ? counts.named : 0);
    block["copied"]=Json::UInt64(counts.copied);
    block["unchanged_not_sent"]=Json::UInt64(counts.unchanged); block["device"]=said(pictures.device);
    const char* asked=overlay.by_box ? kCopiesByBox : overlay.in_room ? kCopiesInRoom :
                      overlay.turns_asked ? kCopiesInTurn : pictures.asked;
    block["busy"]=pictures.busy; block["asked"]=asked ? Json::Value(asked) : Json::Value();
    // Of copies on two panels in turn: the copies that the runtime said it had loaded, and those shown before it had said so.
    const auto loads=[&](double value) { return counts.loaded ? Json::Value(value/1e6) : Json::Value(); };
    block["in_turn"]=overlay.in_turn();
    // Of panels that stand in the room: how many pictures were placed there, and how many went with the head. No place is said.
    block["in_room"]=overlay.in_room; block["in_room_distance_m"]=overlay.in_room ? Json::Value(kRoomDistanceM) : Json::Value();
    block["placed_in_room"]=Json::UInt64(counts.in_room); block["placed_with_head"]=Json::UInt64(counts.with_head);
    // Of a panel for each box, the places are the boxes', of which only those with a new picture have a copy.
    block["by_box"]=overlay.by_box; block["boxes_placed"]=Json::UInt64(counts.boxes);
    block["copied_px"]=Json::UInt64(counts.pixels);
    block["loaded"]=Json::UInt64(counts.loaded); block["not_loaded_in_time"]=Json::UInt64(counts.not_loaded);
    block["load_mean_ms"]=loads(double(counts.load_ns)/double(std::max<std::uint64_t>(1,counts.loaded)));
    block["load_max_ms"]=loads(double(counts.load_max_ns));
    block["runtime_size_after_trial"]=said(counts.size_after_trial); block["runtime_size_at_end"]=said(counts.size_at_end);
    block["making_ms"]=double(counts.made_ns)/1e6;
    block["call_mean_ms"]=given ? Json::Value(double(counts.call_ns)/double(given)/1e6) : Json::Value();
    block["call_max_ms"]=given ? Json::Value(double(counts.call_max_ns)/1e6) : Json::Value();
}
void emit_pictures_copied(const std::string& reason) {
    Json::Value line;
    line["event"]="pictures_copied"; line["reason"]=reason; line["validation_only"]=false;
    emit(line);
}
void emit_ready(const std::string& mode, bool validate, bool marker, std::uint64_t marker_deadline_ns,
                const sightcircuit_overlay::FixedLayout* layout, const char* pictures,
                const std::string& copied_reason, bool in_turn, bool in_room, bool by_box) {
    Json::Value ready;
    ready["event"]="ready"; ready["validation_only"]=validate;
    // Expiry is honoured where the bridge clears the tile itself: validation and the fixed HUD, no other mode.
    ready["frame_expiry_supported"]=mode=="--validate-stdin" || mode=="--fixed-hud";
    ready["observed_frames_supported"]=mode=="--validate-stdin" || mode=="--fixed-hud";
    if (mode=="--fixed-hud") ready["fixed_hud"]=true;
    if (layout) ready["layout_id"]=layout->id;  // Only a run that named its layout says which it took.
    if (pictures) ready["pictures"]=pictures;
    if (!copied_reason.empty()) ready["pictures_copied_reason"]=copied_reason;
    if (in_turn) ready["pictures_in_turn"]=true;
    if (in_room) ready["pictures_in_room"]=true;
    if (by_box) ready["pictures_by_box"]=true;
    ready["runtime_initialized"]=!validate; ready["overlay_interface"]=vr::IVROverlay_Version;
    if (marker) ready["display_deadline_ns"]=Json::UInt64(marker_deadline_ns);
    emit(ready);
}
void emit_frame_expired(const ExpiryRecord& record) {
    Json::Value event;
    event["event"] = "frame_expired";
    event["deadline_ns"] = Json::UInt64(record.deadline_ns);
    event["observed_ns"] = Json::UInt64(record.observed_ns);
    event["validation_only"] = record.validate;
    event["content_current"] = false;
    if (record.identified) {
        event["frame_id"] = Json::UInt64(record.frame_id);
        event["frame_observed_ns"] = Json::UInt64(record.frame_observed_ns);
    }
    if (!record.validate) {
        // Real output: what became of the tile, and when the hide that took it down returned. observed_ns is
        // when the bridge saw the deadline had passed; hide_returned_ns is the earliest the tile can be said
        // to be down, and only when hide_ok is true and api_visible_after_hide is false.
        event["outcome"] = record.outcome;
        if (const auto* withdrawal = record.withdrawal) {
            event["hide_called_ns"] = Json::UInt64(withdrawal->hide_called_ns);
            event["hide_returned_ns"] = Json::UInt64(withdrawal->hide_returned_ns);
            event["hide_ok"] = withdrawal->hide_ok;
            if (!withdrawal->hide_ok) event["hide_error"] = withdrawal->hide_error;
            event["api_visible_after_hide"] = withdrawal->visible_after;  // The instant answer, kept as it was.
            event["texture_cleared"] = withdrawal->texture_cleared;
            if (withdrawal->hide_ok) {
                // What settled the withdrawal and when, each after the hide returned: the API reading going false
                // and the hidden event, both watched for the whole bound so one run answers both questions.
                const auto after = [&](std::uint64_t at) {
                    return at ? Json::Value(double(at > withdrawal->hide_returned_ns ? at - withdrawal->hide_returned_ns : 0) / 1e6)
                              : Json::Value();
                };
                event["api_hidden_ns"] = withdrawal->api_hidden_ns ? Json::Value(Json::UInt64(withdrawal->api_hidden_ns)) : Json::Value();
                event["hidden_event_ns"] = withdrawal->hidden_event_ns ? Json::Value(Json::UInt64(withdrawal->hidden_event_ns)) : Json::Value();
                event["api_hidden_after_hide_ms"] = after(withdrawal->api_hidden_ns);
                event["hidden_event_after_hide_ms"] = after(withdrawal->hidden_event_ns);
                event["withdrawal_settled"] = withdrawal->settled();
                event["already_not_visible"] = withdrawal->already_not_visible;
                const char* by = withdrawal->settled_by();
                event["settled_by"] = by ? Json::Value(by) : Json::Value();
                event["settle_bound_ms"] = double(contract::kVisibilityEventBoundNs) / 1e6;
                // The bridge's bound counts from the hide's return; the stop rule's allowance (row G9) from the
                // frame's deadline. A reading can pass this one and fail that one.
                event["settle_bound_from"] = "hide_returned";
            }
        }
    }
    emit(event);
}
void emit_first_frame(bool validate, std::uint32_t width, std::uint32_t height) {
    Json::Value first;
    first["event"] = validate ? "frame_validated" : "frame_submitted";
    first["width"] = width; first["height"] = height;
    emit(first);
}
void emit_frame_presented(std::uint64_t frame_id, std::uint64_t frame_observed_ns, std::uint64_t deadline_ns,
                          std::uint64_t presented_ns, bool visible, bool validate) {
    // visible is whether the tile was asked to be up when the frame was presented: false after a hide request,
    // until a show request. presented_ns is when the bridge's calls returned, not when anything was displayed.
    Json::Value line;
    line["event"] = "frame_presented"; line["frame_id"] = Json::UInt64(frame_id);
    line["frame_observed_ns"] = Json::UInt64(frame_observed_ns); line["deadline_ns"] = Json::UInt64(deadline_ns);
    line["presented_ns"] = Json::UInt64(presented_ns); line["visible"] = visible; line["validation_only"] = validate;
    emit(line);
}
void emit_frame_refused(std::uint64_t frame_id, std::uint64_t frame_observed_ns, const char* reason,
                        std::uint64_t refused_ns, bool validate) {
    Json::Value line;
    line["event"] = "frame_refused"; line["frame_id"] = Json::UInt64(frame_id);
    line["frame_observed_ns"] = Json::UInt64(frame_observed_ns); line["reason"] = reason;
    line["refused_ns"] = Json::UInt64(refused_ns); line["validation_only"] = validate;
    emit(line);
}
namespace {
Json::Value visibility_line(const char* name, std::uint32_t cycle, bool validate) {
    Json::Value line;
    line["event"] = name; line["cycle"] = cycle; line["validation_only"] = validate;
    return line;
}
} // namespace
void emit_visibility_requested(bool hide, std::uint32_t cycle, std::uint64_t request_ns, bool validate) {
    auto line = visibility_line(hide ? "hide_requested" : "show_requested", cycle, validate);
    line["request_ns"] = Json::UInt64(request_ns);
    emit(line);
}
void emit_visibility_returned(bool hide, std::uint32_t cycle, std::uint64_t returned_ns, bool ok, const char* call,
                              const std::string& reason, bool validate) {
    // call names the OpenVR call actually made ("none" in validation); ok is whether that call was the requested
    // transition and returned without error, and reason says why not (no_image, or the call's error name).
    auto line = visibility_line(hide ? "hide_returned" : "show_returned", cycle, validate);
    line["returned_ns"] = Json::UInt64(returned_ns); line["ok"] = ok; line["call"] = call;
    if (!ok) line["reason"] = reason;
    emit(line);
}
void emit_visibility_event(bool hide, std::uint32_t cycle, std::uint64_t observed_ns, bool validate) {
    auto line = visibility_line(hide ? "overlay_hidden" : "overlay_shown", cycle, validate);
    line["observed_ns"] = Json::UInt64(observed_ns);
    emit(line);
}
void emit_visibility_event_missing(std::uint32_t cycle, std::uint64_t waited_ns, bool validate) {
    auto line = visibility_line("visibility_event_missing", cycle, validate);
    line["waited_ns"] = Json::UInt64(waited_ns);
    emit(line);
}
void emit_visibility_api_reading(bool hide, std::uint32_t cycle, std::uint64_t request_ns, std::uint64_t turned_ns,
                                 const char* outcome, bool validate) {
    // When IsOverlayVisible first answered the requested state after the request (outcome "turned"), or why it
    // was not seen to: "bound_passed", "superseded" (the next request came first) or "run_ended".
    auto line = visibility_line("visibility_api_reading", cycle, validate);
    line["hide"] = hide; line["request_ns"] = Json::UInt64(request_ns); line["outcome"] = outcome;
    line["api_turned_ns"] = turned_ns ? Json::Value(Json::UInt64(turned_ns)) : Json::Value();
    line["api_turned_after_request_ms"] = turned_ns ? Json::Value(double(turned_ns - request_ns) / 1e6) : Json::Value();
    emit(line);
}
void record_run_end(Json::Value& report, const Overlay& overlay, bool marker, std::uint64_t marker_deadline_ns) {
    report["runtime_initialized"]=overlay.active || overlay.probe_active;
    if (marker) {
        report["overlay_shown_event_seen"]=overlay.overlay_shown_event_seen;
        report["overlay_hidden_event_seen"]=overlay.overlay_hidden_event_seen;
        const auto cutoff=monotonic_ns();
        report["cutoff_requested_ns"]=Json::UInt64(cutoff);
        report["software_deadline_overshoot_ms"]=cutoff>marker_deadline_ns ? double(cutoff-marker_deadline_ns)/1e6 : 0.;
    }
}
int record_cleanup(Json::Value& report, const Overlay& overlay, bool marker, bool watchdog_armed, bool ok,
                   int exit_code) {
    report["watchdog_armed_for_cleanup"]=watchdog_armed;
    if (marker) report["cleanup_returned_ns"]=Json::UInt64(monotonic_ns());
    report["overlay_retirement_attempted"]=overlay.retirement_attempted;
    report["hide_returned_ok"]=overlay.retirement_attempted ? Json::Value(overlay.retirement.hidden) : Json::Value();
    report["clear_texture_returned_ok"]=overlay.retirement_attempted ? Json::Value(overlay.retirement.texture_cleared) : Json::Value();
    report["destroy_returned_ok"]=overlay.retirement_attempted ? Json::Value(overlay.retirement.destroyed) : Json::Value();
    report["runtime_shutdown_returned"]=overlay.shutdown_returned;
    // The retirement's hide, confirmed by a reading or an event that belonged to it, or already hidden before it.
    // False makes the cleanup unclean: the panel may still be up, and the wearer is asked.
    report["retirement_hide_confirmed"]=overlay.retirement_attempted ? Json::Value(overlay.retirement_times.confirmed())
                                                                     : Json::Value();
    if (overlay.retirement_attempted || overlay.shutdown_returned) {
        // The paced retirement's sequence, on the bridge's monotonic clock (0 when a step did not run), how the hide
        // was confirmed and after how long, and the settles actually waited: one Frame run shows the whole order.
        const auto& t = overlay.retirement_times;
        const auto ns = [](std::uint64_t value) { return value ? Json::Value(Json::UInt64(value)) : Json::Value(); };
        const auto ms = [](std::uint64_t from, std::uint64_t to) {
            return from && to >= from ? Json::Value(double(to - from) / 1e6) : Json::Value();
        };
        Json::Value& times = report["retirement_times"];
        times["hide_called_ns"] = ns(t.hide_called_ns); times["hide_returned_ns"] = ns(t.hide_returned_ns);
        times["hide_confirmed_by"] = t.hide_confirmed_by ? Json::Value(t.hide_confirmed_by) : Json::Value();
        times["already_not_visible"] = t.already_not_visible;
        times["api_hidden_ns"] = ns(t.api_hidden_ns); times["hidden_event_ns"] = ns(t.hidden_event_ns);
        times["api_hidden_after_hide_ms"] = ms(t.hide_returned_ns, t.api_hidden_ns);
        times["hidden_event_after_hide_ms"] = ms(t.hide_returned_ns, t.hidden_event_ns);
        times["hide_confirmed_after_ms"] = ms(t.hide_returned_ns, t.hide_confirmed_ns);
        times["clear_called_ns"] = ns(t.clear_called_ns); times["clear_returned_ns"] = ns(t.clear_returned_ns);
        times["destroy_called_ns"] = ns(t.destroy_called_ns); times["destroy_returned_ns"] = ns(t.destroy_returned_ns);
        times["shutdown_called_ns"] = ns(t.shutdown_called_ns); times["shutdown_returned_ns"] = ns(t.shutdown_returned_ns);
        times["settle_after_hide_ms"] = ms(t.hide_confirmed_ns ? t.hide_confirmed_ns : t.hide_returned_ns, t.clear_called_ns);
        times["settle_after_clear_ms"] = ms(t.clear_returned_ns, t.destroy_called_ns);
        times["settle_after_destroy_ms"] = ms(t.destroy_returned_ns, t.shutdown_called_ns ? t.shutdown_called_ns : t.settled_after_destroy_ns);
        times["settle_targets_ms"] = Json::Value(Json::arrayValue);
        for (const auto value : {kRetireSettleAfterHideMs, kRetireSettleAfterClearMs, kRetireSettleAfterDestroyMs})
            times["settle_targets_ms"].append(Json::UInt64(value));
        times["hide_confirm_bound_ms"] = double(contract::kVisibilityEventBoundNs) / 1e6;
    }
    report["physical_display_recovery_verified"]=false;
    report["cleanup_ok"]=ok;
    if (!ok) {
        // An error that ended the run keeps its status and name; the cleanup's own failure is named beside it.
        if (!(report.isMember("status") && report["status"].asString()=="error")) report["status"]="cleanup_failure";
        if (overlay.retirement_attempted && !overlay.retirement_times.confirmed())
            report["cleanup_failure_reason"]="retirement_hide_unconfirmed";
        exit_code=1;
    }
    report["exit_code"]=exit_code;
    return exit_code;
}
} // namespace sightcircuit_bridge
