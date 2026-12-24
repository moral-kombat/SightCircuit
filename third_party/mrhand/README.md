# MRHAND protocol reference

`handcam_proto.h` is an unchanged copy from
[spyjacob/steam-frame-hand-tracking](https://github.com/spyjacob/steam-frame-hand-tracking/blob/ff6a2b29bc50c9497d66fd7ff07e00b61f9eb082/capture/handcam_proto.h),
commit `ff6a2b29bc50c9497d66fd7ff07e00b61f9eb082`. The upstream [MIT notice](LICENSE) is beside it.

Two parts of SightCircuit use it:

- the [shared-memory reader](../../docs/reference/shared-memory.md) and its test program use the layout
  of the gray pictures in shared memory;
- the builds of the [capture provider](../../docs/reference/capture-provider.md), which is paused, also
  use the record that describes a camera buffer.

The header only defines formats. It is no camera SDK and installs no layer. It does not show that the
upstream program writes its pictures in a safe order.

The test program is our own code. It writes generated pictures, with a memory barrier that keeps its
writes in order.
