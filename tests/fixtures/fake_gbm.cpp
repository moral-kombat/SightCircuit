// A pretend libgbm and render node for the overlay bridge's tests (tools/overlay_bridge_pictures.cpp), put in front of the
// real ones with LD_PRELOAD. Its buffers are plain memory files, which can be shared, mapped and read like the
// graphics driver's. No device is opened. A mapping is a copy that
// reaches the buffer when it is unmapped, as a driver may do it. Besides the eight gbm functions it answers, for this purpose alone:
//   opendir and open  of /dev/dri: a directory of the test's own ($FAKE_GBM_NODES), so no real node is ever touched
//   dlopen            of libgbm.so.1: this library itself, or nothing with FAKE_GBM_ABSENT
//   poll              of a buffer: ready at once, or not at all for the looks numbered in FAKE_GBM_BUSY ("8,9", "1+": from
//                     the first on)
// FAKE_GBM_STRIDE is a row's bytes (default: the width's), FAKE_GBM_MAP_STRIDE those of a mapping (default: the same);
// FAKE_GBM_FAIL names one function that then fails, FAKE_GBM_MAPS how many mappings there are before it does.
#include <cstdarg>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <dirent.h>
#include <dlfcn.h>
#include <fcntl.h>
#include <poll.h>
#include <string>
#include <sys/mman.h>
#include <time.h>
#include <unistd.h>
#include <vector>

#define PUBLIC extern "C" __attribute__((visibility("default")))
namespace {
struct Buffer { int fd; std::uint32_t stride, height; };
bool fails(const char* name) { const char* one = std::getenv("FAKE_GBM_FAIL"); return one && !std::strcmp(one, name); }
template <class F> F next(const char* name) { return reinterpret_cast<F>(::dlsym(RTLD_NEXT, name)); }
void logged(const char* call, unsigned long long value, const std::string& extra = "") {
    const char* path = std::getenv("FAKE_VR_LOG");
    timespec now{};
    clock_gettime(CLOCK_MONOTONIC, &now);
    if (FILE* log = path ? std::fopen(path, "a") : nullptr) {
        std::fprintf(log, "{\"call\":\"%s\",\"start_ns\":%llu,\"value\":%llu%s}\n", call,
                     static_cast<unsigned long long>(now.tv_sec) * 1000000000ULL + static_cast<unsigned long long>(now.tv_nsec), value, extra.c_str());
        std::fclose(log);
    }
}
bool is_buffer(int fd) {
    char name[64] = {};
    const std::string link = "/proc/self/fd/" + std::to_string(fd);
    return ::readlink(link.c_str(), name, sizeof name - 1) > 0 && std::strstr(name, "memfd:fake-gbm");
}
std::string moved(const char* path) {
    const char* nodes = std::getenv("FAKE_GBM_NODES");
    return std::strncmp(path, "/dev/dri", 8) || !nodes ? std::string(path) : nodes + std::string(path + 8);
}
int device;
struct Mapping { std::vector<unsigned char> bytes; std::uint32_t stride; };
} // namespace

PUBLIC void* gbm_create_device(int fd) { return fd < 0 || fails("gbm_create_device") ? nullptr : &device; }
PUBLIC void gbm_device_destroy(void*) { logged("gbm_device_destroy", 0); }
PUBLIC void* gbm_bo_create(void*, std::uint32_t width, std::uint32_t height, std::uint32_t format,
                           std::uint32_t flags) {
    if (fails("gbm_bo_create")) return nullptr;
    const char* wanted = std::getenv("FAKE_GBM_STRIDE");
    const std::uint32_t stride = wanted ? std::uint32_t(std::strtoul(wanted, nullptr, 10)) : width * 4;
    const int fd = ::memfd_create("fake-gbm", MFD_CLOEXEC);
    if (fd < 0 || ::ftruncate(fd, off_t(stride) * height)) return nullptr;
    logged("gbm_bo_create", stride, ",\"format\":" + std::to_string(format) + ",\"flags\":" + std::to_string(flags));
    return new Buffer{fd, stride, height};
}
PUBLIC void gbm_bo_destroy(void* bo) { auto* one = static_cast<Buffer*>(bo); ::close(one->fd); delete one; logged("gbm_bo_destroy", 0); }
PUBLIC int gbm_bo_get_fd(void* bo) { return fails("gbm_bo_get_fd") ? -1 : ::fcntl(static_cast<Buffer*>(bo)->fd, F_DUPFD_CLOEXEC, 0); }
PUBLIC std::uint32_t gbm_bo_get_stride(void* bo) { return static_cast<Buffer*>(bo)->stride; }
PUBLIC void* gbm_bo_map(void* bo, std::uint32_t, std::uint32_t, std::uint32_t, std::uint32_t height, std::uint32_t flags,
                        std::uint32_t* stride, void** mapping) {
    static long maps = 0;
    const char* most = std::getenv("FAKE_GBM_MAPS");
    if (fails("gbm_bo_map") && ++maps > (most ? std::atol(most) : 0)) return nullptr;
    const char* wanted = std::getenv("FAKE_GBM_MAP_STRIDE");
    *stride = wanted ? std::uint32_t(std::strtoul(wanted, nullptr, 10)) : static_cast<Buffer*>(bo)->stride;
    auto* one = new Mapping{std::vector<unsigned char>(std::size_t(*stride) * height, 0xEE), *stride};
    logged("map", flags);
    *mapping = one;
    return one->bytes.data();
}
PUBLIC void gbm_bo_unmap(void* bo, void* mapping) {
    auto* one = static_cast<Mapping*>(mapping);
    auto* buffer = static_cast<Buffer*>(bo);
    const std::size_t row = one->stride < buffer->stride ? one->stride : buffer->stride;
    for (std::uint32_t y = 0; y < buffer->height; ++y)
        if (::pwrite(buffer->fd, one->bytes.data() + std::size_t(y) * one->stride, row, off_t(y) * buffer->stride) != ssize_t(row)) std::abort();
    logged("unmap", 0, ",\"first\":" + std::to_string(one->bytes.front()));
    delete one;
}

PUBLIC void* dlopen(const char* name, int flags) {
    if (name && !std::strcmp(name, "libgbm.so.1")) {
        if (std::getenv("FAKE_GBM_ABSENT")) return nullptr;
        Dl_info self{};
        ::dladdr(reinterpret_cast<void*>(&gbm_create_device), &self);
        name = self.dli_fname;
    }
    return next<void* (*)(const char*, int)>("dlopen")(name, flags);
}
PUBLIC DIR* opendir(const char* path) { return next<DIR* (*)(const char*)>("opendir")(moved(path).c_str()); }
PUBLIC int open(const char* path, int flags, ...) {
    va_list rest;
    va_start(rest, flags);
    const mode_t mode = flags & O_CREAT ? va_arg(rest, mode_t) : 0;
    va_end(rest);
    return next<int (*)(const char*, int, ...)>("open")(moved(path).c_str(), flags, mode);
}
// The C library declares that poll only writes to its list, so the compiler takes this reading of it for a mistake.
#pragma GCC diagnostic ignored "-Wmaybe-uninitialized"
PUBLIC int poll(pollfd* fds, nfds_t count, int timeout) {
    if (count == 1 && is_buffer(fds->fd)) {
        static long looks = 0;
        const char* which = std::getenv("FAKE_GBM_BUSY");
        const std::string all = std::string(",") + (which ? which : "") + ",";
        ++looks;
        const bool busy = all.find("+") != std::string::npos ? looks >= std::atol(which) : all.find("," + std::to_string(looks) + ",") != std::string::npos;
        logged("busy", busy);
        fds->revents = busy ? 0 : POLLOUT;
        if (busy) ::usleep(useconds_t(timeout) * 1000);
        return !busy;
    }
    return next<int (*)(pollfd*, nfds_t, int)>("poll")(fds, count, timeout);
}
