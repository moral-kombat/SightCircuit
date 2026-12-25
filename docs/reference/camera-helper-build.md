# Building and changing the camera helper

This page is for whoever builds the camera helper or changes its code or its contract. What the helper does, may
touch and reports is on the [camera helper page](camera-helper.md).

## If you change the helper

**Keep two contracts.** The Python side relies on both, and the tests of step 3 check them:

| Contract | Covers | Defined in |
| --- | --- | --- |
| `camera-export/4` | The packets of `--export-frames`: sizes, limits, header fields, names and the export notice | `sightcircuit/camera/contract.py` |
| `camera-helper/1`, `schema_version` 1 | The JSON records of every mode | `tools/camera_helper.cpp` |

The steps:

1. **Change the export contract in `contract.py`,** never in the generated header. Run
   `python3 scripts/camera_contract_header.py --write` and commit `tools/camera_export_protocol.hpp`. CI runs
   the script with `--check`.
2. **After a change of the shader,** `tools/camera_convert.comp`, run
   `bash scripts/build_camera_helper.sh --shader` and commit `tools/camera_convert_spirv.hpp`.
3. **Test in the cloud.** The tests build the fake helper themselves. Their GPU part is skipped without a
   software Vulkan driver (`mesa-vulkan-drivers`); CI has one.

   ```bash
   python3 -m unittest tests.test_camera_contract tests.test_camera_helper tests.test_camera_export \
     tests.test_camera_helper_boundaries
   ```

4. **If the contract digest moved,** put the new one on this page and into `CONTRACT_DIGEST` in
   `tests/test_camera_guide.py`. That file and `tests/test_camera_hud_command.py` compare them, and a failure
   prints the new one. The Python stand-in, `sightcircuit/camera/fake_export.py`, follows by itself.
5. **Before the next use on the headset,** the Frame manager rebuilds the helper there with `--sdk DIR`, on
   the owner's word ([build](#build)). The helper is then a new file, so a new
   [checkpoint manifest](hud-development.md#checkpoint-artifact-manifest) and new one-run records follow. With
   the old manifest a displayed run is refused as `scope_manifest_not_verified`. `helper_digest_mismatch`
   means that the file was replaced while the run was starting.
6. **The new helper's `--describe` must state** its revision (`build_commit`), `build_dirty` false and this
   checkout's contract digest. No program compares the first two. The Frame manager does.

**The contract digest** is a SHA-256 over every name, type and value in the generated header: sizes, limits,
header fields, names, stream rules and the export notice. When one of these changes, a helper built before
that change must be rebuilt before its next use. Until then every command that exports frames
[refuses it by name](#refusal-by-contract-digest).

The digest is compiled into the helper. `contract_digest()` in `sightcircuit/camera/native.py` computes the
one of a checkout. Here it is:

`194eb8b3fb4801472adf82658e5428883f947e6787c1715cbc5f609bd77aa223`

**A change in the helper's C++ alone does not move the digest,** so no contract check refuses the older
binary. For a displayed run the checkpoint manifest does: it pins the binary and its sources.

**The helper never prints the contract's export notice.** The command or window that asks for the confirmation
shows it, from its own checkout. The helper's own notices are in `tools/camera_helper.cpp`.

## Source layout

| File | Role |
| --- | --- |
| `tools/camera_helper.cpp` | Arguments, confirmation, lock, signals, watchdog, records and packets. C++17. Shares `overlay_lifecycle.hpp` with the overlay bridge |
| `tools/camera_backend.hpp` | The backend interface, outcome names, records, and a bound for every count that the camera service supplies. No SDK type. C++11 |
| `tools/camera_backend_sdk.cpp` | The SDK unit: the only `.cpp` that includes the SDK's client header. Copies metadata, or lends a frame set to the export. C++11 |
| `tools/camera_status_map.hpp` | The one place where an SDK status becomes an outcome. CI runs it against the vendored headers |
| `tools/camera_backend_fake.cpp` | The fake backend: a table of scenarios that drives every outcome. Built with `-DSIGHTCIRCUIT_CAMERA_BACKEND_FAKE=1` |
| `tools/camera_sha256.hpp` | The helper's own SHA-256, so the real binary links only the Client Library, pthread and `dl` |
| `tools/camera_export_protocol.hpp` | The export contract, generated from `contract.py`. Never edited by hand |
| `tools/camera_ycbcr.hpp` | The full-range YCbCr-to-BGR formula in Q16 fixed point, for BT.601, 709 and 2020. C++11 |
| `tools/camera_pixels.hpp` | The pixel-path interface. C++11 |
| `tools/camera_pixels_cpu.cpp` | The `cpu_linear` path. C++11 |
| `tools/camera_pixels_gpu.cpp` | The `gpu_convert` path and the driver query. C++17 |
| `tools/camera_convert.comp` | The compute shader: one source, three variants |
| `tools/camera_convert_spirv.hpp` | The three compiled variants, with the source's digest and each module's. Generated |

The checkpoint manifest pins the built helper, its build script and all of these files except the fake
backend.

## Build

```bash
bash scripts/build_camera_helper.sh --fake [--out DIR]          # any architecture; CI and tests
bash scripts/build_camera_helper.sh --sdk DIR [--check-sdk]     # Frame manager only, aarch64 only
bash scripts/build_camera_helper.sh --shader                    # regenerate the three SPIR-V modules (glslang-tools)
```

**The fake** goes to `artifacts/camera-helper-fake/sightcircuit-camera-helper-fake` or into `--out DIR`. The
script refuses a result that references the Client Library. Run it with `--describe` to check it.

**The real helper** is built by the Frame manager on the headset, on the owner's word. The steps are in the
probe guide's [Preparation](../guides/camera-probe.md#preparation) and the camera HUD guide's
[rebuild](../guides/camera-hud.md#the-operators-rebuild). Before it compiles, `--sdk DIR` refuses:

- a folder inside the checkout, also through a link;
- a missing `release.json` or a missing file;
- a file whose SHA-256 differs from the release's manifest;
- a header that differs from the vendored copy.

It then prints the release it checked. `--check-sdk` stops there and works on any machine. The build itself
needs aarch64. It writes `artifacts/camera-helper/sightcircuit-camera-helper` and a `build-report.json` with
the release, the digests of the inputs, the compiler, glibc and the commit. `--image-id ID` is recorded there
too.

- Only the SDK unit may reference the Client Library, and only the ten calls that the script lists. A
  reference to `setControls` fails the build.
- `DIR` is never an include path. Nothing is fetched and no SDK file is copied into the checkout.
- Both builds need the Vulkan headers: `libvulkan-dev`, or the copy that `scripts/build_capture_gpu_check.sh`
  leaves in `.cache/vulkan-headers`.
- A wrong option exits 64. A refusal exits 1.
- CI builds the fake on both architectures and compiles the SDK unit without linking it.
- The generated contract header has [its own script](#if-you-change-the-helper).

**Each checkout has its own `artifacts/`,** because git ignores that folder. A new checkout on the headset
needs its own camera helper, overlay bridge and
[presence watcher](../guides/camera-recognize.md#the-presence-stop---presence-watcher).

### Refusal by contract digest

`contract_digest_mismatch` means that the helper was built from another version of the export contract than
this checkout. No frame of it was accepted.

**What to do:** the Frame manager rebuilds the helper from this checkout, on the owner's word
([build](#build)), then writes a new [checkpoint manifest](hud-development.md#checkpoint-artifact-manifest).

The digest is compared twice:

1. **Before the export is launched.** The source runs the helper's `--describe`, which connects nothing and
   gets at most 10 s. Another digest, or none, ends the run `refused`/`contract_digest_mismatch` with nothing
   launched for the export.
2. **On the `ready` packet,** before any frame. By then the camera's reader is on. Only a helper whose
   `--describe` and `ready` disagree gets this far.

So a helper of an older version is refused by this name too. `unsupported_version` is what `ExportReader`
would say to its packets.

What each command does then:

- **`camera_recognize`** ends `refused`. Its report has both digests in `capture.contract_digest`: `checkout`,
  `helper`, `source` and `detail`.
- **`camera_hud --camera` at a terminal** checks and spends the one-run record first. It then asks only a
  helper whose file digest is the manifest's. A mismatch ends the run `error`/`contract_digest_mismatch`, with
  `command.remedy` `rebuild_camera_helper` and the record spent.
- **A headset window** asks the helper before it opens, so the record is not spent.

All of them, the camera guide window included, ask before they arm the presence watch.

**Nothing compares the digest of a helper that you run by hand** with `--hello` or `--probe-frames`. Check its
`--describe` yourself.

### Earlier contracts

A helper works only with checkouts that have its own digest.

| Version | Longest run | Contract digest | Which helper |
| --- | --- | --- | --- |
| 2 | 90 s, 900 frames | `f3afd174…`, from 25 November `9ff5ff5f…` | None left |
| 3 | 100 s, 1,000 frames | `2dfaec4a…`, from 30 November `947f2ce198eeda49904e71ccc750a3c113e91d2e3f03ea86738d506d6f14083b` | The last one is on the headset, built from 779f0e7 |
| 4 | 1,800 s, 18,000 frames | This checkout's | On the headset since 24 December 2026, built from 14967ff in a second folder ([E119](../evidence/e119.md)) |

On 30 November 2026 the notice changed and the version did not: a version 3 helper built from a checkout
without this change must be rebuilt before its next use. The commands have compared the digest since
1 December 2026; since then a version 3 helper built from a checkout without the change is refused by name.

## Pixel paths

Four words for this section: a **DMA-BUF** is a picture buffer that two Linux programs share. Its **modifier**
says how the bytes are laid out. **UBWC** is one such layout, the compressed one of the headset's GPU. **Q16**
means a whole number whose last 16 bits are the fraction.

| `--pixel-path` | What it does |
| --- | --- |
| `cpu_linear` | Maps a linear buffer read-only and converts it on the CPU. Refuses any other buffer (`modifier_not_linear`) |
| `gpu_convert` | Imports the buffer into Vulkan and converts it in a compute shader |
| `auto` | `cpu_linear` for a linear buffer, `gpu_convert` for anything else |

Both paths take NV12 (8 bits) and P010 (10 bits) and use the same integer formula, so they deliver identical bytes. It
works at full range with the frame's own encoding: Q16 coefficients rounded to nearest, chroma from (x/2, y/2),
ten-bit results scaled by `(v*255+511)/1023`.

- `cpu_linear` checks the plane table against the buffer's size, then reads between two DMA-BUF sync calls. A
  buffer that does not know that call is noted in `pixel_path_notes` and read anyway.
- `gpu_convert` opens the Vulkan loader at run time; the build never links it. If the device cannot import by
  modifier, it copies the planes of a linear buffer into an image instead (`import` is `linear_copy_fallback`
  in the facts). CI's software driver does that.
- The headset delivers NV12 in the compressed UBWC layout, so a run there uses `gpu_convert`
  ([E97](../evidence/e097.md), [E99](../evidence/e099.md)).

### Import strategies and the GPU query

The headset's driver refuses to show a compressed picture plane by plane, which ended the first export there
([E98](../evidence/e098.md)). So the GPU path has three ways to import a frame. For each frame layout it asks
the driver about all three and takes the first one that the driver accepts, in this order:

| Strategy | How the shader reads the picture |
| --- | --- |
| `plane_views_uint` | Each plane through an integer view |
| `plane_views_unorm` | Each plane through a normalised view; the values are rounded back to the stored integers |
| `ycbcr_sampler` | The whole picture through one sampler that converts nothing (`RGB_IDENTITY`). Needs the `samplerYcbcrConversion` feature |

With `ycbcr_sampler` too the shader applies the helper's own formula, so the bytes do not depend on the
driver. `YCBCR_IDENTITY` would not do: it subtracts half the range from chroma before the shader sees it. The
shader reads chroma with a second sample, 0.75 luma texels past the even luma coordinate: there midpoint and
cosited chroma both give the texel that the CPU path reads. The headset uses this strategy, with midpoint
chroma ([E99](../evidence/e099.md)).

**Which strategy a run used:**

- `pixel_path_facts` in `ready.build` holds `import_strategy`, `import_strategy_results` (each answer, for
  example `plane_views_uint=VkResult=-11`) and `chroma_location` (`midpoint`, `cosited_even` or
  `not_applicable`).
- `camera_recognize`'s report has them under `capture.stream.ready.build`.
- With `--pixel-path gpu_convert`, `ready` comes before the first frame, and `import_strategy` says
  `undecided`. Then `pixel_path_notes` in the `final` record names the strategy.

**When the driver accepts none,** `import_strategy` is `none` and the run ends `pixel_path_error` with the
detail `camera_N:no_import_strategy:<answers>`. A modifier that the driver does not list, lists with another
plane count or lists as not sampleable is refused before that. A strategy that the driver accepted can still
fail at the import itself. No flag and no environment variable chooses a strategy.

**`--query-gpu`** asks the driver the same questions without a camera. Its one `gpu_query` record has a `gpu`
object:

| Key | Content |
| --- | --- |
| `device` | As in `pixel_path_facts`: name, versions, extensions, the `samplerYcbcrConversion` feature |
| `modifier_extension` | Whether the device can import by modifier |
| `programs` | Whether each program builds: `plane_views_uint`, `plane_views_unorm`, `ycbcr_sampler_nv12`, `ycbcr_sampler_p010`. The answer is `ok`, `ok:<chroma location>`, the call that failed or `feature_missing:<name>` |
| `columns` | The names of the numbers in each `image_format` row |
| `formats` | For `nv12` and `p010`: `vk_format`, `modifiers_listed`, `modifiers_omitted` and `tilings`, the UBWC modifier first. Each tiling has `listed`, `plane_count`, `features` and `image_format` |
| `trial_image` | A picture with the layout the headset delivers (NV12, UBWC, 2464 x 2464), made and destroyed at once for each accepted strategy. Null without the modifier extension |

A `trial_image` size above 9,564,160 bytes means that the import would be refused later
(`buffer_smaller_than_driver_layout`). The query exits 0 when a device opened and 1 when none did; `error`
says why.

**A good answer does not say that the pixels are right.** It says that the driver accepts a strategy, builds
its program and takes the delivered layout.

- **Reported from the headset:** the query exits 0, and its record stayed the same, byte for byte, across
  updates ([E107](../evidence/e107.md), [E113](../evidence/e113.md), [E115](../evidence/e115.md)). Runs import
  and convert frames, and the detector recognises objects in them ([E99](../evidence/e099.md)).
- **Not checked there:** that the converted pixels are exact (no picture was saved or compared), ten-bit UBWC,
  and whether the SDK's buffers answer the sync call.

**The driver keeps no shader cache.** Before anything else, in every mode, the helper sets
`MESA_SHADER_CACHE_DISABLE=true`, `MESA_GLSL_CACHE_DISABLE=true` and `__GL_SHADER_DISK_CACHE=0` in its own
environment. A Mesa driver would otherwise write compiled shaders to disk. The price: the shader is compiled
on every run, about 65 to 80 ms in the cloud, not measured separately on the headset. There a query left the
cache folder as it was ([E115](../evidence/e115.md)). Whether the SDK's own library, or a Vulkan layer that
Steam adds, writes a file was not checked.

## Containment rules and the tests that pin them

`tests/test_camera_helper_boundaries.py` pins these rules. `tests/test_camera_helper.py` and
`tests/test_camera_export.py` run the fake helper through every scenario, argument limit and end reason, and
through most refusals. No test makes it end `core_files_not_prevented`, `lock_open_failed`, `lock_failed` or
`watchdog_unavailable`. The two files also compare the GPU path with the CPU path, byte for byte, where a
software driver is installed, as in CI. All three run in CI's `native` job and may not skip there.

| Rule | Check |
| --- | --- |
| Only the SDK unit, its status map and that map's test fixture may include the SDK headers | `SDK_INCLUDERS`, over every C and C++ file outside the vendored and ignored folders |
| No helper source has a socket, a control or LED write, a way around the confirmation, a file write, OpenCV or another track's header | Banned text. The lock's `O_CREAT` is the one exception |
| The helper reads one environment variable, `XDG_RUNTIME_DIR`, and a closed list of flags | `getenv` and `HELPER_FLAGS` |
| Only the two pixel paths read a buffer | `mmap`, DMA-BUF, Vulkan import and `dlopen` appear there only, `cameraFd(` once, in the SDK unit. The fake may map its own memory |
| The embedded shader is its source | Digests of the source and the three modules. It is compiled again where the compiler named in the header is installed |
| The GPU query reaches no camera | `main` leaves for it before a backend, the lock or the confirmation exists. It allocates, binds, maps and submits nothing |
| The pixel paths link nothing new | No SDK symbol and no undefined `vk*` symbol |
| The reader is never recording | The second argument of every `setReaderState(` is `false`; only the SDK unit calls it |
| The C++11 units do not include the C++17 lifecycle header | Text check |
| Every enumerator of the vendored headers is mapped by name or listed as raw | Ten protocol enums and `Status::Error` |
| Every SDK status maps to its outcome | A fixture compiled against the vendored headers |
| The SDK unit uses only allowed client calls | Compiled, never linked: at most the ten allowed symbols, at least the four it needs, never `setControls` |
| The fake has no SDK symbol | Its undefined symbols |
| The helper's SHA-256 is right | Compared with Python's `hashlib` |
| The build script refuses what it must | SDK folders inside the checkout, linked into it, without a manifest, with a wrong hash or an edited header; a real build off aarch64; usage errors |
| CI exercises the fake | `--fake` refuses a binary that references the Client Library; every record says `backend: "fake"` |
| The shader cache is off before anything else | Three variables, set first in `main()`, and no other |
| The export's flag ranges are the contract's | Taken from the generated header, and stated by the usage text |
