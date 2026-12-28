# Box panel: contract, renderer, `camera_boxes` and the bridge's layout

Work-order items B1, B2 and B3 of
[lane B](../live-capture.md#lane-b-the-box-panel): the cloud-side pieces of
the head-fixed box panel (Level 1 of the
[box display scope change](../live-capture.md#box-display-scope-change-adopted-2026-11-24)).
A box and a name are drawn around each recognised object on a transparent
panel fixed in front of the head.

**Status: checked in the cloud; shown on the Frame since 2026-11-28, in
attended sessions ([E108](../evidence/e108.md) to [E123](../evidence/e123.md)),
not accepted.** These are a contract, a pure renderer, a pure mapping and,
since item B3, a second fixed layout of the bridge's `--fixed-hud` mode, tested
on generated boxes against a fake runtime. Since the first part of item B5 a
one-run scope record can name the panel, and the one permission site admits a
client with the panel if and only if such a record verifies. Since its second
part `CameraHudStage` draws the panel and `camera_hud --camera --layout
head-fixed-box-panel-v1` names it ([two
layouts](camera-hud.md#two-layouts-and-a-region-of-view-items-b5-and-l17)).
Every gate is closed: without a record that verifies, its callers can show it
only to the fake runtime of the tests and to the validation bridge, which
displays nothing. That is a property of the repository's callers and of the
procedure, not of the bridge binary, which takes the layout from whoever
launches it ([who may show it](#who-may-show-it)). The wearer's alignment step
is B4 ([finding the alignment](#finding-the-alignment-by-matching-item-b4)).
Nothing here opens a gate or reads calibration data. The strip
(`fixed-edge-hud-v1`, [row selection](hud-runtime.md#row-selection)) is
unchanged, byte for byte, and stays the names-only fallback.

| Piece | Where |
| --- | --- |
| Geometry `head-fixed-box-panel-v1` (`BoxPanelConfig`, `BOX_PANEL_CONFIG`), `PanelBox`, `panel_box_valid`, `select_boxes` | `sightcircuit/hud/contract.py` |
| The name font: hand-drawn glyph bitmaps for the 65 characters a label can hold | `sightcircuit/hud/box_font.py` |
| Renderer `draw_boxes(boxes, config)` and its geometry `layout(boxes, config)` | `sightcircuit/hud/box_render.py` |
| The same boxes in the app window's look, `draw_neon_boxes(boxes, config)`, for step `LIVE` ([the app's look](#the-apps-look)) | `sightcircuit/hud/box_neon.py` |
| What of them is up at any moment and where, and the thread that draws it ([how they move](#how-the-apps-boxes-move)) | `sightcircuit/hud/box_glide.py`, `sightcircuit/hud/box_presenter.py` |
| `Alignment`, `camera_boxes`, `panel_point`, `boxes_report` | `sightcircuit/hud/boxes.py` |
| The bridge's fixed layouts (`FIXED_LAYOUTS`, `fixed_layout`), and the header's copy of the panel | `sightcircuit/hud/contract.py`, `sightcircuit/hud/native.py`, `tools/hud_contract.hpp`, `tools/overlay_frame.hpp` |
| The client's `layout`, and the comparison of it with the layout a scope record binds (`layout_bound`, inside the one permission site) | `sightcircuit/observed_frames.py`, `sightcircuit/runtime/scope.py` |
| `orientation_scene`: five boxes named by where they are drawn | `sightcircuit/hud/box_scenes.py` |
| Tests | `tests/test_hud_box_panel.py`, `tests/test_box_neon.py`, `tests/test_box_glide.py`, `tests/test_box_presenter.py`, `tests/test_hud_camera_boxes.py`, `tests/test_box_panel_bridge.py` |

## The geometry

`head-fixed-box-panel-v1` is named in the style of `fixed-edge-hud-v1`: what
it is fixed to (the head, which is Level 1's claim and its limit), what it is
(a box panel) and a version, so a Level 2 panel placed in the room is a new
name and not a silent change of this one. `config_digest(BOX_PANEL_CONFIG)`
pins every field below, drawing style, colours and the font's glyphs
included.

A configuration checks itself when it is built (`box_panel_config_invalid`),
so the selector and the renderer rely on one rule and neither re-checks:
whole positive sizes within the bridge's `MAX_SIDE`; the placement within
`BOX_PANEL_LIMITS`, the contract's copy of the bridge's panel limits (a test
keeps it equal to `overlay.PANEL_LIMITS`); at most 16 boxes; a smallest box
with a transparent inside; the font this checkout holds; colours that are
never the transparent pixel's; and a panel large enough that a name plate
can always avoid its own box (at least 416 × 80 with these name sizes).

| Field | Value | Meaning |
| --- | --- | --- |
| `width_px`, `height_px` | 512 × 512 | the panel image |
| `panel_width_m`, `distance_m`, `x_m`, `y_m` | 0.9, 0.75, 0, 0 | head-fixed placement: centred in the view, 0.75 m ahead, 0.9 m wide and (square) as tall |
| `opacity` | 1.0 | the overlay's own alpha; transparency is per pixel |
| `max_boxes` | 5 | the cap |
| `outline_px`, `casing_px` | 2, 1 | a bright core between two dark lines: a 4-pixel band |
| `min_box_px` | 12 | the smallest box drawn |
| `name_font`, `name_font_sha256` | `sightcircuit-cell-5x9-v1` and the digest of its glyphs | the project's own bitmap font |
| `name_scale`, `name_pad_px`, `name_max_px` | 2, 3, 190 | panel pixels per glyph cell, the plate's padding, the widest name (16 characters) |
| `outline_rgb`, `casing_rgb`, `plate_rgb`, `name_rgb` | (130, 230, 70), (16, 16, 16), (16, 16, 16), (235, 235, 235) | colours, as R, G, B |

### Why these numbers

None of them is a measurement. Each is a cloud choice with its reason, to be
looked at on the Frame in the retargeted displayed steps.

- **512 × 512 pixels.** The largest square the pipe protocol takes today:
  `MAX_SIDE` is 512, so no limit of the bridge has to move. Square because
  the camera image is square (2464 × 2464) and every scan window is a square
  fraction of it; a region of another shape still fills the panel, since the
  mapping scales each axis by itself.
- **0.9 m wide at 0.75 m: about 62° across.** The camera's field of view is
  not measured, so the panel's angular size cannot be derived from it and is
  not a calibration: the wearer's [alignment](#the-alignment) scales and
  moves the region inside the panel. The panel only has to be large enough to
  hold the region of view where the wearer looks and small enough to keep
  names readable. 2·atan(0.45 / 0.75) is 61.9°, the middle of the view. If
  L-D1b's region turns out wider than that, the alignment's scale goes above
  1 and boxes near the region's edge are cut at the panel's edge; the
  remedy is a `-v2` with other numbers, not a change to this one.
- **Pixels per degree and names.** 512 pixels over 61.9° is 8.3 pixels per
  degree on average and 7.45 at the centre, where a flat panel has the
  fewest. A glyph cell is 5 × 9 at 2 panel pixels per cell: capitals and
  digits are 14 pixels tall, 1.9° at the centre; a small letter's body is
  10 pixels, 1.3°; one stroke is 2 pixels, 0.27°. The outline band is 4
  pixels: about half a degree. A larger panel in degrees or a smaller one in
  pixels would push small letters towards one degree and under; a much
  smaller panel in degrees would not cover a useful region.
- **0.75 m ahead, not the strip's 1.25 m.** The panel is drawn for both
  eyes at its own distance, and the acceptance object is held within 1 m. A
  box drawn at 1.25 m around a bottle at 0.5 m differs from it in vergence
  by about 4.3° (0.063 m between the eyes × (1/0.5 − 1/1.25) m⁻¹), which is
  seen double; at 0.75 m the difference is 2.4° for an object at 0.5 m and
  1.2° at 1 m. This is arithmetic with an assumed eye separation, not an
  observation. Width and distance lie inside the bridge's existing panel
  limits (`PANEL_LIMITS`).
- **Five boxes.** The panel sits where the wearer looks
  ([risks](../live-capture.md#box-display-scope-change-adopted-2026-11-24)),
  the acceptance is about one object, and a wrong label is more visible as a
  box than as a name in a strip. Five leaves room for the object and a few
  neighbours and bounds the drawing.
- **Binary alpha and the project's own font.** A pixel is `(0, 0, 0, 0)` or
  has alpha 255; nothing is anti-aliased. Then the image means the same
  whether a compositor reads its alpha as straight or premultiplied (which
  is unverified on the Frame). Every drawn pixel is filled by the renderer
  itself: rectangles, and names from glyph bitmaps drawn by hand for this
  project (`box_font`; no font file and no third-party glyph data). No
  library draws a line or a letter, so the image does not depend on a
  rasteriser's version. (The first draft drew names with OpenCV's Hershey
  font, and OpenCV 4.12 and 4.13 rasterise it differently; review caught the
  digests failing on the Frame's Python 3.14 set.) The font is fixed-cell
  and coarse on purpose: 2-pixel strokes survive the headset's resampling
  better than 1-pixel ones. (This is the plain look. Step `LIVE` smooths its
  letters and slants by their colours, never by clearing an edge:
  [the app's look](#the-apps-look).)
- **Colours over a bright or a dark room.** No single colour contrasts with
  every background, so each mark carries its own contrast: the outline is a
  bright core between two dark lines, and the name is light on a dark plate.
  Core against casing is about 12:1 and name against plate about 16:1 (WCAG
  contrast ratio; a test requires at least 7:1). Over a white wall the dark
  casing is the visible edge, over a dark room the bright core is. The green
  is the strip's arrow colour. (These are the plain look's colours; step
  `LIVE` draws [the app's look](#the-apps-look).)

### Bytes per update

One update is 512 × 512 × 4 = **1,048,576 bytes** (`update_bytes`), 6.4 times
the strip's 163,840 and exactly the largest frame the packet format carries
(`kMaxSide` × `kMaxSide` × 4), so the packet format and its limits did not
move. With the 12-byte packet header and the 32-byte observed-frame prefix
one update is 1,048,620 bytes on the pipe; at 5 updates a second that is
5.2 MB/s against the strip's 0.8 MB/s. What that costs on a cloud host is
measured [below](#the-megabyte-measured-in-the-cloud); what it costs on the
Frame is unknown.

### The generated header

Since item B3 `tools/hud_contract.hpp` carries the panel:
`sightcircuit/hud/native.py` emits every field of `BOX_PANEL_CONFIG` as
`kBoxPanel*` and its digest as `kBoxPanelConfigDigest`, in the change that
made the bridge use them. The bridge reads the name, the size, the placement
and the digest; the drawing fields are carried so that `kContractDigest`
pins the whole record. `kContractDigest` therefore changed (from
`70663bdc…6c98` to `8192f645…0531`), and **every bridge has to be rebuilt**:
a bridge built before B3 reports the old digest and rejects `--layout`. The
strip's block of the header, `kHudConfigDigest` (`82f3f630…f392`) and the
strip's four tile digests are what they were; `tests/test_hud_box_panel.py`
and `tests/test_box_panel_bridge.py` hold both sides.

## The renderer

`draw_boxes(boxes, config)` returns a read-only `uint8` array of shape
(512, 512, 4), RGBA. Its input is at most `max_boxes` `PanelBox` values (a
sanitised name, a score, an integer rectangle `x0, y0, x1, y1` in
`box_panel_pixels` with the lower bounds inclusive and the upper exclusive)
and the configuration. It takes no frame and no image, and a test pins that
the module imports only the contract, the font and NumPy: no camera pixel can
reach the panel through it, and no text rasteriser is involved. More boxes
than the cap, or a box that `panel_box_valid` refuses, is a `ValueError`; the
renderer never drops silently. `layout(boxes, config)` returns the same
decisions as integer rectangles without drawing (each box's rectangle, open
sides, outline strips, the name as drawn, the plate and its placement); the
tests sweep it.

| Case | What is drawn |
| --- | --- |
| Not part of an outline or a name plate | fully transparent, RGB 0. The inside of a box is transparent |
| A box | a 4-pixel band inwards from its rectangle: dark, two bright, dark |
| A side of the box that lies on the panel's edge | nothing: the side is left open and its two neighbours run out to the edge, so a box cut there reads as continuing. Only the box's own side counts: a tiny box moved inwards (next row) keeps all its sides, also where it then touches the edge. A box that fills the panel has no side left and is its name alone |
| A box under 12 pixels wide or tall | 12 pixels on that axis about its own centre (an odd pixel goes right or down), moved back inside the panel when it would leave it |
| A name | light on a dark plate 24 pixels tall and as wide as the name plus 3 pixels each side |
| A name wider than 190 pixels (16 characters) | cut to its longest prefix that fits, without a trailing space and without a mark. Every COCO class name fits whole (the longest have 14 characters, 166 pixels) |
| Boxes that overlap | every outline is drawn before any plate, and within each pass the first box (the most confident, by `select_boxes`) is drawn last: it is on top, and no outline is drawn over a name |

### Where a name plate goes

A plate never covers any part of its own box's outline. The places are tried
in this order (`PLACEMENTS`):

1. `above`: on top of the box, from its upper left corner;
2. `below`: under the box, from its lower left corner;
3. `above_right`, 4. `below_right`: the same, ending at the box's right
   corners;
5. `right`, 6. `left`: beside the box, from its top;
7. `inside`: in the box's upper left corner, within the outline's band, the
   name cut further if the inside is narrower than the name.

A plate above or below is moved along the box only as far as the panel's
edge requires, and one beside it likewise. A place is possible when the
plate lies whole on the panel. Boxes are placed in their order, the most
important first, and each takes the first possible place that touches
neither a plate already placed nor the outline of any other box; failing
that, the first that touches no plate already placed; failing that, the first
possible. At least one place is always possible: a box too tall for a plate
above or below and too wide for one beside it has an inside that holds one
(the configuration's size rule guarantees it).

So a lone box always shows its whole outline, and at least 40 bright core
pixels of it (the smallest box in a corner of the panel, with two sides
open). Tests check this for every place offered to more than 80,000 small
boxes near the edges, corners and middle of the panel, for every position on
a small panel, and as pixels for a sample.

What can still collide: the outlines of two boxes cross where the boxes
overlap (the earlier box is on top); a plate may lie over the transparent
inside of another box; and when every place of a later box is taken, its
plate covers part of another box's outline or lies partly under an earlier
plate. With five boxes and seven places that needs a crowded panel.

Six reference scenes (empty, one box, boxes on the edges, tiny boxes, a
full panel with a long name, and all 65 characters) have pinned SHA-256
digests of their RGBA bytes. One digest per scene holds on both locked sets:
Python 3.12 with NumPy 2.2.6 and Python 3.14 with NumPy 2.3.2 (OpenCV is not
used). All are synthetic: names and rectangles written in the test.

### The app's look

Work-order item L35, on the owner's words of 2026-12-23, "Can the boxes them
selves have some of this theme" and, shown whole frames and corners alone, "I
think full frames, otherwise it gets confusing when the overlap, maybe on
overlapping linel goes magenta when they do?": `draw_neon_boxes(boxes, config)`
(`sightcircuit/hud/box_neon.py`) draws the same boxes as light in the look of
[the app's window](camera-hud.md#the-apps-window). Step `LIVE` alone shows it,
on the panel: `CameraHudStage(box_look="neon")`, chosen by
`commands/camera_hud.py`'s `look_of` and stated in the report as
`config.box_look`. Every other step draws the plain boxes, as before, and
the default is plain.

The look is not in `BOX_PANEL_CONFIG`. The configuration's drawing fields
describe the plain look; the generated header carries them, so another
colour there would be another contract digest and a rebuilt bridge, and the
other steps would show another picture. What binds the look to a run is the
checkpoint manifest, which pins every module of the package. The look's line
and letters are made for this one panel, and any other configuration is
refused (`box_panel_config_invalid`).

What is the same: the input, the panel and the smallest box, and its
transparency (alpha 0 or 255) but for the moment in which a gliding box
[comes or goes](#sure-and-unsure-boxes). Names lie over every outline, and the
first name is whole. One rule,
`layout`, finds the places of the names of both looks; `Lettering` tells it
their sizes, so that a name can stand elsewhere than in the plain look. What
differs:

| Part | In the app's look |
| --- | --- |
| A line | two pixels of the window's cyan, (42, 240, 255), in a dark blue casing, (6, 38, 56), one pixel on either hand; contrast 11.2:1. It has this width along every side |
| Upper right and lower left corner | cut off at 45 degrees, as the window's panel and buttons are: 12 pixels, or a seventh of a small box's shorter side, and nothing under 3. The light gathers there: the slanted piece is a pixel wider than the sides, with a pale thread in its middle, and its light fades along both sides within 24 pixels |
| Upper left and lower right corner | square and plain; so is every corner of a tiny box |
| A side on the panel's edge | closed, like any other (`layout(closed=True)`). The plain look leaves it open, since the thing may go on beyond it; in the headset that looked like a box "cut off at the bottom", with "no bottom uh, boundary" (the owner, [E119](../evidence/e119.md)) |
| Boxes that overlap | the smaller one stands in front: its frame stays whole in its own colour, and the larger one's line is magenta, (255, 116, 223) in a dark violet casing, contrast 7.4:1, where it runs through it. So each frame can be followed around, and a magenta line inside a frame is not its own. A box inside another, clear of its edge and corners, crosses nothing, and both keep their own colours. Of two as large the more confident is in front. The plain look puts the more confident box on top; here the sizes decide, because the confidence changes from one result to the next and the colours would change with it. Two boxes of nearly the same size can still change places |
| A name | in capitals, in the window's tube letters: 13 pixels tall (1.7° at the centre; the plain look's small letters are 10, its capitals 14), strokes of two pixels, in a pale cyan, (176, 248, 255), with cyan light around them |
| A plate | dark glass, 19 pixels tall (24 in the plain look) and as wide as the name plus 6 pixels each side, with a thin rim. It touches its box's line and takes a little of its light there; its upper right and lower left corner are cut where they stand clear of the box. Inside its box it keeps off the slanted corners too. A name's contrast is at least 7:1 on the brightest glass beside its letters |
| A name cut short | only when it can stand whole nowhere clear of the names before it; the plain look cuts a name inside its box sooner than it lays a whole one over another box's line |
| Where a name stands | on the side of its box where it stood in the picture before, while it can stand there whole and clear of the names before it (`layout(stood=…)`). Chosen anew for each picture, a gliding box's name would change sides about once in two seconds on the bench below; kept, one name did so once in 81 seconds |
| Colours | the window's cyan and magenta, and white for a box that [is not sure](#sure-and-unsure-boxes). Nothing drawn is greener than it is blue, and nothing is red or amber: a green view can then only be the fault at which the wearer stops at once, and red and amber stay Stop's and the warnings' |

It covers about as much of the panel as the plain look (5.8 % against 6.5 %
in the made-up room it was designed in, five boxes) and takes three to
four times as long to draw (1.4 ms against 0.4 ms for five boxes, three of them
overlapping, in a cloud container). A
letter is worked out once, in whole numbers: each pixel is looked at in 25
places, and what is counted there mixes its colour, so the picture is the same
on every machine and no library draws anything. `CameraHudStage.prime` draws
every letter before the run, so that no name's first box waits for its own.
Six reference scenes are pinned by their digests here too.

The look was seen in the headset on 2026-12-24, first with sides still open
([E119](../evidence/e119.md)) and then with all four and gliding
([E120](../evidence/e120.md)); how its names read there was asked and not
answered.

### Sure and unsure boxes

Work-order item L40. The owner on 2026-12-24 asked "Can the opacity of the box
indicate the strength of the match 100 percent opacity doesn't equal 100 per
certainty" (item L39, #209), "saw no difference" in the headset
([E120](../evidence/e120.md)), asked "Maybe sure vs unsure can be a color
instead of opacity?" and, shown violet, yellow and white for the unsure ones,
clicked "White". In step `LIVE`, while boxes glide:

| Rule | How |
| --- | --- |
| Two colours | a sure box is cyan, an unsure one white, (222, 228, 234): its line, and on its name's plate the letters, the rim and the light. On a small box the name is most of what one sees; so the letters of a sure one are a pale cyan now, where they were nearly white, and no stronger, or the [box check](mirror.md#checking-the-apps-boxes) would look for lines in them (it can where its pictures are so soft that they show our line at less than three quarters of its strength). Where a line runs through a smaller box it is magenta, whichever it is |
| By the score, each recognizer's own | from the higher of two scores on a box is sure, under the lower one it is not, and in between it stays what it was, a new one unsure: 0.6 and 0.75 for `yolox-nano`, 0.8 and 0.95 for `mobilenet-ssd`, read from [how often boxes of each score were right](detection.md#what-a-score-is-worth) |
| Evened out | the score is that of the name shown, over some looks: what was before a look counts for a third after 0.8 s, and a look that calls the thing something else counts as a score of nothing. A corrected name has to earn its cyan, for a second or two. On [the moving photographs of rooms](detection.md#recognizers-compared-in-rooms-cloud-2026-12-24) a box changes its colour about twice a minute |
| One goes over into the other | in about a third of a second, by eight steps between white and cyan, none of them greener than it is blue. A box is one or the other all the same: how sure it is within its colour is not drawn (the owner, 2026-12-24: "Is the color transition binary?") |
| What the colours are worth | on those photographs, with the app's own code: of `yolox-nano`'s cyan boxes 1 in 100 had a wrong name, of its white ones 18; of all wrong names 91 in 100 were white, of the right ones 37. Of `mobilenet-ssd`'s cyan ones 11 in 100, of its white ones 30. Cyan means sure, not certain |
| Coming and going | a new box begins at 40 % of its light and has all of it about a fifth of a second later. One whose thing is not found again fades from the second missed look on (at 8 a second), and is gone when [its rules](#how-the-apps-boxes-move) take it away |
| Never green | wood, cardboard and cream paint have more green than blue in them, and a half-clear cyan line before them is seen as a pale green, the colour at which the wearer stops. So while a box comes or goes its cyan is bluer. On 182 photographs of rooms a line 40 % opaque would have looked plainly green in 14 places of 100, and now does in 2, before things of a strong yellow |
| One colour on request | `--one-colour` draws every box in cyan, and whole at once; so does `--pictures-per-second 0`. The other steps draw all of theirs in the plain look's one colour, green |
| In the report | `config.box_sure` has the two scores, `boxes.boxes_sent_sure` how many of the `boxes_sent` were sure, and `boxes.colour_changes` how often a box that was up changed; null where every box has one colour. The first version's report could not say how solid the boxes had been, so what the wearer had before them when they saw no difference is not known |

**Not known: how the headset shows a half-clear pixel**, which is now only what
a box is while it comes or goes. The picture's colours are not multiplied by
their alpha beforehand, which is what OpenVR's documentation says an overlay
without the flag for it is read as. If the Frame's compositor reads it the
other way, such a box is lighter for that moment, and no more green (a test
holds both ways against warm walls).

### How the app's boxes move

Work-order item L36, on the owner's words of 2026-12-24 in the headset: "I
think we need to tighten the detection threshold a little bit. There's a lot
of false detects. Also, I'd like to make the boxes move a little bit
smoother. They seem jittery right now. Could they flow from one position to
the next?" The reports of that session show what they saw: a box stood where
the last result had it until the next one came, and at 8 results a second
names came up 238 times in 100 seconds, 171 of them for one result or two
([E119](../evidence/e119.md)). A stricter threshold (0.6) made "No difference"
to them, and in its report 80 of 110 were as short. After session 3, the first
with gliding boxes ([E120](../evidence/e120.md)), the owner clicked "Smooth",
and then: "The gliding was better but it could also be a little more
pronounced" (item L40).

In step `LIVE` a result is therefore not drawn as it comes. `Glide`
(`sightcircuit/hud/box_glide.py`) follows the things from result to result and
says, for any moment, which boxes to draw and where; `BoxPresenter`
(`sightcircuit/hud/box_presenter.py`) draws that on a thread of its own, up to
30 pictures a second while something moves (`--pictures-per-second`; 0 draws
each result once, as every other step does).

| Rule | How |
| --- | --- |
| A box comes up once the detector has been sure enough of its thing's name, and never for one look alone | every sighting adds belief in the name it gives, from nothing at 0.2 under the threshold to one, the most it can, at 0.2 over it (or at a score of 1). Belief fades to a third in a quarter of a second, between two results for an eighth of a second at most. A thing comes up when a sighting at the threshold or above brings one name of its to 1.4. So at threshold 0.5 and 8 results a second or fewer, a thing found under one name with 0.65 or more each time is up at its second look, one with 0.6 at the third, with 0.55 at the fifth, and one with 0.52 or less not at all; one that is called two names by turns takes longer, or never comes up; nor does a name that is found once and not again, wherever it is found |
| It stays through three missed results | what is up stays while at least 0.3 of belief in its name is left: through three results that miss it at 8 a second, two at 5; and it is gone at the first result whose picture was taken more than half a second after the last one its thing was seen in. For this the detector's boxes are looked at from 0.2 under the threshold (not under 0.05, unless the threshold is): weak ones keep a box up and bring none up |
| One thing, one box, one name | a box found where a thing is, is that thing, whatever its name in that result; the name changes when another was found twice within about half a second (1.2 of belief) and has 2.5 times the belief of the one shown. Of two things that cover nearly the same, and of more than the five that are drawn, those that have a box keep it, unless they have been found only under the threshold for a second and another has not. Nearly the same is an overlap of 75 % for two that both have a box, and of 55 % for one that has none yet, so that a shake of the detector's between the two changes nothing |
| Small corrections are taken a little at a time | a side that is off by about what the detector shakes by (1.5 pixels and 3 % of the box) is moved by three tenths of it; one four and a half times as far off, or more, by 85 %. A box whose sides are all, evened out over some looks, off by less than half of what the detector shakes by is not moved at all (item L42), so it can stand off its thing by as much: 2.6 pixels a side for a box of 120, 5.3 for one of 300. On the cloud's bench, without any movement of the picture, the box of a thing that stands still, found with an error of 1 pixel and 1 % of its size, moved by about 0.5 to 1 pixel a second so, and by 3 to 7 before, the larger the more. A thing that moves by itself faster than about 30 pixels a second is followed as before; a slower one is trailed by a few pixels more |
| Everything goes with the picture | how far the camera's picture moved since the result before (`PictureShift`: phase correlation of two grey copies of 128 × 128 pixels) says how far the head turned. Every box is moved by it, those the detector missed too, and goes on, at the picture's speed at first and slower and slower until the next result: a third of the speed is left 0.17 s after the picture was taken. A picture that moved slower than 25 pixels a second is not followed so. A movement of 10 pixels or more does not count when the boxes found contradict it. With a quarter turn in the alignment the movement is not read. Until item L42 a picture that stood still was read as creeping by up to a fifth of a panel pixel at each result, always the same way, because OpenCV changes the picture it is given; it is given a copy now |
| Nothing jumps and nothing darts | what a result changes is a way the box still has to go, and it goes as if a spring drew it. It sets off gently and settles gently. Where the whole picture moved, or this thing by itself so far that nearly all of the correction is taken, it is fastest after 0.05 s, half of the way is done after 0.08 s and nine tenths after 0.2 s; where the detector may only have shaken, after 0.11, 0.19 and 0.43 s; in between, in between. A result that comes before that changes neither its place nor its speed at once. `--glide` makes all of these times so many times longer (0.25 to 4) |

Until item L40 a box set off at its highest speed and had two thirds of the
way behind it after 0.03 s in a turn of the head and after 0.08 s otherwise.
So in a steady turn of the head it all but stood still before each result and
went at 2.6 times the turn's speed after it, eight times a second. Now it goes
at 0.7 to 1.2 times that speed all the time, and trails the turn by 128 ms
where it was 99. When a quick turn ends, it goes past its thing by as much as
before, some 30 pixels (3.5 degrees), and has settled 0.35 s after the turn
instead of 0.24. With `--glide 2` it keeps to 0.9 to 1.06 times the turn's
speed, trails it by 207 ms and settles after half a second. A thing 60 pixels
wide that is moved by hand, 60 pixels in 0.6 s, has its box 290 ms late where
it was 265; a larger one, whose shaking is taken to be larger, up to 70 ms
later than before. (Worked out for results that come 103 ms after their
pictures, 8 a second.)

What stays as it was: a picture's deadline is one second after its camera
frame, and no box is up longer than that after its own thing was last seen;
between two results the same frame's deadline stands, so a detector that stops
takes the panel down as before. A box whose thing is no longer found goes, on the
clock, 0.6 to 0.7 s after the last camera picture that had it (at 8 and at 5
results a second, on the stand-ins). Every picture is packed, sent, acknowledged and
counted like a result's, with an identity of its own ([the
stage](camera-hud.md#gliding-boxes-step-live)). Of the camera's picture only the
grey copy is kept, in memory, until the next result, a clearing or the end;
nothing of it is drawn, saved or sent.

Two benches in the cloud, both with the app's real detector at 8 results a
second and threshold 0.5. *The room*: a made-up room, while a made-up head looks
around and turns, sways, or rests (four runs, 81 seconds). *The photographs*:
the six public ones of the seed set, seen through a view that moves and zooms
as a head would, with noise added (twelve runs, 360 seconds). Session 2's way is
drawn with a delay like session 2's (165 ms from picture to result, p50),
gliding with the new pace's (102 ms):

| | Session 2's way | Gliding |
| --- | --- | --- |
| The photographs: wrong names up, seconds; how often they came | 54.1; 156 | 18.3; 15 |
| the same at threshold 0.6 | 41.6; 123 | not measured |
| the right names up, seconds | 401.8 | 400.4 |
| The room: how often a name came up, run by run | 100, 98, 48, 71 | 16, 17, 7, 11 |
| how much of the time a thing in view had its box, run by run | 44, 44, 60, 62 % | 58, 58, 65, 80 % |
| how often a second a box moved by more than two pixels within a sixtieth of a second: the run with the head at rest; the other three | 5.0; 4.2 to 6.0 | 0.2; 1.5 to 2.8 (until item L40 0.5; 1.8 to 3.8) |
| how far a box is from its thing in a head turn (the middle value), pixels | 46 to 55 | 49 to 57 (until item L40 45 to 52) |

Three things this does not solve. A name the detector gives a thing in every
picture stays, right or wrong: in the photographs a giraffe, which it has no name
for, was a "bird" for 59 seconds either way, and the first row leaves that one
out; and on photographs of rooms wrong names came less than a quarter as often but
were up for as long as before ([a better recognizer](detection.md#recognizers-compared-in-rooms-cloud-2026-12-24)
is for those). A box is drawn where its thing was
when the camera looked, which in a head turn is behind by what the head did in the
meantime. And a small thing that by itself moves about three quarters of its own
width or more from one result to the next is not known for the same thing, and has
no box while it does. Cloud numbers. In the headset the wearer found the first version's movement smooth ([E120](../evidence/e120.md)); this one is unseen there.

## `camera_boxes`

`camera_boxes(detections, mapping, config, *, threshold, alignment=NEUTRAL, limit=0)`
in `sightcircuit/hud/boxes.py` stands beside
[`camera_rows`](hud-runtime.md#row-selection) and returns a `BoxSelection`:
the `PanelBox` values for the renderer and a count of every detection that
got no box.

- `detections` are `Detection` values whose boxes are in
  `whole_frame_processing_pixels`, the one box space of the
  [region of view](../guides/camera-recognize.md#a-region-of-view) (item L14): what `Mapping.result`
  returns.
- `mapping` is the `region.Mapping` the frame was prepared with. It carries
  the region in use as the native crop actually taken, the rotation, and the
  size of the box space, so the region's rectangle is exact and not a
  rounded copy. The boxes themselves are not exact: see
  [resolution](#resolution).
- `threshold` is the caller's, as for `camera_rows` (`POC_THRESHOLD`, 0.5).
- At most 128 detections are accepted per frame.
- Numbers: any real number is taken, NumPy scalars of every width included,
  converted once to a plain `int` or `float`; a `bool` is not a number. This
  is the one place the two selectors differ: `camera_rows` takes `int`,
  `float` and their subclasses, so to it `np.float64` and `True` are numbers
  and `np.float32` and `np.int64` are not. No detector in the checkout emits
  either today.

The selection carries what it was made with: the configuration's digest, the
mapping's space, crop and rotation, the threshold and the alignment.

### The alignment

`Alignment(scale_x=1.0, scale_y=1.0, offset_x=0.0, offset_y=0.0, turn=0)` is
five numbers, frozen and checked when built:

| Number | Does | Range |
| --- | --- | --- |
| `scale_x`, `scale_y` | stretch the picture about the panel's centre, one axis each | 0.25 to 4 |
| `offset_x`, `offset_y` | move it, in panel widths and heights, positive right and down | −1 to 1 |
| `turn` | a further clockwise quarter turn about the centre, before the scale | 0, 90, 180 or 270 |

`+offset_y` increases the row index of the panel image. The bridge hands
row 0 to the overlay call first; whether the Frame displays row 0 at the top
is unproven ([row direction and alpha](#row-direction-and-alpha)).

`Alignment()` is neutral. The numbers are the project's own: the wearer sets
them in item B4, and they are format metadata that may be saved and reported
(the owner's answer 6 of 2026-11-24). They are not the SDK's calibration and
are never derived from it; the module reads no calibration value and a test
pins that it imports nothing that holds one.

### Finding the alignment by matching (item B4)

The owner's decision of 2026-11-28 ("Yes go with B"): the numbers are found
by matching, not by nudging a live box. `camera_hud --synthetic-targets`
(`sightcircuit/hud/synthetic_targets.py`) shows one plain target at a time,
drawn by `draw_boxes` and derived from no camera, at the panel fractions
`(0.5, 0.5)`, `(0.25, 0.5)`, `(0.75, 0.5)`, `(0.5, 0.25)` and `(0.5, 0.75)`
(`centre`, `left`, `right`, `up`, `down`), each `TARGET_SIZE` = 7/64 by
20/64 of the panel, the bottle's own size at 0.59 m; `camera_guide --script targets` records the bottle held
inside each one; `camera_hud --solve-alignment`
(`sightcircuit/hud/alignment_solver.py`) joins the two reports on the host
monotonic clock and fits, per axis, panel position as a straight line
`a + b · u` of upright camera position `u` (the bottle's whole-frame centre
turned by the rotation, `boxes.turned`). For a region whose upright
rectangle spans `[g0, g1]` on an axis, step 3 above gives the numbers
directly: `scale = b · (g1 − g0)` and `offset = a − 0.5 + b · g0 + scale / 2`,
turn 0. Where `a + b · u` is 0 and 1 is the panel's footprint: as a region,
its alignment is neutral. The procedure, the constants and the refusals are
in the [camera HUD guide](../guides/camera-hud.md#the-alignment-targets-step-b4-nothing-camera-derived-displayed);
`tests/test_synthetic_targets.py` feeds the solved numbers back through
`camera_boxes` and checks that each bottle's box lands on its target, at
rotations 0, 90 and 270.

What five matches cannot show: with three places per axis, an end target held
outward looks exactly like a wider footprint, and no check on five matches
refuses it reliably. The solver therefore reports two landing estimates and
gates on neither: `expected_if_held_well`, a model's 95th percentile when
every target was held within the assumed precision (0.03), and
`worst_if_one_target_held_off`, the largest landing error of any camera
mapping consistent with the matches when one target may have been held off
by up to its width plus that precision (0.139) and the other four within it
(`worst_landing`), each within the targets' span and over the whole panel.
A solve that passes the consistency checks is for a scope record; a worst
case larger than the bottle's size on the panel (0.0994, 0.3125) is a
`caution`. The first displayed boxes (L-D4, L-D5) are the check of the
alignment.

### The mapping

Exact rational arithmetic (`fractions.Fraction`), rounded once at the end.
`panel_point(x, y, mapping, config, alignment)` is the unrounded map of one
point, for tests and for item B4.

1. **Region.** The region's rectangle in the box space is the native crop
   times `space / native_size`. A box whose centre is outside it is dropped
   (`outside_region`); a kept box is cut to it.
2. **Upright.** A point becomes fractions `(u, v)` of that rectangle and is
   turned clockwise by the mapping's rotation, in `region.Mapping`'s
   convention: at 90 the pixel `(x, y)` of a `w` × `h` image goes to
   `(h − y, x)`, so `(u, v)` goes to `(1 − v, u)`. The panel therefore shows
   the region as the detector saw it.
3. **Alignment.** The alignment's turn, then on each axis
   `0.5 + (p − 0.5) · scale + offset`.
4. **Panel.** Fractions times the panel's size. A box whose centre is off
   the panel is dropped (`off_panel`); a kept box is cut to the panel,
   rounded to whole pixels with halves up, and kept at least one pixel wide
   and tall.

With the neutral alignment the region's rectangle lands exactly on the
panel's rectangle, for every frame size, region and rotation. A box on the
region's edge therefore lies on the panel's edge, and the plain look draws it
with that side open, as it does a box cut by the panel: in both cases the
object may continue where the picture ends. Step `LIVE` closes it ([the app's
look](#the-apps-look)).

The two drop rules are one rule used twice: a box is kept by its centre and
then cut. So a sliver of an object that is mostly out of the region or off
the panel is not shown as a small box at the edge.

### Resolution

A detection's box reaches `camera_boxes` as whole pixels of the box space:
`Mapping.to_frame` rounds it there, before this module. One frame pixel is
`512 · native / (crop · space)` panel pixels on an axis:

| Region, as a share of the frame's side | One frame pixel in panel pixels | Worst error of a box edge |
| --- | --- | --- |
| whole frame | 0.53 | 0.8 |
| half (the centre half) | 1.07 | 1.0 |
| a quarter | 2.13 | 1.6 |
| 5%, the smallest region allowed | 10.6 | 5.8 |

The worst error is half a frame pixel plus the half panel pixel of the final
rounding. A box edge stays within 2 panel pixels (a quarter of a degree)
while the region is at least 512 / (3 · 960) = 0.178 of the frame's side:
171 box-space pixels, 438 of the Frame's 2464. Below that the panel is
finer than the boxes it is given; a finer box space is a change to item
L14, not to this mapping.

### Selection

In this order, each detection counted under exactly one reason
(`DROP_REASONS`) when it gets no box:

| Reason | Rule |
| --- | --- |
| `invalid` | not a `Detection`, a box that is not four finite numbers, empty or outside the box space, a score that is not a number from 0 to 1, a label that is not text |
| `below_threshold` | score under `threshold` |
| `unnamed` | `row_label` leaves nothing printable: the vocabulary handling of `camera_rows` (ASCII letters, digits, space, `_` and `-`, at most 20 characters) |
| `outside_region`, `off_panel` | the mapping's two rules |
| `duplicate` | the same name and panel rectangle as a box ordered before it. Two objects of one name are two boxes |
| `over_cap` | beyond `limit`, or `max_boxes` without one |

The order is descending score, then name, then rectangle
(`contract.select_boxes`), so the cap keeps the most confident boxes and a
tie never depends on the detector's order.

### The report block

`boxes_report(selection, config)` returns the counts-only block for one
frame, with exactly the keys of `BOX_REPORT_KEYS`. The region, the threshold
and the alignment are the selection's own, the ones `camera_boxes` used, so a
caller cannot report other settings than were applied; a configuration other
than the one the selection was made for is refused
(`box_selection_config_changed`).

| Keys | Kind |
| --- | --- |
| `layout_id`, `config_sha256`, `panel_px`, `max_boxes` | the geometry, as format metadata |
| `box_coordinate_space` (`box_panel_pixels`), `source_coordinate_space` (`whole_frame_processing_pixels`), `source_space_px`, `region_crop_native_xyxy`, `region_rotation` | the two spaces and the region |
| `alignment` (the five numbers), `alignment_neutral`, `threshold` | the settings |
| `detections`, `boxes_shown`, `boxes_dropped`, `dropped` (a count per reason) | counts |

It holds no label, score, box or pixel. The camera stage's `check_report`
accepts it as a block, and since item B5 it is the `boxes` block of
`CameraHudStage`'s report on the panel: per processed frame,
`region.prepare(frame, region)`, the detector, `mapping.result(result)`,
`camera_boxes(...)`, `draw_boxes(selection.boxes, config)`, and for the
report `boxes_report(selection, config)`: the metadata from the first
counted result and the four counts summed over all of them, with
`results_counted`. In the stage's block `boxes_shown` is named
`boxes_selected` (a result can be selected and drawn and then not sent),
beside `results_sent` and `boxes_sent`, and since item L40 `boxes_sent_sure` and
`colour_changes` ([sure and unsure boxes](#sure-and-unsure-boxes)).

## The bridge and the panel (item B3)

The bridge's real-output mode has two fixed layouts, chosen at launch and
never afterwards: `--fixed-hud` alone is the strip, exactly as before, and
`--fixed-hud --layout head-fixed-box-panel-v1` is the panel
([overlay reference](overlay.md#fixed-layouts-work-order-item-b3-2026-11-24)).
With the panel named, the bridge:

| What | How |
| --- | --- |
| Places the overlay | once, at connect, from the contract: 0.9 m wide, 0.75 m ahead, centred on the head (`x`, `y` zero), overlay opacity 1.0. No packet can move it; a settings packet ends the run |
| Takes frames | observed frames (opcode 6) of exactly 512 × 512. Any other size ends the run with `fixed_hud_frame_size`, and the strip's own 320 × 128 with `frame_for_other_layout`, before anything is uploaded |
| Presents pixels | the frame's bytes go to the overlay unchanged ([shared, or as a copy](overlay.md#shared-pictures-work-order-item-l42-2026-12-25)), four bytes a pixel, in the order `draw_boxes(...).tobytes()` wrote them: row 0 first, each pixel R, G, B, A. The bridge does not convert, premultiply or flip them, and the overlay's own opacity is 1.0, so transparency is the image's alpha alone |
| Expires, acknowledges, hides | by the strip's code: the deadline rule, the hide at the deadline, `frame_presented` and `frame_refused`, the visibility requests, the final hide and the watchdogs do not read the layout. The stream loop and the lifecycle unit do not contain the word (a test pins it) |
| Reports | the `fixed_hud` block with the strip's fourteen keys and the panel's values: `config_id`, `config_digest`, `width`, `height`, the placement as applied (`panel_width_m`, `distance_m`, `x_m`, `y_m`, `opacity`) and the three refusals. Numbers, booleans and two closed names. The `ready` line carries `layout_id` |

`--validate-stdin --layout head-fixed-box-panel-v1` applies the same size
rule without a runtime and reports a `validation_layout` block (name,
digest, size; no placement, since validation places nothing).

**No digest of a panel image is reported.** The strip's reports carry no
digest of a displayed tile either: `config_digest` is the digest of the
geometry's fields (sizes, placement, colours, the font's glyphs), which are
this repository's own values and say nothing about any frame. The panel's
equivalent is the same kind of value, `config_digest(BOX_PANEL_CONFIG)`. The
bridge's lines for a frame hold its identity, its times and whether it was
presented; no line or report holds a pixel, a count of drawn pixels or a
hash of an image.

### Who may show it

`ObservedFrameClient(layout=BOX_PANEL_CONFIG)` launches the bridge with the
layout, requires the `ready` line to repeat it, refuses any frame that is
not 512 × 512 × 4 bytes before queueing it (`observed_frame_not_layout_size`)
and confirms cleanup only when the bridge's own report names the layout. A
client without `layout` is the strip's client, unchanged.

Real output with a layout is admitted if and only if a
[one-run scope record](camera-hud.md#the-one-run-scope-record) that verifies
names that layout (work-order item B5, 2026-11-25). A record binds the
layout by id and by the digest of its fields (`hud_config_id`,
`hud_config_sha256`), and the one site that permits real output,
`observed_frames.fixed_hud_output_permitted`, compares them with the layout
the client is about to launch. A record for the strip never admits the
panel, and a record for the panel never admits the strip. There is no list
of layouts allowed real output: the contract's `FIXED_LAYOUTS` says what the
bridge can show, a record says what one run may, and the site compares the
two (`layout_bound`). The stopgap of item B3, a second list beside the
record that admitted the strip alone (`layout_output_permitted`,
`REAL_OUTPUT_LAYOUT_IDS`), is removed.

The comparison is made three times, in this order, and the order is chosen
so that a difference costs no record wherever it can be seen without one:

| When | What is compared | A difference |
| --- | --- | --- |
| Before the record is read (the site's preconditions) | the client's layout value with the layout the run's scope was asked for: the contract's own object, by identity, so a copy or an edited copy is another layout | refused, the record unread and unspent |
| When the scope reads the record (its step 3, before the clock, the revision, the manifest and the ledger) | the scope's layout with the record's id and digest | refused as `scope_layout_mismatch`, the record unspent |
| After the scope's answer, each time the client asks (the check and the start) | the record the scope now holds with the client's layout, id and digest | refused; by then the record is spent, as any record is once it verified |

In all three the client is refused under the name
`fixed_hud_layout_not_approved`, through the `LIVE_HUD_OUTPUT` gate's one
`require` call; every other refusal of the site keeps the name
`fixed_hud_output_not_approved`. A record that verified in full is spent
whatever happens next, and a refused or failed run gives its scope back, as
before ([which refusals spend the record](camera-hud.md#the-one-run-scope-record)).

The manifest binds the layout as well: since its schema version 4 it records
each fixed layout's digest, and the scope refuses a manifest whose digest
for the record's layout is not the record's
(`scope_manifest_layout_mismatch`) before it verifies the rest.

The layout launched is the layout judged. `start` reads the client's
layout once, hands that value to the permission site
(`require_real_output`) and builds the command line from the same value with
`launch_arguments`, a plain function. No method or property of the client
lies between the two, and the start does not go through `check_start`, so a
subclass that answers "the strip" when asked, that would put another layout
on the command line, that replaces `check_start`, or whose layout changes
from one read to the next changes nothing; a test tries each.

So, **through this repository's Python**, the panel reaches a runtime only
under a scope record that names it. The tests do exactly that on the fake
`vrclient.so`, with a record written in a temporary checkout and no
permission patched; the validation bridge needs no record and displays
nothing. `CameraHudStage` draws the panel when it is built with it, and
its camera site refuses a scope whose layout, region, rotation, alignment
or presence-watch requirement is not the stage's own
([the two sites](camera-hud.md#the-one-run-scope-record)).

**The bridge binary itself has no gate for the layout, and never had one
for anything.** Once a Frame's bridge is rebuilt from this source,
`sightcircuit-overlay-bridge --fixed-hud --layout head-fixed-box-panel-v1`
typed in a shell there would present whatever observed frames are piped to
it, exactly as `--fixed-hud` typed in a shell already would with the strip
(`--stdin`, which did the same with a replay frame, is removed from the binary since L24). "Only the fake runtime and the validation
bridge" is a property of the callers in this repository and of the
procedure, not of the binary: the rebuild and every launch of the bridge on
the Frame happen inside approved device steps, and that procedural model is
what stands between the binary and a headset, for the panel as for
everything else it can show.

### The megabyte, measured in the cloud

**Cloud figures, not Frame figures.** One x86_64 cloud container (4 virtual
cores of an Intel Xeon at 2.1 GHz, Linux 6.18, g++ 13.3, Python 3.12), the
real bridge against the fake runtime, whose `SetOverlayRaw` returns without
copying the image (0.04 ms). They show that the bridge's and the client's
own handling of a megabyte is small; they say nothing about the Frame's
compositor.

| Measured, 100 frames at 5 a second | Strip (163,840 B) | Panel (1,048,576 B) |
| --- | --- | --- |
| Building the packet in Python (prefix and header joined to the image: two copies) | 0.08 ms median, 0.2 max | 0.29 ms median, 1.9 max |
| Writing it to the default 65,536-byte pipe | 0.44 ms median, 1.4 max | 1.49 ms median, 3.4 max |
| From the start of the write to `frame_presented` | 0.56 ms median, 0.9 p95, 1.5 max | 1.57 ms median, 2.5 p95, 3.5 max |
| A hide request written right behind a frame, to `hide_returned` | 0.78 ms median, 1.1 max | 2.10 ms median, 2.8 max |
| A tile's deadline to its hide returning, nothing arriving (40 runs, lives spread over one poll) | 0.5 to 19.8 ms, median 10.0 | 1.0 to 20.1 ms, median 11.1 |
| The same with the next frame one third arrived | 0.8 to 20.1 ms, median 10.3 | 1.2 to 20.1 ms, median 10.7 |
| Drawing the panel (`draw_boxes`, five boxes) and `tobytes()` | | 0.67 ms and 0.07 ms median |

What follows from them:

- **The deadline is acted on within one 20 ms poll, for both layouts.**
  The bridge re-checks the deadline each time its input wait returns: when
  bytes arrive, or after 20 ms without any. Two cases follow, and the bound
  covers both. *Nothing arriving, or a frame partly arrived and then held*
  (the two rows of the table, and a sender that stalls): the wait runs its
  full 20 ms, so a hide comes anywhere from 0 to 20 ms after its deadline,
  about 10 ms in the middle, depending only on where in a poll the deadline
  falls. *Bytes still flowing* (a megabyte actually mid-arrival): every
  piece wakes the wait and the deadline is re-checked before the next read,
  so the hide follows the deadline by about the gap between pieces; the
  review measured 0.1 to 2.2 ms, median about 1 ms, for both layouts. A
  frame of 16 pipe-fulls therefore gives the bridge more checks, not a
  longer wait. The lives of the measured tiles are spread over 200 to
  219.5 ms so that the held case samples the whole poll. (A first version of this table used a 200 ms life in every
  run, a whole number of polls, which always put the deadline just before a
  wake-up and reported "within 6 ms" with differences between the layouts;
  both were artefacts of the test's timing.)
  `test_a_megabyte_in_flight_cannot_hold_a_tile_past_its_deadline` asserts
  one poll plus this host's scheduling margin at three split points, each at
  four places in the poll, and that the latenesses differ.
- **While a frame is being written to the overlay nothing can be hidden**,
  for either layout: `SetOverlayRaw` is synchronous and the bridge is one
  thread. The rule is the strip's and so is its bound: both deadlines are
  re-read when the call returns, a late frame is never shown, and the 5 s
  step watchdog ends a call that does not return. The strip's slow-upload
  tests pass on the panel. How long the Frame takes to copy a megabyte is
  the unknown that this bound waits on.
- **A hide request behind a frame trails by that frame's read and upload.**
  This in-band limit of the [stage](camera-hud.md#the-stage) grows with the
  frame: 2.1 ms median here against the strip's 0.8 ms. The new limit is the
  megabyte's read (about 1.3 ms more on this host) plus the Frame's unknown
  upload time; the bridge's own deadline, not the request, is what bounds a
  stale panel.
- **The pipe is not enlarged.** A 1 MiB pipe (`F_SETPIPE_SZ`) brought the
  write from 1.49 to 0.92 ms and write-to-presented from 1.57 to 1.03 ms:
  half a millisecond in a 200 ms period. It cannot hold a whole update
  either (1,048,620 bytes against this host's unprivileged ceiling of
  1,048,576, `/proc/sys/fs/pipe-max-size`, the kernel's default), and a
  kernel may refuse the request (`EPERM` above that ceiling or over the
  per-user pipe page limit), which would leave two transport configurations
  to qualify on the Frame. The default pipe is the one configuration measured and tested. The
  question returns only if a Frame measurement shows the read of a megabyte
  to matter: with the default pipe the bridge takes one update in at least
  17 reads, each preceded by one poll of the runtime's event queues, and the
  cost of those polls on the Frame's runtime is not known.
- **Copies of the megabyte per update.** In Python three: `tobytes()`, then
  the prefix and the header each joined in front (`observed_frame_packet`).
  Into the kernel's pipe and out again: two. In the bridge one: the
  payload is read into one buffer (allocated and zeroed per packet) and
  `SetOverlayRaw` is handed a pointer into it; two more only where shared
  pictures are asked for (item L42). What the runtime's client
  library and the compositor copy is theirs and unmeasured.
- **At 5 updates a second** every frame was presented and no update hid the
  tile (`test_five_updates_a_second_are_each_presented_and_the_tile_stays_up`).

### Row direction and alpha

The cloud establishes what the bridge hands over. On the fake runtime the
bytes `SetOverlayRaw` received are compared with the renderer's, and they
are identical: 1,048,576 bytes, width 512, height 512, 4 bytes a pixel, the
image's row 0 first, alpha 0 or 255 as drawn, colour 0 wherever alpha is 0,
and overlay opacity 1.0 set once.

It cannot establish what the Frame's runtime then does. **Unproven:**
whether row 0 is displayed at the top of the panel and column 0 at its left
(no test here or earlier was built to show it), and whether the Frame's
compositor honours per-pixel alpha for a raw overlay (every image this
bridge has been given so far, the test pattern, the marker and the strip's
tile, is opaque throughout). Both were seen on 2026-11-28: the right way up, and
transparent where nothing is drawn ([E108](../evidence/e108.md)). How a
half-clear pixel looks is still unproven ([coming and going](#sure-and-unsure-boxes)).

`box_scenes.orientation_scene(BOX_PANEL_CONFIG)` is the scene of the
synthetic displayed step that is to settle both
([`camera_hud --synthetic-boxes`](camera-hud.md#the-command-l9), which
draws it five times a second under a record that names the panel). Its five boxes are named by where
they are drawn in the image, `top left`, `top right`, `bottom left`,
`bottom right` and `centre`, and the four corner boxes differ in size and
shape, so a flip or a turn is visible without reading: **the largest box,
wider than tall, is the image's top left.** Both halves of that rule are
needed. Of the seven ways a square picture can be flipped or turned by
quarter turns, six move the largest box out of the top left, and the
seventh, a flip about the diagonal, leaves it there but stands it taller
than wide (160 × 96 pixels becomes 96 × 160); a test checks all seven. If
the wearer sees the largest box at the top left, wider than tall, named
`top left` with names reading left to right, row 0 is the top; if the room is
visible between and inside the boxes, alpha is honoured. Its RGBA digest is
pinned (`b4219d8d…8d0e`). The scene is boxes written in the module, not
detections; showing it is device work that needs its own approval and is
not built.

## Cloud checks and what is unproven

`tests/test_hud_box_panel.py`: the strip's fields, configuration digest and
tiles unchanged; the generated header, which since B3 holds the panel under
its own names with a new contract digest while the strip's block and digest
are what they were; the geometry's pins and its validation; that only the
listed files name the panel itself and only the listed files use the layout
mechanism (two separate lists), and that the package re-exports neither; the
font (exactly the 65 characters, fixed
cells, distinct glyphs, pinned); the layout (open sides, tiny boxes, cut
names, the placement order, the sweeps above, collisions, random scenes);
the renderer's transparency, outline, glyph pixels, order, refusals and
digests. `tests/test_hud_camera_boxes.py`: the alignment's validation; the
identity and each alignment number over seven frame sizes (square and not),
six regions and four rotations; agreement with `region.Mapping` point by
point and through `Mapping.result`; the resolution table; the drop, cut and
rounding rules on the region's and the panel's edges; threshold, vocabulary,
NumPy numbers, order, cap and duplicates; the report block, what it carries
and its acceptance by the stage's schema; a generated frame through
`region.prepare` at each rotation. Both modules and
`tests/test_hud_camera_rows.py` pass on the Python 3.12 and the Python 3.14
locked sets. `tests/test_box_neon.py` (item L35): the app's look under the same
rules, as geometry and as pixels, its contrasts, that nothing in it is green,
every name of both detectors, and its digests; which run draws in it is
checked with the stage and the command.

`tests/test_box_panel_bridge.py` (item B3): the strip's whole fake-runtime
suite (`tests/test_fixed_hud_runtime.py`, unedited) run a second time on the
panel, a megabyte per tile, which is the evidence that expiry, renewal,
refusals, slow and failing hides, stalled uploads, end of input, SIGTERM and
the input timeout are one code path for both layouts; a megabyte in flight
at a deadline, at several places in the bridge's poll; a writer that stalls
mid-panel within and beyond the panel's life; thirty panels back to back;
input ending mid-panel; a hide request behind a megabyte; five updates a second; the
bytes handed to the overlay call; the report block; the launch arguments and
the validation stream's size rule; the bridge retiring the overlay when its
launcher is killed; the client's layout, its refusals and a bridge killed
under it; real output with the panel under a scope record that names it, on
the fake runtime with no permission patched, and its refusal under a strip's
record or none; and the orientation scene under all seven flips and turns.
The binding itself is `tests/test_scope_record.py`'s: each field a record
binds, alone; the record's first schema; and the site's comparison, also
against subclasses that would part the layout judged from the layout
launched.

Shown since on the Frame, by device reports: the panel is upright and see-through
([E108](../evidence/e108.md)); a one-megabyte update takes about a millisecond
there, and one run made 2,458 of them in 100 seconds, none refused and SteamVR's
memory the same but for 1.4 MB ([E120](../evidence/e120.md)); after one of 2,694 in 100 seconds the
wearer spoke of flicker, and in one of 10,050 free memory fell ([E121](../evidence/e121.md); [shared pictures](overlay.md#shared-pictures-work-order-item-l42-2026-12-25), tried as an answer in three ways, left old boxes in the wearer's view each time, [E122](../evidence/e122.md), [E123](../evidence/e123.md); and in a run of 2,621 copies the wearer saw flicker again, E123). Unproven, all
of it device work that needs its own approval: that names at
7.5 pixels per degree (capitals 1.9°) are readable in the headset; that 0.75 m is a
comfortable distance for a box around a hand-held object; that 62° holds the
region L-D1b chooses; whether the third-party reports of a freeze after many raw updates
([risks](../live-capture.md#risks)) apply at this size over a long run with the
up to 30 a second of gliding boxes; whether a
compositor that filters the texture darkens the border of a mark by blending
it with transparent black (the outermost drawn pixel of every mark is
already dark); and row G8. Whether the
hand-drawn font reads well in the headset is likewise unseen.
