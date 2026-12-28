// Overlay bridge, vulkan unit: the pictures as ordinary Vulkan images (SIGHTCIRCUIT_PICTURES=vulkan). A few images of the
// panel's size are made once on the graphics device the runtime names; each picture is uploaded to the next one, and
// SetOverlayTexture names that image (TextureType_Vulkan). The runtime's own library in this process then works on
// our queue (by common description it copies the image there). What the header (openvr.h, VRVulkanTextureData_t) and the page it points to
// (https://github.com/ValveSoftware/openvr/wiki/Vulkan) ask for:
//   - the instance and the device have every extension the runtime lists for them, and the device is the one it names;
//   - the image has the usages TRANSFER_SRC and SAMPLED, one of the formats listed there, and is in the layout
//     TRANSFER_SRC_OPTIMAL when it is named, in which the runtime leaves it;
//   - nobody else uses the queue while the runtime's call runs: this process has one queue and one thread that uses it;
//   - the runtime is shut down before the images, and what they belong to, are destroyed.
// libvulkan is loaded when it is asked for and never linked, so the bridge runs without it (with copies). No shader is
// made here, nothing is shown or hidden, and no picture leaves the process but to the runtime.
#include "overlay_bridge.hpp"
#include <cstring>
#include <dlfcn.h>
#include <iterator>
#include <sstream>
#include <vulkan/vulkan.h>

namespace sightcircuit_bridge {
namespace {
// How long an upload may take, and at the end all that is left on the queue. An upload that takes longer is the last one:
// the thread that waits here also takes the old picture down.
constexpr std::uint64_t kUploadWaitNs = 50 * 1000000ULL, kIdleWaitNs = 1000 * 1000000ULL;
// The bytes of a picture are what a display takes, with sRGB's curve in them. So says the format, and so says
// ColorSpace_Gamma beside it, as for the copies. A copy of the image keeps its bytes under this format as under UNORM;
// but whoever reads it through the format alone gets the right light from this one, and too bright a picture from UNORM.
constexpr VkFormat kFormat = VK_FORMAT_R8G8B8A8_SRGB;
constexpr std::uint32_t kMaxExtensionBytes = 16384;

#define SIGHTCIRCUIT_BRIDGE_VK(X) \
    X(vkDestroyInstance) X(vkGetPhysicalDeviceProperties2) X(vkGetPhysicalDeviceQueueFamilyProperties) \
    X(vkGetPhysicalDeviceMemoryProperties) X(vkCreateDevice) X(vkDestroyDevice) X(vkGetDeviceQueue) \
    X(vkCreateBuffer) X(vkDestroyBuffer) X(vkGetBufferMemoryRequirements) X(vkBindBufferMemory) X(vkMapMemory) \
    X(vkCreateImage) X(vkDestroyImage) X(vkGetImageMemoryRequirements) X(vkBindImageMemory) \
    X(vkAllocateMemory) X(vkFreeMemory) X(vkCreateFence) X(vkDestroyFence) X(vkResetFences) X(vkWaitForFences) \
    X(vkCreateCommandPool) X(vkDestroyCommandPool) X(vkAllocateCommandBuffers) X(vkBeginCommandBuffer) \
    X(vkEndCommandBuffer) X(vkCmdPipelineBarrier) X(vkCmdCopyBufferToImage) X(vkQueueSubmit)

// The names in one of the runtime's lists, which are separated by spaces.
template <class Ask> std::vector<std::string> extensions(Ask ask) {
    std::vector<char> text(std::min(ask(nullptr, 0), kMaxExtensionBytes) + 1, '\0');
    if (text.size() > 1) ask(text.data(), std::uint32_t(text.size() - 1));
    std::istringstream words(text.data());
    return {std::istream_iterator<std::string>(words), std::istream_iterator<std::string>()};
}
std::vector<const char*> pointers(const std::vector<std::string>& names) {
    std::vector<const char*> all;
    for (const auto& name : names) all.push_back(name.c_str());
    return all;
}
VkImageMemoryBarrier turned(VkImage image, VkImageLayout from, VkAccessFlags written, VkImageLayout to, VkAccessFlags next) {
    VkImageMemoryBarrier barrier{};
    barrier.sType = VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER;
    barrier.srcAccessMask = written; barrier.dstAccessMask = next;
    barrier.oldLayout = from; barrier.newLayout = to;
    barrier.srcQueueFamilyIndex = barrier.dstQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED;
    barrier.image = image;
    barrier.subresourceRange = {VK_IMAGE_ASPECT_COLOR_BIT, 0, 1, 0, 1};
    return barrier;
}
} // namespace

struct VulkanPictures::Gpu {
#define SIGHTCIRCUIT_BRIDGE_VK_DECLARE(name) PFN_##name name = nullptr;
    SIGHTCIRCUIT_BRIDGE_VK(SIGHTCIRCUIT_BRIDGE_VK_DECLARE)
#undef SIGHTCIRCUIT_BRIDGE_VK_DECLARE
    VkInstance instance = VK_NULL_HANDLE;
    VkPhysicalDevice physical = VK_NULL_HANDLE;
    VkDevice device = VK_NULL_HANDLE;
    VkQueue queue = VK_NULL_HANDLE;
    std::uint32_t family = 0;
    // One buffer to upload from, always mapped: each upload is waited for before the next picture is written into it.
    VkBuffer staging = VK_NULL_HANDLE;
    VkDeviceMemory staging_memory = VK_NULL_HANDLE;
    void* bytes = nullptr;
    VkCommandPool pool = VK_NULL_HANDLE;
    VkFence uploaded = VK_NULL_HANDLE, idle = VK_NULL_HANDLE;
    struct Image {
        VkImage image = VK_NULL_HANDLE;
        VkDeviceMemory memory = VK_NULL_HANDLE;
        VkCommandBuffer upload = VK_NULL_HANDLE;  // Recorded once; the same for every picture.
        vr::VRVulkanTextureData_t named{};        // What SetOverlayTexture is given a pointer to.
    } images[kCount];

    // Memory of a kind the resource allows, with these properties if there is one.
    VkResult allocate(const VkMemoryRequirements& needs, VkMemoryPropertyFlags wanted, VkDeviceMemory& memory) const {
        VkPhysicalDeviceMemoryProperties kinds{};
        vkGetPhysicalDeviceMemoryProperties(physical, &kinds);
        VkMemoryAllocateInfo info{};
        info.sType = VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO;
        info.allocationSize = needs.size;
        info.memoryTypeIndex = UINT32_MAX;
        for (std::uint32_t at = kinds.memoryTypeCount; at-- > 0;) {
            if (!(needs.memoryTypeBits & 1U << at)) continue;
            if ((kinds.memoryTypes[at].propertyFlags & wanted) == wanted) info.memoryTypeIndex = at;
            else if (info.memoryTypeIndex == UINT32_MAX && !(wanted & VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT)) info.memoryTypeIndex = at;
        }
        if (info.memoryTypeIndex == UINT32_MAX) return VK_ERROR_OUT_OF_DEVICE_MEMORY;
        return vkAllocateMemory(device, &info, nullptr, &memory);
    }
    VkResult submit(const VkCommandBuffer* commands, VkFence fence) const {
        VkSubmitInfo info{};
        info.sType = VK_STRUCTURE_TYPE_SUBMIT_INFO;
        info.commandBufferCount = 1; info.pCommandBuffers = commands;
        return vkQueueSubmit(queue, commands ? 1 : 0, commands ? &info : nullptr, fence);
    }
    // Whether nothing on the queue is still to run, ours or the runtime's; a lost device runs nothing any more.
    // vkDeviceWaitIdle would wait without a bound.
    bool is_idle() const {
        if (!idle) return true;  // Not far enough for anything to have been submitted.
        auto result = submit(nullptr, idle);
        if (result == VK_SUCCESS) result = vkWaitForFences(device, 1, &idle, VK_TRUE, kIdleWaitNs);
        return result == VK_SUCCESS || result == VK_ERROR_DEVICE_LOST;
    }
};

VulkanPictures::VulkanPictures() : NamedPictures("vulkan", true) {}
VulkanPictures::~VulkanPictures() { close(); }
bool VulkanPictures::did(const char* call, int result) {
    if (result == VK_SUCCESS) return true;
    reason = std::string(call) + ":VkResult=" + std::to_string(result);
    return false;
}
bool VulkanPictures::open(std::uint32_t w, std::uint32_t h) noexcept {
    try {
        close();
        reason.clear();
        width = w; height = h;
        asked = way;
        show_each = true;
        gpu = std::make_unique<Gpu>();
        is_ready = make();  // What was made before a step that failed goes with close(), at the end, like everything else.
    } catch (const std::exception&) {
        reason = "out_of_memory";
    }
    return is_ready;
}
bool VulkanPictures::make() {
    auto& vk = *gpu;
    const auto failed = [&](const char* why) { reason = why; return false; };
    // The header does not keep the compositor's interface from an overlay application; a runtime that does gets copies.
    auto* compositor = vr::VRCompositor();
    auto* system = vr::VRSystem();
    if (!compositor || !system) return failed("runtime_lacks_the_interface");
    void* library = ::dlopen("libvulkan.so.1", RTLD_NOW | RTLD_LOCAL);  // Never closed: a driver may not be taken out again.
    if (!library) return failed("libvulkan_not_found");
    const auto find = reinterpret_cast<PFN_vkGetInstanceProcAddr>(::dlsym(library, "vkGetInstanceProcAddr"));
    const auto create = find ? reinterpret_cast<PFN_vkCreateInstance>(find(nullptr, "vkCreateInstance")) : nullptr;
    if (!create) return failed("libvulkan_incomplete");

    const auto instance_extensions = extensions([&](char* text, std::uint32_t size) {
        return compositor->GetVulkanInstanceExtensionsRequired(text, size); });
    const auto instance_names = pointers(instance_extensions);
    VkApplicationInfo application{};
    application.sType = VK_STRUCTURE_TYPE_APPLICATION_INFO;
    application.pApplicationName = "sightcircuit-overlay-bridge";
    application.apiVersion = VK_API_VERSION_1_2;
    VkInstanceCreateInfo instance_info{};
    instance_info.sType = VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO;
    instance_info.pApplicationInfo = &application;
    instance_info.enabledExtensionCount = std::uint32_t(instance_names.size());
    instance_info.ppEnabledExtensionNames = instance_names.data();
    if (!did("vkCreateInstance", create(&instance_info, nullptr, &vk.instance))) { vk.instance = VK_NULL_HANDLE; return false; }
    bool complete = true;
#define SIGHTCIRCUIT_BRIDGE_VK_LOAD(name) \
    complete = (vk.name = reinterpret_cast<PFN_##name>(find(vk.instance, #name))) != nullptr && complete;
    SIGHTCIRCUIT_BRIDGE_VK(SIGHTCIRCUIT_BRIDGE_VK_LOAD)
#undef SIGHTCIRCUIT_BRIDGE_VK_LOAD
    if (!complete) return failed("libvulkan_incomplete");

    std::uint64_t named_device = 0;
    system->GetOutputDevice(&named_device, vr::TextureType_Vulkan, vk.instance);
    vk.physical = reinterpret_cast<VkPhysicalDevice>(named_device);
    if (!vk.physical) return failed("runtime_names_no_device");
    VkPhysicalDeviceProperties2 properties{};
    properties.sType = VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PROPERTIES_2;
    vk.vkGetPhysicalDeviceProperties2(vk.physical, &properties);
    if (properties.properties.apiVersion >= VK_API_VERSION_1_2) {
        VkPhysicalDeviceDriverProperties driver{};
        driver.sType = VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_DRIVER_PROPERTIES;
        properties.pNext = &driver;
        vk.vkGetPhysicalDeviceProperties2(vk.physical, &properties);
        device = driver.driverName;
    }
    std::uint32_t count = 0;
    vk.vkGetPhysicalDeviceQueueFamilyProperties(vk.physical, &count, nullptr);
    std::vector<VkQueueFamilyProperties> families(count);
    vk.vkGetPhysicalDeviceQueueFamilyProperties(vk.physical, &count, families.data());
    const auto family = std::find_if(families.begin(), families.end(), [](const VkQueueFamilyProperties& one) {
        return one.queueCount && (one.queueFlags & VK_QUEUE_GRAPHICS_BIT); });
    if (family == families.end()) return failed("no_graphics_queue");
    vk.family = std::uint32_t(family - families.begin());

    const auto device_extensions = extensions([&](char* text, std::uint32_t size) {
        return compositor->GetVulkanDeviceExtensionsRequired(vk.physical, text, size); });
    const auto device_names = pointers(device_extensions);
    const float priority = 1.0f;
    VkDeviceQueueCreateInfo queue_info{};
    queue_info.sType = VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO;
    queue_info.queueFamilyIndex = vk.family;
    queue_info.queueCount = 1; queue_info.pQueuePriorities = &priority;
    VkDeviceCreateInfo device_info{};
    device_info.sType = VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO;
    device_info.queueCreateInfoCount = 1; device_info.pQueueCreateInfos = &queue_info;
    device_info.enabledExtensionCount = std::uint32_t(device_names.size());
    device_info.ppEnabledExtensionNames = device_names.data();
    if (!did("vkCreateDevice", vk.vkCreateDevice(vk.physical, &device_info, nullptr, &vk.device))) {
        vk.device = VK_NULL_HANDLE; return false;
    }
    vk.vkGetDeviceQueue(vk.device, vk.family, 0, &vk.queue);

    VkBufferCreateInfo buffer_info{};
    buffer_info.sType = VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO;
    buffer_info.size = VkDeviceSize(width) * height * contract::kRgbaBytes;
    buffer_info.usage = VK_BUFFER_USAGE_TRANSFER_SRC_BIT;
    if (!did("vkCreateBuffer", vk.vkCreateBuffer(vk.device, &buffer_info, nullptr, &vk.staging))) return false;
    VkMemoryRequirements needs{};
    vk.vkGetBufferMemoryRequirements(vk.device, vk.staging, &needs);
    constexpr VkMemoryPropertyFlags kMapped = VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT | VK_MEMORY_PROPERTY_HOST_COHERENT_BIT;
    if (!did("vkAllocateMemory", vk.allocate(needs, kMapped, vk.staging_memory)) ||
            !did("vkBindBufferMemory", vk.vkBindBufferMemory(vk.device, vk.staging, vk.staging_memory, 0)) ||
            !did("vkMapMemory", vk.vkMapMemory(vk.device, vk.staging_memory, 0, VK_WHOLE_SIZE, 0, &vk.bytes))) return false;

    VkCommandPoolCreateInfo pool_info{};
    pool_info.sType = VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO;
    pool_info.queueFamilyIndex = vk.family;
    if (!did("vkCreateCommandPool", vk.vkCreateCommandPool(vk.device, &pool_info, nullptr, &vk.pool))) return false;
    VkFenceCreateInfo fence_info{};
    fence_info.sType = VK_STRUCTURE_TYPE_FENCE_CREATE_INFO;
    for (auto* fence : {&vk.uploaded, &vk.idle})
        if (!did("vkCreateFence", vk.vkCreateFence(vk.device, &fence_info, nullptr, fence))) return false;

    for (auto& one : vk.images) {
        VkImageCreateInfo image_info{};
        image_info.sType = VK_STRUCTURE_TYPE_IMAGE_CREATE_INFO;
        image_info.imageType = VK_IMAGE_TYPE_2D;
        image_info.format = kFormat;
        image_info.extent = {width, height, 1};
        image_info.mipLevels = image_info.arrayLayers = 1;
        image_info.samples = VK_SAMPLE_COUNT_1_BIT;
        image_info.tiling = VK_IMAGE_TILING_OPTIMAL;
        image_info.usage = VK_IMAGE_USAGE_TRANSFER_SRC_BIT | VK_IMAGE_USAGE_TRANSFER_DST_BIT | VK_IMAGE_USAGE_SAMPLED_BIT;
        if (!did("vkCreateImage", vk.vkCreateImage(vk.device, &image_info, nullptr, &one.image))) return false;
        vk.vkGetImageMemoryRequirements(vk.device, one.image, &needs);
        if (!did("vkAllocateMemory", vk.allocate(needs, VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT, one.memory)) ||
                !did("vkBindImageMemory", vk.vkBindImageMemory(vk.device, one.image, one.memory, 0))) return false;
        VkCommandBufferAllocateInfo commands_info{};
        commands_info.sType = VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO;
        commands_info.commandPool = vk.pool;
        commands_info.level = VK_COMMAND_BUFFER_LEVEL_PRIMARY;
        commands_info.commandBufferCount = 1;
        VkCommandBufferBeginInfo begin{};
        begin.sType = VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO;
        if (!did("vkAllocateCommandBuffers", vk.vkAllocateCommandBuffers(vk.device, &commands_info, &one.upload)) ||
                !did("vkBeginCommandBuffer", vk.vkBeginCommandBuffer(one.upload, &begin))) return false;
        // After whatever the runtime still does with this image on this queue, whose old picture is not kept.
        const auto to_write = turned(one.image, VK_IMAGE_LAYOUT_UNDEFINED, 0,
                                     VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, VK_ACCESS_TRANSFER_WRITE_BIT);
        vk.vkCmdPipelineBarrier(one.upload, VK_PIPELINE_STAGE_ALL_COMMANDS_BIT, VK_PIPELINE_STAGE_TRANSFER_BIT, 0,
                                0, nullptr, 0, nullptr, 1, &to_write);
        VkBufferImageCopy whole{};
        whole.imageSubresource = {VK_IMAGE_ASPECT_COLOR_BIT, 0, 0, 1};
        whole.imageExtent = image_info.extent;
        vk.vkCmdCopyBufferToImage(one.upload, vk.staging, one.image, VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 1, &whole);
        const auto to_read = turned(one.image, VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, VK_ACCESS_TRANSFER_WRITE_BIT,
                                    VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL, VK_ACCESS_MEMORY_READ_BIT);
        vk.vkCmdPipelineBarrier(one.upload, VK_PIPELINE_STAGE_TRANSFER_BIT, VK_PIPELINE_STAGE_ALL_COMMANDS_BIT, 0,
                                0, nullptr, 0, nullptr, 1, &to_read);
        if (!did("vkEndCommandBuffer", vk.vkEndCommandBuffer(one.upload))) return false;
        one.named.m_nImage = std::uint64_t(one.image);
        one.named.m_pDevice = vk.device; one.named.m_pPhysicalDevice = vk.physical; one.named.m_pInstance = vk.instance;
        one.named.m_pQueue = vk.queue; one.named.m_nQueueFamilyIndex = vk.family;
        one.named.m_nWidth = width; one.named.m_nHeight = height;
        one.named.m_nFormat = kFormat; one.named.m_nSampleCount = 1;
    }
    return true;
}
bool VulkanPictures::write(const void* rgba, vr::Texture_t& texture) noexcept {
    auto& vk = *gpu;
    // The image named longest ago: for a runtime that reads one a little longer than it says.
    auto& to = vk.images[next];
    std::memcpy(vk.bytes, rgba, std::size_t(width) * height * contract::kRgbaBytes);
    if (!did("vkResetFences", vk.vkResetFences(vk.device, 1, &vk.uploaded)) ||
            !did("vkQueueSubmit", vk.submit(&to.upload, vk.uploaded))) return false;
    const auto waited = vk.vkWaitForFences(vk.device, 1, &vk.uploaded, VK_TRUE, kUploadWaitNs);
    if (waited == VK_TIMEOUT) { reason = "upload_timed_out"; return false; }
    if (!did("vkWaitForFences", waited)) return false;
    next = (next + 1) % kCount;
    texture = {};
    texture.handle = &to.named;
    texture.eType = vr::TextureType_Vulkan;
    texture.eColorSpace = vr::ColorSpace_Gamma;
    return true;
}
void VulkanPictures::close() noexcept {
    is_ready = false;
    if (!gpu) return;
    auto& vk = *gpu;
    if (vk.device) {
        if (!vk.is_idle()) {  // The GPU may still use any of it, and waiting on has no bound: the process ends now.
            static_cast<void>(gpu.release());
            return;
        }
        for (auto fence : {vk.uploaded, vk.idle}) vk.vkDestroyFence(vk.device, fence, nullptr);
        vk.vkDestroyCommandPool(vk.device, vk.pool, nullptr);  // And the command buffers.
        for (auto& one : vk.images) {
            vk.vkDestroyImage(vk.device, one.image, nullptr);
            vk.vkFreeMemory(vk.device, one.memory, nullptr);
        }
        vk.vkDestroyBuffer(vk.device, vk.staging, nullptr);
        vk.vkFreeMemory(vk.device, vk.staging_memory, nullptr);  // Unmapped by this.
        vk.vkDestroyDevice(vk.device, nullptr);
    }
    if (vk.instance && vk.vkDestroyInstance) vk.vkDestroyInstance(vk.instance, nullptr);
    gpu.reset();
    next = 0;
}
} // namespace sightcircuit_bridge
