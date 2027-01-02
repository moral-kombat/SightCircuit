// Overlay bridge, boxes unit: a panel for each box (work-order item L51). Where each box of a
// frame stands, and which may stay where it stands from before; which of a box's two panels
// gets its next picture; and when the two change places. What the runtime knows is not said again.
#include "overlay_bridge.hpp"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <stdexcept>
#include <vector>

namespace sightcircuit_bridge {
using sightcircuit_overlay::BoxPlace;
namespace {
// A direction from the headset: so far to the right and up for each metre ahead.
struct Ray { float right, up; };
// The other way round of together(): what stands there, as seen from that place of the headset.
Placing seen_from(const vr::HmdMatrix34_t& head, const Placing& there) noexcept {
    Placing seen = there;
    for (unsigned row = 0; row < 3; ++row) for (unsigned column = 0; column < 4; ++column) {
        seen.matrix.m[row][column] = 0;
        for (unsigned at = 0; at < 3; ++at)
            seen.matrix.m[row][column] += head.m[at][row]*(there.matrix.m[at][column]-(column == 3 ? head.m[at][3] : 0));
    }
    return seen;
}
// How many metres ahead a ray meets a panel.
float ahead(const Placing& panel, Ray ray) noexcept {
    const auto& m = panel.matrix.m;  // Its third side is the way it looks.
    return (m[0][3]*m[0][2]+m[1][3]*m[1][2]+m[2][3]*m[2][2])/(ray.right*m[0][2]+ray.up*m[1][2]-m[2][2]);
}
float away_by(const Placing& panel) noexcept { const auto& m = panel.matrix.m; return std::hypot(m[0][3],m[1][3],m[2][3]); }
// The corners of a panel; false when one of them is not before the headset.
bool corners(const Placing& panel, std::array<Ray,4>& seen) noexcept {
    const auto& m = panel.matrix.m;
    for (unsigned at = 0; at < 4; ++at) {
        const float across = (at%2 ? 0.5F : -0.5F)*panel.wide, along = (at/2 ? 0.5F : -0.5F)*panel.high;
        const auto side = [&](unsigned row) { return m[row][0]*across+m[row][1]*along+m[row][3]; };
        if (!(side(2) < -0.1F)) return false;
        seen[at] = {side(0)/-side(2),side(1)/-side(2)};
    }
    return true;
}
// Whether two panels that cover a part of the same have an order: one that gets its place from this frame, or stands there.
bool ordered(const BoxPlace& one, const BoxPlace& other) noexcept {
    return one.how != contract::kBoxStays && other.how != contract::kBoxStays && one.left < other.right && other.left < one.right &&
           one.top < other.bottom && other.top < one.bottom;
}
} // namespace
std::uint64_t Overlay::load_bound() const noexcept {
    return (silent >= kLoadsAsked ? kLoadPauseMs : says_loaded ? kLoadBoundMs : kLoadAskedMs)*1000000ULL;
}
void Overlay::light(Panel& one, const Stand& stand) {
    if (!(std::fabs(stand.alpha-one.told.alpha) < 0.002F)) {
        check(api->SetOverlayAlpha(one.handle,stand.alpha), "SetOverlayAlpha");
        one.told.alpha = stand.alpha;
    }
    if (!(std::fabs(stand.green-one.told.green) < 0.002F)) {
        check(api->SetOverlayColor(one.handle,1.0F,stand.green,1.0F), "SetOverlayColor");
        one.told.green = stand.green;
    }
}
void Overlay::put(Panel& one, const Stand& stand) {
    light(one,stand);  // All else first: what comes into view has it then.
    // A panel is as high as its width and its picture's shape say; a picture that is drawn out more one way than the other
    // has pixels that are not square ("2.0 means the texels are twice as wide as they are tall", openvr.h).
    const float aspect = (stand.at.wide/float(one.wide))/(stand.at.high/float(one.high));
    if (std::fabs(aspect-one.told.aspect) > 0.0005F) {
        check(api->SetOverlayTexelAspect(one.handle,aspect), "SetOverlayTexelAspect");
        one.told.aspect = aspect;
    }
    if (std::fabs(stand.at.wide-one.told.width) > 0.0001F) {  // A twentieth of one of the large panel's pixels.
        check(api->SetOverlayWidthInMeters(one.handle,stand.at.wide), "SetOverlayWidthInMeters");
        one.told.width = stand.at.wide;
    }
    const auto& now = stand.at.matrix.m;
    const auto& was = one.told.at.matrix.m;
    if (one.told.in_view && stand.at.room == one.told.at.room && std::equal(&now[0][0],&now[0][0]+12,&was[0][0])) return;
    if (stand.at.room) check(api->SetOverlayTransformAbsolute(one.handle,vr::TrackingUniverseStanding,&stand.at.matrix),
                             "SetOverlayTransformAbsolute");
    else with_head(one,stand.at.matrix);
    one.told.at = stand.at;
    one.told.in_view = true;
}
void Overlay::away(Panel& one) {
    if (!one.told.in_view) return;
    with_head(one,behind_the_head(config,farther()));
    one.told.in_view = false;
}
void Overlay::leave(unsigned slot) {
    away(of_stand(slot,0));
    away(of_stand(slot,1));
    const auto on = stands[slot].on;
    stands[slot] = {};
    stands[slot].on = on;
}
void Overlay::put_away() {
    for (unsigned slot = 0; slot < kStands; ++slot) if (!stands[slot].shown) { away(of_stand(slot,0)); away(of_stand(slot,1)); }
}
void Overlay::forget_boxes() noexcept {
    for (auto& stand : stands) { const auto on = stand.on; stand = {}; stand.on = on; }
}
bool Overlay::have_pictures(const std::vector<BoxPlace>& boxes) noexcept {
    const bool all = std::all_of(boxes.begin(),boxes.end(),[](const BoxPlace& box) { return box.rgba != nullptr; });
    if (all) boxes_missed = false;
    return all || (!boxes_missed && std::all_of(boxes.begin(),boxes.end(),[&](const BoxPlace& box) { return box.rgba || stands[box.slot].used; }));
}
void Overlay::arrange(const std::vector<BoxPlace>& boxes, std::uint64_t until_ns) {
    if (retirement_attempted) throw std::runtime_error("upload_after_retirement");  // Nothing after it began.
    boxes_until_ns = until_ns;
    std::array<bool,kStands> goes_on{};
    for (const auto& box : boxes) goes_on[box.slot] = stands[box.slot].used && box.how != contract::kBoxAnother;
    for (unsigned slot = 0; slot < kStands; ++slot) if (!goes_on[slot]) leave(slot);
    vr::HmdMatrix34_t head{};
    const bool known = taken_ns > kCameraDelayMs*1000000ULL && places.at(taken_ns-kCameraDelayMs*1000000ULL,head);
    // Where each box belongs, and where it is to stand: there, or where it stands. All as seen from the headset.
    const float pixel = config.width/config.distance/float(picture_width);  // One of the large panel's, a metre ahead.
    struct Spot { Placing belongs, stands; bool left = false; float slant = 1, far = 0; };
    std::vector<Spot> spots(boxes.size());
    for (std::size_t at = 0; at < boxes.size(); ++at) {
        const auto& box = boxes[at];
        auto& spot = spots[at];
        const Ray middle{config.x/config.distance+((box.left+box.right)/2-float(picture_width)/2)*pixel,
                         config.y/config.distance-((box.top+box.bottom)/2-float(picture_height)/2)*pixel};
        spot.slant = std::hypot(1.0F,middle.right,middle.up);
        spot.far = config.distance*farther();
        // Nearer than each that lies behind it: its plane, and its middle too. By a public report (SteamVR-for-Linux, number
        // 1039) a panel hides what of another is further away; and openvr.h has those drawn first whose middles are.
        for (std::size_t behind = 0; behind < at; ++behind) if (ordered(boxes[behind],box))
            spot.far = std::min(spot.far,spots[behind].far*(1-kNearer)*std::min(1.0F,spots[behind].slant/spot.slant));
        auto& m = spot.belongs.matrix.m;
        m[0][0] = m[1][1] = m[2][2] = 1;
        m[0][3] = middle.right*spot.far; m[1][3] = middle.up*spot.far; m[2][3] = -spot.far;
        spot.belongs.wide = (box.right-box.left)*pixel*spot.far;
        spot.belongs.high = (box.bottom-box.top)*pixel*spot.far;
        spot.stands = spot.belongs;
        // One whose thing rests stays, if its newest picture is seen and it is right there.
        const auto& stand = stands[box.slot];
        const auto& told = of_stand(box.slot,stand.on).told;
        if (box.how != contract::kBoxRests || !known || !stand.shown || stand.since_ns || !told.at.room) continue;
        const auto there = seen_from(head,told.at);
        std::array<Ray,4> is{}, should{};
        if (!corners(there,is) || !corners(spot.belongs,should)) continue;
        spot.left = true;
        for (unsigned side = 0; side < 4; ++side)
            spot.left = spot.left && std::fabs(is[side].right-should[side].right) < kRestsPx*pixel &&
                        std::fabs(is[side].up-should[side].up) < kRestsPx*pixel;
        if (spot.left) spot.stands = there;
    }
    // And if the order holds with those that it covers: where both are, and by their middles. Else each has its place anew.
    const auto in_front = [&](std::size_t one, std::size_t other) {
        const auto &a = boxes[one], &b = boxes[other];
        const auto &near = spots[one].stands, &far = spots[other].stands;
        for (const float x : {std::max(a.left,b.left),std::min(a.right,b.right)}) for (const float y : {std::max(a.top,b.top),std::min(a.bottom,b.bottom)}) {
            const Ray ray{config.x/config.distance+(x-float(picture_width)/2)*pixel, config.y/config.distance-(y-float(picture_height)/2)*pixel};
            if (!(ahead(near,ray) < ahead(far,ray)*(1-kInFront))) return false;
        }
        return away_by(near) < away_by(far)*(1-kInFront);
    };
    for (bool again = true; again;) {
        again = false;
        for (std::size_t at = 0; at < boxes.size(); ++at) for (std::size_t behind = 0; behind < at; ++behind) {
            if ((!spots[at].left && !spots[behind].left) || !ordered(boxes[behind],boxes[at]) || in_front(at,behind)) continue;
            for (const auto one : {at,behind}) { spots[one].left = false; spots[one].stands = spots[one].belongs; }
            again = true;
        }
    }
    for (std::size_t at = 0; at < boxes.size(); ++at) {
        const auto& box = boxes[at];
        auto& stand = stands[box.slot];
        ++picture_counts.boxes;
        stand.used = true;
        stand.alpha = box.alpha*config.alpha;
        stand.green = box.green;
        if (box.how != contract::kBoxStays && !spots[at].left) {
            stand.at = spots[at].belongs;
            if ((stand.at.room = known)) stand.at.matrix = together(head,stand.at.matrix);
            ++(known ? picture_counts.in_room : picture_counts.with_head);
        }
        if (box.rgba) {
            auto& next = of_stand(box.slot,1-stand.on);  // Behind the wearer's head.
            next.wide = box.width; next.high = box.height;
            const auto began = monotonic_ns();
            check(api->SetOverlayRaw(next.handle,const_cast<std::uint8_t*>(box.rgba),box.width,box.height,4), "SetOverlayRaw");
            expect_loaded(next);
            const auto now = monotonic_ns();
            if (!stand.since_ns) stand.since_ns = now;  // One wait for all that come before the first of them is seen.
            ++picture_counts.copied;
            picture_counts.pixels += std::uint64_t(box.width)*box.height;
            picture_counts.call_ns += now-began;
            picture_counts.call_max_ns = std::max(picture_counts.call_max_ns,now-began);
        }
        if (!stand.shown) continue;
        // One that is seen still, because the newest is not loaded, stays where it stands.
        if (stand.since_ns) light(of_stand(box.slot,stand.on),stand);
        else { stand.until_ns = until_ns; put(of_stand(box.slot,stand.on),stand); }
    }
}
void Overlay::turn_boxes() {
    for (unsigned slot = 0; slot < kStands; ++slot) {
        auto& stand = stands[slot];
        if (!stand.since_ns) continue;
        auto& next = of_stand(slot,1-stand.on);
        vr::VREvent_t e{};
        while (next_event(next,e)) {
            if (e.eventType == vr::VREvent_ImageFailed) throw std::runtime_error("overlay_image_failed");  // It is not shown first.
            if (e.eventType != vr::VREvent_ImageLoaded) deferred_events.push_back({e,next.handle});
        }
        if (!next.loading.empty()) {
            auto bound = stand.since_ns+load_bound();
            if (stand.shown) bound = std::min(bound,stand.until_ns);  // What is seen is not seen for longer than it may be.
            if (monotonic_ns() < bound) continue;
            ++picture_counts.not_loaded;
            ++silent;
        }
        // The new picture first, then the old one's going, as of two panels in turn (present()).
        put(next,stand);
        if (stand.shown) away(of_stand(slot,stand.on));
        stand.on = 1-stand.on;
        stand.shown = true;
        stand.since_ns = 0;
        stand.until_ns = boxes_until_ns;
    }
}
} // namespace sightcircuit_bridge
