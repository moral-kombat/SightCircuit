// A fake vrclient.so for the overlay bridge's tests: just enough of a runtime for the bridge's own calls,
// loaded by the SDK's public loader through VR_PATHREG_OVERRIDE. It displays nothing and talks to no device.
// Every overlay call is appended to $FAKE_VR_LOG as one JSON line with CLOCK_MONOTONIC start and end times
// (the bridge's clock), so a test can order the bridge's calls against its own protocol lines. Every overlay has a state
// and events of its own; the lines of any but the first one name it ("panel").
//   FAKE_VR_<Call>_DELAY_MS  comma-separated milliseconds, one per call of that name in order (then none)
//   FAKE_VR_<Call>_FAIL      comma-separated 1-based call numbers that return VROverlayError_RequestFailed
//   FAKE_VR_STICKY_VISIBLE   when set, HideOverlay returns success and the overlay stays visible (no hidden event)
//   FAKE_VR_HIDE_LAG_MS      a successful HideOverlay takes effect this long after it returns, as the Frame's runtime
//                            does: until then IsOverlayVisible answers true and no hidden event is handed out. A show
//                            cancels a hide still due. Every hide and show then hands out its event, changed or not
//                            (the Frame's runtime did)
//   FAKE_VR_ORDERED_LAG_MS   every successful HideOverlay and ShowOverlay takes effect this long after it returns, in
//                            the order they were called, each with its event (a show is then never synchronous)
//   FAKE_VR_HIDE_EVENT_ONLY  when set, a hide takes effect first as VREvent_OverlayHidden only (after the lag, if one is
//                            set); IsOverlayVisible answers false only this many ms later (650 when not a number, as
//                            the Frame read it)
//   FAKE_VR_LOG_QUERIES      when set, IsOverlayVisible and PollNextOverlayEvent are logged too
//   FAKE_VR_EVENTS_ON_CHANGE_ONLY  with a lag: an event only when the state changes, not for every call (the header's
//                            literal reading: a hide that a show overtakes changes nothing and sends nothing)
//   FAKE_VR_HIDDEN_ON_CHANGE_ONLY  with a lag: hidden events only when the state changes, shown events for every call
//   FAKE_VR_SHOW_FLUSHES_HIDES     with FAKE_VR_HIDE_LAG_MS: a show first lets the hides still due take effect, each
//                            with its event, instead of cancelling them (a runtime that answers every hide in order)
//   FAKE_VR_EVENT_DELAY_MS   each overlay event can be polled only this long after it was raised (a runtime whose
//                            events trail its readings, still in order)
//   FAKE_VR_SHOW_READING_LAG_MS    a show's event comes when it takes effect, its true reading this much later
//   FAKE_VR_RAW_DUMP         a path: each SetOverlayRaw writes the bytes it was handed there (the last upload stays);
//                            SetOverlayTexture the bytes the named buffer holds when it is called, without its padding
//   FAKE_VR_SHARED           when set, the runtime has the interface that takes shared buffers (IVRIPCResourceManagerClient);
//                            "nolinear": it names only a layout no linear buffer has; "nomodifiers": it names none;
//                            "noanswer": it does not say which
//                            A buffer nobody asked to keep (RefResource) is gone once another is named in its place.
//   FAKE_VR_VULKAN           when set, the runtime has the compositor's interface, which names the Vulkan extensions it needs, and
//                            takes Vulkan images; "nodevice": it names no graphics device. What it does with Vulkan is in
//                            fake_overlay_vulkan.cpp, which must be preloaded. An image's log line has the CRC-32 of its bytes
//   FAKE_VR_ImportDmabuf_FAIL, FAKE_VR_RefResource_FAIL  as above: the numbered calls are refused
//   FAKE_VR_IMAGE_FAILS      a number: after so many SetOverlayTexture the runtime says VREvent_ImageFailed, once
//   FAKE_VR_IMAGES_FAIL_FROM a number: it says so of that SetOverlayTexture and of every one after it
//   FAKE_VR_COPY_FAILS       a number: it says so of that SetOverlayRaw
//   FAKE_VR_LOADS_MS         comma-separated milliseconds, one per SetOverlayRaw in order (then the last): so long after the
//                            call the runtime says that its picture is loaded (VREvent_ImageLoaded). Unset or 0, it never does
//   FAKE_VR_NEEDS_PICTURE    when set, a panel that is shown before it has a picture is not up, and there is no event, until
//                            it is given one
//   FAKE_VR_VISIBLE_IN_VIEW  when set, a panel that was put behind the head is not visible, shown or not: readings and events
//                            say so (the header's "visible to someone", taken at its word)
// Every setting of a panel's shows, hides, events and loads can be given for one panel alone: FAKE_VR_HIDE_LAG_MS_P8 is for
// the second panel (the first is 7).
//   FAKE_VR_HIDES_ITSELF_MS  the runtime takes the overlay down by itself so long after the first show, and says nothing
//   FAKE_VR_CLOSES_MS        so long after the first show it says that the overlay was closed (VREvent_OverlayClosed), once
//   FAKE_VR_HEAD             "start_ns,rate,pitch,roll": the headset's place by the runtime's tracking, in the standing place alone.
//                            It turns to the left by so many thousandths of a degree a second since that time of
//                            CLOCK_MONOTONIC, tilted up and to the left by so many, at 1.6 m and going 0.1 m a second to the
//                            right. Unset, no place is valid. Each question is counted in the log (GetPoses) when
//                            FAKE_VR_LOG_QUERIES is set, and leaves a number in errno, as any call may
//   FAKE_VR_HEAD_STANDS      when set, it goes nowhere, and only turns
//   FAKE_VR_HEAD_AHEAD       it goes ahead (to -z) by so many thousandths of a metre a second, however it has turned
//   FAKE_VR_HEAD_LOST_MS     "from,to": no place is valid between these times after that start
// For the presence watcher's tests (tools/presence_watcher.cpp), all relative to the first Init:
//   FAKE_VR_EVENTS           comma-separated ms:eventType[:device[:button]] entries PollNextEvent hands out when due
//   FAKE_VR_ACTIVITY         comma-separated ms:level entries: the HMD's activity level from that time on (first: 0:1)
//   FAKE_VR_INIT_FAIL        when set, Init fails as a runtime without a server does for a Background application
//   FAKE_VR_HMD_DISCONNECTED when set, no tracked device is connected
//   FAKE_VR_POLL_BLOCK_MS    PollNextEvent blocks this long once the given time has passed (ms:block_ms)
//   FAKE_VR_LOG_SYSTEM       when set, Init, GetGenericInterface and Cleanup are logged too
// fake_vrclient_stubs.hpp is generated from the pinned openvr.h by tests/fake_vrclient.py: every pure virtual
// of the interfaces with a default body, so this file names only what the bridge calls.
#include <openvr.h>
#include "ivrclientcore.h"
#include "fake_vrclient_stubs.hpp"
#include <algorithm>
#include <cerrno>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <dlfcn.h>
#include <map>
#include <string>
#include <sys/mman.h>
#include <time.h>
#include <unistd.h>
#include <vector>

namespace {
std::uint64_t now_ns() {
    timespec value{};
    clock_gettime(CLOCK_MONOTONIC, &value);
    return std::uint64_t(value.tv_sec)*1000000000ULL + std::uint64_t(value.tv_nsec);
}
std::map<std::string, unsigned> calls;
// The panel whose call this is, and a setting for it: NAME_P8 is for the panel 8 alone and goes before NAME.
vr::VROverlayHandle_t asked_of = 0;
const char* setting(const std::string& name) {
    const char* own = std::getenv((name + "_P" + std::to_string(asked_of)).c_str());
    return own ? own : std::getenv(name.c_str());
}
// The nth comma-separated number of an environment variable (1-based), or 0.
long nth(const std::string& name, unsigned index) {
    const char* text = setting(name);
    for (unsigned at = 1; text && *text; ++at) {
        char* end = nullptr;
        const long value = std::strtol(text, &end, 10);
        if (at == index) return value;
        text = *end == ',' ? end + 1 : end;
        if (end == text && *end != ',') break;
    }
    return 0;
}
bool listed(const std::string& name, unsigned index) {
    const char* text = std::getenv(name.c_str());
    while (text && *text) {
        char* end = nullptr;
        if (std::strtol(text, &end, 10) == long(index)) return true;
        if (end == text) break;
        text = *end == ',' ? end + 1 : end;
    }
    return false;
}
// One logged call: its delay, whether it is told to fail, and the log line when it ends.
struct Call {
    std::string name;
    std::uint64_t start;
    bool fail;
    explicit Call(const char* call) : name(call), start(now_ns()) {
        const unsigned index = ++calls[name];
        if (const long ms = nth("FAKE_VR_" + name + "_DELAY_MS", index); ms > 0) {
            timespec wait{ms / 1000, (ms % 1000) * 1000000L};
            while (nanosleep(&wait, &wait)) {}
        }
        fail = listed("FAKE_VR_" + name + "_FAIL", index);
    }
    vr::EVROverlayError done(bool visible, const std::string& extra = "") {
        if (const char* path = std::getenv("FAKE_VR_LOG")) {
            if (FILE* log = std::fopen(path, "a")) {
                std::fprintf(log, "{\"call\":\"%s\",\"start_ns\":%llu,\"end_ns\":%llu,\"ok\":%s,\"visible\":%s%s}\n",
                             name.c_str(), static_cast<unsigned long long>(start),
                             static_cast<unsigned long long>(now_ns()), fail ? "false" : "true",
                             visible ? "true" : "false", extra.c_str());
                std::fclose(log);
            }
        }
        return fail ? vr::VROverlayError_RequestFailed : vr::VROverlayError_None;
    }
};

// The nth number, or the last one where there are fewer; 0 where there is none.
long nth_or_last(const std::string& name, unsigned index) {
    const char* text = setting(name);
    unsigned count = text && *text ? 1 : 0;
    for (; text && *text; ++text) count += *text == ',';
    return nth(name, std::min(index, count));
}

// The buffers the bridge handed over, kept as the runtime keeps them: by a descriptor of its own.
struct Shared { int fd; vr::DmabufAttributes_t attributes; int kept; };
std::map<vr::SharedTextureHandle_t, Shared> shared;
vr::SharedTextureHandle_t named = 0;  // The one the overlay has.
bool let_go(vr::SharedTextureHandle_t handle) {
    const auto one = shared.find(handle);
    if (one == shared.end()) return false;
    ::close(one->second.fd);
    shared.erase(one);
    return true;
}
struct Resources final : FakeIPCResourceManagerClientStubs {
    static const char* kind() { const char* text = std::getenv("FAKE_VR_SHARED"); return text ? text : ""; }
    bool GetDmabufModifiers(vr::EVRApplicationType, uint32_t, uint32_t* count, uint64_t* modifiers) override {
        if (!std::strcmp(kind(), "noanswer")) return false;
        *count = 1;
        if (modifiers) modifiers[0] = !std::strcmp(kind(), "nolinear") ? 0x0500000000000001ULL :
                                      !std::strcmp(kind(), "nomodifiers") ? 0x00ffffffffffffffULL : 0;
        return true;
    }
    bool ImportDmabuf(vr::EVRApplicationType type, vr::DmabufAttributes_t* a, vr::SharedTextureHandle_t* handle) override {
        Call call("ImportDmabuf");
        if (!call.fail) {
            *handle = 100 + calls["ImportDmabuf"];
            shared[*handle] = Shared{::dup(a->plane[0].nFd), *a, 0};
        }
        call.done(false, ",\"type\":" + std::to_string(type) + ",\"width\":" + std::to_string(a->unWidth) + ",\"height\":" +
                  std::to_string(a->unHeight) + ",\"stride\":" + std::to_string(a->plane[0].unStride) + ",\"format\":" +
                  std::to_string(a->unFormat) + ",\"modifier\":" + std::to_string(a->ulModifier) + ",\"planes\":" +
                  std::to_string(a->unPlaneCount) + ",\"offset\":" + std::to_string(a->plane[0].unOffset) + ",\"ones\":[" +
                  std::to_string(a->unDepth) + "," + std::to_string(a->unMipLevels) + "," + std::to_string(a->unArrayLayers) +
                  "," + std::to_string(a->unSampleCount) + "]");
        return !call.fail;
    }
    bool RefResource(vr::SharedTextureHandle_t handle, uint64_t*) override {
        Call call("RefResource");
        const auto one = shared.find(handle);
        call.fail = call.fail || one == shared.end();
        if (!call.fail) ++one->second.kept;
        call.done(false, ",\"handle\":" + std::to_string(handle));
        return !call.fail;
    }
    bool UnrefResource(vr::SharedTextureHandle_t handle) override {
        Call call("UnrefResource");
        call.fail = !let_go(handle) || call.fail;
        call.done(false, ",\"handle\":" + std::to_string(handle));
        return !call.fail;
    }
};
struct Compositor final : FakeCompositorStubs {
    static std::uint32_t listed_names(const char* names, char* into, std::uint32_t size) {
        if (into) std::snprintf(into, size, "%s", names);
        return std::uint32_t(std::strlen(names) + 1);
    }
    std::uint32_t GetVulkanInstanceExtensionsRequired(char* into, std::uint32_t size) override {
        return listed_names("VK_KHR_get_physical_device_properties2 VK_KHR_external_memory_capabilities", into, size);
    }
    std::uint32_t GetVulkanDeviceExtensionsRequired(VkPhysicalDevice_T*, char* into, std::uint32_t size) override {
        return listed_names("VK_KHR_external_memory VK_KHR_external_memory_fd", into, size);
    }
};
// One overlay of the runtime's: what it shows, what is still due and what it has to say.
struct Panel {
    bool created = false, visible = false, textured = false, behind = false;
    static bool by_view() { return std::getenv("FAKE_VR_VISIBLE_IN_VIEW") != nullptr; }
    void stands(bool is_behind) {
        if (by_view() && is_behind != behind && logical) push_event(is_behind ? vr::VREvent_OverlayHidden : vr::VREvent_OverlayShown);
        behind = is_behind;
    }
    // Hides and shows still due (FAKE_VR_HIDE_LAG_MS, FAKE_VR_ORDERED_LAG_MS): when, and whether a show.
    std::deque<std::pair<std::uint64_t, bool>> due;
    std::uint64_t reading_false_ns = 0;  // Event-only: when IsOverlayVisible starts answering false; 0 when not due.
    std::uint64_t reading_true_ns = 0;   // FAKE_VR_SHOW_READING_LAG_MS: when it starts answering true; 0 when not due.
    bool wants_up = false;  // FAKE_VR_NEEDS_PICTURE: shown, and not up for want of a picture.
    bool logical = false;  // The state the events describe; `visible` is what IsOverlayVisible answers.
    std::deque<vr::EVREventType> events;
    std::deque<std::uint64_t> event_ready_ns;  // FAKE_VR_EVENT_DELAY_MS: when each event can be polled.
    void push_event(vr::EVREventType type) {
        events.push_back(type);
        const long delay = nth("FAKE_VR_EVENT_DELAY_MS", 1);
        event_ready_ns.push_back(now_ns() + (delay > 0 ? std::uint64_t(delay) * 1000000ULL : 0));
    }
    static bool lagging() { return nth("FAKE_VR_HIDE_LAG_MS", 1) > 0 || nth("FAKE_VR_ORDERED_LAG_MS", 1) > 0; }
    static bool per_call() { return lagging() && !setting("FAKE_VR_EVENTS_ON_CHANGE_ONLY"); }
    void set_visible(bool wanted) {
        // Synchronous: an event when the state changes. Lagging: an event for every hide and show (unless
        // FAKE_VR_EVENTS_ON_CHANGE_ONLY). A show's reading may lag its event (FAKE_VR_SHOW_READING_LAG_MS).
        // FAKE_VR_HIDDEN_ON_CHANGE_ONLY: a runtime that sends a hidden event only on a change, a shown one per call.
        const bool quiet_hide = !wanted && setting("FAKE_VR_HIDDEN_ON_CHANGE_ONLY");
        if (!(by_view() && behind) && (wanted != logical || (per_call() && !quiet_hide))) push_event(wanted ? vr::VREvent_OverlayShown : vr::VREvent_OverlayHidden);
        logical = wanted;
        const long show_lag = nth("FAKE_VR_SHOW_READING_LAG_MS", 1);
        if (wanted && show_lag > 0) { reading_true_ns = now_ns() + std::uint64_t(show_lag) * 1000000ULL; }
        else { visible = wanted; reading_true_ns = 0; }
    }
    // A hide taking effect: the overlay goes, or, event-only, its hidden event now and the reading later.
    void take_effect() {
        if (const char* text = setting("FAKE_VR_HIDE_EVENT_ONLY")) {
            if (logical || per_call()) push_event(vr::VREvent_OverlayHidden);
            logical = false; reading_true_ns = 0;
            const long ms = std::strtol(text, nullptr, 10);
            reading_false_ns = now_ns() + std::uint64_t(ms > 0 ? ms : 650) * 1000000ULL;
        } else {
            set_visible(false);
        }
    }
    std::uint64_t first_show_ns = 0;
    bool closed = false;
    std::deque<std::uint64_t> loads;  // FAKE_VR_LOADS_MS: when each copy will have been loaded.
    void apply_due() {
        while (!loads.empty() && now_ns() >= loads.front()) { loads.pop_front(); push_event(vr::VREvent_ImageLoaded); }
        if (const long ms = nth("FAKE_VR_CLOSES_MS", 1); ms > 0 && first_show_ns && !closed &&
                now_ns() >= first_show_ns + std::uint64_t(ms) * 1000000ULL) {
            closed = true;
            push_event(vr::VREvent_OverlayClosed);
        }
        if (const long ms = nth("FAKE_VR_HIDES_ITSELF_MS", 1); ms > 0 && first_show_ns && first_show_ns != UINT64_MAX &&
                now_ns() >= first_show_ns + std::uint64_t(ms) * 1000000ULL) {
            first_show_ns = UINT64_MAX;
            visible = false;
        }
        while (!due.empty() && now_ns() >= due.front().first) {
            const bool show = due.front().second;
            due.pop_front();
            if (show) { reading_false_ns = 0; set_visible(true); } else take_effect();
        }
        if (reading_false_ns && now_ns() >= reading_false_ns) { reading_false_ns = 0; visible = false; }
        if (reading_true_ns && now_ns() >= reading_true_ns) { reading_true_ns = 0; visible = true; }
    }
};
struct Overlay final : FakeOverlayStubs {
    static constexpr vr::VROverlayHandle_t kFirst = 7;  // The first overlay's handle; the next ones follow.
    std::map<vr::VROverlayHandle_t, Panel> panels;
    vr::VROverlayHandle_t next = kFirst;
    Panel& at(vr::VROverlayHandle_t handle) { asked_of = handle; return panels[handle]; }
    // The call's line in the log; of any panel but the first it names the panel.
    vr::EVROverlayError done(Call& call, vr::VROverlayHandle_t handle, const std::string& extra = "") {
        return call.done(at(handle).visible, extra + (handle == kFirst ? "" : ",\"panel\":" + std::to_string(handle)));
    }
    void query(const char* name, vr::VROverlayHandle_t handle) {
        if (!setting("FAKE_VR_LOG_QUERIES")) return;
        Call call(name);
        done(call, handle);
    }
    vr::EVROverlayError CreateOverlay(const char*, const char*, vr::VROverlayHandle_t* handle) override {
        Call call("CreateOverlay");
        const auto made = next;
        if (!call.fail) { ++next; at(made).created = true; *handle = made; }
        return done(call, made);
    }
    vr::EVROverlayError DestroyOverlay(vr::VROverlayHandle_t handle) override {
        Call call("DestroyOverlay");
        auto& one = at(handle);
        if (!call.fail) { one.created = false; one.visible = one.logical = false; one.reading_true_ns = 0; }
        return done(call, handle);
    }
    const char* GetOverlayErrorNameFromEnum(vr::EVROverlayError error) override {
        return error == vr::VROverlayError_None ? "VROverlayError_None" : "VROverlayError_RequestFailed";
    }
    vr::EVROverlayError SetOverlayInputMethod(vr::VROverlayHandle_t handle, vr::VROverlayInputMethod) override {
        query("SetOverlayInputMethod", handle);
        return vr::VROverlayError_None;
    }
    vr::EVROverlayError SetOverlayTextureColorSpace(vr::VROverlayHandle_t handle, vr::EColorSpace) override {
        query("SetOverlayTextureColorSpace", handle);
        return vr::VROverlayError_None;
    }
    vr::EVROverlayError SetOverlayFlag(vr::VROverlayHandle_t, vr::VROverlayFlags, bool) override {
        return vr::VROverlayError_None;
    }
    vr::EVROverlayError GetOverlayFlag(vr::VROverlayHandle_t, vr::VROverlayFlags, bool* value) override {
        *value = false;
        return vr::VROverlayError_None;
    }
    vr::EVROverlayError SetOverlayWidthInMeters(vr::VROverlayHandle_t handle, float width) override {
        Call call("SetOverlayWidthInMeters");
        return done(call, handle, ",\"value\":" + std::to_string(width));
    }
    vr::EVROverlayError SetOverlayAlpha(vr::VROverlayHandle_t handle, float alpha) override {
        Call call("SetOverlayAlpha");
        return done(call, handle, ",\"value\":" + std::to_string(alpha));
    }
    vr::EVROverlayError SetOverlayTexelAspect(vr::VROverlayHandle_t handle, float aspect) override {
        Call call("SetOverlayTexelAspect");
        return done(call, handle, ",\"value\":" + std::to_string(aspect));
    }
    vr::EVROverlayError SetOverlayColor(vr::VROverlayHandle_t handle, float red, float green, float blue) override {
        Call call("SetOverlayColor");
        return done(call, handle, ",\"value\":[" + std::to_string(red) + "," + std::to_string(green) + "," + std::to_string(blue) + "]");
    }
    vr::EVROverlayError SetOverlayTransformTrackedDeviceRelative(vr::VROverlayHandle_t handle, vr::TrackedDeviceIndex_t,
                                                                const vr::HmdMatrix34_t* m) override {
        Call call("SetOverlayTransformTrackedDeviceRelative");
        if (!call.fail) at(handle).stands(m->m[2][3] > 0);
        return done(call, handle, ",\"x\":" + std::to_string(m->m[0][3]) + ",\"y\":" + std::to_string(m->m[1][3]) +
                     ",\"z\":" + std::to_string(m->m[2][3]));
    }
    vr::EVROverlayError SetOverlayTransformAbsolute(vr::VROverlayHandle_t handle, vr::ETrackingUniverseOrigin origin,
                                                    const vr::HmdMatrix34_t* m) override {
        Call call("SetOverlayTransformAbsolute");
        if (!call.fail) at(handle).stands(false);
        std::string text = ",\"origin\":" + std::to_string(origin) + ",\"matrix\":[";
        for (int at = 0; at < 12; ++at) text += (at ? "," : "") + std::to_string(m->m[at / 4][at % 4]);
        return done(call, handle, text + "]");
    }
    vr::EVROverlayError ShowOverlay(vr::VROverlayHandle_t handle) override {
        Call call("ShowOverlay");
        auto& one = at(handle);
        if (!call.fail && setting("FAKE_VR_NEEDS_PICTURE") && !one.textured) one.wants_up = true;
        else if (!call.fail) {
            if (!one.first_show_ns) one.first_show_ns = now_ns();
            if (const long lag = nth("FAKE_VR_ORDERED_LAG_MS", 1); lag > 0) {
                one.due.emplace_back(now_ns() + std::uint64_t(lag) * 1000000ULL, true);
            } else {
                // FAKE_VR_SHOW_FLUSHES_HIDES: a runtime that answers every hide, in call order, before a later show.
                if (setting("FAKE_VR_SHOW_FLUSHES_HIDES")) while (!one.due.empty()) { one.due.pop_front(); one.take_effect(); }
                one.due.clear(); one.reading_false_ns = 0;  // A show cancels a hide still due.
                one.set_visible(true);
            }
        }
        return done(call, handle);
    }
    vr::EVROverlayError HideOverlay(vr::VROverlayHandle_t handle) override {
        Call call("HideOverlay");
        auto& one = at(handle);
        if (!call.fail && one.wants_up) one.wants_up = false;  // It was not up: nothing changes.
        else if (!call.fail && !setting("FAKE_VR_STICKY_VISIBLE")) {
            const long ordered = nth("FAKE_VR_ORDERED_LAG_MS", 1), lag = ordered > 0 ? ordered : nth("FAKE_VR_HIDE_LAG_MS", 1);
            if (lag > 0) one.due.emplace_back(now_ns() + std::uint64_t(lag) * 1000000ULL, false);
            else one.take_effect();
        }
        return done(call, handle);
    }
    bool IsOverlayVisible(vr::VROverlayHandle_t handle) override {
        at(handle).apply_due();
        query("IsOverlayVisible", handle);
        return at(handle).visible && !(Panel::by_view() && at(handle).behind);
    }
    bool IsDashboardVisible() override { return false; }
    vr::EVROverlayError SetOverlayRaw(vr::VROverlayHandle_t handle, void* buffer, uint32_t width, uint32_t height,
                                      uint32_t depth) override {
        Call call("SetOverlayRaw");
        auto& one = at(handle);
        if (!call.fail) {
            one.textured = true;
            if (one.wants_up) { one.wants_up = false; one.set_visible(true); }
        }
        const bool unreadable = nth("FAKE_VR_COPY_FAILS", 1) == long(calls["SetOverlayRaw"]);
        if (unreadable) one.push_event(vr::VREvent_ImageFailed);
        // On request, the bytes handed over, exactly: the last upload replaces the file. Test images only.
        if (const char* path = setting("FAKE_VR_RAW_DUMP")) {
            if (std::FILE* file = std::fopen(path, "wb")) {
                std::fwrite(buffer, 1, std::size_t(width) * height * depth, file);
                std::fclose(file);
            }
        }
        // The first pixel's red byte tells one test tile from another in the log.
        const auto answer = done(call, handle, ",\"width\":" + std::to_string(width) + ",\"height\":" + std::to_string(height) +
                                               ",\"depth\":" + std::to_string(depth) + ",\"first\":" +
                                               std::to_string(static_cast<const unsigned char*>(buffer)[0]));
        if (!unreadable && !call.fail) {  // So long after the call's end in the log, and not a moment less.
            const long ms = nth_or_last("FAKE_VR_LOADS_MS", calls["SetOverlayRaw"]);
            if (ms > 0) one.loads.push_back(now_ns() + std::uint64_t(ms) * 1000000ULL);
        }
        return answer;
    }
    void maybe_unreadable(Panel& one) {
        const long number = long(calls["SetOverlayTexture"]), from = nth("FAKE_VR_IMAGES_FAIL_FROM", 1);
        if (nth("FAKE_VR_IMAGE_FAILS", 1) == number || (from && number >= from)) one.push_event(vr::VREvent_ImageFailed);
    }
    std::uint32_t image_width = 0, image_height = 0;  // Of the Vulkan image named last.
    vr::EVROverlayError named_vulkan(Call& call, vr::VROverlayHandle_t panel, const vr::Texture_t* texture) {
        const auto& data = *static_cast<const vr::VRVulkanTextureData_t*>(texture->handle);
        const auto copies = reinterpret_cast<bool (*)(const vr::VRVulkanTextureData_t*, unsigned char*)>(::dlsym(RTLD_DEFAULT, "fake_runtime_copies"));
        std::vector<unsigned char> bytes(std::size_t(data.m_nWidth) * data.m_nHeight * 4);
        call.fail = call.fail || !copies || !copies(&data, bytes.data());
        if (!call.fail) { at(panel).textured = true; image_width = data.m_nWidth; image_height = data.m_nHeight; maybe_unreadable(at(panel)); }
        std::uint32_t crc = ~0U;
        for (const auto byte : bytes) {
            crc ^= byte;
            for (int bit = 0; bit < 8; ++bit) crc = crc >> 1 ^ (crc & 1 ? 0xEDB88320U : 0);
        }
        return done(call, panel, ",\"image\":" + std::to_string(data.m_nImage) + ",\"color_space\":" + std::to_string(texture->eColorSpace) +
                                  ",\"width\":" + std::to_string(data.m_nWidth) + ",\"height\":" + std::to_string(data.m_nHeight) +
                                  ",\"format\":" + std::to_string(data.m_nFormat) + ",\"samples\":" + std::to_string(data.m_nSampleCount) +
                                  ",\"family\":" + std::to_string(data.m_nQueueFamilyIndex) + ",\"first\":" + std::to_string(bytes[0]) +
                                  ",\"crc\":" + std::to_string(~crc));
    }
    vr::EVROverlayError SetOverlayTexture(vr::VROverlayHandle_t panel, const vr::Texture_t* texture) override {
        Call call("SetOverlayTexture");
        if (texture->eType == vr::TextureType_Vulkan) return named_vulkan(call, panel, texture);
        const auto handle = *static_cast<const vr::SharedTextureHandle_t*>(texture->handle);
        const auto one = shared.find(handle);
        call.fail = call.fail || texture->eType != vr::TextureType_SharedTextureHandle || one == shared.end();
        int first = -1;
        if (!call.fail) {
            at(panel).textured = true;
            if (named && named != handle && shared.count(named) && !shared[named].kept) let_go(named);
            named = handle;
            maybe_unreadable(at(panel));
            const auto& a = one->second.attributes;
            const std::size_t stride = a.plane[0].unStride, size = stride * a.unHeight;
            void* mapped = ::mmap(nullptr, size, PROT_READ, MAP_SHARED, one->second.fd, 0);
            if (mapped != MAP_FAILED) {
                const auto* bytes = static_cast<const unsigned char*>(mapped);
                first = bytes[0];
                if (const char* path = setting("FAKE_VR_RAW_DUMP")) {
                    if (std::FILE* file = std::fopen(path, "wb")) {
                        for (std::size_t y = 0; y < a.unHeight; ++y) std::fwrite(bytes + y * stride, 1, std::size_t(a.unWidth) * 4, file);
                        std::fclose(file);
                    }
                }
                ::munmap(mapped, size);
            }
        }
        return done(call, panel, ",\"handle\":" + std::to_string(handle) + ",\"color_space\":" +
                                  std::to_string(texture->eColorSpace) + ",\"first\":" + std::to_string(first));
    }
    vr::EVROverlayError GetOverlayTextureSize(vr::VROverlayHandle_t, uint32_t* width, uint32_t* height) override {
        if (image_width) { *width = image_width; *height = image_height; return vr::VROverlayError_None; }
        const auto one = shared.find(named);
        if (one == shared.end()) return vr::VROverlayError_InvalidTexture;
        *width = one->second.attributes.unWidth; *height = one->second.attributes.unHeight;
        return vr::VROverlayError_None;
    }
    vr::EVROverlayError ClearOverlayTexture(vr::VROverlayHandle_t handle) override {
        Call call("ClearOverlayTexture");
        if (!call.fail) at(handle).textured = false;
        return done(call, handle);
    }
    bool PollNextOverlayEvent(vr::VROverlayHandle_t handle, vr::VREvent_t* event, uint32_t size) override {
        auto& one = at(handle);
        one.apply_due();
        query("PollNextOverlayEvent", handle);
        if (one.events.empty() || now_ns() < one.event_ready_ns.front()) return false;
        std::memset(event, 0, size);
        event->eventType = one.events.front();
        one.events.pop_front(); one.event_ready_ns.pop_front();
        return true;
    }
};
std::uint64_t init_ns = 0;  // The first Init: the origin of the scripted times.
void log_system(const char* call, const std::string& extra = "") {
    const char* path = std::getenv("FAKE_VR_LOG");
    if (!path || !std::getenv("FAKE_VR_LOG_SYSTEM")) return;
    if (FILE* log = std::fopen(path, "a")) {
        std::fprintf(log, "{\"call\":\"%s\",\"start_ns\":%llu%s}\n", call,
                     static_cast<unsigned long long>(now_ns()), extra.c_str());
        std::fclose(log);
    }
}
// One "a:b:c:d" entry of a comma-separated script; absent fields are 0.
struct Entry { long field[4] = {0, 0, 0, 0}; };
std::deque<Entry> script(const char* name) {
    std::deque<Entry> entries;
    const char* text = std::getenv(name);
    while (text && *text) {
        Entry entry;
        for (int index = 0; index < 4; ++index) {
            char* end = nullptr;
            entry.field[index] = std::strtol(text, &end, 10);
            text = end;
            if (*text != ':') break;
            ++text;
        }
        entries.push_back(entry);
        if (*text != ',') break;
        ++text;
    }
    return entries;
}
struct System final : FakeSystemStubs {
    std::deque<Entry> events = script("FAKE_VR_EVENTS"), activity = script("FAKE_VR_ACTIVITY");
    std::deque<Entry> blocks = script("FAKE_VR_POLL_BLOCK_MS");
    long level = vr::k_EDeviceActivityLevel_UserInteraction;
    long elapsed_ms() const { return static_cast<long>((now_ns() - init_ns) / 1000000ULL); }
    bool IsTrackedDeviceConnected(vr::TrackedDeviceIndex_t) override { return !std::getenv("FAKE_VR_HMD_DISCONNECTED"); }
    void GetDeviceToAbsoluteTrackingPose(vr::ETrackingUniverseOrigin origin, float ahead, vr::TrackedDevicePose_t* poses,
                                         uint32_t count) override {
        std::memset(poses, 0, count * sizeof *poses);
        errno = ENOENT;
        const long start = nth("FAKE_VR_HEAD", 1);
        if (std::getenv("FAKE_VR_LOG_QUERIES")) log_system("GetPoses", "");
        if (!start || !count || origin != vr::TrackingUniverseStanding) return;
        const double now = double(now_ns() - std::uint64_t(start)) / 1e9, since = now + double(ahead);
        const long from = nth("FAKE_VR_HEAD_LOST_MS", 1), to = nth("FAKE_VR_HEAD_LOST_MS", 2);
        if (to && now * 1e3 >= double(from) && now * 1e3 < double(to)) return;
        const auto turned = [](unsigned index) { return double(nth("FAKE_VR_HEAD", index)) / 1e3 * 3.14159265358979323846 / 180; };
        const double yaw = turned(2) * since, pitch = turned(3), roll = turned(4);
        const double a = std::cos(yaw), b = std::sin(yaw), c = std::cos(pitch), d = std::sin(pitch), e = std::cos(roll), f = std::sin(roll);
        const double turn[3][3] = {{a * e + b * d * f, b * d * e - a * f, b * c}, {c * f, c * e, -d}, {a * d * f - b * e, b * f + a * d * e, a * c}};
        auto& m = poses[0].mDeviceToAbsoluteTracking.m;
        for (int row = 0; row < 3; ++row) for (int column = 0; column < 3; ++column) m[row][column] = float(turn[row][column]);
        m[0][3] = std::getenv("FAKE_VR_HEAD_STANDS") ? 0.0f : float(0.1 * since); m[1][3] = 1.6f;
        m[2][3] = float(-double(nth("FAKE_VR_HEAD_AHEAD", 1)) / 1e3 * since);
        poses[0].bPoseIsValid = poses[0].bDeviceIsConnected = true;
        poses[0].eTrackingResult = vr::TrackingResult_Running_OK;
    }
    bool PollNextEvent(vr::VREvent_t* event, uint32_t size) override {
        if (!blocks.empty() && elapsed_ms() >= blocks.front().field[0]) {
            const long ms = blocks.front().field[1];
            blocks.pop_front();
            timespec wait{ms / 1000, (ms % 1000) * 1000000L};
            while (nanosleep(&wait, &wait)) {}
        }
        if (events.empty() || elapsed_ms() < events.front().field[0]) return false;
        std::memset(event, 0, size);
        event->eventType = static_cast<uint32_t>(events.front().field[1]);
        event->trackedDeviceIndex = static_cast<vr::TrackedDeviceIndex_t>(events.front().field[2]);
        event->data.controller.button = static_cast<uint32_t>(events.front().field[3]);
        event->eventAgeSeconds = 0.004f;
        events.pop_front();
        return true;
    }
    vr::EDeviceActivityLevel GetTrackedDeviceActivityLevel(vr::TrackedDeviceIndex_t) override {
        while (!activity.empty() && elapsed_ms() >= activity.front().field[0]) {
            level = activity.front().field[1];
            activity.pop_front();
        }
        return static_cast<vr::EDeviceActivityLevel>(level);
    }
    bool GetBoolTrackedDeviceProperty(vr::TrackedDeviceIndex_t, vr::ETrackedDeviceProperty property,
                                      vr::ETrackedPropertyError* error) override {
        if (error) *error = vr::TrackedProp_Success;
        return property == vr::Prop_ContainsProximitySensor_Bool;
    }
    void GetOutputDevice(uint64_t* device, vr::ETextureType type, VkInstance_T* instance) override {
        const auto first = reinterpret_cast<std::uint64_t (*)(VkInstance_T*)>(::dlsym(RTLD_DEFAULT, "fake_runtime_device"));
        *device = type == vr::TextureType_Vulkan && first && std::strcmp(std::getenv("FAKE_VR_VULKAN"), "nodevice") ? first(instance) : 0;
    }
    void AcknowledgeQuit_Exiting() override { log_system("AcknowledgeQuit_Exiting"); }
};
struct Core final : vr::IVRClientCore {
    Overlay overlay;
    System system;
    Resources resources;
    Compositor compositor;
    vr::EVRInitError Init(vr::EVRApplicationType type, const char*) override {
        if (!init_ns) init_ns = now_ns();
        log_system("Init", ",\"application_type\":" + std::to_string(static_cast<int>(type)));
        return std::getenv("FAKE_VR_INIT_FAIL") ? vr::VRInitError_Init_NoServerForBackgroundApp : vr::VRInitError_None;
    }
    void Cleanup() override { log_system("Cleanup"); }
    vr::EVRInitError IsInterfaceVersionValid(const char*) override { return vr::VRInitError_None; }
    void* GetGenericInterface(const char* name, vr::EVRInitError* error) override {
        log_system("GetGenericInterface", std::string(",\"name\":\"") + name + "\"");
        if (error) *error = vr::VRInitError_None;
        if (!std::strcmp(name, vr::IVRSystem_Version)) return static_cast<vr::IVRSystem*>(&system);
        if (!std::strcmp(name, vr::IVROverlay_Version)) return static_cast<vr::IVROverlay*>(&overlay);
        if (!std::strcmp(name, vr::IVRIPCResourceManagerClient_Version) && std::getenv("FAKE_VR_SHARED"))
            return static_cast<vr::IVRIPCResourceManagerClient*>(&resources);
        if (!std::strcmp(name, vr::IVRCompositor_Version) && std::getenv("FAKE_VR_VULKAN")) return static_cast<vr::IVRCompositor*>(&compositor);
        if (error) *error = vr::VRInitError_Init_InterfaceNotFound;
        return nullptr;
    }
    bool BIsHmdPresent() override { return true; }
    const char* GetEnglishStringForHmdError(vr::EVRInitError) override { return "fake"; }
    const char* GetIDForVRInitError(vr::EVRInitError error) override {
        return error == vr::VRInitError_None ? "VRInitError_None" :
               error == vr::VRInitError_Init_NoServerForBackgroundApp ? "VRInitError_Init_NoServerForBackgroundApp" :
               "VRInitError_Fake";
    }
};
} // namespace

extern "C" __attribute__((visibility("default"))) void* VRClientCoreFactory(const char* name, int* code) {
    static Core core;
    const bool known = !std::strcmp(name, vr::IVRClientCore_Version);
    if (code) *code = known ? vr::VRInitError_None : vr::VRInitError_Init_InterfaceNotFound;
    return known ? static_cast<vr::IVRClientCore*>(&core) : nullptr;
}
