// Overlay bridge, pictures unit: the shared pictures (item L42). A few linear buffers of the panel's size are made
// once through libgbm on the GPU's render node, handed to the runtime once as dma-bufs, and then written in turn by
// this process, through libgbm: SetOverlayTexture names a buffer the runtime was given, instead of handing it another copy. What the
// runtime then does with it is its own affair. libgbm is part of the system's graphics driver; it is loaded when it
// is there and never linked, so the bridge builds and runs without it (with copies, as before). Nothing here shows
// or hides anything, and no buffer's contents ever leave the process but to the runtime.
// Only SIGHTCIRCUIT_PICTURES=shared or shared-shown in the environment asks for this way; else the pictures go as copies. On the
// Frame the runtime took the buffers and every call, and the wearer saw old boxes stand still in front of them (E122),
// which no answer of the runtime's said. "shared-shown" is the same with every picture named and shown, as copies
// are: for a runtime that reads a buffer again only at a show.
#include "overlay_bridge.hpp"
#include <cstdlib>
#include <cstring>
#include <dirent.h>
#include <dlfcn.h>
#include <fcntl.h>
#include <poll.h>
#include <unistd.h>

namespace sightcircuit_bridge {
namespace {
// The part of libgbm's stable C interface used here, declared by hand so that no header of it is needed to build.
struct Gbm {
    void* (*create_device)(int);
    void (*device_destroy)(void*);
    void* (*bo_create)(void*, std::uint32_t, std::uint32_t, std::uint32_t, std::uint32_t);
    void (*bo_destroy)(void*);
    int (*bo_get_fd)(void*);
    std::uint32_t (*bo_get_stride)(void*);
    void* (*bo_map)(void*, std::uint32_t, std::uint32_t, std::uint32_t, std::uint32_t, std::uint32_t, std::uint32_t*, void**);
    void (*bo_unmap)(void*, void*);
} gbm{};
constexpr std::uint32_t kGbmLinear = 1U << 4, kGbmRendering = 1U << 2, kGbmTransferWrite = 1U << 1;
// DRM_FORMAT_ABGR8888, "AB24": the bytes R, G, B, A in memory order, as the frames arrive.
constexpr std::uint32_t kFormat = std::uint32_t('A') | std::uint32_t('B') << 8 | std::uint32_t('2') << 16 | std::uint32_t('4') << 24;
constexpr std::uint64_t kModifierLinear = 0;  // DRM_FORMAT_MOD_LINEAR

template <class F> bool symbol(void* library, const char* name, F& into) {
    into = reinterpret_cast<F>(::dlsym(library, name));
    return into != nullptr;
}
// Whether no fence says any more that the buffer is read, after a few milliseconds at most. (A reader that leaves no
// fence on the buffer itself, as a Vulkan program may, is not seen.) The driver's mapping would wait for that
// without a bound, and with it the loop that takes an old picture down.
constexpr int kBusyWaitMs = 4;
bool free_to_write(int fd) {
    pollfd state{fd, POLLOUT, 0};
    return ::poll(&state, 1, kBusyWaitMs) > 0 && (state.revents & POLLOUT);
}
int open_render_node() {
    DIR* directory = ::opendir("/dev/dri");
    if (!directory) return -1;
    std::vector<std::string> names;
    while (const auto* entry = ::readdir(directory))
        if (!std::strncmp(entry->d_name, "renderD", 7)) names.emplace_back(entry->d_name);
    ::closedir(directory);
    std::sort(names.begin(), names.end());
    for (const auto& name : names) {
        const int fd = ::open(("/dev/dri/" + name).c_str(), O_RDWR | O_CLOEXEC);
        if (fd >= 0) return fd;
    }
    return -1;
}
// Whether the runtime takes a buffer named as linear. One that names no layouts at all (the "invalid" one alone) could
// take the buffer for another layout and show rubbish without saying so: copies then. One that gives no answer is asked
// by the import itself.
bool takes_linear(vr::IVRIPCResourceManagerClient* manager) {
    std::uint32_t count = 0;
    if (!manager->GetDmabufModifiers(vr::VRApplication_Overlay, kFormat, &count, nullptr) || !count || count > 4096) return true;
    std::vector<std::uint64_t> offered(count, ~kModifierLinear);
    if (!manager->GetDmabufModifiers(vr::VRApplication_Overlay, kFormat, &count, offered.data())) return true;
    return std::find(offered.begin(), offered.end(), kModifierLinear) != offered.end();
}
} // namespace

bool SharedPictures::make(Buffer& buffer) {
    buffer.object = gbm.bo_create(buffer_device, width, height, kFormat, kGbmLinear | kGbmRendering);
    if (!buffer.object) buffer.object = gbm.bo_create(buffer_device, width, height, kFormat, kGbmLinear);
    if (!buffer.object) { reason = "buffer_not_made"; return false; }
    stride = gbm.bo_get_stride(buffer.object);
    buffer.fd = gbm.bo_get_fd(buffer.object);
    if (buffer.fd < 0) { reason = "buffer_not_shared"; return false; }
    const auto size = ::lseek(buffer.fd, 0, SEEK_END);
    const auto needed = std::size_t(stride) * height;
    if (stride < width * contract::kRgbaBytes || size < 0 || std::size_t(size) < needed) { reason = "buffer_too_small"; return false; }
    vr::DmabufAttributes_t attributes{};
    attributes.unWidth = width; attributes.unHeight = height; attributes.unDepth = 1;
    attributes.unMipLevels = attributes.unArrayLayers = attributes.unSampleCount = 1;
    attributes.unFormat = kFormat; attributes.ulModifier = kModifierLinear;
    attributes.unPlaneCount = 1;
    attributes.plane[0].unOffset = 0; attributes.plane[0].unStride = stride; attributes.plane[0].nFd = buffer.fd;
    if (!vr::VRIPCResourceManager()->ImportDmabuf(vr::VRApplication_Overlay, &attributes, &buffer.shared) ||
            buffer.shared == INVALID_SHARED_TEXTURE_HANDLE) {
        buffer.shared = INVALID_SHARED_TEXTURE_HANDLE;
        reason = "runtime_did_not_import"; return false;
    }
    // The header does not say whether the import itself holds the buffer. Asked for by name, it is held until close().
    if (!vr::VRIPCResourceManager()->RefResource(buffer.shared, nullptr)) { reason = "runtime_did_not_keep"; return false; }
    return true;
}
bool SharedPictures::open(std::uint32_t w, std::uint32_t h) noexcept {
    try {
        close();
        reason.clear();
        width = w; height = h;
        const auto failed = [&](const char* why) { close(); reason = why; return false; };
        const char* wanted = std::getenv("SIGHTCIRCUIT_PICTURES");
        asked = nullptr;
        for (const char* way : {"shared", "shared-shown"}) if (wanted && !std::strcmp(wanted, way)) asked = way;
        show_each = asked && !std::strcmp(asked, "shared-shown");
        if (!asked) return failed("not_asked_for");
        auto* manager = vr::VRIPCResourceManager();
        if (!manager) return failed("runtime_lacks_the_interface");
        void* library = ::dlopen("libgbm.so.1", RTLD_NOW | RTLD_LOCAL);
        if (!library) return failed("libgbm_not_found");
        if (!symbol(library, "gbm_create_device", gbm.create_device) || !symbol(library, "gbm_device_destroy", gbm.device_destroy) ||
                !symbol(library, "gbm_bo_create", gbm.bo_create) || !symbol(library, "gbm_bo_destroy", gbm.bo_destroy) ||
                !symbol(library, "gbm_bo_get_fd", gbm.bo_get_fd) || !symbol(library, "gbm_bo_get_stride", gbm.bo_get_stride) ||
                !symbol(library, "gbm_bo_map", gbm.bo_map) || !symbol(library, "gbm_bo_unmap", gbm.bo_unmap))
            return failed("libgbm_incomplete");
        node = open_render_node();
        if (node < 0) return failed("no_render_node");
        buffer_device = gbm.create_device(node);
        if (!buffer_device) return failed("no_buffer_device");
        if (!takes_linear(manager)) return failed("runtime_takes_no_linear_buffer");
        for (auto& buffer : buffers)
            if (!make(buffer)) return failed(std::string(reason).c_str());
        is_ready = true;
        return true;
    } catch (const std::exception&) {
        close();
        reason = "out_of_memory";
        return false;
    }
}
SharedPictures::Buffer* SharedPictures::free_buffer() noexcept {
    // The one named longest ago, or the one after it; never the one named last.
    for (unsigned at = 0; at + 1 < kCount; ++at) {
        auto& buffer = buffers[(next + at) % kCount];
        if (free_to_write(buffer.fd)) { next = (next + at + 1) % kCount; return &buffer; }
        ++busy;
    }
    return nullptr;
}
bool SharedPictures::write(const void* rgba, vr::Texture_t& texture) noexcept {
    auto* buffer = free_buffer();
    if (!buffer) { reason = "buffers_busy"; return false; }
    // Through the graphics driver's own mapping, whatever it takes there for the GPU to see the bytes. At first they went
    // into the dma-buf's own mapping, between its begin and end calls; whether that left the old pictures of E122 in the
    // wearer's view is not known.
    std::uint32_t mapped_stride = 0;
    void* mapping = nullptr;
    auto* to = static_cast<std::uint8_t*>(gbm.bo_map(buffer->object, 0, 0, width, height, kGbmTransferWrite, &mapped_stride, &mapping));
    const std::size_t row = std::size_t(width) * contract::kRgbaBytes;
    if (!to || mapped_stride < row) {
        if (to) gbm.bo_unmap(buffer->object, mapping);
        reason = "buffer_not_mapped"; return false;
    }
    const auto* from = static_cast<const std::uint8_t*>(rgba);
    if (mapped_stride == row) std::memcpy(to, from, row * height);
    else for (std::uint32_t y = 0; y < height; ++y) std::memcpy(to + std::size_t(y) * mapped_stride, from + y * row, row);
    gbm.bo_unmap(buffer->object, mapping);
    texture = {};
    texture.handle = &buffer->shared;  // A pointer to the handle, as the header says; it lives as long as the buffer.
    texture.eType = vr::TextureType_SharedTextureHandle;
    texture.eColorSpace = vr::ColorSpace_Gamma;
    return true;
}
void SharedPictures::close() noexcept {
    is_ready = false;
    for (auto& buffer : buffers) {
        if (buffer.shared != INVALID_SHARED_TEXTURE_HANDLE)
            if (auto* manager = vr::VRIPCResourceManager()) manager->UnrefResource(buffer.shared);
        if (buffer.fd >= 0) ::close(buffer.fd);
        if (buffer.object) gbm.bo_destroy(buffer.object);
        buffer = Buffer{};
    }
    if (buffer_device) { gbm.device_destroy(buffer_device); buffer_device = nullptr; }
    if (node >= 0) { ::close(node); node = -1; }
    // libgbm stays loaded: a graphics driver taken out of a running process can take the process with it.
    next = 0;
}
} // namespace sightcircuit_bridge
