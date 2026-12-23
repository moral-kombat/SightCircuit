// sightcircuit-camera-helper: reports what the Arcturus camera SDK provides,
// and, in --export-frames, delivers its frames to the parent process. The only
// SightCircuit binary that links the Client Library (through
// camera_backend_sdk.cpp); the fake build drives the same code from
// camera_backend_fake.cpp on any architecture.
//
// Modes: --describe (no connect), --query-gpu (no connect and no camera: what
// the Vulkan driver answers for the GPU pixel path), --hello (connect, handshake and control
// state; the reader stays off), --probe-frames N --max-seconds S (metadata
// of a few frame sets with the reader active, paced well below camera rate)
// and --export-frames (BGR3 frames to the parent over stdout under the camera
// export protocol, camera_export_protocol.hpp, paced by dropping frame sets).
// The metadata modes write NDJSON on the real stdout; the export mode writes
// packets there and nothing else, and every diagnostic record becomes a JSON
// line on stderr. The confirmation notice goes to the terminal, never to the
// protocol stream.
//
// It never writes a control, never asks for exclusive access and writes no
// file except one empty lock file (the runtime-directory lock); it tells the
// graphics driver to keep no shader cache (main(), the owner's answer of
// 2026-12-07). The metadata modes never touch a buffer descriptor; the export
// mode reads buffers only through the pixel paths (camera_pixels.hpp) and a
// pixel leaves the process only through the pipe to its parent. C++17: it includes
// overlay_lifecycle.hpp for stdout isolation and the SIGALRM watchdog.
#include <algorithm>
#include <cerrno>
#include <cmath>
#include <csignal>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <optional>
#include <string>
#include <vector>

#include <fcntl.h>
#include <limits.h>
#include <poll.h>
#include <pthread.h>
#include <signal.h>
#include <sys/file.h>
#include <sys/prctl.h>
#include <sys/resource.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

#include "camera_backend.hpp"
#include "camera_export_protocol.hpp"
#include "camera_pixels.hpp"
#include "overlay_lifecycle.hpp"

namespace lifecycle = sightcircuit_lifecycle;
namespace export_protocol = sightcircuit_camera_export;
using namespace sightcircuit_camera;

namespace {

constexpr const char* kReportKind = "sightcircuit_camera_helper";
constexpr int kSchemaVersion = 1;
constexpr const char* kContract = "camera-helper/1";
constexpr std::size_t kMaxLineBytes = 8192;
constexpr uint32_t kFrameTimeoutMs = 50;
constexpr int kExitRefused = 5;
constexpr int kExitInvalidArguments = 64;
constexpr int kExitCancelled = 130;
// The export mode acquires at camera rate with this server-side timeout and
// ends the run when no frame set has arrived for the presence gap.
constexpr uint32_t kExportFrameTimeoutMs = 100;
constexpr int64_t kPresenceGapNs = 2000000000ll;
// A packet write that makes no progress for this long means the parent stopped
// reading: the run ends (consumer_stalled) instead of holding the camera. The
// metadata modes bound their records with kProtocolWriteBudgetMs instead.
constexpr int64_t kConsumerStallNs = 2000000000ll;
constexpr int64_t kEndPacketGraceNs = 1000000000ll;
constexpr unsigned kConvertWatchdogSeconds = 10;
// The export mode's flag ranges are the contract's (camera_export_protocol.hpp, generated): 1-10, 1-1800, 1-18000.
constexpr unsigned kMaxExportFps = sightcircuit_camera_export::kMaxFps;
constexpr unsigned kMaxExportSeconds = sightcircuit_camera_export::kMaxSeconds;
constexpr unsigned kMaxExportFrames = sightcircuit_camera_export::kMaxFrames;
constexpr unsigned kMaxProbeSeconds = 10;

#ifdef SIGHTCIRCUIT_CAMERA_BACKEND_FAKE
constexpr const char* kBackendName = "fake";
constexpr bool kFakeBuild = true;
#else
constexpr const char* kBackendName = "sdk";
constexpr bool kFakeBuild = false;
#endif

#ifdef SIGHTCIRCUIT_BUILD_COMMIT
constexpr const char* kBuildCommit = SIGHTCIRCUIT_BUILD_COMMIT;
#else
constexpr const char* kBuildCommit = nullptr;
#endif
#ifdef SIGHTCIRCUIT_BUILD_DIRTY
constexpr int kBuildDirty = SIGHTCIRCUIT_BUILD_DIRTY;
#else
constexpr int kBuildDirty = -1;
#endif
#ifdef SIGHTCIRCUIT_BUILD_COMMIT_REASON
constexpr const char* kBuildCommitReason = SIGHTCIRCUIT_BUILD_COMMIT_REASON;
#else
constexpr const char* kBuildCommitReason = "not_recorded_at_build";
#endif
#if defined(SIGHTCIRCUIT_SDK_SOURCE_REVISION) && defined(SIGHTCIRCUIT_SDK_AGREEMENT_VERSION)
constexpr const char* kSdkSourceRevision = SIGHTCIRCUIT_SDK_SOURCE_REVISION;
constexpr const char* kSdkAgreementVersion = SIGHTCIRCUIT_SDK_AGREEMENT_VERSION;
#else
constexpr const char* kSdkSourceRevision = nullptr;
constexpr const char* kSdkAgreementVersion = nullptr;
#endif

// ---- a small JSON writer -------------------------------------------------

// The length of the well-formed UTF-8 sequence starting at text[index], or 0 when the bytes
// there are not one (an unexpected lead or continuation byte, an overlong form, a surrogate,
// a code point past U+10FFFF, or a truncated sequence).
std::size_t utf8_sequence_length(const std::string& text, std::size_t index) {
    const unsigned char lead = static_cast<unsigned char>(text[index]);
    std::size_t length = 0;
    unsigned char second_min = 0x80, second_max = 0xbf;
    if (lead >= 0xc2 && lead <= 0xdf) length = 2;
    else if (lead >= 0xe0 && lead <= 0xef) { length = 3; if (lead == 0xe0) second_min = 0xa0; if (lead == 0xed) second_max = 0x9f; }
    else if (lead >= 0xf0 && lead <= 0xf4) { length = 4; if (lead == 0xf0) second_min = 0x90; if (lead == 0xf4) second_max = 0x8f; }
    else return 0;
    if (index + length > text.size()) return 0;
    const unsigned char second = static_cast<unsigned char>(text[index + 1]);
    if (second < second_min || second > second_max) return 0;
    for (std::size_t i = 2; i < length; ++i) {
        const unsigned char c = static_cast<unsigned char>(text[index + i]);
        if (c < 0x80 || c > 0xbf) return 0;
    }
    return length;
}

// Control characters are escaped; well-formed UTF-8 passes through unchanged; a byte that is
// not part of a well-formed sequence becomes U+FFFD, so every line stays valid JSON.
std::string json_quote(const std::string& text) {
    std::string out = "\"";
    for (std::size_t index = 0; index < text.size();) {
        const unsigned char c = static_cast<unsigned char>(text[index]);
        switch (c) {
            case '"': out += "\\\""; break;
            case '\\': out += "\\\\"; break;
            case '\n': out += "\\n"; break;
            case '\r': out += "\\r"; break;
            case '\t': out += "\\t"; break;
            default:
                if (c < 0x20 || c == 0x7f) {
                    char escaped[8];
                    std::snprintf(escaped, sizeof escaped, "\\u%04x", static_cast<unsigned>(c));
                    out += escaped;
                } else if (c < 0x80) {
                    out += static_cast<char>(c);
                } else if (const std::size_t length = utf8_sequence_length(text, index)) {
                    out.append(text, index, length);
                    index += length;
                    continue;
                } else {
                    out += "\\ufffd";
                }
        }
        ++index;
    }
    out += '"';
    return out;
}

class JsonArray {
public:
    JsonArray& raw(const std::string& json) { begin(); text_ += json; return *this; }
    JsonArray& str(const std::string& value) { return raw(json_quote(value)); }
    std::string done() const { return text_ + "]"; }
private:
    void begin() { text_ += first_ ? "" : ","; first_ = false; }
    std::string text_ = "[";
    bool first_ = true;
};

class JsonObject {
public:
    JsonObject& str(const char* key, const std::string& value) { begin(key); text_ += json_quote(value); return *this; }
    JsonObject& boolean(const char* key, bool value) { begin(key); text_ += value ? "true" : "false"; return *this; }
    JsonObject& integer(const char* key, long long value) { begin(key); text_ += std::to_string(value); return *this; }
    JsonObject& unsigned_integer(const char* key, unsigned long long value) {
        begin(key); text_ += std::to_string(value); return *this;
    }
    // Finite numbers only; NaN and infinities become null, as JSON has no spelling for them.
    JsonObject& number(const char* key, double value) {
        begin(key);
        if (std::isfinite(value)) {
            char text[32];
            std::snprintf(text, sizeof text, "%.17g", value);
            text_ += text;
        } else {
            text_ += "null";
        }
        return *this;
    }
    JsonObject& real(const char* key, float value) {
        begin(key);
        if (std::isfinite(value)) {
            char text[32];
            std::snprintf(text, sizeof text, "%.9g", static_cast<double>(value));
            text_ += text;
        } else {
            text_ += "null";
        }
        return *this;
    }
    JsonObject& null(const char* key) { begin(key); text_ += "null"; return *this; }
    JsonObject& raw(const char* key, const std::string& json) { begin(key); text_ += json; return *this; }
    JsonObject& optional_integer(const char* key, bool present, long long value) {
        return present ? integer(key, value) : null(key);
    }
    std::string done() const { return text_ + "}"; }
private:
    void begin(const char* key) { text_ += first_ ? "" : ","; first_ = false; text_ += json_quote(key); text_ += ':'; }
    std::string text_ = "{";
    bool first_ = true;
};

// ---- clocks and signals ----------------------------------------------------

int64_t clock_ns(clockid_t clock) {
    timespec now{};
    if (clock_gettime(clock, &now) != 0) return 0;
    return static_cast<int64_t>(now.tv_sec) * 1000000000ll + now.tv_nsec;
}

struct HostClocks {
    int64_t monotonic_ns = 0, boottime_ns = 0, realtime_ns = 0;
    static HostClocks sample() {
        HostClocks clocks;
        clocks.monotonic_ns = clock_ns(CLOCK_MONOTONIC);
        clocks.boottime_ns = clock_ns(CLOCK_BOOTTIME);
        clocks.realtime_ns = clock_ns(CLOCK_REALTIME);
        return clocks;
    }
    std::string json() const {
        return JsonObject().integer("monotonic_ns", monotonic_ns).integer("boottime_ns", boottime_ns)
            .integer("realtime_ns", realtime_ns).done();
    }
};

sigset_t stop_signals() {
    sigset_t set;
    sigemptyset(&set);
    sigaddset(&set, SIGINT);
    sigaddset(&set, SIGTERM);
    sigaddset(&set, SIGHUP);
    sigaddset(&set, SIGQUIT);  // Ctrl-\ or a direct SIGQUIT: a stop like SIGTERM, never a default (core) exit.
    return set;
}
const char* signal_name(int signal) {
    switch (signal) {
        case SIGINT: return "SIGINT";
        case SIGTERM: return "SIGTERM";
        case SIGHUP: return "SIGHUP";
        case SIGQUIT: return "SIGQUIT";
        default: return "signal";
    }
}
// A stop signal already pending, consumed, or 0. Never interrupts an SDK call:
// the signals stay blocked and are only ever collected between calls.
int pending_stop() {
    const sigset_t set = stop_signals();
    siginfo_t info{};
    const timespec zero{0, 0};
    const int signal = sigtimedwait(&set, &info, &zero);
    return signal > 0 ? signal : 0;
}
// Waits until the monotonic deadline, returning early with the stop signal if one arrives.
int wait_for_stop_until(int64_t deadline_ns) {
    const sigset_t set = stop_signals();
    for (;;) {
        const int64_t remaining = deadline_ns - clock_ns(CLOCK_MONOTONIC);
        if (remaining <= 0) return 0;
        timespec wait{};
        wait.tv_sec = static_cast<time_t>(remaining / 1000000000ll);
        wait.tv_nsec = static_cast<long>(remaining % 1000000000ll);
        siginfo_t info{};
        const int signal = sigtimedwait(&set, &info, &wait);
        if (signal > 0) return signal;
        if (errno == EAGAIN) return 0;
        if (errno != EINTR) return 0;
    }
}

void write_fd(int fd, const std::string& text) {
    const char* data = text.data();
    std::size_t size = text.size();
    while (size) {
        const ssize_t count = ::write(fd, data, size);
        if (count < 0 && errno == EINTR) continue;
        if (count <= 0) return;
        data += count;
        size -= static_cast<std::size_t>(count);
    }
}
// Set once --export-frames is parsed: stdout then carries packets only, so
// records go to stderr as JSON lines and plain notes are wrapped as JSON.
bool g_export_mode = false;
// Whether this process can leave no core file (set first thing in main, before anything connects).
bool g_core_limit_zero = false;
bool g_not_dumpable = false;
JsonObject record(const char* event);
void note(const std::string& text) {
    if (g_export_mode) {
        write_fd(STDERR_FILENO, record("note").str("message", text).done() + "\n");
        return;
    }
    write_fd(STDERR_FILENO, text + "\n");
}

// ---- arguments -------------------------------------------------------------

struct Options {
    enum Mode { none, describe, query_gpu, hello, probe, export_frames };
    Mode mode = none;
    unsigned frame_sets = 0;
    unsigned max_seconds = 0;
    unsigned interval_ms = 200;
    unsigned timeout_ms = 2000;
    unsigned fps = 5;
    unsigned max_frames = 0;
    std::string cameras = "0";          // --cameras: 0, 1 or 0,1 (camera indices, as the contract names them)
    bool camera_selected[kMaxCameras] = {true, false};
    std::string pixel_path = "auto";    // auto, cpu_linear or gpu_convert
    // The owner's decision of 2026-11-09: in --export-frames the typed yes may be
    // given by the parent process instead of the terminal. The only flag that
    // stands in for the prompt; no environment variable does.
    bool parent_confirmed = false;
    std::string fake_scenario = "ok_linear_nv12";
    bool help = false;
    std::string error;
    const char* confirmation() const { return parent_confirmed ? "parent" : "terminal"; }

    bool exports_camera(uint32_t index) const { return index < kMaxCameras && camera_selected[index]; }
    uint32_t highest_camera_index() const {
        uint32_t highest = 0;
        for (uint32_t index = 0; index < kMaxCameras; ++index) if (camera_selected[index]) highest = index;
        return highest;
    }
};

// "0", "1" or "0,1" (either order, no repeats): the selected camera indices.
bool parse_cameras(const std::string& text, bool selected[kMaxCameras]) {
    for (uint32_t index = 0; index < kMaxCameras; ++index) selected[index] = false;
    if (text.empty() || text.size() > 3) return false;
    std::size_t start = 0;
    while (start <= text.size()) {
        const std::size_t comma = text.find(',', start);
        const std::string item = text.substr(start, comma == std::string::npos ? std::string::npos : comma - start);
        if (item.size() != 1 || item[0] < '0' || item[0] >= static_cast<char>('0' + kMaxCameras)) return false;
        const uint32_t index = static_cast<uint32_t>(item[0] - '0');
        if (selected[index]) return false;
        selected[index] = true;
        if (comma == std::string::npos) break;
        start = comma + 1;
    }
    return true;
}

bool parse_unsigned(const char* text, unsigned& value) {
    if (!text || !*text || std::strlen(text) > 7) return false;
    unsigned parsed = 0;
    for (const char* p = text; *p; ++p) {
        if (*p < '0' || *p > '9') return false;
        parsed = parsed * 10 + static_cast<unsigned>(*p - '0');
    }
    value = parsed;
    return true;
}

Options parse_arguments(int argc, char** argv) {
    Options options;
    bool have_max_seconds = false, have_max_frames = false, have_interval = false;
    bool have_fps = false, have_camera = false, have_pixel_path = false;
    auto set_mode = [&](Options::Mode mode) {
        if (options.mode != Options::none) options.error = "exactly one mode is allowed";
        options.mode = mode;
    };
    auto take_value = [&](int& index, const char* flag, unsigned& value, unsigned low, unsigned high) {
        if (index + 1 >= argc || !parse_unsigned(argv[index + 1], value) || value < low || value > high) {
            options.error = std::string(flag) + " needs an integer between " + std::to_string(low) + " and " +
                            std::to_string(high);
            return false;
        }
        ++index;
        return true;
    };
    for (int index = 1; index < argc && options.error.empty(); ++index) {
        const std::string argument = argv[index];
        if (argument == "--help") {
            options.help = true;
        } else if (argument == "--describe") {
            set_mode(Options::describe);
        } else if (argument == "--query-gpu") {
            set_mode(Options::query_gpu);
        } else if (argument == "--hello") {
            set_mode(Options::hello);
        } else if (argument == "--probe-frames") {
            set_mode(Options::probe);
            take_value(index, "--probe-frames", options.frame_sets, 1, 50);
        } else if (argument == "--export-frames") {
            set_mode(Options::export_frames);
            g_export_mode = true;
        } else if (argument == "--max-seconds") {
            // The probe's bound (1-10) is checked once the mode is known, below.
            if (take_value(index, "--max-seconds", options.max_seconds, 1, kMaxExportSeconds)) have_max_seconds = true;
        } else if (argument == "--max-frames") {
            if (take_value(index, "--max-frames", options.max_frames, 1, kMaxExportFrames)) have_max_frames = true;
        } else if (argument == "--fps") {
            if (take_value(index, "--fps", options.fps, 1, kMaxExportFps)) have_fps = true;
        } else if (argument == "--cameras") {
            have_camera = true;
            if (index + 1 >= argc) options.error = "--cameras needs 0, 1 or 0,1";
            else options.cameras = argv[++index];
            if (!parse_cameras(options.cameras, options.camera_selected)) options.error = "--cameras needs 0, 1 or 0,1";
        } else if (argument == "--pixel-path") {
            have_pixel_path = true;
            if (index + 1 >= argc) options.error = "--pixel-path needs auto, cpu_linear or gpu_convert";
            else options.pixel_path = argv[++index];
            if (options.pixel_path != "auto" && options.pixel_path != export_protocol::kPixelPathCpuLinear &&
                options.pixel_path != export_protocol::kPixelPathGpuConvert) {
                options.error = "--pixel-path needs auto, cpu_linear or gpu_convert";
            }
        } else if (argument == "--parent-confirmed") {
            options.parent_confirmed = true;
        } else if (argument == "--interval-ms") {
            have_interval = true;
            take_value(index, "--interval-ms", options.interval_ms, 100, 1000);
        } else if (argument == "--timeout-ms") {
            take_value(index, "--timeout-ms", options.timeout_ms, 1, 10000);
        } else if (argument == "--fake-scenario" && kFakeBuild) {
            if (index + 1 >= argc) options.error = "--fake-scenario needs a name";
            else options.fake_scenario = argv[++index];
        } else {
            options.error = "unknown argument: " + argument;
        }
    }
    if (options.help || !options.error.empty()) return options;
    const bool export_only = have_max_frames || have_fps || have_camera || have_pixel_path || options.parent_confirmed;
    if (options.mode == Options::none) {
        options.error = "one of --describe, --query-gpu, --hello, --probe-frames or --export-frames is required";
    } else if (options.mode == Options::export_frames) {
        if (!have_max_seconds || !have_max_frames) options.error = "--export-frames needs --max-seconds and --max-frames";
        else if (have_interval) options.error = "--interval-ms applies to --probe-frames";
    } else if (options.parent_confirmed) {
        options.error = "--parent-confirmed applies to --export-frames";
    } else if (export_only) {
        options.error = "--fps, --max-frames, --cameras and --pixel-path apply to --export-frames";
    } else if (options.mode == Options::probe) {
        if (!have_max_seconds) options.error = "--probe-frames needs --max-seconds";
        else if (options.max_seconds > kMaxProbeSeconds) {
            options.error = "--max-seconds needs an integer between 1 and " + std::to_string(kMaxProbeSeconds);
        }
    } else if (have_max_seconds) {
        options.error = "--max-seconds applies to --probe-frames and --export-frames";
    }
    return options;
}

const char* usage_text() {
    return "sightcircuit-camera-helper: Arcturus camera SDK metadata probe and frame export; writes no file except "
           "one empty lock file.\n"
           "  --describe                                  build, backend and SDK release facts; no connect\n"
           "  --query-gpu                                 what the Vulkan driver answers for the gpu_convert pixel path's\n"
           "                                              formats, modifiers and import strategies; no connect, no camera\n"
           "  --hello [--timeout-ms N]                    connect, handshake and control state; reader stays off\n"
           "  --probe-frames N --max-seconds S [--interval-ms M] [--timeout-ms T]\n"
           "                                              metadata of up to N frame sets (1-50) within S seconds (1-10),\n"
           "                                              one pass per M ms (100-1000, default 200); no pixels are read\n"
           "  --export-frames --max-seconds S --max-frames N [--fps F] [--cameras 0|1|0,1]\n"
           "                 [--pixel-path auto|cpu_linear|gpu_convert] [--timeout-ms T] [--parent-confirmed]\n"
           "                                              BGR3 frames to the parent over stdout (camera export protocol 4),\n"
           "                                              at most F per second (1-10, default 5), S seconds (1-1800) and\n"
           "                                              N frames (1-18000); stdout must be a pipe; stderr carries JSON lines;\n"
           "                                              --parent-confirmed: the parent process gave the confirmation\n"
           "  --timeout-ms N                              connect timeout, 1-10000 (default 2000)\n"
           "--hello, --probe-frames and --export-frames ask for confirmation on the terminal and take a lock in\n"
           "$XDG_RUNTIME_DIR. Output of the metadata modes: NDJSON records on stdout (report_kind\n"
           "sightcircuit_camera_helper, schema 1).\n";
}

// ---- records -----------------------------------------------------------------

// Protocol writes are bounded, so a consumer that stopped reading cannot hold the helper past
// the run bound with the reader active. Each record waits at most kProtocolWriteBudgetMs for
// the pipe to drain, and in probe mode never past the run deadline; the final record waits
// kFinalWriteBudgetMs, so a consumer that resumes still receives it. A write that does not
// complete marks the protocol stalled: the session ends (reason protocol_stalled, outcome
// helper_error), the reader is deactivated and nothing but the final record is written.
constexpr unsigned kProtocolWriteBudgetMs = 1000;
constexpr unsigned kFinalWriteBudgetMs = 5000;
constexpr std::size_t kProtocolChunkBytes = 4096;  // PIPE_BUF: a chunk this size completes once poll() reports room
bool g_protocol_write_failed = false;
bool g_protocol_stalled = false;
bool g_protocol_torn = false;      // a stalled write left a partial line in the pipe
int64_t g_run_deadline_ns = 0;     // probe loop only; 0 means no run bound applies to writes

// The outcome of one bounded protocol write. deadline: the deadline passed
// while the consumer was still making progress; stalled: the no-progress bound
// passed with the consumer not reading; failed: the descriptor failed (EPIPE:
// the parent is gone). written_bytes says whether the stream is torn.
enum class WriteOutcome { ok, deadline, stalled, failed };
struct WriteResult {
    WriteOutcome outcome = WriteOutcome::ok;
    std::size_t written_bytes = 0;
};

// The helper's one protocol writer, for the metadata modes' records and the
// export mode's packets alike: chunked, each chunk written only after poll()
// reports room, partial writes continued, EINTR and EAGAIN retried, never past
// deadline_ns and, with progress_ns > 0, never longer than progress_ns without
// a byte going through. mark_line arms the watchdog's torn-line newline, which
// has a place in an NDJSON stream and none in a packet stream.
WriteResult write_protocol_bounded(const char* data, std::size_t size, int64_t deadline_ns, int64_t progress_ns,
                                   bool mark_line) {
    WriteResult result;
    int64_t last_progress_ns = clock_ns(CLOCK_MONOTONIC);
    if (mark_line) lifecycle::emitting = 1;
    while (size) {
        const int64_t now = clock_ns(CLOCK_MONOTONIC);
        int64_t until = deadline_ns;
        if (progress_ns > 0 && last_progress_ns + progress_ns < until) until = last_progress_ns + progress_ns;
        const int64_t remaining = until - now;
        const int64_t remaining_ms = (remaining + 999999) / 1000000;  // rounded up; re-checked each turn
        const int wait_ms = remaining <= 0 ? 0 : static_cast<int>(remaining_ms < 1000 ? remaining_ms : 1000);
        pollfd poll_fd{};
        poll_fd.fd = lifecycle::protocol_fd;
        poll_fd.events = POLLOUT;
        const int ready = ::poll(&poll_fd, 1, wait_ms);
        if (ready < 0) {
            if (errno == EINTR) continue;
            result.outcome = WriteOutcome::failed;
            break;
        }
        if (ready == 0) {
            if (remaining <= 0) {
                // No byte for the whole no-progress bound is a stall; otherwise the deadline passed.
                const bool no_progress = progress_ns > 0 && now - last_progress_ns >= progress_ns;
                result.outcome = no_progress ? WriteOutcome::stalled : WriteOutcome::deadline;
                break;
            }
            continue;
        }
        if ((poll_fd.revents & (POLLERR | POLLHUP)) && !(poll_fd.revents & POLLOUT)) {
            result.outcome = WriteOutcome::failed;
            break;
        }
        const std::size_t chunk = size < kProtocolChunkBytes ? size : kProtocolChunkBytes;
        const ssize_t count = ::write(lifecycle::protocol_fd, data, chunk);
        if (count < 0 && (errno == EINTR || errno == EAGAIN)) continue;
        if (count <= 0) { result.outcome = WriteOutcome::failed; break; }
        data += count;
        size -= static_cast<std::size_t>(count);
        result.written_bytes += static_cast<std::size_t>(count);
        last_progress_ns = clock_ns(CLOCK_MONOTONIC);
    }
    if (mark_line) lifecycle::emitting = 0;
    return result;
}

// One NDJSON line of the metadata modes, within its budget. False when the
// deadline passed or the descriptor failed; a partial line is noted as torn.
bool write_protocol_line(const std::string& line, int64_t deadline_ns) {
    const WriteResult result = write_protocol_bounded(line.data(), line.size(), deadline_ns, 0, true);
    if (result.outcome != WriteOutcome::ok && result.written_bytes) g_protocol_torn = true;
    return result.outcome == WriteOutcome::ok;
}

int64_t write_deadline(bool final) {
    const int64_t now = clock_ns(CLOCK_MONOTONIC);
    int64_t deadline = now + static_cast<int64_t>(final ? kFinalWriteBudgetMs : kProtocolWriteBudgetMs) * 1000000ll;
    if (!final && g_run_deadline_ns && g_run_deadline_ns < deadline) deadline = g_run_deadline_ns;
    return deadline;
}

JsonObject record(const char* event) {
    JsonObject object;
    object.str("report_kind", kReportKind).integer("schema_version", kSchemaVersion).str("backend", kBackendName)
        .str("contract", kContract).str("event", event);
    return object;
}

void emit(const JsonObject& object, bool final = false) {
    if (g_protocol_stalled && !final) return;  // one stall ends the run; only the final record follows
    std::string line = object.done() + "\n";
    if (line.size() > kMaxLineBytes) {
        // Never emit a torn or oversized line; say what happened instead.
        line = record("outcome").str("call", "emit").str("outcome", "helper_error")
            .boolean("retryable", false).str("message", "record exceeded 8 KiB").done() + "\n";
        if (g_export_mode) write_fd(STDERR_FILENO, line);
        else if (!write_protocol_line(line, write_deadline(final))) { g_protocol_write_failed = true; g_protocol_stalled = true; }
        return;
    }
    if (g_export_mode) { write_fd(STDERR_FILENO, line); return; }  // the export mode's records are stderr diagnostics
    const int64_t deadline = write_deadline(final);
    // A line torn by an earlier stall is terminated first, so the final record parses on its own.
    if (final && g_protocol_torn && write_protocol_line("\n", deadline)) g_protocol_torn = false;
    if (!write_protocol_line(line, deadline)) {
        g_protocol_write_failed = true;
        g_protocol_stalled = true;
    }
}

// ---- library text written to stderr while the GPU path opens -------------------------
// The Vulkan loader, the driver (Mesa's driconf: "ATTENTION: default value of option ...
// overridden by environment.") and implicit layers (Gamescope's WSI layer) write plain text
// straight to fd 2, and some to stdout, which isolate_stdout has pointed at the same file,
// mostly while the instance and the device are created. Around that window, the GPU path's
// open() and --query-gpu, fds 1 and 2 point at a non-blocking pipe instead; afterwards they
// are restored and every captured line becomes a note record on stderr, so the export
// mode's stderr stays JSON lines and the text is kept as evidence instead of being counted
// and dropped. Nothing waits on the pipe: a library that writes more than the pipe holds
// loses the rest (its write fails with EAGAIN), and the summary note says the pipe was
// full. Text written outside the window (a driver thread later, a teardown message) is
// not captured and still reaches stderr as written; the helper changes no environment
// variable to silence anything (the only ones it sets turn the driver's shader cache off;
// see main()).
constexpr std::size_t kCapturedLines = 32;           // note records per window, before the summary
constexpr std::size_t kCapturedMessageBytes = 1024;  // of one line; json_quote keeps any cut valid JSON

class LibraryOutputCapture {
public:
    explicit LibraryOutputCapture(const char* window) : window_(window) {
        int fds[2];
        if (::pipe2(fds, O_CLOEXEC | O_NONBLOCK) != 0) return;
        saved_err_ = ::fcntl(STDERR_FILENO, F_DUPFD_CLOEXEC, 3);
        saved_out_ = ::fcntl(STDOUT_FILENO, F_DUPFD_CLOEXEC, 3);
        if (saved_err_ < 0 || saved_out_ < 0) {  // no usable stderr: the window runs uncaptured
            close_saved();
            ::close(fds[0]);
            ::close(fds[1]);
            return;
        }
        std::fflush(stdout);
        std::fflush(stderr);
        const int capacity = ::fcntl(fds[0], F_GETPIPE_SZ);
        capacity_ = capacity > 0 ? static_cast<std::size_t>(capacity) : 0;
        ::dup2(fds[1], STDERR_FILENO);
        ::dup2(fds[1], STDOUT_FILENO);
        ::close(fds[1]);
        read_fd_ = fds[0];
    }
    LibraryOutputCapture(const LibraryOutputCapture&) = delete;
    LibraryOutputCapture& operator=(const LibraryOutputCapture&) = delete;
    ~LibraryOutputCapture() { finish(); }

    // Restores fds 1 and 2, then writes the captured lines as note records. Idempotent.
    void finish() {
        if (read_fd_ < 0) return;
        std::fflush(stdout);  // text a library left in stdio's buffer belongs to the window
        std::fflush(stderr);
        ::dup2(saved_err_, STDERR_FILENO);
        ::dup2(saved_out_, STDOUT_FILENO);
        close_saved();
        std::string text;
        char buffer[16384];
        while (true) {
            const ssize_t count = ::read(read_fd_, buffer, sizeof buffer);
            if (count < 0 && errno == EINTR) continue;
            if (count <= 0) break;
            text.append(buffer, static_cast<std::size_t>(count));
        }
        ::close(read_fd_);
        read_fd_ = -1;
        std::size_t written = 0, omitted_lines = 0, omitted_bytes = 0;
        for (std::size_t start = 0; start < text.size();) {
            std::size_t end = text.find('\n', start);
            if (end == std::string::npos) end = text.size();
            std::string line = text.substr(start, end - start);
            start = end + 1;
            while (!line.empty() && (line.back() == '\r' || line.back() == ' ' || line.back() == '\t')) line.pop_back();
            if (line.empty()) continue;
            if (written == kCapturedLines) {
                ++omitted_lines;
                omitted_bytes += line.size();
                continue;
            }
            const bool cut = line.size() > kCapturedMessageBytes;
            if (cut) line.resize(kCapturedMessageBytes);
            write_fd(STDERR_FILENO, record("note").str("source", "library_output").str("window", window_)
                                        .str("message", line).boolean("truncated", cut).done() + "\n");
            ++written;
        }
        // Full: less room was left than one atomic write (PIPE_BUF), so a library's write may have been refused.
        const bool full = capacity_ && text.size() + PIPE_BUF > capacity_;
        if (omitted_lines || full) {
            write_fd(STDERR_FILENO, record("note").str("source", "library_output").str("window", window_)
                                        .str("message", "sightcircuit-camera-helper: library output beyond the note bound was not recorded")
                                        .integer("omitted_lines", static_cast<int64_t>(omitted_lines))
                                        .integer("omitted_bytes", static_cast<int64_t>(omitted_bytes))
                                        .boolean("pipe_full", full).done() + "\n");
        }
    }

private:
    void close_saved() {
        if (saved_err_ >= 0) ::close(saved_err_);
        if (saved_out_ >= 0) ::close(saved_out_);
        saved_err_ = saved_out_ = -1;
    }

    const char* window_;
    int read_fd_ = -1;
    int saved_err_ = -1;
    int saved_out_ = -1;
    std::size_t capacity_ = 0;
};

// ---- the export packet stream ------------------------------------------------------

void put_u32(std::string& out, uint32_t value) {
    for (int shift = 0; shift < 32; shift += 8) out += static_cast<char>((value >> shift) & 0xffu);
}

// A whole packet: prefix, header JSON, payload. Empty when the header is too large.
std::string packet_bytes(const std::string& header_json, const uint8_t* payload, std::size_t payload_bytes) {
    if (header_json.size() > export_protocol::kMaxHeaderBytes || payload_bytes > export_protocol::kMaxPayloadBytes) return "";
    std::string bytes;
    bytes.reserve(export_protocol::kPrefixBytes + header_json.size() + payload_bytes);
    bytes.append(export_protocol::kMagic, 4);
    put_u32(bytes, export_protocol::kVersion);
    put_u32(bytes, static_cast<uint32_t>(header_json.size()));
    put_u32(bytes, static_cast<uint32_t>(payload_bytes));
    bytes += header_json;
    if (payload_bytes) bytes.append(reinterpret_cast<const char*>(payload), payload_bytes);
    return bytes;
}

// A packet through the same writer as the records: never past deadline_ns, and
// never longer than kConsumerStallNs without a byte going through. A packet is
// not a line, so the watchdog's torn-line newline is not armed for it.
WriteResult write_packet(const std::string& header_json, const uint8_t* payload, std::size_t payload_bytes,
                         int64_t deadline_ns) {
    const std::string bytes = packet_bytes(header_json, payload, payload_bytes);
    WriteResult result;
    if (bytes.empty()) { result.outcome = WriteOutcome::failed; return result; }
    return write_protocol_bounded(bytes.data(), bytes.size(), deadline_ns, kConsumerStallNs, false);
}

int exit_code_for(Outcome outcome) {
    switch (outcome) {
        case Outcome::ok:
        case Outcome::no_frame:
        case Outcome::not_ready:
        case Outcome::unavailable: return 0;
        case Outcome::permission_denied: return 2;
        case Outcome::camera_busy: return 3;
        case Outcome::protocol_mismatch: return 4;
        case Outcome::transport_lost:
        case Outcome::provider_unreachable:
        case Outcome::invalid_metadata:
        case Outcome::helper_error: return 1;
        case Outcome::cancelled: return kExitCancelled;
    }
    return 1;
}

const char* outcome_message(Outcome outcome) {
    switch (outcome) {
        case Outcome::permission_denied:
            return "Enable Developer camera access in Camera Switch, close Arcturus Vision Camera, then rerun.";
        case Outcome::camera_busy:
            return "Another client owns the cameras. Close Arcturus Vision Camera or the other client; "
                   "this helper never takes over.";
        default: return nullptr;
    }
}

// The export mode reads pixels and hands them to its parent; every other claim
// holds for every mode. The persistence value says where the output went.
void add_false_claims(JsonObject& object) {
    object.boolean("pixels_read", g_export_mode).boolean("images_saved", false).boolean("controls_written", false)
        .boolean("exclusive_control_requested", false).boolean("led_written", false)
        .raw("camera_data_fields", g_export_mode ? "[\"frame_pixels_to_parent\"]" : "[]")
        .str("persistence", g_export_mode ? "stdout_pipe_to_parent_only" : "stdout_only");
}

std::string controls_json(const ControlSummary& c) {
    JsonObject object;
    object.str("supported_controls", c.supported_controls).str("current_controls", c.current_controls)
        .str("supported_sensor_bit_depths", c.supported_sensor_bit_depths)
        .str("supported_auto_white_balance_modes", c.supported_auto_white_balance_modes)
        .str("supported_transfer_functions", c.supported_transfer_functions)
        .str("supported_color_primaries", c.supported_color_primaries)
        .str("supported_ycbcr_encodings", c.supported_ycbcr_encodings)
        .str("supported_resolution_modes", c.supported_resolution_modes)
        .unsigned_integer("red_recording_led_enabled", c.red_recording_led_enabled)
        .unsigned_integer("sensor_bit_depth", c.sensor_bit_depth)
        .str("auto_white_balance_mode", c.auto_white_balance_mode)
        .unsigned_integer("hdr_enabled", c.hdr_enabled).unsigned_integer("tone_mapping_enabled", c.tone_mapping_enabled)
        .str("transfer_function", c.transfer_function).str("color_primaries", c.color_primaries)
        .str("ycbcr_encoding", c.ycbcr_encoding).str("resolution_mode", c.resolution_mode)
        .real("brightness_ev", c.brightness_ev).unsigned_integer("auto_exposure_enabled", c.auto_exposure_enabled)
        .real("min_exposure_ms", c.min_exposure_ms).real("max_exposure_ms", c.max_exposure_ms)
        .real("min_gain", c.min_gain).real("max_gain", c.max_gain)
        .real("current_fps", c.current_fps).real("current_fps_rounded", c.current_fps_rounded())
        .str("digest", c.digest()).str("digest_input", c.canonical());
    return object.done();
}

std::string camera_json(const CameraMeta& camera) {
    JsonArray planes;
    for (uint32_t plane = 0; plane < camera.plane_count && plane < kMaxPlanes; ++plane) {
        planes.raw(JsonObject().unsigned_integer("offset", camera.planes[plane].offset)
                       .unsigned_integer("stride", camera.planes[plane].stride)
                       .unsigned_integer("size", camera.planes[plane].size).done());
    }
    JsonObject object;
    object.unsigned_integer("frame_id", camera.frame_id).integer("exposure_timestamp_ns", camera.exposure_timestamp_ns)
        .number("timestamp_seconds", camera.timestamp_seconds)
        .unsigned_integer("width", camera.width).unsigned_integer("height", camera.height)
        .str("drm_format", camera.drm_format).str("pixel_format", camera.pixel_format)
        .str("drm_modifier", camera.drm_modifier).unsigned_integer("plane_count", camera.plane_count)
        .raw("planes", planes.done())
        .boolean("texture_bounds_valid", camera.texture_bounds_valid)
        .boolean("intrinsics_valid", camera.intrinsics_valid).str("camera_model", camera.camera_model)
        .boolean("kb4_valid", camera.kb4_valid)
        .boolean("first_camera_from_camera_valid", camera.first_camera_from_camera_valid)
        .unsigned_integer("aux_json_size", camera.aux_json_size)
        .str("transfer", camera.transfer).str("primaries", camera.primaries).str("ycbcr_encoding", camera.ycbcr_encoding);
    return object.done();
}

// ---- the session -------------------------------------------------------------

struct Range {
    bool any = false;
    int64_t min = 0, max = 0;
    void add(int64_t value) {
        if (!any || value < min) min = value;
        if (!any || value > max) max = value;
        any = true;
    }
    std::string json() const {
        return any ? JsonObject().integer("min", min).integer("max", max).done() : "null";
    }
};

struct FormatKey {
    std::string pixel_format, drm_modifier, drm_format;
    uint32_t width = 0, height = 0, plane_count = 0;
    static FormatKey of(const CameraMeta& camera) {
        FormatKey key;
        key.pixel_format = camera.pixel_format;
        key.drm_modifier = camera.drm_modifier;
        key.drm_format = camera.drm_format;
        key.width = camera.width;
        key.height = camera.height;
        key.plane_count = camera.plane_count;
        return key;
    }
    // The first differing field, or empty.
    std::string differs_from(const FormatKey& other, std::string& from, std::string& to) const {
        if (pixel_format != other.pixel_format) { from = pixel_format; to = other.pixel_format; return "pixel_format"; }
        if (drm_modifier != other.drm_modifier) { from = drm_modifier; to = other.drm_modifier; return "drm_modifier"; }
        if (drm_format != other.drm_format) { from = drm_format; to = other.drm_format; return "drm_format"; }
        if (width != other.width) { from = std::to_string(width); to = std::to_string(other.width); return "width"; }
        if (height != other.height) { from = std::to_string(height); to = std::to_string(other.height); return "height"; }
        if (plane_count != other.plane_count) {
            from = std::to_string(plane_count); to = std::to_string(other.plane_count); return "plane_count";
        }
        return "";
    }
};

class Session {
public:
    // The alarm covers one acquire at its full socket timeout (the command timeout plus the frame
    // timeout) followed by the release at the command timeout, plus one second of margin.
    Session(const Options& options, CameraBackend& backend)
        : options_(options), backend_(backend),
          watchdog_seconds_(static_cast<unsigned>(std::ceil((2.0 * options.timeout_ms + kFrameTimeoutMs) / 1000.0)) + 1) {
        for (int i = 0; i < kOutcomeCount; ++i) counts_[i] = 0;
    }

    const char* mode_name() const {
        switch (options_.mode) {
            case Options::probe: return "probe_frames";
            case Options::export_frames: return "export_frames";
            default: return "hello";
        }
    }

    // The watchdog's pre-built message: a final record, or in the export mode an
    // "end" packet with reason "watchdog" and the counts at the time it was built.
    std::string watchdog_line() const {
        if (options_.mode == Options::export_frames) {
            // Before the ready went out, the watchdog's message carries it too, so the stream stays complete.
            const std::string end = packet_bytes(end_header(export_protocol::kEndReasonWatchdog), nullptr, 0);
            return ready_written_ ? end : packet_bytes(ready_header(), nullptr, 0) + end;
        }
        JsonObject object = record("final");
        object.str("mode", mode_name()).null("outcome").str("reason", "watchdog_expired")
            .integer("exit_code", lifecycle::kWatchdogExitCode).boolean("cleanup_ok", false)
            .str("reader_deactivated", "unknown");
        add_false_claims(object);
        return object.done() + "\n";
    }

    // Refused before any SDK call: a final record with the reason and the exit code (5 unless given).
    int refuse(const std::string& reason, int exit_code = kExitRefused, const std::string& detail = "") {
        reason_ = reason;
        detail_ = detail;
        emit_final(exit_code);
        return exit_code;
    }

    // The export mode's pixel path, opened before any SDK call when it was
    // named; "auto" opens the CPU path now and decides on the first frame set.
    // Called from run(), after main has blocked the stop signals, so threads a
    // driver starts here inherit the blocked mask and a stop still ends the run
    // through the loop with the reader deactivated.
    bool open_pixel_path(std::string& error) {
        if (options_.pixel_path == export_protocol::kPixelPathGpuConvert) pixel_path_ = make_gpu_convert_path();
        else pixel_path_ = make_cpu_linear_path();
        if (options_.pixel_path != "auto") pixel_path_settled_ = true;
        lifecycle::rearm_watchdog(kConvertWatchdogSeconds);
        std::optional<LibraryOutputCapture> capture;  // the CPU path loads no library
        if (options_.pixel_path == export_protocol::kPixelPathGpuConvert) capture.emplace("gpu_convert_open");
        const bool opened = pixel_path_->open(error, pixel_path_facts_);
        if (capture) capture->finish();
        lifecycle::disarm_watchdog();
        return opened;
    }

    int run() {
        if (options_.mode == Options::export_frames) {
            // The stream is complete for every run that passed the confirmation:
            // one ready first, one end last, frames only after a ready that names
            // the pixel path. The ready waits until the path is known and the
            // connect has given its facts (export_loop, or the first frame set
            // under auto); a run that ends before then gets a ready, "undecided"
            // if the path was never chosen, right before its end (finish).
            std::string error;
            if (!open_pixel_path(error)) {
                note("sightcircuit-camera-helper: the pixel path did not open: " + error);
                end_export(export_protocol::kEndReasonPixelPathError, "pixel_path_open_failed:" + error);
                return finish();
            }
        }
        if (!step_connect() || stalled()) return finish();
        if (options_.mode == Options::hello) {
            ControlSummary controls;
            if (step_controls("hello", controls)) {
                start_controls_ = controls;
                have_start_ = true;
            }
            return finish();
        }
        if (!step_controls("start", start_controls_) || stalled()) return finish();
        have_start_ = true;
        if (check_stop()) return finish();
        if (!call_set_reader(true)) return finish();
        reader_active_ = reader_activated_ = true;
        if (options_.mode == Options::export_frames) export_loop();
        else loop();
        return finish();
    }

private:
    // A protocol write that did not complete ends the run: the consumer is gone or stalled, and
    // the reader must not stay active for it.
    bool stalled() {
        if (!g_protocol_stalled) return false;
        protocol_stalled_ = true;
        // A run that had reached no failing outcome ends as helper_error with the stall as its
        // reason: ok, and the retryable outcomes whose exit code is 0 (no_frame, not_ready,
        // unavailable), since a stalled run must not keep an outcome that maps to exit 0. A run
        // that had a failing one (permission denied, a cancellation, a lost transport) keeps its
        // outcome, reason and exit code; the final record's protocol_stalled flag records the stall.
        if (exit_code_for(outcome_) == 0 && reason_.empty()) {
            outcome_ = Outcome::helper_error;
            reason_ = "protocol_stalled";
        }
        return true;
    }

    bool check_stop() {
        if (!stop_signal_.empty()) return true;
        const int signal = pending_stop();
        if (!signal) return false;
        stop_signal_ = signal_name(signal);
        outcome_ = Outcome::cancelled;
        return true;
    }

    template <class Call>
    Outcome sdk(Call call) {
        lifecycle::rearm_watchdog(watchdog_seconds_);
        const Outcome outcome = call();
        lifecycle::disarm_watchdog();
        ++counts_[static_cast<int>(outcome)];
        if (outcome == Outcome::transport_lost) session_lost_ = true;
        return outcome;
    }

    void emit_outcome(const char* call, Outcome outcome, bool have_pass) {
        const StatusDiagnostics& status = backend_.last_status();
        JsonObject object = record("outcome");
        object.str("call", call).str("outcome", outcome_name(outcome)).boolean("retryable", outcome_retryable(outcome))
            .optional_integer("pass", have_pass, passes_)
            .str("status_error", status.status_error).str("result", status.result)
            .integer("system_error", status.system_error).str("sdk_message", status.sdk_message)
            .integer("monotonic_ns", clock_ns(CLOCK_MONOTONIC));
        if (const char* message = outcome_message(outcome)) object.str("message", message);
        emit(object);
    }

    bool step_connect() {
        if (check_stop()) return false;
        const Outcome outcome = sdk([&] { return backend_.connect(options_.timeout_ms); });
        connect_attempted_ = true;
        if (outcome != Outcome::ok && outcome != Outcome::invalid_metadata) {
            emit_outcome("connect", outcome, false);
            outcome_ = outcome;
            return false;
        }
        connected_ = true;
        hello_known_ = true;
        const HelloFacts& hello = backend_.hello();
        JsonObject object = record("hello");
        object.unsigned_integer("protocol_version", hello.protocol_version)
            .unsigned_integer("camera_count", hello.camera_count).str("offline_cal_source", hello.offline_cal_source)
            .unsigned_integer("offline_cal_size", hello.offline_cal_size)
            .boolean("offline_cal_size_within_bound", hello.offline_cal_size_within_bound)
            .boolean("core_limit_zero", g_core_limit_zero).boolean("not_dumpable", g_not_dumpable);
        if (hello.offline_cal_sha256.empty()) object.null("offline_cal_sha256");
        else object.str("offline_cal_sha256", hello.offline_cal_sha256);
        emit(object);
        if (outcome == Outcome::invalid_metadata) {
            emit_outcome("connect", outcome, false);
            outcome_ = outcome;
            return false;
        }
        return true;
    }

    // The end read is part of cleanup, so a pending stop does not skip it.
    bool step_controls(const char* phase, ControlSummary& controls, bool stop_check = true) {
        if (stop_check && check_stop()) return false;
        const Outcome outcome = sdk([&] { return backend_.control_state(controls); });
        if (outcome != Outcome::ok) {
            emit_outcome("control_state", outcome, false);
            if (outcome_ == Outcome::ok) outcome_ = outcome;
            return false;
        }
        JsonObject object = record("controls");
        object.str("phase", phase).raw("controls", controls_json(controls));
        emit(object);
        return true;
    }

    bool call_set_reader(bool active) {
        const Outcome outcome = sdk([&] { return backend_.set_reader(active); });
        if (outcome != Outcome::ok) {
            emit_outcome(active ? "set_reader:true" : "set_reader:false", outcome, false);
            if (outcome_ == Outcome::ok) outcome_ = outcome;
            return false;
        }
        return true;
    }

    void loop() {
        const int64_t started = clock_ns(CLOCK_MONOTONIC);
        const int64_t deadline = started + static_cast<int64_t>(options_.max_seconds) * 1000000000ll;
        g_run_deadline_ns = deadline;  // record writes never wait past the run bound
        for (;;) {
            if (stalled()) return;
            if (check_stop()) return;
            if (frame_sets_ >= options_.frame_sets) return;
            const int64_t pass_started = clock_ns(CLOCK_MONOTONIC);
            if (pass_started >= deadline) return;
            ++passes_;
            FrameSetMeta meta;
            const HostClocks before = HostClocks::sample();
            const Outcome outcome = sdk([&] { return backend_.acquire(kFrameTimeoutMs, meta); });
            const HostClocks after = HostClocks::sample();
            if (outcome == Outcome::ok) {
                ++frame_sets_;
                last_frame_set_ns_ = after.monotonic_ns;
                have_last_frame_set_ = true;
                have_first_retryable_after_ = false;
                account(meta, after);
                JsonObject object = record("frame_set");
                object.unsigned_integer("pass", passes_).unsigned_integer("sequence", meta.sequence)
                    .unsigned_integer("camera_count", meta.camera_count).boolean("pose_valid", meta.pose_valid)
                    .boolean("front_from_head_valid", meta.front_from_head_valid)
                    .boolean("front_from_avcam0_valid", meta.front_from_avcam0_valid)
                    .boolean("velocity_valid", meta.velocity_valid);
                JsonArray cameras;
                for (uint32_t camera = 0; camera < meta.camera_count && camera < kMaxCameras; ++camera) {
                    cameras.raw(camera_json(meta.cameras[camera]));
                }
                object.raw("cameras", cameras.done()).raw("host_clocks_before", before.json())
                    .raw("host_clocks_after", after.json());
                emit(object);
                if (stalled()) return;
            } else if (outcome_retryable(outcome)) {
                emit_outcome("acquire", outcome, true);
                if (stalled()) return;
                if (have_last_frame_set_ && !have_first_retryable_after_) {
                    first_retryable_after_ns_ = after.monotonic_ns;
                    have_first_retryable_after_ = true;
                }
            } else {
                emit_outcome("acquire", outcome, true);
                outcome_ = outcome;
                return;
            }
            if (frame_sets_ >= options_.frame_sets) return;
            int64_t next = pass_started + static_cast<int64_t>(options_.interval_ms) * 1000000ll;
            if (next > deadline) next = deadline;
            const int signal = wait_for_stop_until(next);
            if (signal) {
                stop_signal_ = signal_name(signal);
                outcome_ = Outcome::cancelled;
                return;
            }
        }
    }

    // ---- the export mode --------------------------------------------------------------

    // Releases the held frame set; a failure is transport_lost and ends the run.
    bool release_lease() {
        const Outcome outcome = sdk([&] { return backend_.release_lease(); });
        if (outcome != Outcome::ok) {
            ++release_failures_;
            emit_outcome("release", outcome, true);
            if (outcome_ == Outcome::ok) outcome_ = outcome;
            end_reason_ = export_protocol::kEndReasonSdkError;
            return false;
        }
        return true;
    }

    void end_export(const char* reason, const std::string& detail = "") {
        if (end_reason_.empty()) end_reason_ = reason;
        if (!detail.empty() && detail_.empty()) detail_ = detail;
    }

    // The selected cameras must be in the frame set; otherwise the run ends as sdk_error.
    bool cameras_present(const FrameSetMeta& meta) {
        if (options_.highest_camera_index() < meta.camera_count) return true;
        end_export(export_protocol::kEndReasonSdkError, "camera_missing:--cameras " + options_.cameras + " needs " +
                                                             std::to_string(options_.highest_camera_index() + 1) +
                                                             " cameras, the frame set has " +
                                                             std::to_string(meta.camera_count));
        return false;
    }

    // "auto" chooses by the first frame set's modifier: linear stays on the CPU
    // path, anything else opens the GPU path. The chosen path is fixed for the run.
    bool settle_pixel_path(const FrameSetMeta& meta) {
        if (pixel_path_settled_) return true;
        pixel_path_settled_ = true;
        if (options_.pixel_path != "auto") return true;
        // The first selected camera's modifier; camera 0's when the selection is absent from the set.
        uint64_t modifier = meta.camera_count ? meta.cameras[0].drm_modifier_value : 0;
        for (uint32_t camera = 0; camera < meta.camera_count && camera < kMaxCameras; ++camera) {
            if (options_.exports_camera(camera)) { modifier = meta.cameras[camera].drm_modifier_value; break; }
        }
        if (modifier_is_linear(modifier)) return true;
        std::string error;
        pixel_path_ = make_gpu_convert_path();
        lifecycle::rearm_watchdog(kConvertWatchdogSeconds);
        bool opened;
        {
            LibraryOutputCapture capture("gpu_convert_open");
            opened = pixel_path_->open(error, pixel_path_facts_);
        }
        lifecycle::disarm_watchdog();
        if (!opened) {
            pixel_path_settled_ = false;  // never chosen: the ready that precedes the end says "undecided"
            end_export(export_protocol::kEndReasonPixelPathError, "gpu_convert_open_failed:" + error);
            return false;
        }
        // The ready that follows names the import strategy the driver accepts for this layout
        // (pixel_path_facts.import_strategy); a layout it accepts none for ends at the first convert.
        for (uint32_t camera = 0; camera < meta.camera_count && camera < kMaxCameras; ++camera) {
            if (!options_.exports_camera(camera)) continue;
            SourceFrame layout;
            if (source_layout_from_meta(meta.cameras[camera], layout, error)) {
                lifecycle::rearm_watchdog(kConvertWatchdogSeconds);
                pixel_path_->plan(layout, pixel_path_facts_);
                lifecycle::disarm_watchdog();
            }
            break;
        }
        return true;
    }

    // Every packet write of the run waits at most until the run's deadline; the
    // writer's no-progress bound (kConsumerStallNs) applies within that.
    int64_t export_write_deadline() const {
        const int64_t now = clock_ns(CLOCK_MONOTONIC);
        const int64_t stall = now + kConsumerStallNs;
        return run_deadline_ns_ && run_deadline_ns_ < stall ? run_deadline_ns_ : stall;
    }

    // Records a packet write that did not complete: a stall (the shared writer's
    // deadline or no-progress bound passed) ends the run as consumer_stalled, a
    // failure as sdk_error (protocol_write_failed); either way no further packet
    // is attempted on a torn stream.
    void note_write(const WriteResult& result) {
        if (result.outcome == WriteOutcome::ok) return;
        if (result.written_bytes) stream_torn_ = true;
        if (result.outcome == WriteOutcome::deadline) {
            // The run bound passed while the consumer was still reading: the bound ended the run.
            end_export(export_protocol::kEndReasonMaxSeconds);
        } else if (result.outcome == WriteOutcome::stalled) {
            consumer_stalled_ = true;
            note("sightcircuit-camera-helper: the parent stopped reading the protocol stream; ending the run");
            end_export(export_protocol::kEndReasonConsumerStalled, "no_progress_for_ns:" + std::to_string(kConsumerStallNs));
        } else {
            protocol_lost_ = true;
            note("sightcircuit-camera-helper: the protocol stream failed; the parent is gone");
            end_export(export_protocol::kEndReasonSdkError, "protocol_write_failed");
        }
    }

    void export_loop() {
        export_started_ns_ = clock_ns(CLOCK_MONOTONIC);
        run_deadline_ns_ = export_started_ns_ + static_cast<int64_t>(options_.max_seconds) * 1000000000ll;
        // A named path is known, and the connect has given its facts: the ready goes out now.
        if (pixel_path_settled_ && !write_ready()) return;
        const int64_t deadline = run_deadline_ns_;
        const int64_t interval_ns = 1000000000ll / static_cast<int64_t>(options_.fps);
        int64_t next_due_ns = export_started_ns_;
        int64_t last_frame_set_ns = export_started_ns_;
        Outcome last_retryable = Outcome::ok;
        bool any_frame_set = false;
        for (;;) {
            if (check_stop()) { end_export(export_protocol::kEndReasonStopSignal); return; }
            if (clock_ns(CLOCK_MONOTONIC) >= deadline) { end_export(export_protocol::kEndReasonMaxSeconds); return; }
            if (exported_ >= options_.max_frames) { end_export(export_protocol::kEndReasonMaxFrames); return; }
            ++passes_;
            FrameSetLease lease;
            arm_export_watchdog();
            const Outcome outcome = sdk([&] { return backend_.acquire_lease(kExportFrameTimeoutMs, lease); });
            const HostClocks clocks = HostClocks::sample();
            if (outcome_retryable(outcome)) {
                ++acquire_failures_;
                last_retryable = outcome;
                emit_outcome("acquire", outcome, true);
                if (clocks.monotonic_ns - last_frame_set_ns > kPresenceGapNs) {
                    // Frames stopped: without a reported reason that is the headset
                    // coming off (the only observable the SDK offers); a reported
                    // not-ready or unavailable is the service's standby. Before the
                    // first frame set the service never served, which is standby too.
                    const bool removed = any_frame_set && last_retryable == Outcome::no_frame;
                    end_export(removed ? export_protocol::kEndReasonHeadsetRemoved : export_protocol::kEndReasonStandby,
                               std::string("no_frame_set_for_ns:") + std::to_string(clocks.monotonic_ns - last_frame_set_ns));
                    return;
                }
                continue;
            }
            if (outcome == Outcome::invalid_metadata) {
                ++acquire_failures_;
                emit_outcome("acquire", outcome, true);
                release_lease();
                outcome_ = outcome;
                end_export(export_protocol::kEndReasonSdkError, "invalid_metadata");
                return;
            }
            if (outcome != Outcome::ok) {
                ++acquire_failures_;
                emit_outcome("acquire", outcome, true);
                outcome_ = outcome;
                end_export(export_protocol::kEndReasonSdkError, outcome_name(outcome));
                return;
            }
            // A frame set is held from here until release_lease().
            any_frame_set = true;
            last_frame_set_ns = clocks.monotonic_ns;
            ++frame_sets_;
            account(lease.meta, clocks);
            if (!pixel_path_settled_) {
                // auto: the first frame set's modifier decides the path. The set is
                // released before the GPU path opens (which may take the watchdog's
                // bound) and is not exported; the next set is.
                const FrameSetMeta first = lease.meta;
                if (!release_lease()) return;
                if (!settle_pixel_path(first)) return;
                if (!write_ready()) return;  // the path is known now: the ready names it
                if (!cameras_present(first)) return;
                ++dropped_;
                ++dropped_since_last_;
                continue;
            }
            if (!cameras_present(lease.meta)) { release_lease(); return; }
            if (clocks.monotonic_ns < next_due_ns) {
                ++dropped_;
                ++dropped_since_last_;
                if (!release_lease()) return;
                continue;
            }
            next_due_ns = std::max(next_due_ns + interval_ns, clocks.monotonic_ns);
            // Convert every selected camera while the set is held, release, then write.
            pending_in_set_ = 0;
            std::vector<std::string> headers;
            std::vector<BgrImage> images;
            for (uint32_t camera = 0; camera < lease.meta.camera_count && camera < kMaxCameras; ++camera) {
                if (!options_.exports_camera(camera)) continue;
                if (exported_ + headers.size() >= options_.max_frames) break;  // the bound counts frames, not sets
                SourceFrame source;
                std::string error;
                if (!source_frame_from_meta(lease.meta.cameras[camera], lease.camera_fd[camera], source, error)) {
                    release_lease();
                    end_export(export_protocol::kEndReasonPixelPathError, "camera_" + std::to_string(camera) + ":" + error);
                    return;
                }
                BgrImage image;
                lifecycle::rearm_watchdog(kConvertWatchdogSeconds);
                const bool converted = pixel_path_->convert(source, image, error);
                lifecycle::disarm_watchdog();
                if (!converted) {
                    release_lease();
                    end_export(export_protocol::kEndReasonPixelPathError, "camera_" + std::to_string(camera) + ":" + error);
                    return;
                }
                headers.push_back(frame_header(lease.meta, camera, clocks, image));
                images.push_back(std::move(image));
            }
            if (!release_lease()) return;
            ++frame_set_sequence_;
            for (std::size_t i = 0; i < headers.size(); ++i) {
                const WriteResult written = write_packet(headers[i], images[i].pixels.data(), images[i].pixels.size(),
                                                         export_write_deadline());
                if (written.outcome != WriteOutcome::ok) { note_write(written); return; }
                ++exported_;
            }
            dropped_since_last_ = 0;
        }
    }

    void arm_export_watchdog() {
        // The message carries the counts so far; if a call hangs, the end packet says where it stopped.
        const std::string message = watchdog_line();
        if (!message.empty()) lifecycle::set_watchdog(message, watchdog_seconds_);
        lifecycle::disarm_watchdog();
    }

    std::string cameras_json() const {
        JsonArray indices;
        for (uint32_t camera = 0; camera < kMaxCameras; ++camera) {
            if (options_.exports_camera(camera)) indices.raw(std::to_string(camera));
        }
        return indices.done();
    }

    // The ready packet carries exactly the contract's fields (kReadyFields). The
    // run's other facts (the pixel path's device, the pacing constants, the
    // start digest) are scalars under build, which the contract leaves open.
    bool write_ready() {
        const WriteResult written = write_packet(ready_header(), nullptr, 0, export_write_deadline());
        if (written.outcome != WriteOutcome::ok) { note_write(written); return false; }
        ready_written_ = true;
        return true;
    }

    std::string ready_header() const {
        const HelloFacts& hello = backend_.hello();
        JsonObject build;
        if (kBuildCommit) build.str("build_commit", kBuildCommit);
        else build.null("build_commit").str("build_commit_reason", kBuildCommitReason);
        if (kBuildDirty < 0) build.null("build_dirty");
        else build.boolean("build_dirty", kBuildDirty != 0);
        if (kSdkSourceRevision && kSdkAgreementVersion) {
            build.raw("sdk_release", JsonObject().str("source_revision", kSdkSourceRevision)
                                         .str("agreement_version", kSdkAgreementVersion).done());
        } else {
            build.null("sdk_release");
        }
        build.str("compiler", __VERSION__).str("contract_digest", export_protocol::kContractDigest)
            .raw("pixel_path_facts", pixel_path_facts_.empty() ? "{}" : pixel_path_facts_)
            .str("camera_index_mapping", "assumed_avcam0_left")  // until the device's transforms say otherwise
            .unsigned_integer("frame_timeout_ms", kExportFrameTimeoutMs).integer("presence_gap_ns", kPresenceGapNs)
            .integer("monotonic_ns", clock_ns(CLOCK_MONOTONIC)).integer("realtime_ns", clock_ns(CLOCK_REALTIME));
        // Null when the run ended before the connect gave these facts.
        if (hello_known_) build.unsigned_integer("hello_camera_count", hello.camera_count);
        else build.null("hello_camera_count");
        if (have_start_) build.str("controls_digest_start", start_controls_.digest());
        else build.null("controls_digest_start");
        // "undecided" only in a ready that an early end writes before auto chose the path; a frame never follows it.
        const char* pixel_path = pixel_path_settled_ && pixel_path_ ? pixel_path_->name() : export_protocol::kPixelPathUndecided;
        JsonObject header;
        header.str("kind", export_protocol::kKindReady).integer("protocol", export_protocol::kVersion)
            .str("backend", kBackendName).str("pixel_path", pixel_path).raw("build", build.done())
            .raw("delivered_format", JsonObject().str("fourcc", export_protocol::kFourcc).done())
            .raw("cameras", cameras_json())
            .raw("limits", JsonObject().unsigned_integer("fps", options_.fps).unsigned_integer("max_seconds", options_.max_seconds)
                               .unsigned_integer("max_frames", options_.max_frames).done())
            .str("confirmation", options_.confirmation());
        return header.done();
    }

    std::string frame_header(const FrameSetMeta& meta, uint32_t camera, const HostClocks& clocks, const BgrImage& image) const {
        const CameraMeta& source = meta.cameras[camera];
        JsonArray planes;
        for (uint32_t plane = 0; plane < source.plane_count && plane < kMaxPlanes; ++plane) {
            planes.raw(JsonObject().unsigned_integer("offset", source.planes[plane].offset)
                           .unsigned_integer("stride", source.planes[plane].stride)
                           .unsigned_integer("size", source.planes[plane].size).done());
        }
        JsonObject acquisition;
        acquisition.str("drm_fourcc", source.drm_format).str("modifier", source.drm_modifier)
            .unsigned_integer("plane_count", source.plane_count).raw("planes", planes.done())
            .str("pixel_format", source.pixel_format).str("encoding", source.ycbcr_encoding)
            .str("transfer", source.transfer).str("primaries", source.primaries);
        JsonObject header;
        header.str("kind", export_protocol::kKindFrame).unsigned_integer("sequence", exported_ + 1 + pending_in_set_)
            .unsigned_integer("frame_set_sequence", frame_set_sequence_ + 1).unsigned_integer("frame_id", source.frame_id)
            .unsigned_integer("camera_index", camera)
            .integer("exposure_ns", source.exposure_timestamp_ns).integer("monotonic_ns", clocks.monotonic_ns)
            .integer("realtime_ns", clocks.realtime_ns).unsigned_integer("width", image.width)
            .unsigned_integer("height", image.height).str("fourcc", export_protocol::kFourcc)
            .unsigned_integer("stride_bytes", image.stride_bytes).unsigned_integer("buffer_bytes", image.pixels.size())
            .str("derivation", pixel_path_->derivation()).raw("acquisition_format", acquisition.done())
            .unsigned_integer("dropped_since_last", dropped_since_last_);
        ++pending_in_set_;
        return header.done();
    }

    // The end header: exactly the contract's fields (kEndFields). The digests are
    // the ones the other modes end with, each present only when it was read; the
    // exit code, cleanup state, detail and pixel-path notes are in the stderr
    // final record. The watchdog's copy is built before each call with the counts so far.
    std::string end_header(const std::string& reason) const {
        JsonObject counts;
        counts.unsigned_integer("exported", exported_).unsigned_integer("dropped", dropped_)
            .unsigned_integer("acquire_failures", acquire_failures_).unsigned_integer("release_failures", release_failures_);
        JsonObject digests;
        if (have_start_) digests.str("controls_start", start_controls_.digest());
        if (have_end_) digests.str("controls_end", end_controls_.digest());
        const HelloFacts& hello = backend_.hello();
        if (!hello.offline_cal_sha256.empty()) digests.str("offline_cal", hello.offline_cal_sha256);
        JsonObject header;
        header.str("kind", export_protocol::kKindEnd).str("reason", reason).raw("counts", counts.done())
            .integer("elapsed_ns", export_started_ns_ ? clock_ns(CLOCK_MONOTONIC) - export_started_ns_ : 0)
            .raw("digests", digests.done()).str("confirmation", options_.confirmation());
        return header.done();
    }

    void account(const FrameSetMeta& meta, const HostClocks& after) {
        if (have_last_sequence_ && meta.sequence != last_sequence_ + 1) {
            ++sequence_gaps_;
            if (sequence_gaps_ == 1) {
                first_gap_ = JsonObject().unsigned_integer("pass", passes_).unsigned_integer("from", last_sequence_)
                                 .unsigned_integer("to", meta.sequence).done();
            }
        }
        last_sequence_ = meta.sequence;
        have_last_sequence_ = true;
        for (uint32_t camera = 0; camera < kMaxCameras && camera < meta.camera_count; ++camera) {
            const CameraMeta& frame = meta.cameras[camera];
            // Server-supplied timestamps are data: a non-finite or out-of-range timestamp_seconds, or a
            // difference that would overflow, is counted in invalid_timestamps and takes no part in the ranges.
            const double scaled = frame.timestamp_seconds * 1e9;
            const bool timestamp_ok = std::isfinite(scaled) && scaled > -9.2e18 && scaled < 9.2e18;
            const int64_t timestamp_ns = timestamp_ok ? static_cast<int64_t>(scaled) : 0;
            const int64_t host[3] = {after.monotonic_ns, after.boottime_ns, after.realtime_ns};
            bool invalid = !timestamp_ok;
            for (int clock = 0; clock < 3; ++clock) {
                int64_t difference = 0;
                if (__builtin_sub_overflow(host[clock], frame.exposure_timestamp_ns, &difference)) invalid = true;
                else exposure_offsets_[clock].add(difference);
                if (timestamp_ok) {
                    if (__builtin_sub_overflow(host[clock], timestamp_ns, &difference)) invalid = true;
                    else timestamp_offsets_[clock].add(difference);
                }
            }
            if (invalid) ++invalid_timestamps_;
            const FormatKey key = FormatKey::of(frame);
            if (!have_format_[camera]) {
                first_format_[camera] = key;
                have_format_[camera] = true;
            } else if (!format_changed_) {
                std::string from, to;
                const std::string field = first_format_[camera].differs_from(key, from, to);
                if (!field.empty()) {
                    format_changed_ = true;
                    first_format_change_ = JsonObject().unsigned_integer("pass", passes_)
                                               .unsigned_integer("camera", camera).str("field", field)
                                               .str("from", from).str("to", to).done();
                }
            }
        }
    }

    // Deactivate the reader, read the end control state, disconnect, report.
    int finish() {
        // The loop is over: the records of the cleanup (a failed reader deactivation, the end
        // control state) get the normal write budget even when the run bound has passed, since
        // the reader is being turned off, not kept active.
        g_run_deadline_ns = 0;
        if (session_lost_) {
            reader_deactivated_ = reader_active_ ? "session_closed" : "true";
            if (reader_active_) cleanup_ok_ = false;
        } else {
            if (reader_active_) {
                if (call_set_reader(false)) {
                    reader_deactivated_ = "true";
                } else {
                    reader_deactivated_ = session_lost_ ? "session_closed" : "deactivation_failed";
                    cleanup_ok_ = false;
                }
                reader_active_ = false;
            }
            if ((options_.mode == Options::probe || options_.mode == Options::export_frames) && have_start_ &&
                !session_lost_ && passes_ > 0) {
                have_end_ = step_controls("end", end_controls_, false);
            }
        }
        if (connect_attempted_) {
            lifecycle::rearm_watchdog(watchdog_seconds_);
            backend_.disconnect();
            lifecycle::disarm_watchdog();
        }
        connected_ = false;
        stalled();
        if (reason_.empty()) reason_ = outcome_name(outcome_);
        int exit_code = exit_code_for(outcome_);
        if (options_.mode == Options::export_frames) {
            if (end_reason_.empty()) end_reason_ = export_protocol::kEndReasonSdkError;
            if (end_reason_ == export_protocol::kEndReasonStopSignal) exit_code = kExitCancelled;
            else if (end_reason_ == export_protocol::kEndReasonPixelPathError || end_reason_ == export_protocol::kEndReasonConsumerStalled) exit_code = 1;
            else if (end_reason_ == export_protocol::kEndReasonSdkError && exit_code == 0) exit_code = 1;
            else if (end_reason_ != export_protocol::kEndReasonSdkError) exit_code = 0;
            if (protocol_lost_) exit_code = 1;
            if (!cleanup_ok_ && exit_code == 0) exit_code = 1;
            reason_ = end_reason_;
            // A run that ended before its ready (a refused connect, no frame set before
            // standby, removal or a stall, a pixel path that did not open) writes the
            // ready now, "undecided" when the path was never chosen, then its end.
            if (!ready_written_ && !protocol_lost_ && !stream_torn_) {
                const WriteResult written = write_packet(ready_header(), nullptr, 0,
                                                         clock_ns(CLOCK_MONOTONIC) + kEndPacketGraceNs);
                ready_written_ = written.outcome == WriteOutcome::ok;
                if (!ready_written_) exit_code = 1;
            }
            if (ready_written_ && !protocol_lost_ && !stream_torn_) {
                const WriteResult written = write_packet(end_header(end_reason_), nullptr, 0,
                                                         clock_ns(CLOCK_MONOTONIC) + kEndPacketGraceNs);
                end_packet_written_ = written.outcome == WriteOutcome::ok;
                if (!end_packet_written_) exit_code = 1;
            }
        } else {
            if (reason_.empty()) reason_ = outcome_name(outcome_);
            if (exit_code == 0 && g_protocol_write_failed) exit_code = 1;
        }
        emit_final(exit_code);
        return exit_code;
    }

    void emit_final(int exit_code) {
        JsonObject object = record("final");
        object.str("mode", options_.mode == Options::none ? "none" : mode_name());
        if (connect_attempted_) object.str("outcome", outcome_name(outcome_));
        else object.null("outcome");
        object.str("reason", reason_).integer("exit_code", exit_code).boolean("cleanup_ok", cleanup_ok_)
            .boolean("protocol_stalled", protocol_stalled_);
        if (detail_.empty()) object.null("detail");
        else object.str("detail", detail_);
        if (stop_signal_.empty()) object.null("stop_signal");
        else object.str("stop_signal", stop_signal_);
        if (options_.mode == Options::export_frames) {
            object.unsigned_integer("exported", exported_).unsigned_integer("dropped", dropped_)
                .unsigned_integer("acquire_failures", acquire_failures_).unsigned_integer("release_failures", release_failures_)
                .boolean("ready_written", ready_written_).str("pixel_path", pixel_path_ ? pixel_path_->name() : "")
                .raw("pixel_path_facts", pixel_path_facts_.empty() ? "{}" : pixel_path_facts_)
                .raw("pixel_path_notes", pixel_path_ ? pixel_path_->notes_json() : "{}").raw("cameras", cameras_json())
                .str("confirmation", options_.confirmation()).boolean("end_packet_written", end_packet_written_)
                .boolean("stream_torn", stream_torn_).boolean("consumer_stalled", consumer_stalled_);
        }
        JsonObject counts;
        for (int i = 0; i < kOutcomeCount; ++i) counts.unsigned_integer(outcome_name(static_cast<Outcome>(i)), counts_[i]);
        object.raw("outcome_counts", counts.done()).unsigned_integer("passes", passes_)
            .unsigned_integer("frame_sets", frame_sets_);
        object.raw("bounds", JsonObject().unsigned_integer("frame_sets", options_.frame_sets)
                                 .unsigned_integer("max_seconds", options_.max_seconds)
                                 .unsigned_integer("interval_ms", options_.interval_ms)
                                 .unsigned_integer("connect_timeout_ms", options_.timeout_ms)
                                 .unsigned_integer("frame_timeout_ms", kFrameTimeoutMs).done());
        object.raw("sequence_gaps", JsonObject().unsigned_integer("count", sequence_gaps_)
                                        .raw("first", first_gap_.empty() ? "null" : first_gap_).done());
        object.boolean("format_changed", format_changed_)
            .raw("first_format_change", first_format_change_.empty() ? "null" : first_format_change_)
            .optional_integer("last_frame_set_monotonic_ns", have_last_frame_set_, last_frame_set_ns_)
            .optional_integer("first_retryable_after_last_frame_set_monotonic_ns", have_first_retryable_after_,
                              first_retryable_after_ns_);
        static const char* const clock_names[3] = {"monotonic", "boottime", "realtime"};
        JsonObject offsets;
        for (int clock = 0; clock < 3; ++clock) {
            offsets.raw(clock_names[clock], JsonObject().raw("after_minus_exposure_timestamp_ns", exposure_offsets_[clock].json())
                                                .raw("after_minus_timestamp_seconds_ns", timestamp_offsets_[clock].json())
                                                .done());
        }
        offsets.unsigned_integer("invalid_timestamps", invalid_timestamps_);
        object.raw("clock_offsets", offsets.done());
        if (have_start_ && have_end_) {
            const std::vector<std::string> changed = start_controls_.changed_fields(end_controls_);
            JsonArray fields;
            for (const std::string& name : changed) fields.str(name);
            object.boolean("controls_changed_during_run", !changed.empty()).raw("controls_changed_fields", fields.done());
        } else {
            object.null("controls_changed_during_run").raw("controls_changed_fields", "[]");
        }
        if (have_start_) object.str("controls_digest_start", start_controls_.digest());
        else object.null("controls_digest_start");
        if (have_end_) object.str("controls_digest_end", end_controls_.digest());
        else object.null("controls_digest_end");
        add_false_claims(object);
        object.boolean("reader_activated", reader_activated_);
        if (reader_deactivated_ == "true") object.boolean("reader_deactivated", true);
        else object.str("reader_deactivated", reader_deactivated_);
        if (const std::vector<std::string>* calls = backend_.call_log()) {
            JsonArray array;
            for (const std::string& call : *calls) array.str(call);
            object.raw("fake_calls", array.done());
        }
        emit(object, true);
    }

    const Options& options_;
    CameraBackend& backend_;
    const unsigned watchdog_seconds_;
    unsigned counts_[kOutcomeCount];
    Outcome outcome_ = Outcome::ok;
    std::string reason_;
    std::string stop_signal_;
    bool connect_attempted_ = false, connected_ = false, hello_known_ = false, reader_active_ = false, reader_activated_ = false;
    bool session_lost_ = false;
    bool cleanup_ok_ = true;
    bool protocol_stalled_ = false;  // a protocol write did not complete within its budget
    std::string reader_deactivated_ = "true";
    unsigned passes_ = 0, frame_sets_ = 0;
    ControlSummary start_controls_, end_controls_;
    bool have_start_ = false, have_end_ = false;
    bool have_last_sequence_ = false;
    uint64_t last_sequence_ = 0;
    unsigned sequence_gaps_ = 0;
    std::string first_gap_;
    bool format_changed_ = false;
    std::string first_format_change_;
    bool have_format_[kMaxCameras] = {false, false};
    FormatKey first_format_[kMaxCameras];
    bool have_last_frame_set_ = false, have_first_retryable_after_ = false;
    int64_t last_frame_set_ns_ = 0, first_retryable_after_ns_ = 0;
    Range exposure_offsets_[3], timestamp_offsets_[3];
    // The export mode.
    std::unique_ptr<PixelPath> pixel_path_;
    std::string pixel_path_facts_;
    bool pixel_path_settled_ = false;
    std::string end_reason_, detail_;
    bool ready_written_ = false, protocol_lost_ = false, stream_torn_ = false, consumer_stalled_ = false;
    bool end_packet_written_ = false;
    int64_t export_started_ns_ = 0, run_deadline_ns_ = 0;
    uint64_t frame_set_sequence_ = 0;
    unsigned exported_ = 0, dropped_ = 0, dropped_since_last_ = 0, acquire_failures_ = 0, release_failures_ = 0;
    mutable unsigned pending_in_set_ = 0;
    unsigned invalid_timestamps_ = 0;
};

// ---- process setup, refusals and modes ----------------------------------------

int emit_invalid_arguments(const std::string& error) {
    JsonObject object = record("final");
    object.str("mode", "none").null("outcome").str("reason", "invalid_arguments").str("detail", error)
        .integer("exit_code", kExitInvalidArguments).boolean("cleanup_ok", true);
    add_false_claims(object);
    emit(object);
    note("sightcircuit-camera-helper: " + error);
    if (g_export_mode) note(usage_text());
    else write_fd(STDERR_FILENO, usage_text());
    return kExitInvalidArguments;
}

int run_describe() {
    JsonObject object = record("describe");
    if (kBuildCommit) object.str("build_commit", kBuildCommit);
    else object.null("build_commit").str("build_commit_reason", kBuildCommitReason);
    if (kBuildDirty < 0) object.null("build_dirty");
    else object.boolean("build_dirty", kBuildDirty != 0);
    if (kSdkSourceRevision && kSdkAgreementVersion) {
        object.raw("sdk_release", JsonObject().str("source_revision", kSdkSourceRevision)
                                      .str("agreement_version", kSdkAgreementVersion).done());
    } else {
        object.null("sdk_release");
    }
    // The contract this binary was built from: the parent refuses a helper of another contract before launching
    // the export, without a connect, a camera or an SDK call (and refuses its ready again, as a second line).
    object.str("compiler", __VERSION__).str("contract_digest", export_protocol::kContractDigest);
    add_false_claims(object);
    emit(object);
    return g_protocol_write_failed ? 1 : 0;
}

// --query-gpu: what the Vulkan driver answers for the gpu_convert pixel path. Like
// --describe it makes no backend, connects nothing, takes no lock and asks for no
// confirmation: it touches no camera and reads no buffer.
int run_query_gpu() {
    std::string gpu, error;
    bool opened;
    {
        LibraryOutputCapture capture("query_gpu");  // its notes go to stderr; stdout keeps the one record
        opened = query_gpu_convert(gpu, error);
    }
    JsonObject object = record("gpu_query");
    object.boolean("opened", opened);
    if (opened) object.null("error").raw("gpu", gpu);
    else object.str("error", error).null("gpu");
    add_false_claims(object);
    emit(object);
    return g_protocol_write_failed || !opened ? 1 : 0;
}

std::string notice_for(const Options& options) {
    if (options.mode == Options::export_frames) {
        const std::string cameras = options.exports_camera(0) && options.exports_camera(1) ? "both passthrough cameras" :
                                    options.exports_camera(0) ? "passthrough camera 0 (avCam0, reported as left)" :
                                                                "passthrough camera 1 (avCam1, reported as right)";
        return "sightcircuit-camera-helper --export-frames: activates this client's frame reader for both passthrough "
               "cameras and delivers converted BGR images of " + cameras + " to the parent process over stdout, at most " +
               std::to_string(options.fps) + " per second, for at most " + std::to_string(options.max_seconds) +
               " seconds or " + std::to_string(options.max_frames) + " frames. This helper saves nothing and writes no "
               "file except one empty lock file; what the parent does with the images, and anything you redirect, "
               "falls under the owner's consent decision (licence section 3.2). Export stops when frames stop (the "
               "headset removed) or the camera service reports standby. The red LED is left untouched and no "
               "exclusive control is requested. Watch passthrough during the run and for at least 10 seconds "
               "afterwards, 30 seconds on the first run of a displayed step.";
    }
    if (options.mode == Options::hello) {
        return "sightcircuit-camera-helper --hello: connects to the camera service; the reader stays off; no frames "
               "are read; watch passthrough during the run and for at least 10 seconds afterwards; this helper writes "
               "no file except one empty lock file.";
    }
    return "sightcircuit-camera-helper --probe-frames: activates this client's frame reader for both passthrough "
           "cameras (avCam0 and avCam1) and reads the metadata of up to " + std::to_string(options.frame_sets) +
           " frame sets within " + std::to_string(options.max_seconds) + " seconds, one pass every " +
           std::to_string(options.interval_ms) + " ms. Metadata only; no images are read; this helper writes no "
           "file except one empty lock file; anything you redirect or publish falls under the owner's consent "
           "decision (licence section 3.2); if you remove the headset during the run, metadata reading continues "
           "until the time bound. Watch passthrough during the run and for at least 10 seconds afterwards.";
}

// The lock keeps one helper per runtime directory; never /tmp. The directory must be what a
// runtime directory is: an absolute path to an existing directory owned by this user with
// mode 0700; anything else (a relative path would put the lock in the working directory) is
// refused as runtime_dir_invalid.
int take_lock(std::string& reason) {
    const char* directory = std::getenv("XDG_RUNTIME_DIR");
    if (!directory || !*directory) {
        reason = "runtime_dir_missing";
        return -1;
    }
    // The directory itself is opened without following a link in its last component and judged
    // by its descriptor, and the lock is created relative to that descriptor, so nothing can be
    // swapped between the check and the open. O_NOFOLLOW covers only the last component, and
    // Linux follows a link named with a trailing "/" or a final "." or "..", so those spellings
    // are refused; links in earlier components are followed, and the descriptor's owner and mode
    // decide.
    const std::string value(directory);
    const auto ends_with = [&value](const char* tail) {
        const std::size_t length = std::strlen(tail);
        return value.size() >= length && value.compare(value.size() - length, length, tail) == 0;
    };
    if (value[0] != '/' || ends_with("/") || ends_with("/.") || ends_with("/..")) {
        reason = "runtime_dir_invalid";
        return -1;
    }
    const int directory_fd = ::open(directory, O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC);
    if (directory_fd < 0) {
        reason = "runtime_dir_invalid";
        return -1;
    }
    struct stat status {};
    if (::fstat(directory_fd, &status) != 0 || !S_ISDIR(status.st_mode) || status.st_uid != ::getuid() ||
        (status.st_mode & 07777) != 0700) {
        ::close(directory_fd);
        reason = "runtime_dir_invalid";
        return -1;
    }
    const int fd = ::openat(directory_fd, "sightcircuit-camera-helper.lock", O_RDWR | O_CREAT | O_CLOEXEC | O_NOFOLLOW, 0600);
    ::close(directory_fd);
    if (fd < 0) {
        reason = "lock_open_failed";
        return -1;
    }
    if (::flock(fd, LOCK_EX | LOCK_NB) != 0) {
        reason = errno == EWOULDBLOCK ? "helper_already_running" : "lock_failed";
        ::close(fd);
        return -1;
    }
    return fd;
}

// The answer is read from stdin only when it is a terminal; the notice goes to
// the terminal (or stderr), never to the protocol stream. Nothing skips this.
bool confirm(const std::string& notice, std::string& reason) {
    if (!::isatty(STDIN_FILENO)) {
        reason = "confirmation_required";
        note(notice);
        note("sightcircuit-camera-helper: stdin is not a terminal; confirmation is required and cannot be given.");
        return false;
    }
    const int tty = ::open("/dev/tty", O_RDWR | O_NOCTTY | O_CLOEXEC);
    // Without a controlling terminal the notice goes to stderr: as a JSON line in
    // the export mode, where stderr carries nothing else.
    if (tty < 0 && g_export_mode) note(notice + " Type yes to continue.");
    else write_fd(tty >= 0 ? tty : STDERR_FILENO, notice + "\nType yes to continue: ");
    std::string answer;
    for (;;) {
        char c = 0;
        const ssize_t count = ::read(STDIN_FILENO, &c, 1);
        if (count < 0 && errno == EINTR) continue;
        if (count <= 0 || c == '\n') break;
        if (answer.size() < 64) answer += c;
    }
    if (tty >= 0) ::close(tty);
    while (!answer.empty() && (answer.back() == '\r' || answer.back() == ' ' || answer.back() == '\t')) answer.pop_back();
    if (answer != "yes") {
        reason = "confirmation_declined";
        return false;
    }
    return true;
}

// The graphics driver keeps no shader cache: the owner's answer of 2026-12-07, "Turn the cache off
// (Recommended)", so that the notices' "writes no file except one empty lock file" is exact. A Mesa Vulkan
// driver (lavapipe in the cloud, Turnip on the Frame) otherwise writes compiled shaders to its on-disk cache,
// in $MESA_SHADER_CACHE_DIR, else $XDG_CACHE_HOME/mesa_shader_cache, else ~/.cache/mesa_shader_cache, whenever
// the GPU path opens (gpu_convert, or auto when it picks the GPU) or --query-gpu asks the driver. With Mesa
// 25.2's lavapipe, MESA_SHADER_CACHE_DISABLE=true leaves every storage format empty (the multi-file default,
// MESA_DISK_CACHE_SINGLE_FILE and MESA_DISK_CACHE_DATABASE) and wins over MESA_SHADER_CACHE_DIR;
// MESA_GLSL_CACHE_DISABLE is its older name, which Mesa reads only when the new one is unset (for a driver
// older than the rename); __GL_SHADER_DISK_CACHE=0 is what NVIDIA documents for its own driver, not tested here.
// The cache's path variables are left alone: with the cache off no path is used. All three are set,
// overwriting any value, first thing in main(), before anything can open the Vulkan loader (the GPU code
// opens it at run time, in the GPU path's open() and in --query-gpu, never earlier); setenv changes only this
// process's environment, never its parent's. The driver then compiles its shader on every run (the measured
// cost: docs/reference/camera-helper.md, "Import strategies and the GPU query").
bool disable_driver_shader_caches() {
    return ::setenv("MESA_SHADER_CACHE_DISABLE", "true", 1) == 0 &&
           ::setenv("MESA_GLSL_CACHE_DISABLE", "true", 1) == 0 && ::setenv("__GL_SHADER_DISK_CACHE", "0", 1) == 0;
}

} // namespace

int main(int argc, char** argv) {
    if (!disable_driver_shader_caches()) {
        note("sightcircuit-camera-helper: cannot turn the graphics driver's shader cache off");
        return 1;
    }
    if (!lifecycle::isolate_stdout()) {
        note("sightcircuit-camera-helper: cannot isolate stdout for the protocol stream");
        return 1;
    }
    ::prctl(PR_SET_PDEATHSIG, SIGTERM);
    // A parent that closed the protocol pipe must not end the helper by SIGPIPE before its
    // final record: the write then fails with EPIPE, which emit() records and the exit code shows.
    std::signal(SIGPIPE, SIG_IGN);
    std::signal(SIGTSTP, SIG_IGN);  // A stop request never leaves the helper suspended with the reader active.
    // No core file: this process holds the raw frames. Both are set before anything is connected, and checked:
    // the limit (which a piped core pattern ignores) and the dumpable flag (which the kernel always honours).
    rlimit no_core{};
    no_core.rlim_cur = 0;
    no_core.rlim_max = 0;
    rlimit core_now{};
    g_core_limit_zero = ::setrlimit(RLIMIT_CORE, &no_core) == 0 && ::getrlimit(RLIMIT_CORE, &core_now) == 0 &&
                                 core_now.rlim_cur == 0 && core_now.rlim_max == 0;
    g_not_dumpable = ::prctl(PR_SET_DUMPABLE, 0, 0, 0, 0) == 0 && ::prctl(PR_GET_DUMPABLE, 0, 0, 0, 0) == 0;

    const Options options = parse_arguments(argc, argv);
    if (options.help) {
        if (g_export_mode) note(usage_text());  // the export mode's stderr carries JSON lines only
        else write_fd(STDERR_FILENO, usage_text());
        return 0;
    }
    if (!options.error.empty()) return emit_invalid_arguments(options.error);
    if (options.mode == Options::describe) return run_describe();
    if (options.mode == Options::query_gpu) return run_query_gpu();

    std::unique_ptr<CameraBackend> backend = make_camera_backend(options.fake_scenario);
    if (!backend) return emit_invalid_arguments("unknown fake scenario: " + options.fake_scenario);
    Session session(options, *backend);

    std::string reason;
    // Every mode that connects to the camera service refuses by name, before it connects, when it could leave a
    // core file. It says what holds: exporting, in a stderr diagnostic before any record or packet (outside the
    // export contract); in --hello and --probe-frames, in the hello record, the first after the connection.
    if (options.mode == Options::export_frames) {
        emit(record("protection").boolean("core_limit_zero", g_core_limit_zero).boolean("not_dumpable", g_not_dumpable));
    }
    if (options.mode == Options::hello || options.mode == Options::probe || options.mode == Options::export_frames) {
        if (!g_core_limit_zero || !g_not_dumpable) {
            note("sightcircuit-camera-helper: refused: core_files_not_prevented (no frame is read by a process that could leave a core file)");
            return session.refuse("core_files_not_prevented");
        }
    }
    if (options.mode == Options::export_frames) {
        // Pixels leave only through a pipe or socket to the parent: never a file, never a terminal.
        struct stat protocol_stat{};
        if (::fstat(lifecycle::protocol_fd, &protocol_stat) != 0 ||
            !(S_ISFIFO(protocol_stat.st_mode) || S_ISSOCK(protocol_stat.st_mode))) {
            note("sightcircuit-camera-helper: refused: stdout_not_a_pipe (--export-frames writes packets to its parent only)");
            return session.refuse("stdout_not_a_pipe");
        }
    }
    const int lock_fd = take_lock(reason);
    if (lock_fd < 0) {
        note("sightcircuit-camera-helper: refused: " + reason);
        return session.refuse(reason);
    }
    if (options.parent_confirmed) {
        // The owner's decision: the parent process asked and confirmed; the notice is still recorded.
        note(notice_for(options) + " Confirmation given by the parent process (--parent-confirmed).");
    } else if (!confirm(notice_for(options), reason)) {
        return session.refuse(reason);
    }
    // From here on a stop signal is collected between SDK calls, never delivered
    // during one: the mask is set before the first SDK call so library threads
    // inherit it, and no handler is installed for these signals.
    const sigset_t stops = stop_signals();
    pthread_sigmask(SIG_BLOCK, &stops, nullptr);
    // SIGALRM stays deliverable: the watchdog ends a hung call with a pre-built final record.
    const std::string watchdog_line = session.watchdog_line();
    if (watchdog_line.empty() || !lifecycle::install_watchdog() || !lifecycle::set_watchdog(watchdog_line, 1)) {
        note("sightcircuit-camera-helper: cannot install the watchdog");
        return session.refuse("watchdog_unavailable");
    }
    lifecycle::disarm_watchdog();  // set_watchdog armed it; each SDK call re-arms its own.
    const int exit_code = session.run();
    ::close(lock_fd);
    return exit_code;
}
