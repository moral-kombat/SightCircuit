// Overlay bridge, pictures unit: the shared pictures (item L42). A few linear buffers of the panel's size are made
// once through libgbm on the GPU's render node, handed to the runtime once as dma-bufs, and then written in turn by
// this process: SetOverlayTexture names a buffer the runtime already has, so no picture is copied through the
// runtime's pipe and no texture is made for it. libgbm is part of the system's graphics driver; it is loaded when it
// is there and never linked, so the bridge builds and runs without it (with copies, as before). Nothing here shows
// or hides anything, and no buffer's contents ever leave the process but to the runtime.
#include "overlay_bridge.hpp"
#include <cerrno>
#include <cstring>
#include <dirent.h>
#include <dlfcn.h>
#include <fcntl.h>
#include <linux/dma-buf.h>
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <unistd.h>

// Where the render nodes are; the tests' build names a directory of its own.
#ifndef SIGHTCIRCUIT_RENDER_NODES
#define SIGHTCIRCUIT_RENDER_NODES "/dev/dri"
#endif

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
} gbm{};
constexpr std::uint32_t kGbmLinear = 1U << 4, kGbmRendering = 1U << 2;
// DRM_FORMAT_ABGR8888, "AB24": the bytes R, G, B, A in memory order, as the frames arrive.
constexpr std::uint32_t kFormat = std::uint32_t('A') | std::uint32_t('B') << 8 | std::uint32_t('2') << 16 | std::uint32_t('4') << 24;
constexpr std::uint64_t kModifierLinear = 0, kModifierInvalid = 0x00ffffffffffffffULL;

template <class F> bool symbol(void* library, const char* name, F& into) {
    into = reinterpret_cast<F>(::dlsym(library, name));
    return into != nullptr;
}
bool sync(int fd, std::uint64_t flags) {
    dma_buf_sync request{};
    request.flags = flags | DMA_BUF_SYNC_WRITE;
    int result;
    do result = ::ioctl(fd, DMA_BUF_IOCTL_SYNC, &request); while (result && (errno == EINTR || errno == EAGAIN));
    return result == 0;
}
int open_render_node() {
    DIR* directory = ::opendir(SIGHTCIRCUIT_RENDER_NODES);
    if (!directory) return -1;
    std::vector<std::string> names;
    while (const auto* entry = ::readdir(directory))
        if (!std::strncmp(entry->d_name, "renderD", 7)) names.emplace_back(entry->d_name);
    ::closedir(directory);
    std::sort(names.begin(), names.end());
    for (const auto& name : names) {
        const int fd = ::open((std::string(SIGHTCIRCUIT_RENDER_NODES "/") + name).c_str(), O_RDWR | O_CLOEXEC);
        if (fd >= 0) return fd;
    }
    return -1;
}
// The layout a linear buffer is to be named by, from what the runtime says it takes; false when it takes neither.
bool linear_modifier(vr::IVRIPCResourceManagerClient* manager, std::uint64_t& modifier) {
    std::uint32_t count = 0;
    modifier = kModifierLinear;
    if (!manager->GetDmabufModifiers(vr::VRApplication_Overlay, kFormat, &count, nullptr) || !count || count > 4096) return true;
    std::vector<std::uint64_t> offered(count, kModifierInvalid);
    if (!manager->GetDmabufModifiers(vr::VRApplication_Overlay, kFormat, &count, offered.data())) return true;
    const auto has = [&](std::uint64_t one) { return std::find(offered.begin(), offered.end(), one) != offered.end(); };
    if (has(kModifierLinear)) return true;
    modifier = kModifierInvalid;  // The runtime names no layouts at all: the driver's own understanding of the buffer.
    return has(kModifierInvalid);
}
} // namespace

bool SharedPictures::make(Buffer& buffer, std::uint64_t modifier) {
    buffer.object = gbm.bo_create(device, width, height, kFormat, kGbmLinear | kGbmRendering);
    if (!buffer.object) buffer.object = gbm.bo_create(device, width, height, kFormat, kGbmLinear);
    if (!buffer.object) { reason = "buffer_not_made"; return false; }
    stride = gbm.bo_get_stride(buffer.object);
    buffer.fd = gbm.bo_get_fd(buffer.object);
    if (buffer.fd < 0) { reason = "buffer_not_shared"; return false; }
    const auto size = ::lseek(buffer.fd, 0, SEEK_END);
    const auto needed = std::size_t(stride) * height;
    if (stride < width * contract::kRgbaBytes || size < 0 || std::size_t(size) < needed) { reason = "buffer_too_small"; return false; }
    buffer.mapped = ::mmap(nullptr, needed, PROT_READ | PROT_WRITE, MAP_SHARED, buffer.fd, 0);
    if (buffer.mapped == MAP_FAILED) { buffer.mapped = nullptr; reason = "buffer_not_mapped"; return false; }
    buffer.size = needed;
    vr::DmabufAttributes_t attributes{};
    attributes.unWidth = width; attributes.unHeight = height; attributes.unDepth = 1;
    attributes.unMipLevels = attributes.unArrayLayers = attributes.unSampleCount = 1;
    attributes.unFormat = kFormat; attributes.ulModifier = modifier;
    attributes.unPlaneCount = 1;
    attributes.plane[0].unOffset = 0; attributes.plane[0].unStride = stride; attributes.plane[0].nFd = buffer.fd;
    if (!vr::VRIPCResourceManager()->ImportDmabuf(vr::VRApplication_Overlay, &attributes, &buffer.shared) ||
            buffer.shared == INVALID_SHARED_TEXTURE_HANDLE) {
        buffer.shared = INVALID_SHARED_TEXTURE_HANDLE;
        reason = "runtime_did_not_import"; return false;
    }
    return true;
}
bool SharedPictures::open(std::uint32_t w, std::uint32_t h) noexcept {
    try {
        close();
        reason.clear();
        width = w; height = h;
        const auto failed = [&](const char* why) { close(); reason = why; return false; };
        auto* manager = vr::VRIPCResourceManager();
        if (!manager) return failed("runtime_lacks_the_interface");
        library = ::dlopen("libgbm.so.1", RTLD_NOW | RTLD_LOCAL);
        if (!library) return failed("libgbm_not_found");
        if (!symbol(library, "gbm_create_device", gbm.create_device) || !symbol(library, "gbm_device_destroy", gbm.device_destroy) ||
                !symbol(library, "gbm_bo_create", gbm.bo_create) || !symbol(library, "gbm_bo_destroy", gbm.bo_destroy) ||
                !symbol(library, "gbm_bo_get_fd", gbm.bo_get_fd) || !symbol(library, "gbm_bo_get_stride", gbm.bo_get_stride))
            return failed("libgbm_incomplete");
        node = open_render_node();
        if (node < 0) return failed("no_render_node");
        device = gbm.create_device(node);
        if (!device) return failed("no_buffer_device");
        std::uint64_t modifier = kModifierLinear;
        if (!linear_modifier(manager, modifier)) return failed("runtime_takes_no_linear_buffer");
        for (auto& buffer : buffers)
            if (!make(buffer, modifier)) return failed(std::string(reason).c_str());
        is_ready = true;
        return true;
    } catch (const std::exception&) {
        close();
        reason = "out_of_memory";
        return false;
    }
}
vr::Texture_t SharedPictures::write(const void* rgba) noexcept {
    auto& buffer = buffers[next];
    next = (next + 1) % kCount;
    const bool began = sync(buffer.fd, DMA_BUF_SYNC_START);
    const std::size_t row = std::size_t(width) * contract::kRgbaBytes;
    const auto* from = static_cast<const std::uint8_t*>(rgba);
    auto* to = static_cast<std::uint8_t*>(buffer.mapped);
    if (stride == row) std::memcpy(to, from, row * height);
    else for (std::uint32_t y = 0; y < height; ++y) std::memcpy(to + std::size_t(y) * stride, from + y * row, row);
    if (!sync(buffer.fd, DMA_BUF_SYNC_END) || !began) ++sync_failures;
    vr::Texture_t texture{};
    texture.handle = &buffer.shared;  // A pointer to the handle, as the header says; it lives as long as the buffer.
    texture.eType = vr::TextureType_SharedTextureHandle;
    texture.eColorSpace = vr::ColorSpace_Gamma;
    return texture;
}
void SharedPictures::close() noexcept {
    is_ready = false;
    for (auto& buffer : buffers) {
        if (buffer.shared != INVALID_SHARED_TEXTURE_HANDLE)
            if (auto* manager = vr::VRIPCResourceManager()) manager->UnrefResource(buffer.shared);
        if (buffer.mapped) ::munmap(buffer.mapped, buffer.size);
        if (buffer.fd >= 0) ::close(buffer.fd);
        if (buffer.object) gbm.bo_destroy(buffer.object);
        buffer = Buffer{};
    }
    if (device) { gbm.device_destroy(device); device = nullptr; }
    if (node >= 0) { ::close(node); node = -1; }
    if (library) { ::dlclose(library); library = nullptr; }
    next = 0;
}
} // namespace sightcircuit_bridge
