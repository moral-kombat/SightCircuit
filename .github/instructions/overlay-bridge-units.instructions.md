---
description: The split overlay bridge units follow the Frame service lifecycle constraints
applyTo: 'tools/overlay_bridge.hpp,tools/overlay_bridge_boxes.cpp,tools/overlay_bridge_lifecycle.cpp,tools/overlay_bridge_pictures.cpp,tools/overlay_bridge_rendering.cpp,tools/overlay_bridge_reporting.cpp,tools/overlay_bridge_sensing.cpp,tools/overlay_bridge_vulkan.cpp'
---

These files are the units of the native overlay bridge. They were split from `tools/overlay_bridge.cpp` on 8 November 2026.
The rules in [frame-service-lifecycle.instructions.md](frame-service-lifecycle.instructions.md) apply to them exactly as to
that file:

- No SteamVR restart, no layer activation and no service change from a cloud session.
- The bridge supervises no other program. It ends only in
  [the ways its reference lists](../../docs/reference/overlay.md#how-a-run-ends), such as its watchdog or the death of its
  parent.
- Contract values come from the generated `tools/hud_contract.hpp`. Never type them by hand.

The source layout is in [docs/reference/overlay.md](../../docs/reference/overlay.md#source-layout).
