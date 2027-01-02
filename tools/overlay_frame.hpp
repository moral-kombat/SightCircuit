// Shared packet decoding and teardown sequencing; no OpenVR or device access.
// Packet layout and limits come from the generated hud_contract.hpp.
#pragma once
#include "hud_contract.hpp"
#include <cmath>
#include <cstdint>
#include <cstring>
#include <stdexcept>
#include <vector>

namespace sightcircuit_overlay {
inline std::uint32_t read_u32(const std::uint8_t* p) {
    return std::uint32_t(p[0]) | (std::uint32_t(p[1]) << 8) |
           (std::uint32_t(p[2]) << 16) | (std::uint32_t(p[3]) << 24);
}
inline std::uint64_t read_u64(const std::uint8_t* p) {
    return std::uint64_t(read_u32(p)) | (std::uint64_t(read_u32(p + 4)) << 32);
}
struct FrameView {
    std::uint32_t width, height;
    std::uint64_t expiry;
    const std::uint8_t* rgba;
    // An observed frame (kOpcodeObservedFrame) also says which frame it is and when its source was observed.
    bool observed = false;
    std::uint64_t frame_id = 0, observed_ns = 0;
};
inline FrameView decode_frame(std::uint32_t kind, const std::vector<std::uint8_t>& payload) {
    namespace contract = sightcircuit_contract;
    if (kind != contract::kOpcodeFrame && kind != contract::kOpcodeExpiringFrame &&
            kind != contract::kOpcodeObservedFrame)
        throw std::runtime_error("invalid_frame_kind");
    const bool expiring = kind == contract::kOpcodeExpiringFrame, observed = kind == contract::kOpcodeObservedFrame;
    const unsigned pixels = observed ? contract::kObservedFramePrefixBytes :
                            expiring ? contract::kExpiringFramePrefixBytes : contract::kFramePrefixBytes;
    if (payload.size() < pixels) throw std::runtime_error("invalid_rgba_frame");
    const auto w = read_u32(payload.data() +
        (observed ? contract::kObservedFramePrefixWidthOffset :
         expiring ? contract::kExpiringFramePrefixWidthOffset : contract::kFramePrefixWidthOffset));
    const auto h = read_u32(payload.data() +
        (observed ? contract::kObservedFramePrefixHeightOffset :
         expiring ? contract::kExpiringFramePrefixHeightOffset : contract::kFramePrefixHeightOffset));
    if (!w || !h || w > contract::kMaxSide || h > contract::kMaxSide ||
            payload.size() != pixels + w*h*contract::kRgbaBytes)
        throw std::runtime_error("invalid_rgba_frame");
    FrameView frame{w, h, 0, payload.data() + pixels};
    if (expiring) frame.expiry = read_u64(payload.data() + contract::kExpiringFramePrefixExpiresNsOffset);
    if (observed) {
        frame.observed = true;
        frame.frame_id = read_u64(payload.data() + contract::kObservedFramePrefixFrameIdOffset);
        frame.observed_ns = read_u64(payload.data() + contract::kObservedFramePrefixObservedNsOffset);
        frame.expiry = read_u64(payload.data() + contract::kObservedFramePrefixExpiresNsOffset);
    }
    return frame;
}
inline float read_f32(const std::uint8_t* p) {
    const std::uint32_t bits = read_u32(p);
    float value;
    static_assert(sizeof value == sizeof bits);
    std::memcpy(&value, &bits, sizeof value);
    return value;
}
// One box of a frame whose boxes have a panel each (kOpcodeObservedBoxes): where its picture is on the panel the layout
// describes, in that panel's pixels and parts of them, how much of it is there, how much of its green, how it comes to stand
// there (kBoxPlaced and the next three), and its new picture, if it has one (rgba, in the packet).
struct BoxPlace {
    std::uint32_t slot = 0;
    float left = 0, top = 0, right = 0, bottom = 0, alpha = 1, green = 1;
    std::uint32_t how = sightcircuit_contract::kBoxPlaced, width = 0, height = 0;
    const std::uint8_t* rgba = nullptr;
};
struct BoxesView { FrameView frame; std::vector<BoxPlace> boxes; };
inline BoxesView decode_boxes(const std::vector<std::uint8_t>& payload) {
    namespace contract = sightcircuit_contract;
    const auto refuse = [] { throw std::runtime_error("invalid_boxes_frame"); };
    if (payload.size() < contract::kObservedBoxesPrefixBytes) refuse();
    BoxesView view{FrameView{0, 0, read_u64(payload.data() + contract::kObservedBoxesPrefixExpiresNsOffset), nullptr}, {}};
    view.frame.observed = true;
    view.frame.frame_id = read_u64(payload.data() + contract::kObservedBoxesPrefixFrameIdOffset);
    view.frame.observed_ns = read_u64(payload.data() + contract::kObservedBoxesPrefixObservedNsOffset);
    const auto count = read_u32(payload.data() + contract::kObservedBoxesPrefixCountOffset);
    std::size_t pixels = contract::kObservedBoxesPrefixBytes + std::size_t(count)*contract::kBoxPlaceBytes;
    if (!count || count > contract::kBoxPanelMaxBoxes || payload.size() < pixels) refuse();
    bool named[contract::kBoxPanelMaxBoxes]{};
    // Beside the panel as far as it is wide, and no further: a picture that is moved or grows may reach beyond its edge.
    const float wide = float(contract::kBoxPanelWidthPx), high = float(contract::kBoxPanelHeightPx);
    const auto within = [](float low, float end, float size) { return low >= -size && end <= 2*size && end-low >= 1; };
    const auto part = [](float much) { return much > 0 && much <= 1; };  // Written so that "not a number" fails them.
    for (std::uint32_t at = 0; at < count; ++at) {
        const auto* p = payload.data() + contract::kObservedBoxesPrefixBytes + std::size_t(at)*contract::kBoxPlaceBytes;
        BoxPlace box{read_u32(p + contract::kBoxPlaceSlotOffset), read_f32(p + contract::kBoxPlaceLeftOffset),
                     read_f32(p + contract::kBoxPlaceTopOffset), read_f32(p + contract::kBoxPlaceRightOffset),
                     read_f32(p + contract::kBoxPlaceBottomOffset), read_f32(p + contract::kBoxPlaceAlphaOffset),
                     read_f32(p + contract::kBoxPlaceGreenOffset), read_u32(p + contract::kBoxPlaceHowOffset),
                     read_u32(p + contract::kBoxPlaceWidthOffset), read_u32(p + contract::kBoxPlaceHeightOffset), nullptr};
        if (box.slot >= contract::kBoxPanelMaxBoxes || named[box.slot] || !within(box.left, box.right, wide) ||
                !within(box.top, box.bottom, high) || !part(box.alpha) || !part(box.green) || !box.width != !box.height ||
                box.how > contract::kBoxAnother || (box.how == contract::kBoxAnother && !box.width) ||
                ((box.how == contract::kBoxRests || box.how == contract::kBoxStays) && box.width) || box.width > contract::kBoxPanelWidthPx || box.height > contract::kBoxPanelHeightPx) refuse();
        named[box.slot] = true;
        if (box.width) {
            const std::size_t bytes = std::size_t(box.width)*box.height*contract::kRgbaBytes;
            if (payload.size()-pixels < bytes) refuse();
            box.rgba = payload.data() + pixels;
            pixels += bytes;
        }
        view.boxes.push_back(box);
    }
    if (pixels != payload.size()) refuse();
    return view;
}
inline bool deadline_current(const FrameView& frame, std::uint64_t now) {
    if (!frame.expiry || frame.expiry > now + sightcircuit_contract::kMaxDisplayAgeNs)
        throw std::runtime_error("invalid_frame_expiry");
    return frame.expiry > now;
}
// The two modes that read the stream protocol, and what each accepts: validation, which presents nothing, and
// the fixed HUD, the one real-output mode, which clears each tile at its deadline. The replay stream's real
// output (--stdin), which took no deadline, is removed (work-order item L24).
enum class StreamMode { Validation, FixedHud };
// The largest payload any packet may announce: the longest frame prefix and the largest frame.
constexpr std::uint32_t kMaxPayloadBytes = sightcircuit_contract::kObservedFramePrefixBytes +
    sightcircuit_contract::kMaxSide*sightcircuit_contract::kMaxSide*sightcircuit_contract::kRgbaBytes;
static_assert(sightcircuit_contract::kObservedFramePrefixBytes >= sightcircuit_contract::kExpiringFramePrefixBytes &&
              sightcircuit_contract::kObservedFramePrefixBytes >= sightcircuit_contract::kFramePrefixBytes);
// And of a frame whose boxes have a panel each: as many boxes as there can be, each with a picture as large as the panel.
constexpr std::uint32_t kMaxBoxesPayloadBytes = sightcircuit_contract::kObservedBoxesPrefixBytes +
    sightcircuit_contract::kBoxPanelMaxBoxes*(sightcircuit_contract::kBoxPlaceBytes + sightcircuit_contract::kBoxPanelWidthPx*
    sightcircuit_contract::kBoxPanelHeightPx*sightcircuit_contract::kRgbaBytes);
constexpr std::uint32_t kMostBoxes = sightcircuit_contract::kBoxPanelMaxBoxes;  // That can be up at once.
// Whether this process gives each box a panel of its own (written once by the entry point, before the first packet is read).
// It then takes frames of boxes and no others, and otherwise every other frame and none of these.
inline bool a_panel_each = false;
// The named refusal of a packet header in this mode, or nullptr when the packet is taken. The fixed HUD's
// placement is compiled in and each of its frames must carry its observation time, identity and deadline, so
// it takes the observed frame alone: no settings packet, no frame without a deadline, and no expiring frame
// of the validation layout, whose deadline the bridge could not tie to an observation.
inline const char* packet_refusal(StreamMode mode, std::uint32_t kind, std::uint32_t size) {
    namespace contract = sightcircuit_contract;
    if (kind == contract::kOpcodeObservedBoxes)
        return mode != StreamMode::FixedHud || !a_panel_each ? "boxes_need_a_panel_each" :
               size < contract::kObservedBoxesPrefixBytes || size > kMaxBoxesPayloadBytes ? "invalid_packet_size" : nullptr;
    if (size > kMaxPayloadBytes || (kind != contract::kOpcodeFrame && kind != contract::kOpcodeSettings &&
                                    kind != contract::kOpcodeStop && kind != contract::kOpcodeExpiringFrame &&
                                    kind != contract::kOpcodeVisibility && kind != contract::kOpcodeObservedFrame))
        return "invalid_packet_header";
    if ((kind == contract::kOpcodeSettings && size != contract::kSettingsBytes) ||
            (kind == contract::kOpcodeStop && size) ||
            (kind == contract::kOpcodeVisibility && size != contract::kVisibilityBytes) ||
            (kind == contract::kOpcodeFrame && size < contract::kFramePrefixBytes))
        return "invalid_packet_size";
    if (mode == StreamMode::FixedHud) {
        if (kind == contract::kOpcodeSettings) return "fixed_hud_refuses_settings";
        if (kind == contract::kOpcodeFrame || kind == contract::kOpcodeExpiringFrame)
            return "fixed_hud_requires_observed_frame";
        if (kind == contract::kOpcodeObservedFrame && a_panel_each) return "a_panel_each_requires_boxes";
    }
    // The validation stream keeps the name it has always given a short expiring packet.
    if (kind == contract::kOpcodeExpiringFrame && size < contract::kExpiringFramePrefixBytes)
        return "expiring_frames_validation_only";
    if (kind == contract::kOpcodeObservedFrame && size < contract::kObservedFramePrefixBytes)
        return "invalid_packet_size";
    return nullptr;
}
// The fixed geometries a run can be pinned to (work-order item B3): each a tile size and a head-fixed placement
// from the generated contract, the strip first. A layout changes what size of frame is taken, where the overlay
// is placed and what the report names; the packet rules, the deadline, the acknowledgements, the hide and the
// watchdogs are the same code for every layout and never read it.
struct FixedLayout {
    const char* id;
    const char* digest;
    std::uint32_t width, height;
    float panel_width_m, distance_m, x_m, y_m, opacity;
};
constexpr FixedLayout kFixedLayouts[] = {
    {sightcircuit_contract::kHudLayoutId, sightcircuit_contract::kHudConfigDigest,
     sightcircuit_contract::kHudWidthPx, sightcircuit_contract::kHudHeightPx,
     sightcircuit_contract::kHudPanelWidthM, sightcircuit_contract::kHudDistanceM,
     sightcircuit_contract::kHudXM, sightcircuit_contract::kHudYM, sightcircuit_contract::kHudOpacity},
    {sightcircuit_contract::kBoxPanelLayoutId, sightcircuit_contract::kBoxPanelConfigDigest,
     sightcircuit_contract::kBoxPanelWidthPx, sightcircuit_contract::kBoxPanelHeightPx,
     sightcircuit_contract::kBoxPanelPanelWidthM, sightcircuit_contract::kBoxPanelDistanceM,
     sightcircuit_contract::kBoxPanelXM, sightcircuit_contract::kBoxPanelYM, sightcircuit_contract::kBoxPanelOpacity},
};
constexpr int kFixedLayoutCount = int(sizeof kFixedLayouts / sizeof kFixedLayouts[0]);
constexpr int kStripLayout = 0, kNoLayout = -1;
constexpr bool layout_within_limits(const FixedLayout& layout) {
    namespace contract = sightcircuit_contract;
    return layout.width >= 1 && layout.width <= contract::kMaxSide &&
           layout.height >= 1 && layout.height <= contract::kMaxSide &&
           layout.panel_width_m >= contract::kPanelWidthMin && layout.panel_width_m <= contract::kPanelWidthMax &&
           layout.distance_m >= contract::kPanelDistanceMin && layout.distance_m <= contract::kPanelDistanceMax &&
           layout.x_m >= contract::kPanelXMin && layout.x_m <= contract::kPanelXMax &&
           layout.y_m >= contract::kPanelYMin && layout.y_m <= contract::kPanelYMax &&
           layout.opacity >= contract::kPanelOpacityMin && layout.opacity <= contract::kPanelOpacityMax;
}
constexpr bool every_layout_within_limits() {
    for (const FixedLayout& layout : kFixedLayouts)
        if (!layout_within_limits(layout)) return false;
    return true;
}
// A table with any layout outside the limits every settings packet is held to does not compile.
static_assert(every_layout_within_limits());
// The index of the layout named `id`, or kNoLayout.
inline int layout_index(const char* id) {
    for (int index = 0; index < kFixedLayoutCount; ++index)
        if (!std::strcmp(id, kFixedLayouts[index].id)) return index;
    return kNoLayout;
}
// Whether its picture is of boxes, so that each of them can have a panel of its own (a_panel_each).
inline bool holds_boxes(const FixedLayout& layout) { return !std::strcmp(layout.id, sightcircuit_contract::kBoxPanelLayoutId); }
// The layout this process was launched with ("--layout ID"): written once by the entry point, before the first
// packet is read, and only read afterwards. kNoLayout when none was named.
inline int pinned_layout = kNoLayout;
// The layout whose size rule applies: the named one; without a name the strip in the fixed HUD and none in the
// other streams, as before layouts existed.
inline const FixedLayout* layout_in_force(StreamMode mode) {
    if (pinned_layout != kNoLayout) return &kFixedLayouts[pinned_layout];
    return mode == StreamMode::FixedHud ? &kFixedLayouts[kStripLayout] : nullptr;
}
// A run pinned to a layout presents that layout's tile and nothing else. A run that named its layout also says
// when a refused frame has exactly the size of another layout: its sender drew for the wrong one.
inline void check_frame_size(StreamMode mode, const FrameView& frame) {
    const FixedLayout* layout = layout_in_force(mode);
    if (!layout || (frame.width == layout->width && frame.height == layout->height)) return;
    if (pinned_layout != kNoLayout)
        for (const FixedLayout& other : kFixedLayouts)
            if (frame.width == other.width && frame.height == other.height)
                throw std::runtime_error("frame_for_other_layout");
    throw std::runtime_error("fixed_hud_frame_size");
}
// What becomes of an arriving frame.
enum class Arrival {
    Present,         // may be presented; its deadline is committed once its pixels are
    Expired,         // its deadline had passed when the bridge observed it: refused, never presented
    Stale,           // older than the frame already taken (a lower identity or an earlier observation): refused
    Retransmission,  // the frame already taken, sent again unchanged: ignored, its deadline stays where it was
};
// The deadline of the presented frame, and the identity and observation time of the last frame taken.
//
// A frame is judged when the bridge observes it and committed only once its pixels are presented, so a
// slow upload can never leave a deadline standing for pixels that are not up, nor hide a tile's expiry
// behind its successor's deadline.
//
// An observed frame carries its identity and the time its source was observed. Its deadline may not be later
// than that observation plus the contract's maximum display age, its observation may not lie in the future
// (beyond a small tolerance) and neither its identity nor its observation may go backwards. A deadline
// is therefore renewed only by a frame with a newer identity, and never beyond one maximum display age after
// what that frame says it observed. The same identity again is a retransmission and changes nothing; the
// same identity with another observation or deadline is a contradiction and ends the run.
//
// The validation layout (kOpcodeExpiringFrame) carries a deadline alone; the bound there is one maximum
// display age from arrival, as it has always been.
struct FrameDeadline {
    std::uint64_t expiry = 0;  // of the presented frame; zero while nothing with a deadline is presented
    bool identified = false;   // an observed frame has been taken; the three values below are its own
    std::uint64_t frame_id = 0, observed_ns = 0, frame_expiry = 0;

    Arrival judge(const FrameView& frame, bool expiring, std::uint64_t now) const {
        namespace contract = sightcircuit_contract;
        if (!expiring) return Arrival::Present;
        if (!frame.observed) return deadline_current(frame, now) ? Arrival::Present : Arrival::Expired;
        if (!frame.expiry || frame.expiry <= frame.observed_ns ||
                frame.expiry - frame.observed_ns > contract::kMaxDisplayAgeNs)
            throw std::runtime_error("invalid_frame_expiry");
        if (frame.observed_ns > now && frame.observed_ns - now > contract::kObservationFutureToleranceNs)
            throw std::runtime_error("frame_observed_in_future");
        if (identified && frame.frame_id == frame_id) {
            if (frame.observed_ns != observed_ns || frame.expiry != frame_expiry)
                throw std::runtime_error("frame_identity_changed");
            return Arrival::Retransmission;
        }
        if (identified && (frame.frame_id < frame_id || frame.observed_ns < observed_ns)) return Arrival::Stale;
        return frame.expiry > now ? Arrival::Present : Arrival::Expired;
    }
    // The frame's pixels are presented: its deadline now stands. A frame without a deadline (the replay
    // opcode) clears it.
    void commit(const FrameView& frame, bool expiring) {
        expiry = expiring ? frame.expiry : 0;
        if (frame.observed) {
            identified = true;
            frame_id = frame.frame_id; observed_ns = frame.observed_ns; frame_expiry = frame.expiry;
        }
    }
    // The deadline that has passed at `now`, once (it is cleared), or zero.
    std::uint64_t due(std::uint64_t now) {
        if (!expiry || now < expiry) return 0;
        const auto passed = expiry;
        expiry = 0;
        return passed;
    }
    // Whether `passed` (a value due() returned) was the deadline of the identified frame.
    bool names(std::uint64_t passed) const { return identified && passed == frame_expiry; }
};
template <class Target> void dispatch_frame(Target& target, const FrameView& frame) {
    target.frame(frame.width, frame.height, frame.rgba);
}
struct Retirement {
    bool hidden = false, texture_cleared = false, destroyed = false;
    bool ok() const { return hidden && texture_cleared && destroyed; }
};
template <class Hide, class Clear, class Destroy>
Retirement retire_overlay(Hide hide, Clear clear, Destroy destroy) {
    // A failed earlier call must not prevent later cleanup attempts.
    Retirement result;
    result.hidden = hide();
    result.texture_cleared = clear();
    result.destroyed = destroy();
    return result;
}
} // namespace sightcircuit_overlay
