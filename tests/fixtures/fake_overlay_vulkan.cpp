// A pretend libvulkan for the overlay bridge's tests (tools/overlay_bridge_vulkan.cpp), put in front of the real one with
// LD_PRELOAD: dlopen of libvulkan.so.1 finds this library. No device is opened. A submitted command buffer runs later, when
// somebody waits, so bytes that were changed too early are seen; what the specification forbids is logged as "vk_wrong".
// Written to $FAKE_VR_LOG, among the fake runtime's calls. It knows only the functions and the uses that the bridge and
// the reader below have.
//   FAKE_VK_ABSENT   there is no libvulkan
//   FAKE_VK_REAL     dlopen finds the machine's own libvulkan: only the reader below is of use then
//   FAKE_VK_FAIL     "name" or "name:3": that function fails (from its third call on); one that returns nothing is missing
//   FAKE_VK_RESULT   with what (a VkResult; -3 when not given)
//   FAKE_VK_STUCK    a number: the upload of that number, and all after it, never ends
//   FAKE_VK_QUEUES   "compute": no queue draws
// It also holds what the fake runtime (fake_vrclient.cpp) does with Vulkan, so that that one needs no header of it: naming
// the device, and copying a named image out through the application's own queue, as the real one's library does.
#define VK_NO_PROTOTYPES
#include <vulkan/vulkan.h>
#include <openvr.h>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <dlfcn.h>
#include <functional>
#include <map>
#include <string>
#include <time.h>
#include <vector>

#define PUBLIC extern "C" __attribute__((visibility("default")))
namespace {
void logged(const std::string& call, const std::string& extra = "") {
    const char* path = std::getenv("FAKE_VR_LOG");
    timespec now{};
    clock_gettime(CLOCK_MONOTONIC, &now);
    if (FILE* log = path ? std::fopen(path, "a") : nullptr) {
        std::fprintf(log, "{\"call\":\"%s\",\"start_ns\":%llu%s}\n", call.c_str(),
                     static_cast<unsigned long long>(now.tv_sec) * 1000000000ULL + static_cast<unsigned long long>(now.tv_nsec), extra.c_str());
        std::fclose(log);
    }
}
std::string text(const char* name, const std::string& value) { return std::string(",\"") + name + "\":\"" + value + "\""; }
std::string number(const char* name, long long value) { return std::string(",\"") + name + "\":" + std::to_string(value); }
void right(bool condition, const char* what) { if (!condition) logged("vk_wrong", text("what", what)); }
std::string setting(const char* name) { const char* value = std::getenv(name); return value ? value : ""; }

VkResult outcome(const char* name) {
    static std::map<std::string, long> calls;
    const std::string told = setting("FAKE_VK_FAIL");
    const auto colon = told.find(':');
    if (++calls[name] < (colon == std::string::npos ? 1 : std::atol(told.c_str() + colon + 1)) || told.substr(0, colon) != name) return VK_SUCCESS;
    const std::string result = setting("FAKE_VK_RESULT");
    return result.empty() ? VK_ERROR_INITIALIZATION_FAILED : VkResult(std::atoi(result.c_str()));
}
#define MAY_FAIL(name) if (const auto result = outcome(name); result != VK_SUCCESS) return result

struct Memory { std::vector<unsigned char> bytes; };
struct Buffer { VkDeviceSize size; Memory* memory; };
struct Image { VkImageCreateInfo info; VkImageLayout layout; Memory* memory; };
struct Commands { std::vector<std::function<void()>> steps; bool ended, pending; };
struct Pool { std::vector<Commands*> commands; };
struct Fence { bool signaled, pending; };
struct Submission { Commands* commands; Fence* fence; bool stuck; };
std::deque<Submission> queue;
long alive = 0;  // Everything made and not destroyed, but for the instance and the device.
int physical, device, the_queue, instance;
template <class T, class H> T* as(H handle) { return reinterpret_cast<T*>(handle); }
template <class T, class H> void gone(H handle) { if (handle) { --alive; delete as<T>(handle); } }

void run_queue() {
    while (!queue.empty() && !queue.front().stuck) {
        const auto one = queue.front();
        queue.pop_front();
        if (one.commands) {
            for (const auto& step : one.commands->steps) step();
            one.commands->pending = false;
        }
        if (one.fence) { one.fence->signaled = true; one.fence->pending = false; }
    }
}

VkResult VKAPI_CALL vkCreateInstance(const VkInstanceCreateInfo* info, const VkAllocationCallbacks*, VkInstance* made) {
    std::string names;
    for (std::uint32_t at = 0; at < info->enabledExtensionCount; ++at) names += (at ? " " : "") + std::string(info->ppEnabledExtensionNames[at]);
    logged("vkCreateInstance", text("extensions", names) + text("no_shader_cache", setting("MESA_SHADER_CACHE_DISABLE")));
    MAY_FAIL("vkCreateInstance");
    *made = reinterpret_cast<VkInstance>(&instance);
    return VK_SUCCESS;
}
void VKAPI_CALL vkDestroyInstance(VkInstance, const VkAllocationCallbacks*) { logged("vkDestroyInstance", number("alive", alive)); }
VkResult VKAPI_CALL vkEnumeratePhysicalDevices(VkInstance, std::uint32_t* count, VkPhysicalDevice* all) {
    if (all && *count) all[0] = reinterpret_cast<VkPhysicalDevice>(&physical);
    *count = 1;
    return VK_SUCCESS;
}
void VKAPI_CALL vkGetPhysicalDeviceProperties2(VkPhysicalDevice, VkPhysicalDeviceProperties2* properties) {
    properties->properties.apiVersion = VK_API_VERSION_1_3;
    if (auto* driver = static_cast<VkPhysicalDeviceDriverProperties*>(properties->pNext)) std::strcpy(driver->driverName, "pretend driver");
}
void VKAPI_CALL vkGetPhysicalDeviceQueueFamilyProperties(VkPhysicalDevice, std::uint32_t* count, VkQueueFamilyProperties* all) {
    // The first family only copies: the one that draws is to be taken.
    if (all) {
        all[0] = {}; all[0].queueCount = 1; all[0].queueFlags = VK_QUEUE_TRANSFER_BIT;
        all[1] = {}; all[1].queueCount = 1; all[1].queueFlags = setting("FAKE_VK_QUEUES") == "compute" ? VK_QUEUE_COMPUTE_BIT : VK_QUEUE_GRAPHICS_BIT;
    }
    *count = 2;
}
void VKAPI_CALL vkGetPhysicalDeviceMemoryProperties(VkPhysicalDevice, VkPhysicalDeviceMemoryProperties* all) {
    *all = {};
    all->memoryTypeCount = 2;
    all->memoryTypes[0].propertyFlags = VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT;
    all->memoryTypes[1].propertyFlags = VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT | VK_MEMORY_PROPERTY_HOST_COHERENT_BIT;
}
VkResult VKAPI_CALL vkCreateDevice(VkPhysicalDevice, const VkDeviceCreateInfo* info, const VkAllocationCallbacks*, VkDevice* made) {
    std::string names;
    for (std::uint32_t at = 0; at < info->enabledExtensionCount; ++at) names += (at ? " " : "") + std::string(info->ppEnabledExtensionNames[at]);
    logged("vkCreateDevice", text("extensions", names) + number("family", info->pQueueCreateInfos[0].queueFamilyIndex));
    MAY_FAIL("vkCreateDevice");
    *made = reinterpret_cast<VkDevice>(&device);
    return VK_SUCCESS;
}
void VKAPI_CALL vkDestroyDevice(VkDevice, const VkAllocationCallbacks*) {
    right(queue.empty(), "device destroyed with work on its queue");
    logged("vkDestroyDevice", number("alive", alive));
}
void VKAPI_CALL vkGetDeviceQueue(VkDevice, std::uint32_t, std::uint32_t, VkQueue* found) { *found = reinterpret_cast<VkQueue>(&the_queue); }

VkResult VKAPI_CALL vkCreateBuffer(VkDevice, const VkBufferCreateInfo* info, const VkAllocationCallbacks*, VkBuffer* made) {
    MAY_FAIL("vkCreateBuffer");
    *made = reinterpret_cast<VkBuffer>(new Buffer{info->size, nullptr});
    ++alive;
    return VK_SUCCESS;
}
void VKAPI_CALL vkDestroyBuffer(VkDevice, VkBuffer buffer, const VkAllocationCallbacks*) { gone<Buffer>(buffer); }
void VKAPI_CALL vkGetBufferMemoryRequirements(VkDevice, VkBuffer buffer, VkMemoryRequirements* needs) { *needs = {as<Buffer>(buffer)->size, 16, 2}; }
VkResult VKAPI_CALL vkBindBufferMemory(VkDevice, VkBuffer buffer, VkDeviceMemory memory, VkDeviceSize) {
    MAY_FAIL("vkBindBufferMemory");
    as<Buffer>(buffer)->memory = as<Memory>(memory);
    return VK_SUCCESS;
}
VkResult VKAPI_CALL vkMapMemory(VkDevice, VkDeviceMemory memory, VkDeviceSize, VkDeviceSize, VkMemoryMapFlags, void** bytes) {
    MAY_FAIL("vkMapMemory");
    *bytes = as<Memory>(memory)->bytes.data();
    return VK_SUCCESS;
}
VkResult VKAPI_CALL vkCreateImage(VkDevice, const VkImageCreateInfo* info, const VkAllocationCallbacks*, VkImage* made) {
    logged("vkCreateImage", number("format", info->format) + number("usage", info->usage) + number("tiling", info->tiling) +
                            number("width", info->extent.width) + number("height", info->extent.height));
    MAY_FAIL("vkCreateImage");
    *made = reinterpret_cast<VkImage>(new Image{*info, info->initialLayout, nullptr});
    ++alive;
    return VK_SUCCESS;
}
void VKAPI_CALL vkDestroyImage(VkDevice, VkImage image, const VkAllocationCallbacks*) { gone<Image>(image); }
void VKAPI_CALL vkGetImageMemoryRequirements(VkDevice, VkImage image, VkMemoryRequirements* needs) {
    const auto& extent = as<Image>(image)->info.extent;
    *needs = {VkDeviceSize(extent.width) * extent.height * 4, 16, 1};
}
VkResult VKAPI_CALL vkBindImageMemory(VkDevice, VkImage image, VkDeviceMemory memory, VkDeviceSize) {
    MAY_FAIL("vkBindImageMemory");
    as<Image>(image)->memory = as<Memory>(memory);
    return VK_SUCCESS;
}
VkResult VKAPI_CALL vkAllocateMemory(VkDevice, const VkMemoryAllocateInfo* info, const VkAllocationCallbacks*, VkDeviceMemory* made) {
    MAY_FAIL("vkAllocateMemory");
    *made = reinterpret_cast<VkDeviceMemory>(new Memory{std::vector<unsigned char>(info->allocationSize, 0xEE)});
    ++alive;
    return VK_SUCCESS;
}
void VKAPI_CALL vkFreeMemory(VkDevice, VkDeviceMemory memory, const VkAllocationCallbacks*) { gone<Memory>(memory); }

VkResult VKAPI_CALL vkCreateFence(VkDevice, const VkFenceCreateInfo* info, const VkAllocationCallbacks*, VkFence* made) {
    MAY_FAIL("vkCreateFence");
    *made = reinterpret_cast<VkFence>(new Fence{(info->flags & VK_FENCE_CREATE_SIGNALED_BIT) != 0, false});
    ++alive;
    return VK_SUCCESS;
}
void VKAPI_CALL vkDestroyFence(VkDevice, VkFence fence, const VkAllocationCallbacks*) { gone<Fence>(fence); }
VkResult VKAPI_CALL vkResetFences(VkDevice, std::uint32_t, const VkFence* fences) {
    MAY_FAIL("vkResetFences");
    right(!as<Fence>(fences[0])->pending, "a fence reset while it is awaited");
    as<Fence>(fences[0])->signaled = false;
    return VK_SUCCESS;
}
VkResult VKAPI_CALL vkWaitForFences(VkDevice, std::uint32_t, const VkFence* fences, VkBool32, std::uint64_t timeout_ns) {
    const auto told = outcome("vkWaitForFences");
    if (told != VK_SUCCESS) {  // Lost: nothing on the queue goes on.
        for (const auto& one : queue) {
            if (one.fence) one.fence->pending = false;
            if (one.commands) one.commands->pending = false;
        }
        queue.clear();
        return told;
    }
    run_queue();
    const bool signaled = as<Fence>(fences[0])->signaled;
    if (!signaled) {
        timespec wait{time_t(timeout_ns / 1000000000ULL), long(timeout_ns % 1000000000ULL)};
        while (nanosleep(&wait, &wait)) {}
    }
    logged("vkWaitForFences", number("signaled", signaled) + number("timeout_ns", static_cast<long long>(timeout_ns)));
    return signaled ? VK_SUCCESS : VK_TIMEOUT;
}

VkResult VKAPI_CALL vkCreateCommandPool(VkDevice, const VkCommandPoolCreateInfo*, const VkAllocationCallbacks*, VkCommandPool* made) {
    MAY_FAIL("vkCreateCommandPool");
    *made = reinterpret_cast<VkCommandPool>(new Pool{});
    ++alive;
    return VK_SUCCESS;
}
void VKAPI_CALL vkDestroyCommandPool(VkDevice, VkCommandPool pool, const VkAllocationCallbacks*) {
    if (pool) for (auto* one : as<Pool>(pool)->commands) { right(!one->pending, "commands destroyed while they run"); delete one; }
    gone<Pool>(pool);
}
VkResult VKAPI_CALL vkAllocateCommandBuffers(VkDevice, const VkCommandBufferAllocateInfo* info, VkCommandBuffer* made) {
    MAY_FAIL("vkAllocateCommandBuffers");
    auto* one = new Commands{{}, false, false};
    as<Pool>(info->commandPool)->commands.push_back(one);
    *made = reinterpret_cast<VkCommandBuffer>(one);
    return VK_SUCCESS;
}
VkResult VKAPI_CALL vkBeginCommandBuffer(VkCommandBuffer, const VkCommandBufferBeginInfo*) { MAY_FAIL("vkBeginCommandBuffer"); return VK_SUCCESS; }
VkResult VKAPI_CALL vkEndCommandBuffer(VkCommandBuffer commands) {
    MAY_FAIL("vkEndCommandBuffer");
    as<Commands>(commands)->ended = true;
    return VK_SUCCESS;
}
void VKAPI_CALL vkCmdPipelineBarrier(VkCommandBuffer commands, VkPipelineStageFlags from, VkPipelineStageFlags to, VkDependencyFlags,
                                     std::uint32_t, const VkMemoryBarrier*, std::uint32_t, const VkBufferMemoryBarrier*,
                                     std::uint32_t, const VkImageMemoryBarrier* barriers) {
    const auto one = barriers[0];
    const auto waits_for = [](VkPipelineStageFlags stages) { return (stages & (VK_PIPELINE_STAGE_TRANSFER_BIT | VK_PIPELINE_STAGE_ALL_COMMANDS_BIT)) != 0; };
    right(waits_for(from) && waits_for(to), "a barrier that no copy waits for");
    as<Commands>(commands)->steps.push_back([one] {
        auto& image = *as<Image>(one.image);
        right(one.oldLayout == VK_IMAGE_LAYOUT_UNDEFINED || one.oldLayout == image.layout, "a barrier from another layout");
        if (one.oldLayout == VK_IMAGE_LAYOUT_UNDEFINED) image.memory->bytes.assign(image.memory->bytes.size(), 0xEE);  // Not kept.
        if (one.oldLayout == VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL) right(one.srcAccessMask & VK_ACCESS_TRANSFER_WRITE_BIT, "a write not made available");
        if (one.newLayout == VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL) right(one.dstAccessMask & VK_ACCESS_TRANSFER_WRITE_BIT, "a write before its barrier");
        if (one.newLayout == VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            right(one.dstAccessMask & (VK_ACCESS_TRANSFER_READ_BIT | VK_ACCESS_MEMORY_READ_BIT), "a read before its barrier");
        image.layout = one.newLayout;
    });
}
void VKAPI_CALL vkCmdCopyBufferToImage(VkCommandBuffer commands, VkBuffer from, VkImage to, VkImageLayout layout, std::uint32_t, const VkBufferImageCopy* region) {
    const auto extent = region->imageExtent;
    as<Commands>(commands)->steps.push_back([from, to, layout, extent] {
        auto& image = *as<Image>(to);
        right(layout == VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL && image.layout == layout, "a copy into an image in another layout");
        right(extent.width == image.info.extent.width && extent.height == image.info.extent.height, "a copy of a part");
        std::memcpy(image.memory->bytes.data(), as<Buffer>(from)->memory->bytes.data(), image.memory->bytes.size());
    });
}
void VKAPI_CALL vkCmdCopyImageToBuffer(VkCommandBuffer commands, VkImage from, VkImageLayout layout, VkBuffer to, std::uint32_t, const VkBufferImageCopy*) {
    as<Commands>(commands)->steps.push_back([from, to, layout] {
        auto& image = *as<Image>(from);
        right(layout == VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL && image.layout == layout, "an image named in another layout");
        std::memcpy(as<Buffer>(to)->memory->bytes.data(), image.memory->bytes.data(), image.memory->bytes.size());
    });
}
VkResult VKAPI_CALL vkQueueSubmit(VkQueue, std::uint32_t count, const VkSubmitInfo* info, VkFence fence) {
    static long uploads = 0;
    auto* commands = count ? as<Commands>(info->pCommandBuffers[0]) : nullptr;
    auto* one = as<Fence>(fence);
    if (one) {  // The bridge's; the reader below has none.
        logged("vkQueueSubmit", number("upload", commands != nullptr));
        MAY_FAIL("vkQueueSubmit");
        right(!one->signaled && !one->pending, "a fence that is in use");
        one->pending = true;
    }
    if (commands) { right(commands->ended && !commands->pending, "commands that are not ready"); commands->pending = true; }
    const long stuck = std::atol(setting("FAKE_VK_STUCK").c_str());
    queue.push_back({commands, one, commands && one && stuck && ++uploads >= stuck});
    return VK_SUCCESS;
}
VkResult VKAPI_CALL vkQueueWaitIdle(VkQueue) { run_queue(); return VK_SUCCESS; }

PFN_vkVoidFunction VKAPI_CALL find(VkInstance, const char* name) {
#define KNOWN(function) {#function, reinterpret_cast<PFN_vkVoidFunction>(function)}
    static const std::map<std::string, PFN_vkVoidFunction> all{
        KNOWN(vkCreateInstance), KNOWN(vkDestroyInstance), KNOWN(vkEnumeratePhysicalDevices), KNOWN(vkGetPhysicalDeviceProperties2),
        KNOWN(vkGetPhysicalDeviceQueueFamilyProperties), KNOWN(vkGetPhysicalDeviceMemoryProperties), KNOWN(vkCreateDevice), KNOWN(vkDestroyDevice),
        KNOWN(vkGetDeviceQueue), KNOWN(vkCreateBuffer), KNOWN(vkDestroyBuffer), KNOWN(vkGetBufferMemoryRequirements), KNOWN(vkBindBufferMemory),
        KNOWN(vkMapMemory), KNOWN(vkCreateImage), KNOWN(vkDestroyImage), KNOWN(vkGetImageMemoryRequirements), KNOWN(vkBindImageMemory),
        KNOWN(vkAllocateMemory), KNOWN(vkFreeMemory), KNOWN(vkCreateFence), KNOWN(vkDestroyFence), KNOWN(vkResetFences), KNOWN(vkWaitForFences),
        KNOWN(vkCreateCommandPool), KNOWN(vkDestroyCommandPool), KNOWN(vkAllocateCommandBuffers), KNOWN(vkBeginCommandBuffer), KNOWN(vkEndCommandBuffer),
        KNOWN(vkCmdPipelineBarrier), KNOWN(vkCmdCopyBufferToImage), KNOWN(vkCmdCopyImageToBuffer), KNOWN(vkQueueSubmit), KNOWN(vkQueueWaitIdle)};
    const auto one = all.find(name);
    if (one == all.end() || setting("FAKE_VK_FAIL") == std::string(name) + ":missing") return nullptr;
    return one->second;
}
#undef KNOWN

// The machine's libvulkan or the one above, whichever the bridge got.
PFN_vkGetInstanceProcAddr loader() {
    void* library = ::dlopen("libvulkan.so.1", RTLD_NOW | RTLD_LOCAL);
    return reinterpret_cast<PFN_vkGetInstanceProcAddr>(::dlsym(library, "vkGetInstanceProcAddr"));
}
} // namespace

PUBLIC PFN_vkVoidFunction VKAPI_CALL vkGetInstanceProcAddr(VkInstance made, const char* name) { return find(made, name); }
PUBLIC void* dlopen(const char* name, int flags) {
    if (name && !std::strcmp(name, "libvulkan.so.1") && !std::getenv("FAKE_VK_REAL")) {
        logged("load_vulkan");
        if (std::getenv("FAKE_VK_ABSENT")) return nullptr;
        Dl_info self{};
        ::dladdr(reinterpret_cast<void*>(&vkGetInstanceProcAddr), &self);
        name = self.dli_fname;
    }
    return reinterpret_cast<void* (*)(const char*, int)>(::dlsym(RTLD_NEXT, "dlopen"))(name, flags);
}

// What the fake runtime does with Vulkan.
#define FOUND(name) const auto name = reinterpret_cast<PFN_##name>(get(made, #name))
PUBLIC std::uint64_t fake_runtime_device(VkInstance made) {
    const auto get = loader();
    FOUND(vkEnumeratePhysicalDevices);
    std::uint32_t count = 1;
    VkPhysicalDevice first = VK_NULL_HANDLE;
    vkEnumeratePhysicalDevices(made, &count, &first);
    return reinterpret_cast<std::uint64_t>(first);
}
PUBLIC bool fake_runtime_copies(const vr::VRVulkanTextureData_t* named, unsigned char* into) {
    const auto get = loader();
    const VkInstance made = named->m_pInstance;
    const VkDevice on = named->m_pDevice;
    FOUND(vkGetPhysicalDeviceMemoryProperties); FOUND(vkCreateBuffer); FOUND(vkDestroyBuffer); FOUND(vkGetBufferMemoryRequirements);
    FOUND(vkAllocateMemory); FOUND(vkFreeMemory); FOUND(vkBindBufferMemory); FOUND(vkMapMemory); FOUND(vkCreateCommandPool);
    FOUND(vkDestroyCommandPool); FOUND(vkAllocateCommandBuffers); FOUND(vkBeginCommandBuffer); FOUND(vkEndCommandBuffer);
    FOUND(vkCmdCopyImageToBuffer); FOUND(vkQueueSubmit); FOUND(vkQueueWaitIdle);
    const std::size_t size = std::size_t(named->m_nWidth) * named->m_nHeight * 4;
    VkBufferCreateInfo buffer_info{VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO, nullptr, 0, size, VK_BUFFER_USAGE_TRANSFER_DST_BIT, VK_SHARING_MODE_EXCLUSIVE, 0, nullptr};
    VkBuffer buffer = VK_NULL_HANDLE;
    vkCreateBuffer(on, &buffer_info, nullptr, &buffer);
    VkMemoryRequirements needs{};
    vkGetBufferMemoryRequirements(on, buffer, &needs);
    VkPhysicalDeviceMemoryProperties kinds{};
    vkGetPhysicalDeviceMemoryProperties(named->m_pPhysicalDevice, &kinds);
    VkMemoryAllocateInfo memory_info{VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO, nullptr, needs.size, 0};
    constexpr VkMemoryPropertyFlags kMapped = VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT | VK_MEMORY_PROPERTY_HOST_COHERENT_BIT;
    while (!(needs.memoryTypeBits & 1U << memory_info.memoryTypeIndex) ||
           (kinds.memoryTypes[memory_info.memoryTypeIndex].propertyFlags & kMapped) != kMapped) ++memory_info.memoryTypeIndex;
    VkDeviceMemory memory = VK_NULL_HANDLE;
    vkAllocateMemory(on, &memory_info, nullptr, &memory);
    vkBindBufferMemory(on, buffer, memory, 0);
    void* bytes = nullptr;
    vkMapMemory(on, memory, 0, VK_WHOLE_SIZE, 0, &bytes);
    VkCommandPoolCreateInfo pool_info{VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO, nullptr, 0, named->m_nQueueFamilyIndex};
    VkCommandPool pool = VK_NULL_HANDLE;
    vkCreateCommandPool(on, &pool_info, nullptr, &pool);
    VkCommandBufferAllocateInfo commands_info{VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO, nullptr, pool, VK_COMMAND_BUFFER_LEVEL_PRIMARY, 1};
    VkCommandBuffer commands = VK_NULL_HANDLE;
    vkAllocateCommandBuffers(on, &commands_info, &commands);
    VkCommandBufferBeginInfo begin{VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO, nullptr, 0, nullptr};
    vkBeginCommandBuffer(commands, &begin);
    VkBufferImageCopy whole{};
    whole.imageSubresource = {VK_IMAGE_ASPECT_COLOR_BIT, 0, 0, 1};
    whole.imageExtent = {named->m_nWidth, named->m_nHeight, 1};
    vkCmdCopyImageToBuffer(commands, reinterpret_cast<VkImage>(named->m_nImage), VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL, buffer, 1, &whole);
    vkEndCommandBuffer(commands);
    VkSubmitInfo submit{};
    submit.sType = VK_STRUCTURE_TYPE_SUBMIT_INFO;
    submit.commandBufferCount = 1; submit.pCommandBuffers = &commands;
    const bool done = vkQueueSubmit(named->m_pQueue, 1, &submit, VK_NULL_HANDLE) == VK_SUCCESS && vkQueueWaitIdle(named->m_pQueue) == VK_SUCCESS;
    std::memcpy(into, bytes, size);
    vkDestroyCommandPool(on, pool, nullptr);
    vkDestroyBuffer(on, buffer, nullptr);
    vkFreeMemory(on, memory, nullptr);
    return done;
}
