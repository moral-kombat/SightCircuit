<a id="capture-transport-adaptation"></a>

# Patches for the paused capture provider

**The [capture provider](../../docs/reference/capture-provider.md) is paused. Nothing here is a step to
run now.** These six patches change the capture code of a community project. Our builds use them to
examine that code and to test our own parts of it without a headset.

They apply only to the capture files of
[spyjacob/steam-frame-hand-tracking](https://github.com/spyjacob/steam-frame-hand-tracking) at commit
`ff6a2b29bc50c9497d66fd7ff07e00b61f9eb082`. `scripts/build_capture_reference.sh` applies them to a
disposable copy. The pinned cache stays clean.

| Patch | Build option | What it changes |
| --- | --- | --- |
| `0001-bounded-descriptor-transport.patch` | `--transport-fixes` | How file descriptors are handed over: copied under a lock, all from one state of the registry (the layer's list of images), with limits and a clear owner |
| `0002-owned-bounded-publication.patch` | `--publication-fixes` | The picture file: always new, checked, written in a safe order. Streaming must be asked for and has limits. The mode that saved images is gone |
| `0003-validated-image-import.patch` | `--import-fixes` | The image import: metadata, planes and memory are checked first. Images are freed only when the GPU has finished |
| `0004-owned-gpu-resources.patch` | `--resource-fixes` | The GPU device and its memory: one owner, a memory limit, and a clean way back if the start fails |
| `0005-provider-lifetime-and-provenance.patch` | `--provider-fixes` | The layer: replaced by our own registry and socket server, which also report the GPU and driver behind an image |
| `0006-block-unleased-camera-reads.patch` | `--provider-fixes` | The capture program: replaced by a stub that refuses. The provider then gives metadata only |

- Each option applies its own patch and all earlier ones. `--provider-fixes` applies all six.
- The builds without patch 0006 keep the earlier code for examination. **They are no way around the
  block.**
- Patches 0001 and 0005 change the layer (`handcam_layer.cpp`) and the capture program (`ptgrab.cpp`).
  The others change only the capture program.
- The helpers they use are our own, in `tools/capture_*.hpp`. The provider page says
  [what each one guarantees](../../docs/reference/capture-provider.md#what-the-native-helpers-guarantee).

**Why patch 0006 blocks the capture program:** the images belong to XRService, the headset's tracking
service. There is no known way to tell when XRService has finished an image, or to hand the image back.

## What is not proved

With this code, three things have never been checked:

- reading a real image on the GPU;
- who owns an image buffer, and when;
- which camera an image comes from.

The builds leave the layer and the capture program without execute permission. The provider page has the
[results from the headset](../../docs/reference/capture-provider.md#where-the-track-stands), up to the
metadata-only layer of [E65](../../docs/evidence/e065.md).

## License

The upstream [MIT notice](../../third_party/mrhand/LICENSE) covers the upstream source in these patches,
including the text that 0005 and 0006 remove. Our helpers and test programs are under SightCircuit's own
MIT license.
