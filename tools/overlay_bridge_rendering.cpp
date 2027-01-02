// Overlay bridge, rendering unit: settings decoding and bounds, the
// calibration marker, the upload, show and hide,
// and the validation-only --render-calibration-marker mode. Every size,
// position, gray level, corner id, limit and default comes from the generated
// contract header; this unit keeps no copy of those values.
#include "overlay_bridge.hpp"
#include <algorithm>
#include <cerrno>
#include <cmath>
#include <cstring>
#include <fcntl.h>
#include <iterator>
#include <limits>
#include <stdexcept>
#include <thread>
#include <unistd.h>

namespace sightcircuit_bridge {
namespace {
float f32(const std::uint8_t* p) {
    static_assert(sizeof(float) == 4 && std::numeric_limits<float>::is_iec559);
    const auto bits = read_u32(p);
    float result;
    std::memcpy(&result, &bits, 4);
    return result;
}
void bounded(float value, float low, float high) {
    if (!std::isfinite(value) || value < low || value > high)
        throw std::runtime_error("panel_setting_out_of_range");
}
void write_new_file(const char* path, const std::vector<std::uint8_t>& bytes) {
    // Exclusive creation: never replaces or follows an existing path.
    const int fd=::open(path,O_WRONLY|O_CREAT|O_EXCL|O_CLOEXEC|O_NOFOLLOW,0600);
    if (fd<0) throw std::runtime_error("render_output_open_failed");
    std::size_t done=0;
    while (done<bytes.size()) {
        const auto count=::write(fd,bytes.data()+done,bytes.size()-done);
        if (count<0 && errno==EINTR) continue;
        if (count<=0) { ::close(fd); ::unlink(path); throw std::runtime_error("render_output_write_failed"); }
        done+=static_cast<std::size_t>(count);
    }
    if (::close(fd)) { ::unlink(path); throw std::runtime_error("render_output_close_failed"); }
}
} // namespace

Settings settings(const std::vector<std::uint8_t>& b) {
    if (b.size() != contract::kSettingsBytes) throw std::runtime_error("invalid_settings_size");
    const auto visible = read_u32(b.data()+contract::kSettingsVisibleOffset);
    Settings s{f32(b.data()+contract::kSettingsWidthOffset), f32(b.data()+contract::kSettingsDistanceOffset),
               f32(b.data()+contract::kSettingsXOffset), f32(b.data()+contract::kSettingsYOffset),
               f32(b.data()+contract::kSettingsOpacityOffset), visible != 0};
    bounded(s.width, contract::kPanelWidthMin, contract::kPanelWidthMax);
    bounded(s.distance, contract::kPanelDistanceMin, contract::kPanelDistanceMax);
    bounded(s.x, contract::kPanelXMin, contract::kPanelXMax);
    bounded(s.y, contract::kPanelYMin, contract::kPanelYMax);
    bounded(s.alpha, contract::kPanelOpacityMin, contract::kPanelOpacityMax);
    if (visible > 1) throw std::runtime_error("invalid_visibility");
    return s;
}
Settings hud_settings() {
    // The fixed HUD placement (fixed-edge-hud-v1), from the generated contract alone.
    return Settings{contract::kHudPanelWidthM, contract::kHudDistanceM, contract::kHudXM, contract::kHudYM,
                    contract::kHudOpacity, true};
}
Settings layout_settings(const sightcircuit_overlay::FixedLayout& layout) {
    // A named layout's placement (item B3): the contract's values, visible, and its own opacity. The pixels of a
    // frame are handed to the overlay as they arrive, four bytes each, so their alpha is the sender's.
    return Settings{layout.panel_width_m, layout.distance_m, layout.x_m, layout.y_m, layout.opacity, true};
}
Settings marker_settings() {
    // The marker is shown at the fixed HUD placement and never takes settings from stdin.
    return hud_settings();
}
namespace {
// Where a panel is as seen from the headset: in front of it, unturned; so many times as far away as the settings say.
vr::HmdMatrix34_t before_the_eyes(const Settings& s, float farther) {
    vr::HmdMatrix34_t matrix{};
    matrix.m[0][0] = matrix.m[1][1] = matrix.m[2][2] = 1;
    matrix.m[0][3] = s.x*farther; matrix.m[1][3] = s.y*farther; matrix.m[2][3] = -s.distance*farther;
    return matrix;
}
} // namespace
vr::HmdMatrix34_t behind_the_head(const Settings& s, float farther) {
    auto matrix = before_the_eyes(s,farther);
    matrix.m[2][3] = -matrix.m[2][3];
    return matrix;
}
void Overlay::with_head(Panel& one, const vr::HmdMatrix34_t& matrix) {
    check(api->SetOverlayTransformTrackedDeviceRelative(one.handle,vr::k_unTrackedDeviceIndex_Hmd,&matrix),
          "SetOverlayTransformTrackedDeviceRelative");
}
void Overlay::place(Panel& one) {
    vr::HmdMatrix34_t head{};
    const auto before = before_the_eyes(config,farther());
    if (in_room && taken_ns > kCameraDelayMs*1000000ULL && places.at(taken_ns-kCameraDelayMs*1000000ULL,head)) {
        const auto matrix = together(head,before);
        check(api->SetOverlayTransformAbsolute(one.handle,vr::TrackingUniverseStanding,&matrix), "SetOverlayTransformAbsolute");
        ++picture_counts.in_room;
    } else {
        with_head(one,before);
        picture_counts.with_head += in_room;
    }
}
void Overlay::configure(const Settings& s) {
    config = s;
    each([&](Panel& one) {
        check(api->SetOverlayWidthInMeters(one.handle,s.width*farther()), "SetOverlayWidthInMeters");
        const bool seen = &one == &panel && !by_box;
        one.told = {};
        check(api->SetOverlayAlpha(one.handle,s.alpha), "SetOverlayAlpha");
        with_head(one,seen ? before_the_eyes(s,farther()) : behind_the_head(s,farther()));
    });
    visibility();
}
void Overlay::visibility() {
    if (retirement_attempted) throw std::runtime_error("show_or_hide_after_retirement");  // Nothing after it began.
    if (config.visible && has_image) {
        if (by_box) put_away();  // What is not seen must not come into view with the others.
        // A late upload's return must not initiate a new ShowOverlay.
        // A call that never returns still requires external containment.
        if (calibration_show_deadline_ns && monotonic_ns()>=calibration_show_deadline_ns)
            throw std::runtime_error("calibration_deadline_before_show");
        const auto seq = next_call_seq++;
        each([&](Panel& one) { check(api->ShowOverlay(one.handle), "ShowOverlay"); one.note_show(seq); });
        asked_up_ns = monotonic_ns();
    }
    else {
        note_hide_call();
        auto said = vr::VROverlayError_None;
        each([&](Panel& one) {  // Both, whatever the first one's says.
            if (const auto error = api->HideOverlay(one.handle); error != vr::VROverlayError_None) said = error;
        });
        check(said, "HideOverlay");  // A refusal ends the run.
    }
}
void Overlay::upload(std::uint32_t w, std::uint32_t h, const void* rgba) {
    if (retirement_attempted) throw std::runtime_error("upload_after_retirement");  // Nothing after it began.
    const auto* bytes = static_cast<const std::uint8_t*>(rgba);
    const std::size_t size = std::size_t(w)*h*contract::kRgbaBytes;
    // A picture that is up already (has_image: not withdrawn since) is not given again, shared or as a copy in turn; its
    // deadline is the stream's. Copies to one panel go as they always have, and so does every way that shows each.
    if (given_once() && has_image && last_picture.size()==size && !std::memcmp(last_picture.data(),bytes,size)) {
        ++picture_counts.unchanged;
        if (in_room) place(panel);  // Of another camera frame: what it shows goes along with the head, or nothing has moved.
        return;
    }
    const auto began = monotonic_ns();
    bool given = false;
    if (pictures->ready()) {
        vr::Texture_t texture{};
        if (!pictures->write(rgba,texture)) copies_from_now(std::string(pictures->reason));
        else if (const auto error = api->SetOverlayTexture(panel.handle,&texture); error == vr::VROverlayError_None) {
            given = true;
            ++picture_counts.named;
            last_picture.assign(bytes,bytes+size);
        } else copies_from_now(std::string("SetOverlayTexture:")+api->GetOverlayErrorNameFromEnum(error));
    }
    if (!given) {
        const auto to = in_turn() ? spare.handle : panel.handle;
        check(api->SetOverlayRaw(to,const_cast<void*>(rgba),w,h,4), "SetOverlayRaw");
        ++picture_counts.copied;
        picture_counts.pixels += std::uint64_t(w)*h;
        if (in_turn()) {
            fresh_on_spare = true;
            last_picture.assign(bytes,bytes+size);
            expect_loaded(spare);
        }
    }
    const auto took = monotonic_ns()-began;
    picture_counts.call_ns += took;
    picture_counts.call_max_ns = std::max(picture_counts.call_max_ns,took);
    if (in_turn()) await_loaded();
}
void Overlay::expect_loaded(Panel& one, bool clear) {
    const auto now = monotonic_ns();
    while (!one.loading.empty() && now-one.loading.front().ns >= kLoadBoundMs*1000000ULL) one.loading.pop_front();
    one.loading.push_back({now,clear});
}
void Overlay::clear_both() {
    const auto w = by_box ? 16U : picture_width, h = by_box ? 16U : picture_height;  // Ten panels get a small one each.
    std::vector<std::uint8_t> clear(std::size_t(w)*h*contract::kRgbaBytes, 0);
    each([&](Panel& one) {
        check(api->SetOverlayRaw(one.handle,clear.data(),w,h,4), "SetOverlayRaw");
        expect_loaded(one,true);
    });
    for (const auto until = monotonic_ns()+kPictureTrialMs*1000000ULL; monotonic_ns() < until && !stopping;) {
        poll_overlay_events_quietly();  // events() ends the run if one could not be read.
        if (in_room) places.look(system);
        if (all([](const Panel& one) { return one.loading.empty(); })) break;
        std::this_thread::sleep_for(std::chrono::milliseconds(1));
    }
}
void Overlay::await_loaded() {
    auto& counts = picture_counts;
    const auto began = monotonic_ns();
    std::uint64_t bound = began + load_bound();
    if (up_until_ns) bound = std::min(bound,std::max(began,up_until_ns));  // What is up is not up for longer than it may be.
    for (vr::VREvent_t e{};;) {
        if (in_room) places.look(system);
        while (next_event(spare,e)) {
            if (e.eventType == vr::VREvent_ImageFailed) throw std::runtime_error("overlay_image_failed");  // It is not shown first.
            if (e.eventType != vr::VREvent_ImageLoaded) deferred_events.push_back({e,spare.handle});
        }
        if (stopping) throw Stopped{};  // Nothing is shown after a signal.
        if (spare.loading.empty()) return;  // Every copy this panel was given is loaded, this one last.
        if (monotonic_ns() >= bound) {
            ++counts.not_loaded;
            ++silent;
            last_picture.clear();  // Perhaps it is not there: the same picture is copied again.
            return;
        }
        std::this_thread::sleep_for(std::chrono::milliseconds(1));
    }
}
void Overlay::stop_sharing(const std::string& why) {
    pictures->stop(why);
    sharing_stopped_ns = monotonic_ns();
}
void Overlay::copies_from_now(const std::string& why) {
    stop_sharing(why);
    emit_pictures_copied(why);
}
std::string Overlay::runtime_size() noexcept {
    if (!api || panel.handle == vr::k_ulOverlayHandleInvalid) return {};
    std::uint32_t w = 0, h = 0;
    const auto error = api->GetOverlayTextureSize(panel.handle,&w,&h);
    return error == vr::VROverlayError_None ? std::to_string(w)+"x"+std::to_string(h) : api->GetOverlayErrorNameFromEnum(error);
}
void Overlay::try_pictures() {
    if (!pictures->ready()) return;
    const std::vector<std::uint8_t> clear(std::size_t(picture_width)*picture_height*contract::kRgbaBytes, 0);
    for (unsigned at = 0; at < 2*NamedPictures::kCount; ++at) {
        vr::Texture_t texture{};
        if (!pictures->write(clear.data(),texture)) { stop_sharing(std::string(pictures->reason)); return; }
        const auto error = api->SetOverlayTexture(panel.handle,&texture);
        if (error != vr::VROverlayError_None) {
            stop_sharing(std::string("SetOverlayTexture:")+api->GetOverlayErrorNameFromEnum(error));
            return;
        }
    }
    // A runtime may find only later that it cannot read an image, and says so by an event.
    for (const auto until = monotonic_ns()+kPictureTrialMs*1000000ULL; monotonic_ns() < until && !stopping;) {
        poll_overlay_events_quietly();
        const auto failed = std::remove_if(deferred_events.begin(), deferred_events.end(),
                                           [](const PanelEvent& one) { return one.event.eventType == vr::VREvent_ImageFailed; });
        if (failed != deferred_events.end()) {  // One of the six or all of them.
            deferred_events.erase(failed, deferred_events.end());
            stop_sharing("image_failed");
            return;
        }
        std::this_thread::sleep_for(std::chrono::milliseconds(kWithdrawalPollMs));
    }
    picture_counts.size_after_trial = runtime_size();
}
void Overlay::present() {
    if (fresh_on_spare) {
        // The new picture first, then the old one's going: for a moment both are in view, and, once the new one is loaded, never
        // neither.
        place(spare);
        with_head(panel,behind_the_head(config,farther()));
        std::swap(panel,spare);
        fresh_on_spare = false;
    }
    has_image = true;
    // Over a picture that is up, answered and read to be up just now, a shared picture needs no show: naming the texture
    // was all. (A show for each would be a call and an event for each, up to thirty times a second.) Nor does a copy on
    // the spare panel, which is up as well.
    // Ten panels are not asked to come up with every frame until the runtime has said that they are, which may take long.
    if (by_box && config.visible && asked_up_ns && monotonic_ns() < asked_up_ns+contract::kVisibilityEventBoundNs) return;
    if (given_once() && config.visible && known_up()) {
        if (by_box && monotonic_ns() < seen_up_ns+kQuietPollMs*1000000ULL) return;  // Read a moment ago.
        if (read_all_visible() && known_up()) { seen_up_ns = monotonic_ns(); return; }
    }
    visibility();
}
void Overlay::frame(std::uint32_t w, std::uint32_t h, const void* rgba) {
    upload(w,h,rgba);
    present();
}
Withdrawal Overlay::withdraw() noexcept {
    Withdrawal result;
    has_image = false;
    poll_overlay_events_quietly();  // What was already answered is counted before this hide's own answers.
    read_visible();  // And a reading, so the state is known caught up (or not) before the hide.
    result.already_not_visible = nothing_outstanding_and_hidden();
    result.hide_seq = note_hide_call();  // Only a reading or an event that belongs to this hide settles it.
    result.hide_called_ns = monotonic_ns();
    result.hide_ok = true;
    each([&](Panel& one) {  // Both, whatever the first one's says.
        const auto hidden = api->HideOverlay(one.handle);
        if (hidden == vr::VROverlayError_None) return;
        result.hide_ok = false;
        result.hide_error = api->GetOverlayErrorNameFromEnum(hidden);
        one.forget_hide();  // A refused hide is not outstanding: nothing will answer it.
    });
    result.hide_returned_ns = monotonic_ns();
    // The return code alone is not the tile being down: ask the runtime (the instant answer is kept, and is
    // settling only when it answers this hide: hidden, with no show called before it still unanswered). The texture is no longer cleared
    // here (L23 review: no texture call microseconds after a hide during a run): nothing is shown without a
    // fresh upload (has_image), and the retirement clears it, paced.
    result.visible_after = read_visible();
    if (by_box) forget_boxes();  // What they show is over.
    if (result.hide_ok && latest_hide_is(result.hide_seq)) result.api_hidden_ns = latest_hide(&Panel::latest_hide_api_ns);
    result.texture_cleared = false;
    return result;
}
bool Overlay::settle_withdrawal(Withdrawal& withdrawal, std::uint64_t now) noexcept {
    // The reading first, then the events: a reading and an event that change together are recorded in that order.
    read_visible();
    poll_overlay_events_quietly();
    if (answers_hide(withdrawal.hide_seq)) {
        if (!withdrawal.api_hidden_ns) withdrawal.api_hidden_ns = latest_hide(&Panel::latest_hide_api_ns);
        if (!withdrawal.hidden_event_ns) withdrawal.hidden_event_ns = latest_hide(&Panel::latest_hide_event_ns);
    }
    return (withdrawal.api_hidden_ns && withdrawal.hidden_event_ns) ||
           now >= withdrawal.hide_returned_ns + contract::kVisibilityEventBoundNs;
}
std::vector<std::uint8_t> calibration_marker(Json::Value& description, const Settings& applied) {
    // Every size, position, gray level and corner id comes from the generated
    // contract, which sightcircuit.hud.observation.marker_template also uses.
    constexpr unsigned w=contract::kHudWidthPx, h=contract::kHudHeightPx;
    constexpr unsigned border=contract::kMarkerBorderPx, size=contract::kMarkerTagSizePx;
    constexpr unsigned inset=contract::kMarkerTagInsetPx, outline=contract::kMarkerTagOutlinePx;
    constexpr unsigned bit_size=contract::kMarkerBitSizePx, columns=contract::kMarkerBitColumns;
    static_assert(contract::kMarkerBorderValue<=255 && contract::kMarkerBackgroundValue<=255 &&
                  contract::kMarkerTagOutlineValue<=255 && contract::kMarkerTagFillValue<=255 &&
                  contract::kMarkerBitSetValue<=255 && contract::kMarkerBitClearValue<=255);
    std::vector<std::uint8_t> pixels(w*h*contract::kRgbaBytes,255);
    const auto paint = [&](unsigned x, unsigned y, std::uint8_t value) {
        const auto p=(y*w+x)*contract::kRgbaBytes;
        pixels[p]=pixels[p+1]=pixels[p+2]=value;
    };
    for (unsigned y=0;y<h;++y) for (unsigned x=0;x<w;++x)
        paint(x,y,(x<border || y<border || x>=w-border || y>=h-border) ?
              contract::kMarkerBorderValue : contract::kMarkerBackgroundValue);
    // Four distinct binary corner tags; the outer border marks the full texture.
    // This is a generated marker, not an automatic eye/layout detector.
    for (unsigned tag=0;tag<std::size(contract::kMarkerCornerIds);++tag) {
        const unsigned x0=tag%2 ? w-inset-size : inset, y0=tag/2 ? h-inset-size : inset;
        for (unsigned y=0;y<size;++y) for (unsigned x=0;x<size;++x)
            paint(x0+x,y0+y,(x<outline || y<outline || x>=size-outline || y>=size-outline) ?
                  contract::kMarkerTagOutlineValue : contract::kMarkerTagFillValue);
        unsigned decoded=0;
        for (unsigned bit=0;bit<contract::kMarkerBits;++bit) {
            const unsigned x=x0+contract::kMarkerBitOffsetPx+(bit%columns)*contract::kMarkerBitPitchPx;
            const unsigned y=y0+contract::kMarkerBitOffsetPx+(bit/columns)*contract::kMarkerBitPitchPx;
            const bool set=(contract::kMarkerCornerIds[tag]>>bit)&1U;
            for (unsigned dy=0;dy<bit_size;++dy) for (unsigned dx=0;dx<bit_size;++dx)
                paint(x+dx,y+dy,set ? contract::kMarkerBitSetValue : contract::kMarkerBitClearValue);
            if (pixels[(y*w+x)*contract::kRgbaBytes]==contract::kMarkerBitSetValue) decoded|=1U<<bit;
        }
        description["corner_ids"].append(decoded);
    }
    unsigned opaque=0;
    for (std::size_t i=3;i<pixels.size();i+=contract::kRgbaBytes) opaque+=pixels[i]==255;
    description["width"]=w; description["height"]=h;
    description["opaque_pixels"]=opaque; description["border_pixels"]=border;
    description["tag_size_pixels"]=size; description["tag_inset_pixels"]=inset;
    description["corner_order"]=contract::kMarkerCornerOrder;
    description["config_id"]=contract::kHudLayoutId;
    description["visible_in_dashboard"]=kCalibrationVisibleInDashboard;
    description["panel_width_m"]=applied.width; description["distance_m"]=applied.distance;
    description["x_m"]=applied.x; description["y_m"]=applied.y; description["opacity"]=applied.alpha;
    return pixels;
}
int render_marker(int argc, char* argv[]) {
    // Validation only: draw the marker into a new RGBA file; no OpenVR call.
    Json::Value report;
    report["event"]="closed"; report["mode"]="--render-calibration-marker";
    report["validation_only"]=true; report["runtime_initialized"]=false;
    report["contract_digest"]=contract::kContractDigest; report["config_digest"]=contract::kHudConfigDigest;
    report["physical_display_recovery_verified"]=false;
    if (argc!=3 || !*argv[2]) {
        report["event"]="error"; report["status"]="error";
        report["error"]="render_requires_one_new_output_path"; report["exit_code"]=64;
        emit(report); return 64;
    }
    int exit_code=0;
    try {
        const auto pixels=calibration_marker(report["marker"],marker_settings());
        write_new_file(argv[2],pixels);
        report["status"]="rendered"; report["rgba_bytes"]=Json::UInt64(pixels.size());
    } catch (const std::exception& error) {
        report["event"]="error"; report["status"]="error"; report["error"]=error.what(); exit_code=1;
    }
    report["exit_code"]=exit_code;
    emit(report);
    return exit_code;
}
} // namespace sightcircuit_bridge
