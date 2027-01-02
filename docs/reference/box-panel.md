# Box panel reference

<a id="box-panel-contract-renderer-camera_boxes-and-the-bridges-layout"></a>

The box panel is a transparent picture fixed in front of the wearer's head. A box and a name are drawn on it around each
recognised object. Its layout is called `head-fixed-box-panel-v1`.

Read this page before you change the panel's size, its drawing, or how a camera box lands on it. To run anything, use
the [camera HUD guide](../guides/camera-hud.md).

From the detector to the view:

1. [`camera_boxes`](#camera_boxes) chooses which detections get a box and places them on the panel, using the wearer's
   [alignment](#the-alignment).
2. [`draw_boxes`](#the-renderer) draws one picture of 512 × 512 pixels. In step `LIVE` it is drawn in [the app's
   look](#the-apps-look), many times a second, while [the boxes glide](#how-the-apps-boxes-move).
3. The [overlay bridge](#the-bridge-and-the-panel) hands it to SteamVR.

**Where it stands.** The headset has shown the panel in [thirty-one
runs](../evidence/capability-notes.md#displayed-runs-so-far) since 28 November 2026, twenty-five of them with the
camera. In the last fourteen the boxes glided, in the last thirteen in [two colours](#sure-and-unsure-boxes). No final
alignment has been chosen.

**Nothing on this page approves a run.** Every gate is closed. [Current work](../live-capture.md#current-work-order)
says what is stopped and what comes next.

The older [edge strip](hud-runtime.md#row-selection), layout `fixed-edge-hud-v1`, shows names without boxes.
`camera_hud --camera` still uses it unless `--layout` names the panel.

## What you see, and why

| You see | Why |
| --- | --- |
| A box beside its object | No [alignment](#the-alignment) is final yet, and each fits one region and about one distance |
| A box that trails in a head turn | The panel moves with the head, and each box is drawn where the camera saw its object [a moment before](../live-capture.md#risks) |
| A box with an open side | It ends at [the panel's edge](#the-mapping), and the object may go on. Step `LIVE` closes it |
| An object that gets its box late | In step `LIVE` a box comes up only after [more than one look](#how-the-apps-boxes-move) |
| A box that ends before its object | It was cut to [the region](#the-mapping), whose edge can lie inside the panel |
| A magenta line inside a box | In step `LIVE`: the line of a larger box [behind this one](#the-apps-look) |
| A white box | In step `LIVE`: the recognizer is [not sure of its name](#sure-and-unsure-boxes) |
| A cut name | It is wider than 190 pixels, or it had to go [inside a narrow box](#where-a-name-plate-goes) |
| No box | The model did not find the object, or its detection was dropped for [one of seven reasons](#selection). In step `LIVE` it may also have been found [too rarely or too weakly](#how-the-apps-boxes-move) |
| All boxes vanish | Nothing in the newest camera picture got a box, so the panel goes at once. In step `LIVE` a box stays through [a few misses](#how-the-apps-boxes-move) |
| All boxes vanish, and none comes back | No newer picture came. None stays up [longer than one second](hud-runtime.md#one-maximum-age) |

## Where the code is

| Part | File |
| --- | --- |
| Geometry, `PanelBox`, `panel_box_valid`, `select_boxes`, `FIXED_LAYOUTS`, `fixed_layout` | `sightcircuit/hud/contract.py` |
| The name font | `sightcircuit/hud/box_font.py` |
| `camera_boxes`, `Alignment`, `parse_alignment`, `panel_point`, `boxes_report` | `sightcircuit/hud/boxes.py` |
| `draw_boxes`, `layout` | `sightcircuit/hud/box_render.py` |
| `draw_neon_boxes`, the look of step `LIVE` | `sightcircuit/hud/box_neon.py` |
| Which boxes of step `LIVE` are up at any moment, where and in which colour, and the thread that draws them | `sightcircuit/hud/box_glide.py`, `sightcircuit/hud/box_presenter.py` |
| The test picture, `orientation_scene` | `sightcircuit/hud/box_scenes.py` |
| The bridge's copy of the geometry | `sightcircuit/hud/native.py`, `tools/hud_contract.hpp`, `tools/overlay_frame.hpp` |
| The check of who may show it, `layout_bound` | `sightcircuit/observed_frames.py`, `sightcircuit/runtime/scope.py` |
| The alignment targets and the solver | `sightcircuit/hud/synthetic_targets.py`, `sightcircuit/hud/alignment_solver.py` |

## The geometry

| Field | Value | Meaning |
| --- | --- | --- |
| `layout_id` | `head-fixed-box-panel-v1` | What it is fixed to, what it is, and its version |
| `width_px`, `height_px` | 512, 512 | The picture's size |
| `panel_width_m` | 0.9 | Metres wide, and as tall |
| `distance_m` | 0.75 | Metres ahead |
| `x_m`, `y_m` | 0, 0 | Centred in the view |
| `opacity` | 1.0 | The overlay's own. Transparency is set pixel by pixel |
| `max_boxes` | 5 | The most boxes drawn |
| `outline_px`, `casing_px` | 2, 1 | A bright line between two dark ones: 4 pixels together |
| `min_box_px` | 12 | The smallest box drawn |
| `name_font`, `name_font_sha256` | `sightcircuit-cell-5x9-v1` and its digest | The project's own font of 65 characters |
| `name_scale`, `name_pad_px` | 2, 3 | Panel pixels for each cell of a letter; the plate's margin |
| `name_max_px` | 190 | The widest name: 16 characters |
| `outline_rgb` | (130, 230, 70) | The bright line, green |
| `casing_rgb`, `plate_rgb` | (16, 16, 16) | The dark lines, and the plate behind a name |
| `name_rgb` | (235, 235, 235) | The name |

The colours and the font are the plain look's. Step `LIVE` has [the app's look](#the-apps-look).

**Other numbers need another name.** A changed panel is `-v2`, never a silent change of this one. A panel placed in the
room would be a new name too. `config_digest(BOX_PANEL_CONFIG)` covers every field, colours and font included.

A configuration checks itself when it is built, and nothing checks it again. Any fault is `box_panel_config_invalid`.
The limits:

- whole pixels, at most 512 a side (`MAX_SIDE`), and at least 416 × 80 with these name sizes, so that a name plate never
  has to cover its own box's outline;
- width 0.25 to 1.5 m, distance 0.5 to 3 m, x and y −1 to 1 m, opacity 0.2 to 1 (`BOX_PANEL_LIMITS`; a test keeps them
  equal to the bridge's `PANEL_LIMITS`);
- at most 16 boxes, and a smallest box with a transparent inside;
- this checkout's font, and no colour of (0, 0, 0), which is the transparent pixel's.

### Why these numbers

Each is a choice with a reason. None is a measurement.

- **512 × 512 pixels** is the largest square the bridge takes, and the camera's picture is square too (2464 × 2464).
- **0.9 m wide at 0.75 m** covers about 62 degrees. That is no calibration: the camera's field of view has not been
  measured, and the alignment does the matching. If the region is wider than the panel, the stretch goes above 1 and
  boxes near the region's edge are cut. The remedy is a `-v2`.
- **0.75 m ahead**, because the object is held within 1 m and a box at another distance is seen double. For an object at
  0.5 m, the angle between the eyes differs by 2.4 degrees from the box's. With the strip's 1.25 m it would differ by
  4.3. This is arithmetic with an assumed 0.063 m between the eyes, not an observation.
- **Readable names.** The panel has 7.45 pixels a degree at its centre, 8.3 on average. A capital is 14 pixels tall (1.9
  degrees), a small letter's body 10 (1.3 degrees). A box's outline is 4 pixels wide, about half a degree.
- **Five boxes** leave room for the object and a few neighbours.
- **Every pixel is fully transparent or fully opaque**, so it does not matter whether SteamVR reads transparency as
  straight or premultiplied. A box of step `LIVE` that comes or goes is [the exception](#sure-and-unsure-boxes).
- **No library draws a line or a letter**, so the picture does not depend on a library's version.
- **Each mark carries its own contrast**, for bright and dark rooms: about 12:1 for the bright line on its dark edges,
  about 16:1 for a name on its plate. A test asks for at least 7:1.

<a id="the-generated-header"></a>

### After a change of a number

Give the layout a new name, write the bridge's header again and rebuild every overlay bridge
([the commands](hud-development.md#change-a-value-that-python-and-the-bridge-share)). One-run records and checkpoint
manifests that hold another digest for a layout are refused: `scope_geometry_mismatch`,
`scope_manifest_layout_mismatch`.

The header, `tools/hud_contract.hpp`, holds every field (`kBoxPanel…`), so even a changed colour is a new digest and
needs a rebuild. The bridge itself uses only the name, the size, the placement and the digest. The strip's own digest
stays as it is.

**A run does not notice a bridge built from older numbers until its end.** At the start it compares only the layout's
name (`overlay_bridge_layout_mismatch`). The digest is compared at the end, where a difference leaves the cleanup
unconfirmed. The unit tests do compare the built bridge, and say "rebuild the bridge".

The refusal `contract_digest_mismatch` is something else: it is about the camera helper.

<a id="camera_boxes"></a>

## Choosing the boxes: `camera_boxes`

`camera_boxes(detections, mapping, config, *, threshold, alignment=NEUTRAL, limit=0)` returns a `BoxSelection`: the
boxes to draw, a count of every detection that got none, and the settings it was made with.

| Input | What it is | Refused as |
| --- | --- | --- |
| `detections` | At most 128, with their boxes in the box space, as `Mapping.result` returns them | `hud_detection_budget_exceeded` |
| `mapping` | The `region.Mapping` of the frame: the piece of the picture in use, its rotation, and the size of the box space | `box_mapping_invalid` |
| `config` | The geometry above | `box_panel_config_invalid` |
| `threshold` | The caller's, 0 to 1. The project uses 0.5 (`POC_THRESHOLD`) | `hud_threshold_invalid` |
| `alignment` | [The five numbers](#the-alignment) | `box_alignment_invalid` |
| `limit` | The most boxes to keep; 0 means `max_boxes`. The [gliding boxes](#how-the-apps-boxes-move) keep more than are drawn | `box_limit_invalid` |

The box space is the whole camera frame, scaled down to at most 960 pixels a side (`whole_frame_processing_pixels`).
Boxes, scores, `threshold` and the alignment's scales and offsets may be any real number, NumPy's included, but not a
`bool`. The numbers in `mapping` and `turn` must be plain `int`.

<a id="selection"></a>

### Which detections get a box

Each detection without a box is counted once, under the first reason that applies (`DROP_REASONS`):

| Reason | When |
| --- | --- |
| `invalid` | Not a `Detection`; a box that is not four finite numbers, is empty or leaves the box space; a score outside 0 to 1; a label that is not text |
| `below_threshold` | The score is under `threshold` |
| `unnamed` | Nothing printable is left of the name. ASCII letters, digits, space, `_` and `-` are kept, at most 20 characters |
| `outside_region` | The box's centre is outside the region |
| `off_panel` | The box's centre lands off the panel |
| `duplicate` | The same name and rectangle as a box before it. Two objects of one name are two boxes |
| `over_cap` | More boxes than `limit`, or than five (`max_boxes`) without one |

Boxes are ordered by score, highest first, then by name, then by rectangle. So the most confident stay, and a tie never
depends on the detector.

<a id="the-mapping"></a>

### Where a box lands

Four steps lead from the camera's picture to the panel. They use exact fractions and round once, at the end.
`panel_point(x, y, mapping, config, alignment)` gives one point unrounded, for tests and tools.

1. **Region.** This is the piece of the camera's picture in use. A box whose centre is outside it is dropped. Any other
   box is cut to it.
2. **Upright.** The region is turned clockwise by its rotation, so the panel shows it as the detector saw it. At 90 the
   point `(u, v)` goes to `(1 − v, u)`.
3. **Alignment.** First its own turn, then on each axis `0.5 + (p − 0.5) · scale + offset`, where `p` runs from 0 to 1
   across the upright region.
4. **Panel.** A box whose centre is off the panel is dropped. Any other box is cut to the panel and rounded to whole
   pixels, halves up. It stays at least one pixel wide and tall.

With the neutral alignment the region fills the panel exactly, whatever its shape or rotation. The plain look then
draws a box at the region's edge with that side open, like a box cut by the panel's edge. With another alignment the
region's edge can lie inside the panel, and a box cut there has a closed side.

An object that is mostly outside leaves no thin box at the edge, because the centre decides.

<a id="resolution"></a>

### How exact a box is

Boxes arrive in whole pixels of the box space. In a small region one such pixel covers several panel pixels. The table
is for a stretch of 1. A larger stretch makes both numbers larger.

| Region, share of the frame's side | One pixel of the box space, in panel pixels | Worst error of a box edge, in panel pixels |
| --- | --- | --- |
| The whole frame | 0.53 | 0.8 |
| Half | 1.07 | 1.0 |
| A quarter | 2.13 | 1.6 |
| 5 %, the smallest allowed | 10.6 | 5.8 |

An edge stays within 2 panel pixels, a quarter of a degree, while the region is at least 0.178 of the frame's side: 438
of the camera's 2464 pixels. A smaller region is allowed, but its boxes are coarser.

## The alignment

The alignment stretches and moves the region on the panel, so that a box sits on its object. It is five numbers, in the
order `--alignment` takes them:

| Number | What it does | Range | Refused as |
| --- | --- | --- | --- |
| `scale_x`, `scale_y` | Stretch across and up-down, about the panel's centre | 0.25 to 4 | `box_alignment_scale_invalid` |
| `offset_x`, `offset_y` | Move across and up-down, in panel widths and heights. Positive is right and down | −1 to 1 | `box_alignment_offset_invalid` |
| `turn` | A further clockwise turn, before the stretch | 0, 90, 180, 270 | `box_alignment_turn_invalid` |

`1,1,0,0,0` is neutral and changes nothing. `turn` is not `--rotation`, which turns the region of the camera's picture.

**The numbers are the project's own.** They may be saved and reported. They are never read or derived from the Arcturus
camera SDK's calibration; a test holds that the module imports nothing that has one.

**They belong to the region and the rotation they were judged in.** Another region needs other numbers. A box also sits
[off to the side](../live-capture.md#risks) when its object is nearer or farther than the one they were judged on.

So far they have been set by hand, for the region `0.19,0.33,0.83,0.97` turned 90 degrees
([E109](../evidence/e109.md), [E118](../evidence/e118.md), [E119](../evidence/e119.md) to
[E122](../evidence/e122.md)). The wearer judged the first three sets:

- `1,1,0,0,0`: the box overlapped the bottle but sat too high.
- `1,1,0,0.05,0` was right straight ahead. Toward the edges, boxes sat too near the centre.
- `1.1,1.1,0,0.055,0` was still on the object straight ahead, and right upward. At the sides, boxes went too far out.
- `1.05,1.1,0,0.055,0` was used in sessions 2 to 5. Where the boxes sat with it is not known: in session 2 the wearer
  was asked and did not answer, and the [box check](mirror.md#checking-the-apps-boxes) got only one picture in session
  4 ([E121](../evidence/e121.md)).

[What comes next](../live-capture.md#what-comes-next) has the numbers the next session starts with. Two other ways to
find them have been tested in the cloud only: [matching](#finding-the-alignment-by-matching), and the [box
check](../guides/box-check.md), which measures how far off the boxes are.

<a id="the-renderer"></a>

## Drawing the boxes: `draw_boxes`

`draw_boxes(boxes, config)` returns one picture: a read-only `uint8` array of 512 × 512 × 4, RGBA.
`layout(boxes, config)` returns the same decisions as rectangles, without drawing.

Each box is a `PanelBox`: a cleaned name, a score and a whole-pixel rectangle `x0, y0, x1, y1` in `box_panel_pixels`.
The low sides belong to the box, the high sides do not.

**No camera pixel can reach the panel through the renderer.** It takes no camera picture and imports only the contract,
the font and NumPy. A test holds this.

It never drops a box silently. Too many boxes are `box_panel_box_budget_exceeded`; a box that `panel_box_valid` rejects
is `box_panel_box_invalid`.

| Case | What is drawn |
| --- | --- |
| Outside outlines and name plates, also inside a box | Nothing: fully transparent |
| A box | A band of 4 pixels inwards from its rectangle: dark, bright, bright, dark |
| A side of the box on the panel's edge | Left open. The two sides next to it run to the edge, so the box reads as going on |
| A box that fills the panel | Its name alone |
| A box under 12 pixels on an axis | 12 pixels on that axis about its own centre, moved back inside the panel. Moving it opens no side |
| A name | Light on a dark plate, 24 pixels tall and 3 pixels wider than the name on each side |
| A name over 190 pixels | Cut to the longest part that fits, without a mark. Every COCO class name fits |
| Boxes that overlap | All outlines first, then all plates. In each pass the most confident box is on top |

A camera run draws plain names: "tv" for `mobilenet-ssd`'s `tvmonitor`, "dining table" for its `diningtable`. The
names of `yolox-nano` are plain already. The selection and every report keep the detector's names.

Six reference pictures have fixed SHA-256 digests in the tests, for each of the two looks. A change of the drawing has
to change them on purpose.

### Where a name plate goes

A plate never covers the outline of its own box. The places are tried in this order (`PLACEMENTS`):

1. `above` the box, from its left corner
2. `below` it, from its left corner
3. `above_right`: above, ending at the right corner
4. `below_right`: below, ending at the right corner
5. `right` of the box
6. `left` of the box
7. `inside` the box, in its upper left corner, where the name may be cut further

A place counts only if the whole plate fits on the panel. A plate moves along its box only as far as the panel's edge
requires.

The most confident box chooses first. Each box takes the first place that touches no other plate and no other box's
outline. Failing that, it takes the first that touches no other plate; failing that, the first possible one. One is
always possible.

So a single box always shows its whole outline. With several boxes, outlines can cross, and a plate can lie over the
transparent inside of another box. On a crowded panel a plate can also cover part of another outline or lie partly under
an earlier plate.

### The app's look

In step `LIVE` the boxes are drawn like [the app's window](../guides/camera-hud.md#the-apps-window): cyan or white
frames, and names in capitals. Every other step keeps the plain look above. The headset has shown this look since 24
December, first with open sides ([E119](../evidence/e119.md)) and then with all four ([E120](../evidence/e120.md)),
and white boxes too since 25 December ([E121](../evidence/e121.md)). The wearer was asked whether the names can be
read there and did not answer.

| Part | In the app's look |
| --- | --- |
| A line | Two pixels of cyan, (42, 240, 255), with a dark blue one, (6, 38, 56), on either side. Contrast 11.2:1. A box that is [not sure](#sure-and-unsure-boxes) is white, (222, 228, 234), with a dark grey, (34, 38, 44) |
| The upper right and lower left corner | Cut off at 45 degrees: 12 pixels, or a seventh of a small box's shorter side, and nothing under 3. The cut is brighter, and its light fades along both sides within 24 pixels |
| A side on the panel's edge | Closed, like any other (`layout(closed=True)`). Left open, it looked "cut off at the bottom" to the wearer ([E119](../evidence/e119.md)) |
| Boxes that overlap | The smaller one is in front and keeps its colour. The larger one's line is magenta, (255, 116, 223), where it runs through it. Contrast 7.4:1 |
| A name | In capitals, 13 pixels tall (1.7 degrees), with strokes of two pixels. A sure one is pale cyan, (176, 248, 255), an unsure one white. Contrast at least 7:1 |
| A name plate | Dark glass, 19 pixels tall (24 in the plain look) and as wide as the name plus 6 pixels each side |
| A name cut short | Only if there is no place where it can stand whole and clear of the names before it |
| Where a name stands | On the side of its box where it stood in the picture before, while it can stand there whole and clear of the names before it (`layout(stood=…)`). So a gliding box's name does not jump from side to side |

**Which box is in front depends on size, not on confidence**, because the confidence changes from one result to the
next. Of two gliding boxes of one size, the one that came up first is in front. Two of nearly one size keep their order:
each counts as large as before until it is more than a tenth larger or smaller than that.
A box inside another, clear of its line, crosses nothing, and both keep their colour.

**The cyan of a sure name must stay this pale.** Otherwise the [box check](mirror.md#checking-the-apps-boxes) would look
for boxes in the letters. It still can, if its pictures are so soft that they show our line at less than three quarters of
its strength.

**Nothing in this look is green, red or amber.** So a green view can only be the fault at which the wearer stops at
once. Red stays the colour of Stop, amber that of the warnings. A cyan box is [bluer](#sure-and-unsure-boxes) while it
comes or goes, so that it hardly ever looks green either.

The smallest box and the order of places for a name are as in the plain look. So is the transparency, except while a
box [comes or goes](#sure-and-unsure-boxes). The letters have other sizes, so a name can stand elsewhere. With gliding
boxes, the one that came up first chooses its place first. [The next section](#how-the-apps-boxes-move) says which
boxes are up.

**The look is not part of the geometry.** `BOX_PANEL_CONFIG` holds the plain look's colours, so no bridge is rebuilt for
this one. The checkpoint manifest binds it to a run, because it pins every module. Any other configuration is refused
(`box_panel_config_invalid`).

`look_of` in `sightcircuit/commands/camera_hud.py` chooses the look, and `CameraHudStage(box_look=…)` takes it. The
report says `plain` or `neon` in `config.box_look`, or null for the strip. A build from before #204 draws `LIVE` plain
too, and its report has no such field.

Five boxes, three of them overlapping, take about 1.4 ms to draw in a cloud container, against 0.4 ms in the plain look.

### How the app's boxes move

In step `LIVE` a result is not drawn as it comes. `Glide` (`sightcircuit/hud/box_glide.py`) follows the things from
result to result, and says for any moment which boxes to draw and where. `BoxPresenter`
(`sightcircuit/hud/box_presenter.py`) draws that on a thread of its own, up to 30 pictures a second while something
moves, comes, goes or changes its colour. `--pictures-per-second` changes that number. With 0 each result is drawn
once, as every other step does.

**Why.** In session 2 a box stood still until the next result came. At 8 results a second 171 of the 238 names that
came up were gone after one result or two. A stricter threshold of 0.6 did not help: 80 of 110 were gone as soon, and
the wearer saw no difference ([E119](../evidence/e119.md)).

**On the headset** the boxes glided for 100 seconds in session 3. Names came up 54 times there, one of them for less
than 0.3 seconds, and the wearer clicked "Smooth" for how the boxes moved ([E120](../evidence/e120.md)). After the
session they typed: "The gliding was better but it could also be a little more pronounced". So since #212 a box also
sets off and settles gently. After that the wearer typed: "Glide seems okay, but they do flicker and seem a little bit
jittery" ([E121](../evidence/e121.md)). Since #216 a box therefore rests while its thing does, and in session 5 the
wearer clicked that boxes on still things stood still ([E122](../evidence/e122.md)). In session 7 they tried `--glide`
0.5, 1 and 2, which the launch screen calls SNAPPY, SMOOTH and DREAMY: "Snappy was the best"
([E124](../evidence/e124.md)).

| Rule | How it works |
| --- | --- |
| A box comes up after more than one look | Each time a thing is found, that adds belief in its name: the more, the higher the score, and 1 at most. Between looks belief fades. The box comes up when one name reaches 1.4 with a score at the threshold or above |
| It stays through a few misses | As long as 0.3 of belief is left: through three misses at 8 results a second, two at 5. At the latest it goes at the first result whose picture was taken more than half a second after the last picture with its thing. With stand-ins the box was gone 0.6 to 0.7 seconds after that last picture |
| One thing, one box, one name | What is found where a thing already is, is that thing, whatever its name in that result. The name changes when another was found twice within about half a second and has 2.5 times the belief |
| Small corrections come a little at a time | A side that is off by about what the detector shakes by (1.5 pixels and 3 % of the box) moves three tenths of the way to its new place. One off by four and a half times as much, or more, moves 85 % of the way |
| A box rests while its thing does | If all its sides, evened out over some looks, are off by less than half of what the detector shakes by, the box does not move. So it can stand off its thing by that much: 2.6 pixels a side for a box of 120, 5.3 for one of 300. A thing that moves by itself slower than about 30 pixels a second is trailed by a few pixels more |
| Everything moves with the picture | How far the camera's picture moved since the last result says how far the head turned. Every box moves by it, also one that the detector missed. It then goes on, slower and slower, until the next result: a third of the speed is left 0.17 seconds after the picture was taken |
| Nothing jumps, and nothing darts | What a result changes is not drawn at once. A box goes to its new place as if a spring drew it: it sets off gently, settles gently, and takes its speed along from one result to the next |
| A picture is drawn only when it looks different | When a side of a box is 3 pixels or more from where it was drawn (a third of a degree), when its light has changed by an eighth, or when a name or a number is another. Otherwise the picture stays up, but not for long: when a result finds what is up 0.4 seconds old, counted from the camera picture, it is drawn whatever it changes ([why](#fewer-pictures)) |

So the score decides how soon a box comes up, at the usual threshold of 0.5 and at 8 results a second or fewer:

| Score at each look | The box comes up |
| --- | --- |
| 0.65 or more | At the second look |
| 0.6 | At the third |
| 0.55 | At the fifth |
| 0.52 or less | Not at all |

A thing that is called two names by turns takes longer, or never gets a box. A name that is found only once is never
shown.

How long a box takes to its new place:

| What happened | Fastest after | Half of the way | Nine tenths |
| --- | --- | --- | --- |
| The whole picture moved, or the thing has clearly moved | 0.05 s | 0.08 s | 0.2 s |
| The detector may only have shaken | 0.11 s | 0.19 s | 0.43 s |

What lies between the two takes a time between. `--glide` makes all these times so many times longer, for the runs of
one command: 0.25 to 4, and 1 unless given. The softer the boxes glide, the further they trail.

Some details:

- **How belief is counted.** A look adds nothing at a score 0.2 under the threshold, and 1 at 0.2 over it or more.
  Belief falls to a third in a quarter of a second. Between two results it falls for an eighth of a second at most, so
  a slow detector needs no more looks.
- **Weak detections keep a box up and bring none up.** So the detector's boxes are looked at from 0.2 under the
  threshold, but not under 0.05 unless the threshold is.
- **Who gets a box.** Of more than five things, those that have a box keep it. Of two that cover nearly the same place
  only one gets a box: the one that already has one, or, if that does not decide it, the one that came up first.
  Nearly the same place means an overlap of more than 75 % if both have a box, and of more than 55 % otherwise. A
  thing gives its box up when it has been found only under the threshold for a second and another has not.
- **The move of the picture** (`PictureShift`) is read by phase correlation of two grey copies of 128 × 128 pixels. A
  move slower than 25 pixels a second is not carried on. A move of 10 pixels or more does not count when the boxes
  found contradict it. With a turned alignment it is not read.
- **The one-second limit stands.** Every picture made from a camera frame has that frame's deadline, and no box is up
  longer than a second after its thing was last seen. If the detector stops, the panel goes down.
- **Of a camera picture two things are kept,** in memory alone: its grey copy until the next result, a clearing or the
  end, and for the last 64 pictures a number that stands for that copy (its hash), to count pictures that come again.
  Nothing of either is drawn, saved or sent.

[The stage's side of it](camera-hud.md#gliding-boxes-step-live) says how these pictures are sent and counted.

**Measured in the cloud,** with `mobilenet-ssd`, the app's default until #212, at 8 results a second and threshold
0.5:

- **The photographs** are the six public ones of the seed set, seen through a view that moves like a head, with noise
  added: 12 runs, 360 seconds.
- **The room** is made up, and so is the head that looks around in it: 4 runs, 81 seconds.
- **The delay** from picture to result is 165 ms for the way of session 2, like the delay there. For gliding it is 102
  ms, that of a stage that [looks at each frame when it
  arrives](camera-hud.md#each-frame-is-looked-at-when-it-arrives) (medians).

| | Drawn as in session 2 | Gliding |
| --- | --- | --- |
| Photographs: wrong names were up | 54 seconds; they came 156 times | 18 seconds; 15 times |
| The same at threshold 0.6 | 42 seconds; 123 times | Not measured |
| Photographs: right names were up | 402 seconds | 400 seconds |
| Room: times a name came up in a run | 48 to 100 | 7 to 17 |
| Room: how long a thing in view had its box | 44 to 62 % of the time | 58 to 80 % |
| Room: jumps of more than two pixels with the head at rest | 5.0 a second | 0.2 a second |
| Room: the same in the other three runs | 4.2 to 6.0 a second | 1.5 to 2.8 a second |
| Room: distance of a box from its thing in a head turn (median) | 46 to 55 pixels | 49 to 57 pixels |

The last three rows under "Gliding" were measured again for #212. Before it they were 0.5 a second, 1.8 to 3.8 a
second, and 45 to 52 pixels.

**What the gentler gliding changed.** This is worked out for 8 results a second that come 103 ms after their pictures:

| | Before #212 | Now | `--glide 2` |
| --- | --- | --- | --- |
| A box's speed in a steady turn of the head, against the turn's | From nearly 0 to 2.6 times, eight times a second | 0.7 to 1.2 times | 0.9 to 1.06 times |
| How far it trails such a turn | 99 ms | 128 ms | 207 ms |
| When it has settled after a quick turn | 0.24 s | 0.35 s | About 0.5 s |

At the end of a quick turn a box still goes past its thing, by some 30 pixels (3.5 degrees). A thing 60 pixels wide
that is moved by hand, by 60 pixels in 0.6 seconds, has its box 290 ms late, where it was 265. The box of a larger
thing can be up to 70 ms later than before.

**What it does not solve:**

- A name that the detector gives a thing in every picture stays up, right or wrong. In the photographs a giraffe,
  which `mobilenet-ssd` has no name for, was a "bird" for 59 seconds either way; the first row leaves that one out. In
  photographs of rooms wrong names came less than a quarter as often, and were up for as long as before. Against those
  a [better recognizer](detection.md#recognizers-compared-in-rooms-cloud-2026-12-24) helps, and since #212 the app has
  one.
- In a head turn a box still trails, by what the head did since the picture was taken. Against that there is a
  [panel that stands in the room](overlay.md#copies-in-room-2027-01-01), which has not run on the headset yet, and
  [one for each box](overlay.md#copies-by-box-2027-01-02), which has not either.
- A small thing that moves by itself about three quarters of its own width or more from one result to the next has no
  box while it does.

### Fewer pictures

With the pictures handed over as copies, the headset's display driver reported an error about once in 4,150 of them,
all in runs with more than 20 pictures a second ([E124](../evidence/e124.md)). If each picture carries the same small
risk, fewer pictures make errors rarer, and never impossible. Until item L48 every result was drawn, and a
picture between two results as soon as a side had moved by 2 pixels.

Worked out on a made-up room, looked at by `yolox-nano` 8 times a second, with `--glide 0.5`:

| | Before, pictures a second | Now | How far a box is from its place at any moment, 95 in 100 times |
| --- | --- | --- | --- |
| The head at rest | 9 | 4 | 2 pixels at most, 1 before |
| Looking around | 18 | 12 | 4 pixels, 3 before |
| A slow steady turn | 24 | 15 | 3 pixels, 2 before |

It has not been seen on the headset.

<a id="how-solid-a-box-is"></a>

### Sure and unsure boxes

In step `LIVE`, while the boxes glide, **a box is cyan when the recognizer is sure of its name, and white when it is
not.** Cyan means sure, not certain: on photographs 1 in 100 of `yolox-nano`'s cyan boxes had a wrong name, and 18 in
100 of its white ones ([the numbers](detection.md#what-a-score-is-worth)).

The owner chose the colours after session 3. There an unsure box was meant to look fainter instead, and the wearer saw
no difference ([E120](../evidence/e120.md)). In session 4 the wearer clicked "Yes", the two colours tell sure from
unsure ([E121](../evidence/e121.md)).

| Rule | How it works |
| --- | --- |
| The score decides, for each recognizer by two scores of its own | With `yolox-nano` a box is sure from 0.75 on and unsure under 0.6, with `mobilenet-ssd` from 0.95 on and under 0.8 (`sure_scores` in `sightcircuit/detection.py`). They were read from [how often boxes of each score were right](detection.md#what-a-score-is-worth) |
| Between the two, it stays what it was | A new box is unsure there. On photographs seen as by a moving head a box changed its colour about twice a minute |
| The score is evened out | What was before a look counts for a third after 0.8 seconds. A look that calls the thing something else counts as a score of nothing for the name shown. So a corrected name has to earn its cyan, for a second or two |
| The name has the colour too | Its letters, and the rim of its plate and the light on it. Only where a line runs through a smaller box is it magenta, whichever colour its box has |
| One colour melts into the other | In about a third of a second, by eight steps. Even so a box is one or the other: how sure it is within its colour is not shown |
| A box comes on, and fades before it goes | A new box begins at 40 % of its light and has all of it about a fifth of a second later. A box whose thing is missed fades from the third miss in a row on, at 8 results a second; at 4 or fewer it can go without. Before item L48 it did so one miss earlier, and a box that stayed up dimmed and lit up again, up to 26 times a minute in a made-up room. [The rules above](#how-the-apps-boxes-move) say when it goes. At any other time it is solid |
| Never green | In front of wood, cardboard or cream paint a half-clear cyan line looks pale green, the colour at which the wearer stops. So while a box comes or goes its cyan is bluer |
| One colour on request | With `--one-colour` every box is cyan and whole at once. So it is with `--pictures-per-second 0`. The other steps draw all their boxes green, in the plain look |

The report has the two scores in `config.box_sure`, how many of the boxes sent were sure in `boxes.boxes_sent_sure`,
and how often a box that was up changed its colour in `boxes.colour_changes`. All three are null where every box has
one colour.

### The strength of a match

The owner after session 7: "Maybe it'd be nice to see a number that showed how strong our recognition was"
([E124](../evidence/e124.md)). So in step `LIVE`, while the boxes glide, the number stands after the name: "CAT 87%".

| Rule | How it works |
| --- | --- |
| It is the score that the colour goes by | The detector's score for the name shown, evened out over the last looks, in per cent. 87% is no probability: [what a score is worth](detection.md#what-a-score-is-worth) was counted on photographs |
| It stands still while it is nearly right | The detector's score shakes from look to look. A new number comes when the score is 7 or more away from the one shown, and not sooner than a second after the last, or 0.35 seconds when it is 20 or more away. Worked out on a made-up room, a box changes its number every two to three seconds, and a match that gets much weaker has its number after one to two |
| A new name or a new colour brings its own number | At that moment the number is the score, so the number never belongs to the name before. That of a new name is low at first, because the looks before it said something else, and it climbs: for a thing then found at 0.9 in every look 34, 55, 76 and 86 % within two seconds |
| Never 100% | The most is 99% |
| The name comes first | Where name and number have no place together, the name stands without its number, and only where it has no place either does it lose letters. A neighbour's number can still be in its way, but seldom is. Of the names that the recognizers know only "baseball glove" is too long for a number |
| Names alone on request | With `--no-strength`. So it is with `--pictures-per-second 0`, and in every other step |

A new number is drawn with the result that brings it, and that makes a few pictures more: in a made-up room 4.4 a second
in place of 3.9 with the head at rest, and 12.4 in place of 12.0 when looking around. `config.box_strength` in the
report says whether numbers were drawn.

**How green a half-clear line still looks** was tried on 182 photographs of rooms, with a line that is 40 % opaque.
Without the blue it would have looked plainly green in 14 places of 100. Now it does in 2, in front of things of a
strong yellow.

**Not known: how the headset shows a half-clear pixel.** Only a box that comes or goes has any. The picture's colours
are not multiplied by their opacity beforehand. OpenVR's documentation says that an overlay is read that way unless a
flag says otherwise, and the bridge sets no such flag. If the headset reads it the other way, such a box is lighter
for that moment, and no greener.

## The report block

`boxes_report(selection, config)` describes one frame, with exactly the keys of `BOX_REPORT_KEYS`. It holds counts and
settings, never a name, a score, a box or a pixel.

| Keys | What they say |
| --- | --- |
| `layout_id`, `config_sha256`, `panel_px`, `max_boxes` | The geometry |
| `box_coordinate_space`, `source_coordinate_space` | `box_panel_pixels` and `whole_frame_processing_pixels` |
| `source_space_px`, `region_crop_native_xyxy`, `region_rotation` | The size of the box space, and the region as taken from the camera's picture |
| `alignment`, `alignment_neutral`, `threshold` | The settings used |
| `detections`, `boxes_shown`, `boxes_dropped`, `dropped` | The counts. `dropped` has one for each reason |

A selection that does not add up is `box_selection_invalid`. A configuration other than the selection's own is
`box_selection_config_changed`.

In [the stage's report](camera-hud-report.md) this is the block `boxes`: the settings of the first counted result, and
the counts of all of them summed. There `boxes_shown` is called `boxes_selected`, because a box can be selected and
then not sent. `results_counted`, `results_sent` and `boxes_sent` stand beside it, and so do `boxes_sent_sure` and
`colour_changes` ([sure and unsure boxes](#sure-and-unsure-boxes)). A detection the stage drops before the mapping
counts as `invalid`. None of these counts says that a person saw a box.

<a id="the-bridge-and-the-panel-item-b3"></a>

## The bridge and the panel

`--fixed-hud --layout head-fixed-box-panel-v1` makes the bridge show the panel; `--fixed-hud` alone is the strip. The
layout is chosen at launch and never changes in a run.

The bridge places the panel once, from the numbers compiled in. No packet can move it, but where it [stands in the
room](overlay.md#copies-in-room-2027-01-01) the bridge puts it there anew with every picture. It takes pictures of exactly
512 × 512 and hands their bytes to SteamVR unchanged, [as copies unless asked
otherwise](overlay.md#shared-pictures-work-order-item-l42-2026-12-25). Where [each box has a panel of its
own](overlay.md#copies-by-box-2027-01-02) the packets are others: they move the boxes, and carry a picture for each box
that needs one. The [overlay reference](overlay.md#the-two-layouts) has the rest, which is the same for both layouts:
packets, expiry, refusals and report lines.

No line and no report holds a pixel, a count of drawn pixels or a digest of a picture. `config_digest` is a digest of
the geometry's fields.

### Who may show it

**The panel is shown only under a [one-run record](one-run-record.md) that names it**, by its name
and its digest (`hud_config_id`, `hud_config_sha256`). A record for the strip never admits the panel, nor the other way
round. `FIXED_LAYOUTS` lists what the bridge can show; standing in that list permits nothing.

**The bridge program itself has no such check.** Typed in a shell on the headset,
`sightcircuit-overlay-bridge --fixed-hud --layout head-fixed-box-panel-v1` shows whatever pictures it is given. So every
launch of the bridge on the headset happens inside an approved step.
[The guide](../guides/camera-hud.md#the-operators-rebuild) has the rules for building it there.

In this repository's Python the check stands in one place, `observed_frames.fixed_hud_output_permitted`. It compares the
layout of the client, `ObservedFrameClient(layout=BOX_PANEL_CONFIG)`, three times. The scope (`RunScope`) is the object
that reads the record for one run.

| When | What is compared | The record |
| --- | --- | --- |
| Before the record is read | The client's layout and the one the scope was asked for. They must be the same object; a copy is another layout | Unspent |
| While the record is checked | The scope's layout and the record's name and digest (`scope_layout_mismatch`) | Unspent |
| After the record has verified, each time the client asks | The client's layout and the record's | Spent |

A difference in any of them is refused as `fixed_hud_layout_not_approved`, everything else as
`fixed_hud_output_not_approved`. Around that check:

- What is launched is what was judged: the client reads its layout once and builds the command line from that value.
- The bridge's `ready` line must repeat the layout's name. A picture of another size is refused before it is queued
  (`observed_frame_not_layout_size`). The cleanup counts as confirmed only if the bridge's report names the layout.
- For a camera run the stage also compares the region, the rotation, the alignment and the need for the presence watch.

<a id="bytes-per-update"></a>
<a id="the-megabyte-measured-in-the-cloud"></a>

### One megabyte per update

One picture is 512 × 512 × 4 = 1,048,576 bytes (`update_bytes`): the largest there can be, and 6.4 times the strip's.
With its header and prefix it is 1,048,620 bytes on the pipe, or 5.2 MB a second at five updates. (A packet for [a panel
for each box](overlay.md#copies-by-box-2027-01-02) could carry five of them, 5,243,120 bytes; in the made-up room
it carried 13,000 in the mean.)

**On the headset**, one run with gliding boxes made 2,458 updates in 100 seconds, and none was refused. SteamVR's
compositor used 1.4 MB more memory after it than before, its server the same ([E120](../evidence/e120.md)). In session
2 it took about a millisecond from the write of a picture to the answer that it is up ([E119](../evidence/e119.md)).
The cost in processor time and heat has not been measured. In session 4 a run made 10,050 updates in 7 min 54 s, none
refused. Free memory fell by 0.9 GB in it, and SteamVR's compositor was killed at its end, neither shown to be the
updates' doing ([E121](../evidence/e121.md)). The kernel's display errors seem to go with the number of pictures sent as
copies, about one for 4,150 ([E124](../evidence/e124.md)). How SteamVR takes such a rate for half an hour [is not
known](../live-capture.md#risks).

**In a cloud container**, writing one update took 1.5 ms, and `frame_presented` followed 1.6 ms after the start of the
write (medians). The stand-in for SteamVR copies nothing, so this is only the bridge's own share.

- **Deadlines hold as with the strip.** The bridge looks at them whenever bytes arrive, and at least every 20 ms.
- **Nothing can be hidden during an upload**, because it blocks the bridge's only thread. The bridge reads the deadlines
  again afterwards. A picture that is too late by then is [taken down at once](overlay.md#expiry). Until that moment it
  can be seen, if the picture before it was still up. A watchdog of 5 seconds ends an upload that does not return.
- **A hide request waits** for the picture written before it. The bridge's own deadline, not the request, limits how
  long an old picture stays.
- **The pipe keeps its default size.** A larger one saved half a millisecond in 200, and it could not hold a whole
  update either.

<a id="row-direction-and-alpha"></a>

### Which way up, and transparency

**Both are settled on the headset** ([E108](../evidence/e108.md)). The panel is the right way up and not mirrored: row
0 of the picture is at the top, column 0 at the left. The room is visible where nothing is drawn, so transparency
works pixel by pixel. The names are readable. How it shows a pixel that is only half clear [is not
known](#sure-and-unsure-boxes).

The test picture is `orientation_scene`: five boxes named by where they are drawn, `top left`, `top right`,
`bottom left`, `bottom right` and `centre`. **The largest box, wider than tall, is the picture's top left.** Any flip or
quarter turn breaks one half of that rule. `camera_hud --synthetic-boxes` shows this picture, under a record that names
the panel. The session's click must name each showing.

<a id="finding-the-alignment-by-matching-item-b4"></a>

## Finding the alignment by matching

The alignment can be measured instead of judged by eye. The panel shows five boxes, one after another. The wearer holds
a bottle inside each, and the camera records where the bottle is. This is step B4, and the
[steps page](../guides/camera-hud-steps.md#the-alignment-targets-by-window-b4) has the procedure. It has been tested in
the cloud only: no report from the headset has been solved yet.

1. `camera_hud --synthetic-targets` shows the boxes. They come from no camera.
2. `camera_guide --script targets` runs beside it and records the bottle.
3. `camera_hud --solve-alignment` reads the two reports. It works offline and writes nothing but its own report. The
   headset window shows a result of its own at the end, but the numbers to use come from this command, because its
   report names both files.

The five places, as fractions of the panel, are `centre` (0.5, 0.5), `left` (0.25, 0.5), `right` (0.75, 0.5), `up` (0.5,
0.25) and `down` (0.5, 0.75). Each box is 7/64 by 20/64 of the panel (`TARGET_SIZE`): about the bottle's size at 0.59 m.

### How it is computed

1. **Frames.** A camera frame counts for a target if it shows the bottle and was taken while that target was up. The
   first 1.5 s, for the arm to move, and the last 0.25 s are left out (`SETTLE_SECONDS`, `END_SECONDS`).
2. **Places.** Each target gives the median of the bottle's centre, turned by `--rotation` into the upright picture.
3. **Lines.** Each axis gives one straight line by least squares: panel position = `a + b · u`, with `u` the upright
   position.
4. **Numbers.** For a region from `g0` to `g1` on an axis of the upright picture, `scale = b · (g1 − g0)` and
   `offset = a − 0.5 + b · g0 + scale / 2`. The turn is 0.

The panel's *footprint* is the part of the camera's picture that it covers: from where the line gives 0 to where it
gives 1. With the footprint as the region, the alignment is neutral.

### What the solution holds

Give the solver the `--region` and `--rotation` that the camera run will use. Without `--rotation` it takes 0. The exit
code is 0 for `solved` and `rehearsal_solved`, and 1 for `refused`.

| Field | What it says |
| --- | --- |
| `status`, `refusals` | `solved`, `rehearsal_solved` or `refused`, and [why](#when-it-refuses) |
| `given` | The alignment for `--region`. [This is the one](../guides/camera-hud-steps.md#which-solution-stages-l-d4) for the first camera boxes |
| `clipped` | The alignment for the footprint cut to the frame. It shows where the panel lies in the camera's picture |
| `footprint` | The footprint as a region, and whether it lies inside the frame |
| `for_scope_record`, `not_for_scope_record` | True only for `solved`. The second can give the reason: `refused`, or `validation_reports` for a rehearsal |
| `landing_estimate`, `caution` | [How far to trust it](#how-far-to-trust-a-solution) |
| `staging` | For `solved` only: the same in one line, "usable, to be checked by first boxes: …" |
| `targets`, `fit`, `checks` | Frames, medians, spreads and residuals of each target; the lines; the two checks of the places |
| `segments_skipped`, `display_notes` | What was missing in the display run |
| `inputs` | Both files by SHA-256 and size |

**A one-run record does not prove that its alignment came from a solve.** Only the procedure and the owner's approval
tie the two together.

### How far to trust a solution

**A solved alignment is not proven right.** With three places on each axis, an end target held too far out looks exactly
like a wider footprint, and its residual stays small. The first camera boxes are the check.

In seeded cloud runs the solver refused this many in 100:

| How the bottle was held | Refused |
| --- | --- |
| Every target within 0.03 of the panel | About 3 at frame noise up to 0.004 of the picture, about 8 at 0.012. About half if the footprint is much smaller than the frame |
| A middle target 0.10 off | About 96 |
| An end target 0.10 inward | About 85 |
| An end target 0.10 outward | 54 to 61 |

The 0.03 (`SLACK`) is an assumption about how well a person fits a bottle to a box. The first run on the headset has to
check it.

`landing_estimate` says how far beside its object a box may land, as a fraction of the panel; times 90 gives
centimetres. It has two values for each axis: `span` between the outer targets, and `edge` for the whole panel.

| Estimate | Assumes | Usual `span` | Usual `edge` |
| --- | --- | --- | --- |
| `expected_if_held_well` | Every target was held within 0.03. A model's 95th percentile, no guarantee | 0.03 | 0.06 |
| `worst_if_one_target_held_off` | One target was off by up to 0.139 (`FREE_TARGET_LIMIT`), the others within 0.03. Rounded up | 0.097 to 0.191, median 0.142 | 0.172 to 0.322, median 0.242 |

Neither value refuses a solve, except a worst case without any limit. If the worst `span` is larger than the bottle on
the panel (0.0994 across, 0.3125 up-down), `caution` says `worst_case_<axis>_over_bottle_size`. On x that is usual.

### When it refuses

| Refusal | What it means |
| --- | --- |
| `target_<name>_too_few_frames` | Fewer than 5 frames count for this target (`MIN_FRAMES`) |
| `target_<name>_spread_too_large` | The bottle was not held still: its median deviation is over 0.05 of the picture (`MAX_SPREAD`) |
| `targets_<axis>_not_evenly_spaced` | The middle place is more than 0.0396 of the panel off the midpoint of the ends (`SPACING_BOUND`) |
| `middle_targets_<axis>_disagree` | The three middle places differ by more than 0.075 (`MIDDLE_BOUND`) |
| `rotation_looks_a_quarter_turn_off`, `rotation_looks_a_half_turn_off` | `--rotation` does not fit the matches |
| `fit_<axis>_degenerate`, `fit_<axis>_mirrored` | The places hardly differ (under 0.02 of the picture), or run backwards |
| `worst_case_<axis>_unbounded` | The matches are too loose to limit the error |
| `clipped_region_too_small` | The footprint inside the frame is under 5 % of a side |
| `clipped_alignment_outside_limits`, `given_alignment_outside_limits` | The numbers leave [the alignment's ranges](#the-alignment) |
| `reports_not_from_one_boot` | The two reports' clocks differ by more than 2 s |
| `display_report_status_not_usable` | The display run was `cancelled` or ended with `error`: the wearer may have stopped holding the bottle early |
| `recognition_report_not_recognized` | The camera run did not end as `recognized` |
| `display_report_validation_only`, `recognition_report_validation_only` | A validation run's report. `--accept-validation-reports` allows it, for tests and rehearsals only |

The other names mean that a file is not what the two commands write. They begin with `display_report_` or
`recognition_report_`:

- either: `unreadable`, `not_a_file`, `too_large` (over 1 MiB for the display's report, 16 MiB for the camera's),
  `not_json`, `not_an_object`, `kind_invalid`, `validation_only_invalid`, `anchor_invalid`
- the display's only: `segments_invalid`, `too_many_segments`, `segment_invalid`, `segments_out_of_order`,
  `segment_not_the_plan`, `segment_box_not_the_targets`, `segment_time_invalid`
- the camera's only: `not_targets`, `frames_invalid`, `frame_invalid`

**A display run need not be complete.** A segment is one target's time on the panel. The solver uses every segment that
misses at most one planned update and keeps the planned pace (`segment_intact` has the limits). `segments_skipped` names
the others that reached the panel: `updates_missing`, `span_off_cadence` or `overlaps_previous`. `display_notes` can
hold `display_not_complete`, `stops_not_within_bound` and `display_stopped_early`.

**A display run ended by Stop or a signal cannot be solved**, because `camera_hud` reports it as `cancelled`.

<a id="cloud-checks-and-what-is-unproven"></a>

## What is checked, and what is open

These tests run in the cloud and in CI, without a headset:

| Tests | What they hold |
| --- | --- |
| `tests/test_hud_box_panel.py` | The geometry, the font, the drawing and its digests |
| `tests/test_box_neon.py` | The app's look: its rules, sizes, contrasts, colours and digests |
| `tests/test_box_glide.py`, `tests/test_box_presenter.py` | How the app's boxes come, move and go, which of them are sure, and the thread that draws them |
| `tests/test_hud_camera_boxes.py` | The alignment, the mapping, the choice of boxes, the report block |
| `tests/test_box_panel_bridge.py` | The real bridge with the panel on a stand-in for SteamVR, the client, the permission, the test picture. It also runs the strip's whole suite on the panel |
| `tests/test_camera_hud_stage_panel.py` | The camera stage with the panel |
| `tests/test_scope_record.py` | What a one-run record binds |
| `tests/test_synthetic_targets.py` | The targets and the solver, its numbers fed back through `camera_boxes` |

The headset has settled [which way up the panel is](#which-way-up-and-transparency) and that an update [takes about a
millisecond](#one-megabyte-per-update). Still open there:

- a final alignment, and matching with targets;
- whether the names in the app's look can be read;
- how to hand over the pictures so that the boxes neither flicker, as with copies, nor stay behind, as with shared and
  Vulkan pictures ([E123](../evidence/e123.md), [E124](../evidence/e124.md));
- how SteamVR takes up to 30 updates a second for 10 minutes or more;
- how the headset shows [a half-clear pixel](#sure-and-unsure-boxes), which a box has only while it comes or goes;
- whether 0.75 m is comfortable;
- whether 62 degrees are enough. The wearer missed the bottom line of boxes that reach the panel's lower edge
  ([E118](../evidence/e118.md), [E119](../evidence/e119.md)). Since then the app closes them, but what lies below the
  panel still gets no box;
- the cost in processor time and heat;
- [a displayed run of 10 minutes or more](../live-capture.md#risks);
- whether SteamVR's scaling darkens the border of a mark;
- whether the camera sees the panel itself (row G8).
