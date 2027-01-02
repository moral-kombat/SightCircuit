// Overlay bridge, boxes unit: a panel for each box (work-order item L51). Where each box of a
// frame stands, and which may stay where it stands from before; which of a box's two panels
// gets its next picture; and when the two change places. What the runtime knows is not said again.
#include "overlay_bridge.hpp"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <limits>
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
    const bool there = one.told.in_view && stand.at.room == one.told.at.room && std::equal(&now[0][0],&now[0][0]+12,&was[0][0]);
    one.told.at = stand.at;  // Its size too, where that alone is another.
    if (there) return;
    if (stand.at.room) check(api->SetOverlayTransformAbsolute(one.handle,vr::TrackingUniverseStanding,&stand.at.matrix),
                             "SetOverlayTransformAbsolute");
    else with_head(one,stand.at.matrix);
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
    return std::all_of(boxes.begin(),boxes.end(),[&](const BoxPlace& box) { return box.rgba || (!boxes_missed && stands[box.slot].used); });
}
void Overlay::arrange(const std::vector<BoxPlace>& boxes, std::uint64_t until_ns) {
    if (retirement_attempted) throw std::runtime_error("upload_after_retirement");  // Nothing after it began.
    boxes_until_ns = until_ns;
    std::array<bool,kStands> goes_on{};  // After a refused frame nobody knows whose picture is in a slot: then none does.
    for (const auto& box : boxes) goes_on[box.slot] = stands[box.slot].used && box.how != contract::kBoxAnother && !boxes_missed;
    boxes_missed = false;
    for (unsigned slot = 0; slot < kStands; ++slot) if (!goes_on[slot]) leave(slot);
    vr::HmdMatrix34_t head{};
    const bool known = taken_ns > kCameraDelayMs*1000000ULL && places.at(taken_ns-kCameraDelayMs*1000000ULL,head);
    // One of the large panel's pixels, a metre ahead; and the way to a point of it, as seen from the headset.
    const float pixel = config.width/config.distance/float(picture_width);
    const auto way = [&](float x, float y) {
        return Ray{config.x/config.distance+(x-float(picture_width)/2)*pixel, config.y/config.distance-(y-float(picture_height)/2)*pixel};
    };
    // Where each box belongs, and where it is to stand: there, or where it stands. All as seen from the headset.
    struct Spot {
        Placing belongs, stands;
        bool left = false;  // It is left where it stands.
        bool seen = true;   // It is known where it is seen: between these sides of the large panel.
        bool out = false;   // It is taken out of view.
        float side[4]{}, far = 0;
    };
    std::vector<Spot> spots(boxes.size());
    const auto waits = [&](std::size_t at) { return boxes[at].how == contract::kBoxStays; };
    // Whether two boxes cover a part of the same, as far as it is known where they are seen; and the corners of that part.
    const auto both_cover = [&](std::size_t one, std::size_t other, std::array<Ray,4>& part) {
        const auto &a = spots[one], &b = spots[other];
        const float left = std::max(a.side[0],b.side[0]), top = std::max(a.side[1],b.side[1]),
                    right = std::min(a.side[2],b.side[2]), bottom = std::min(a.side[3],b.side[3]);
        part = {way(left,top),way(right,top),way(left,bottom),way(right,bottom)};
        return a.seen && b.seen && left < right && top < bottom;
    };
    std::array<Ray,4> part{};
    for (std::size_t at = 0; at < boxes.size(); ++at) {
        const auto& box = boxes[at];
        const auto& stand = stands[box.slot];
        const auto& told = of_stand(box.slot,stand.on).told;
        auto& spot = spots[at];
        const bool stands_there = stand.shown && !stand.since_ns && told.at.room;  // In the room, with its newest picture.
        const auto there = seen_from(head,told.at);
        std::array<Ray,4> is{}, should{};
        const bool in_sight = known && stands_there && corners(there,is);
        spot.side[0] = box.left; spot.side[1] = box.top; spot.side[2] = box.right; spot.side[3] = box.bottom;
        if (waits(at)) {  // Where it is on this panel the frame cannot say: how far the head has turned the app does not know.
            spot.left = true; spot.seen = in_sight; spot.out = known && !in_sight; spot.stands = there;
            if (!in_sight) continue;
            const auto [low,high] = std::minmax({is[0].right,is[1].right,is[2].right,is[3].right});
            const auto [under,over] = std::minmax({is[0].up,is[1].up,is[2].up,is[3].up});
            const auto origin = way(0,0);
            spot.side[0] = (low-origin.right)/pixel; spot.side[1] = (origin.up-over)/pixel;
            spot.side[2] = (high-origin.right)/pixel; spot.side[3] = (origin.up-under)/pixel;
            continue;
        }
        // Nearer than each that lies behind it, where both are. By a public report (SteamVR-for-Linux, number 1039) a panel
        // hides what of another is further away. The middles may have another order: where a runtime draws by those
        // (openvr.h), a line runs over the other box and not under it, and nothing more.
        spot.far = config.distance*farther();
        for (std::size_t behind = 0; behind < at; ++behind) if (!waits(behind) && both_cover(at,behind,part))
            spot.far = std::min(spot.far,spots[behind].far*(1-kNearer));
        const auto middle = way((box.left+box.right)/2,(box.top+box.bottom)/2);
        auto& m = spot.belongs.matrix.m;
        m[0][0] = m[1][1] = m[2][2] = 1;
        m[0][3] = middle.right*spot.far; m[1][3] = middle.up*spot.far; m[2][3] = -spot.far;
        spot.belongs.wide = (box.right-box.left)*pixel*spot.far;
        spot.belongs.high = (box.bottom-box.top)*pixel*spot.far;
        // One whose thing rests is left where it stands if it is right there, or if nobody knows where the headset was.
        if (box.how == contract::kBoxRests && stands_there) {
            spot.left = !known || (in_sight && corners(spot.belongs,should));
            for (unsigned side = 0; side < 4 && known; ++side)
                spot.left = spot.left && std::fabs(is[side].right-should[side].right) < kRestsPx*pixel &&
                            std::fabs(is[side].up-should[side].up) < kRestsPx*pixel;
        }
        spot.stands = spot.left ? there : spot.belongs;
    }
    // And if it is in front of those that it covers, or behind, as they are named. Else both have their places anew. Where
    // the headset was unknown, one of the two goes with the head then, and so does the other.
    for (bool again = true; again;) {
        again = false;
        for (std::size_t at = 0; at < boxes.size(); ++at) for (std::size_t behind = 0; behind < at; ++behind) {
            if (waits(at) || waits(behind) || (!spots[at].left && !spots[behind].left) || !both_cover(at,behind,part)) continue;
            if (known ? std::all_of(part.begin(),part.end(),[&](const Ray& ray) {
                            return ahead(spots[at].stands,ray) < ahead(spots[behind].stands,ray)*(1-kInFront); })
                      : spots[at].left && spots[behind].left) continue;
            for (const auto one : {at,behind}) { spots[one].left = false; spots[one].stands = spots[one].belongs; }
            again = true;
        }
    }
    // One whose thing is lost is before those found again, or behind them, by going nearer or further away, smaller or larger
    // by as much: to the last line it is seen as before. Where that is not enough it goes: one that is found is not hidden for
    // it. From back to front: the next that waits goes by where this one is then.
    for (std::size_t at = 0; at < boxes.size(); ++at) if (waits(at) && spots[at].seen) {
        auto& spot = spots[at];
        bool holds = true;
        float least = 0, most = std::numeric_limits<float>::max();  // So many times as far away.
        for (std::size_t other = 0; other < boxes.size(); ++other) {
            if (other == at || (waits(other) && (other > at || spots[other].out)) || !both_cover(at,other,part)) continue;
            for (const auto& ray : part) {
                const float it = ahead(spot.stands,ray), that = ahead(spots[other].stands,ray);
                if (!(it > 0) || !(that > 0)) continue;
                if (other > at) { holds = holds && that < it*(1-kInFront); least = std::max(least,that/(1-kNearer)/it); }
                else { holds = holds && it < that*(1-kInFront); most = std::min(most,that*(1-kNearer)/it); }
            }
        }
        if (holds) continue;
        const float by = least > most ? least : std::clamp(1.0F,least,most);
        spot.out = !(by > 1/kAsFar && by < kAsFar);
        if (spot.out) continue;
        spot.left = false;
        spot.belongs = spot.stands;
        for (auto& row : spot.belongs.matrix.m) row[3] *= by;
        spot.belongs.wide *= by; spot.belongs.high *= by;
        spot.stands = spot.belongs;
    }
    for (std::size_t at = 0; at < boxes.size(); ++at) {
        const auto& box = boxes[at];
        auto& stand = stands[box.slot];
        ++picture_counts.boxes;
        stand.used = true;
        stand.alpha = box.alpha*config.alpha;
        stand.green = box.green;
        // Counted whether it is left where it stands or not: that depends on how the head has moved, and no report says it.
        if (!waits(at)) ++(known ? picture_counts.in_room : picture_counts.with_head);
        if (!spots[at].left) {
            stand.at = spots[at].belongs;
            if ((stand.at.room = known)) stand.at.matrix = together(head,stand.at.matrix);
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
        if (stand.since_ns) { light(of_stand(box.slot,stand.on),stand); continue; }
        stand.until_ns = until_ns;
        if (spots[at].out) away(of_stand(box.slot,stand.on));
        else put(of_stand(box.slot,stand.on),stand);
    }
}
void Overlay::turn_boxes() {
    if (monotonic_ns() >= boxes_until_ns) return;  // What the last frame said is over: nothing of it comes up any more.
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
