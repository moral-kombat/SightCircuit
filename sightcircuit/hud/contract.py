"""Versioned HUD layout, native capture format and calibration records.

These types describe a mapping; they never approve one. ``HudMask`` decides
whether a calibration may be used, and today it accepts synthetic fixtures only.
Head-relative panel coordinates do NOT establish a fixed mirror-pixel mapping.
A ``Calibration`` has no public constructor: only the synthetic fixture and a
schema-checked mapping candidate issue one. ``margin_valid`` is the one margin
rule for the runtime mask, the marker observer and candidate records.

This module also owns the values the native bridge shares: ``HUD_CONFIG``, the
calibration ``MARKER``, the pipe packet layout and opcodes, and the duration,
age and frame-size limits. ``tools/hud_contract.hpp`` is generated from them
(``sightcircuit.hud.native``); neither side keeps its own copy.
"""
from dataclasses import asdict, dataclass, fields, is_dataclass
import hashlib
import json
import math

from ..frame import MAX_NATIVE_BYTES, MAX_NATIVE_SIDE
from . import box_font
from .geometry import eye_viewports


@dataclass(frozen=True)
class HudConfig:
    layout_id: str = "fixed-edge-hud-v1"
    width_px: int = 320
    height_px: int = 128
    rows: int = 3
    panel_width_m: float = 0.32
    distance_m: float = 1.25
    x_m: float = 0.55
    y_m: float = -0.35
    opacity: float = 1.0
    inference_max_side: int = 960


HUD_CONFIG = HudConfig()


@dataclass(frozen=True)
class MarkerGeometry:
    """The native calibration marker, in pixels of a ``HudConfig``-sized tile.

    An opaque gray tile with a bright border and one binary tag per corner,
    in ``corner_order``. A tag is a dark outline around a bright square that
    holds a grid of code bits: bit ``b`` sits in column ``b % bit_columns`` and
    row ``b // bit_columns``, and is bright when bit ``b`` of the corner's id is
    set. Values are gray levels; the native bridge writes them to R, G and B.
    """
    background_value: int = 32
    border_px: int = 4
    border_value: int = 255
    tag_size_px: int = 24
    tag_inset_px: int = 8
    tag_outline_px: int = 2
    tag_outline_value: int = 0
    tag_fill_value: int = 255
    bit_offset_px: int = 4
    bit_pitch_px: int = 8
    bit_size_px: int = 6
    bit_columns: int = 2
    bits: int = 4
    bit_set_value: int = 255
    bit_clear_value: int = 0
    corner_ids: tuple = (1, 2, 3, 4)
    corner_order: str = "top_left,top_right,bottom_left,bottom_right"

    def tag_origin(self, tag, config=HUD_CONFIG):
        """Top-left pixel of the tag at index ``tag`` of ``corner_ids``."""
        far = self.tag_inset_px + self.tag_size_px
        return (config.width_px - far if tag % 2 else self.tag_inset_px,
                config.height_px - far if tag // 2 else self.tag_inset_px)

    def bit_origin(self, bit):
        """Top-left pixel of code bit ``bit``, relative to its tag's origin."""
        return (self.bit_offset_px + (bit % self.bit_columns) * self.bit_pitch_px,
                self.bit_offset_px + (bit // self.bit_columns) * self.bit_pitch_px)

    def bit_set(self, tag, bit):
        return bool((self.corner_ids[tag] >> bit) & 1)


MARKER = MarkerGeometry()

# Limits shared with the native bridge.
MARKER_MIN_SECONDS = 1  # Bounded calibration-marker display duration.
MARKER_MAX_SECONDS = 20
MAX_DISPLAY_AGE_NS = 1_000_000_000  # Longest a result or presented frame may stay current.
MAX_DISPLAY_AGE_MS = MAX_DISPLAY_AGE_NS // 1_000_000
MAX_SIDE = 512  # Largest RGBA frame side sent to the bridge.
RGBA_BYTES = 4

# Bridge start-up budgets, paired so that they move together
# (docs/reference/hud-observation.md#pre-attempt-review-of-the-stops-before-a-marker-2026-11-07).
# The bridge arms its connect watchdog for BRIDGE_CONNECT_BUDGET_SECONDS (up to
# three Background probes, three Overlay VR_Init attempts and their backoff) and
# ends itself with a named report when it expires. Its Python clients wait
# BRIDGE_READY_WAIT_SECONDS for the ready line: the connect budget plus a margin
# for process start, SDK load and the delivery of the watchdog's own line, so a
# bridge that gives up names its stop before the client escalates. The numbers
# are cloud choices; the headset check of the budget is a separately approved
# device step.
BRIDGE_CONNECT_BUDGET_SECONDS = 6
BRIDGE_READY_MARGIN_SECONDS = 2
BRIDGE_READY_WAIT_SECONDS = BRIDGE_CONNECT_BUDGET_SECONDS + BRIDGE_READY_MARGIN_SECONDS

# How a bridge in real output says it hands its pictures over: buffers the runtime was given once, Vulkan images, or a
# copy of each (``SetOverlayRaw``). Copies are the standard since session 5, where the wearer saw old pictures with the buffers (E122).
# Sessions 3 and 4 ran 100 seconds with copies; the longer run of session 4 ended after some eight minutes with the
# compositor's crash, for which the copies are a suspected cause, not a proven one. So a camera run ends 100 seconds after
# its bridge says that the pictures go as copies at the latest, as at any bound of its own. The synthetic steps, five
# pictures a second for 180 seconds at most, have their own bounds alone.
SHARED, VULKAN, COPIED = "shared", "vulkan", "copied"
COPIED_PICTURES_SECONDS = 100.0

# The one footprint margin rule, from the G4 method's error budget
# (docs/hud-qualification.md#runtime-calibration-and-one-margin-rule-2026-11-01):
# at least the measured error terms rounded up plus a guard, never below the
# floor, never above the ceiling. Python only; the native bridge draws no mask.
MARGIN_MIN_PX = 8
MARGIN_MAX_PX = 128
MARGIN_GUARD_PX = 2
MAX_MAPPING_LIFETIME_NS = 300 * 1_000_000_000  # Longest candidate or calibration lifetime.

# Anonymous-pipe packets to the bridge: a little-endian header, then the payload.
# Frame payloads are a prefix followed by width * height RGBA pixels.
PACKET_MAGIC = b"FJO1"
PACKET_HEADER_FIELDS = (("magic", "4s"), ("opcode", "I"), ("payload_bytes", "I"))
SETTINGS_FIELDS = (("width", "f"), ("distance", "f"), ("x", "f"), ("y", "f"), ("opacity", "f"), ("visible", "I"))
FRAME_PREFIX_FIELDS = (("width", "I"), ("height", "I"))
EXPIRING_FRAME_PREFIX_FIELDS = (("expires_ns", "Q"), ("width", "I"), ("height", "I"))
# An expiring frame that also says which frame it is and when its source frame was observed (work-order item
# L7): ``observed_ns`` is the capture time on the host's CLOCK_MONOTONIC, the clock of ``Frame.observed_ns``,
# and ``frame_id`` increases with every new frame. With them the bridge itself can refuse a deadline later than
# ``observed_ns + MAX_DISPLAY_AGE_NS``, so a deadline is renewed only by a newer observation.
OBSERVED_FRAME_PREFIX_FIELDS = (("frame_id", "Q"), ("observed_ns", "Q"), ("expires_ns", "Q"), ("width", "I"),
                                ("height", "I"))
# The boxes of one observed frame, each on a panel of its own (work-order item L51). In place of a size comes how many
# boxes there are; then, for each, the fields below; and last the pixels of those that have a new picture, in the same
# order. The list is complete: a box that is not in it is gone; and it goes from back to front. ``slot`` is the box's number,
# under ``max_boxes``, for as long as it is up. ``left`` to ``bottom`` say where its picture is on the panel, in its pixels and
# parts of them. ``alpha`` is how much of it is there, and ``green`` how much of its green (``box_neon.bluer``). ``width`` and
# ``height`` are its new picture's; both 0: it keeps the one it has. ``how`` is one of these:
# PLACED: it is put there. RESTS: so does its thing, and it may stay where it stands in the room if that is right there, as
# the bridge can tell, which knows where the headset was. STAYS: it waits where it stands in the room, or in that direction
# nearer or further away, whatever the head has done since; where its thing would be on this frame's panel nobody knows.
# ANOTHER: another box has the slot now, with its first picture.
BOX_PLACED, BOX_RESTS, BOX_STAYS, BOX_ANOTHER = range(4)
OBSERVED_BOXES_PREFIX_FIELDS = (("frame_id", "Q"), ("observed_ns", "Q"), ("expires_ns", "Q"), ("count", "I"))
BOX_PLACE_FIELDS = (("slot", "I"), ("left", "f"), ("top", "f"), ("right", "f"), ("bottom", "f"), ("alpha", "f"),
                    ("green", "f"), ("how", "I"), ("width", "I"), ("height", "I"))
# A show or hide request of one fallback cycle (docs/reference/hud-fallback.md#bridge-events, F1): the bridge
# answers with timestamped lines that carry the cycle number, so the Python side can correlate them.
VISIBILITY_FIELDS = (("cycle", "I"), ("visible", "I"))
OPCODE_FRAME = 1
OPCODE_SETTINGS = 2
OPCODE_STOP = 3
OPCODE_EXPIRING_FRAME = 4  # Validation bridge only.
OPCODE_VISIBILITY = 5
OPCODE_OBSERVED_FRAME = 6  # The fixed-HUD bridge mode's only frame; the validation bridge takes it too.
OPCODE_OBSERVED_BOXES = 7  # In its place where each box has a panel of its own.
# How far ahead of the bridge's own clock reading an observation time may lie. Both read the same host clock,
# so an observation is never truly in the future; the tolerance only absorbs a capture timestamp converted
# from another timebase. A cloud choice, unmeasured on the Frame.
OBSERVATION_FUTURE_TOLERANCE_NS = 10_000_000


def layout_format(fields):
    """``struct`` format of a little-endian field layout."""
    return "<" + "".join(code for _, code in fields)


PACKET_HEADER_FORMAT = layout_format(PACKET_HEADER_FIELDS)
SETTINGS_FORMAT = layout_format(SETTINGS_FIELDS)
FRAME_PREFIX_FORMAT = layout_format(FRAME_PREFIX_FIELDS)
EXPIRING_FRAME_PREFIX_FORMAT = layout_format(EXPIRING_FRAME_PREFIX_FIELDS)
OBSERVED_FRAME_PREFIX_FORMAT = layout_format(OBSERVED_FRAME_PREFIX_FIELDS)
OBSERVED_BOXES_PREFIX_FORMAT = layout_format(OBSERVED_BOXES_PREFIX_FIELDS)
BOX_PLACE_FORMAT = layout_format(BOX_PLACE_FIELDS)
VISIBILITY_FORMAT = layout_format(VISIBILITY_FIELDS)

# The bridge's lines for one visibility request, in its CLOCK_MONOTONIC nanoseconds (the clock of
# Frame.observed_ns on the same host). The request and return lines are written for every request; the
# event lines when the runtime's overlay event is polled while that request is pending; the missing line
# when a request's matching event has not been polled within VISIBILITY_EVENT_BOUND_NS, or the request was
# superseded or input ended first (waited_ns may then be under the bound), so every request ends in exactly
# one terminal line and a cycle without a confirmed hide fails closed (no admission window). The returned
# line names the call made (``call``: ShowOverlay, HideOverlay or none) and, when ``ok`` is false, the
# ``reason`` (no_image for a show with nothing presented, else the call's error). The bound is a cloud
# default: the bridge
# polls runtime events on every input wait (20 ms), so it is a dozen polls, ten times the illustrative
# 25 ms request-to-hidden term of the fallback costing and half of its fastest costed cycle (500 ms at
# two per second), so a late event still confirms the hide within the cycle and a missing one is reported
# before the next request at that pacing. It is unmeasured on the Frame; the hidden-event delivery
# measurement (F3) replaces it with a device value.
VISIBILITY_EVENT_BOUND_NS = 250_000_000
VISIBILITY_LINES = ("hide_requested", "hide_returned", "overlay_hidden",
                    "show_requested", "show_returned", "overlay_shown", "visibility_event_missing")
# One request's lines in the order the bridge writes them (requested, returned, event), by the request's
# direction, and the terminal line both directions share; derived from VISIBILITY_LINES so the names stay in
# one place. The Python client (sightcircuit.overlay, F2) reads its queue by these.
VISIBILITY_HIDE_LINES, VISIBILITY_SHOW_LINES = VISIBILITY_LINES[:3], VISIBILITY_LINES[3:6]
VISIBILITY_MISSING_LINE = VISIBILITY_LINES[6]


def required_margin_px(error_terms_px=()):
    """Smallest margin for measured error terms (px): their sum rounded up plus the guard, at least the floor."""
    terms = tuple(error_terms_px)
    if any(type(term) not in (int, float) or not math.isfinite(term) or term < 0 for term in terms):
        raise ValueError("hud_margin_error_terms_invalid")
    return max(MARGIN_MIN_PX, math.ceil(sum(terms)) + MARGIN_GUARD_PX)


def margin_valid(margin_px, error_terms_px=()):
    """The margin rule: an int from ``required_margin_px(error_terms_px)`` to ``MARGIN_MAX_PX``.

    Pass only measured terms. An unknown term adds nothing here; it must stay a
    named unknown, and the G4 method rejects any mapping that has one.
    """
    return type(margin_px) is int and required_margin_px(error_terms_px) <= margin_px <= MARGIN_MAX_PX


def token_valid(value, limit=160):
    """A bounded, printable identity token (source, session, runtime, timebase, tracking origin)."""
    return (type(value) is str and 1 <= len(value) <= limit and
            not any(ord(char) < 32 or ord(char) == 127 for char in value))


def config_digest(config):
    """Pin all HUD fields, not merely the human-readable layout name."""
    value = asdict(config) if is_dataclass(config) else config
    if type(value) is not dict:
        raise ValueError("hud_config_fields_invalid")
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode()).hexdigest()


NATIVE_FORMAT_FIELDS = ("width", "height", "fourcc", "stride_bytes", "buffer_bytes", "minimum_buffer_bytes")
# Candidate record versions (docs/reference/hud-candidates.md). Version 1 carries the six native-format
# fields only; version 2 (2026-11-07) adds ``native_format.metadata``, the source's other format metadata,
# so a mirror format is representable and compared exactly. Both are read; new records are version 2.
CANDIDATE_SCHEMA_VERSIONS = (1, 2)
CANDIDATE_SCHEMA_VERSION = 2
NATIVE_FORMAT_METADATA_FIELD = "metadata"


@dataclass(frozen=True)
class CaptureFormat:
    """One acquisition layout: the six native-format fields and the source's other format metadata.

    ``metadata`` holds every further key the source reports with its format
    (the mirror's V4L2 ``field``, ``colorspace_code``, ``format_flags``,
    ``ycbcr_encoding_code``, ``quantization_code`` and
    ``transfer_function_code``), as sorted ``(key, value)`` pairs, so two
    formats are equal only when every field and every metadata value agrees.
    ``from_mapping`` reads a source's flat format (extra keys beside the six)
    or a record's ``native_format`` (the six keys plus a ``metadata`` object,
    the version 2 record form); ``record()`` writes the record form.
    """
    width: int
    height: int
    fourcc: str
    stride_bytes: int
    buffer_bytes: int
    minimum_buffer_bytes: int
    metadata: tuple = ()

    @classmethod
    def from_mapping(cls, fmt):
        keys = tuple(key for key in cls.__dataclass_fields__ if key != "metadata")
        extra = {key: value for key, value in fmt.items() if key not in keys}
        if NATIVE_FORMAT_METADATA_FIELD in extra:
            # The record form: the metadata object carries every extra key, none sits beside it.
            nested = extra.pop(NATIVE_FORMAT_METADATA_FIELD)
            if type(nested) is not dict or extra or any(type(key) is not str for key in nested):
                raise ValueError("hud_capture_metadata_invalid")
            extra = nested
        metadata = tuple(sorted(extra.items()))
        return cls(*(fmt[key] for key in keys), metadata=metadata)

    def record(self):
        """The version 2 ``native_format`` record form: the six fields plus the ``metadata`` object."""
        return {**{name: getattr(self, name) for name in NATIVE_FORMAT_FIELDS},
                NATIVE_FORMAT_METADATA_FIELD: dict(self.metadata)}

    @classmethod
    def bgr(cls, image):
        return cls(image.shape[1], image.shape[0], "BGR3", image.strides[0],
                   image.nbytes, image.strides[0] * image.shape[0])

    def validate(self):
        values = (self.width, self.height, self.stride_bytes, self.buffer_bytes, self.minimum_buffer_bytes)
        if (any(type(value) is not int for value in values) or
                not 1 <= self.width <= MAX_NATIVE_SIDE or not 1 <= self.height <= MAX_NATIVE_SIDE or
                self.fourcc not in ("RGB3", "BGR3") or self.stride_bytes < self.width * 3 or
                self.minimum_buffer_bytes != self.stride_bytes * self.height or
                not self.minimum_buffer_bytes <= self.buffer_bytes <= MAX_NATIVE_BYTES):
            raise ValueError("hud_capture_format_invalid")
        if (type(self.metadata) is not tuple or len(self.metadata) > 16 or
                any(type(pair) is not tuple or len(pair) != 2 or not isinstance(pair[0], str) or
                    len(pair[0]) > 64 or type(pair[1]) not in (int, str) or len(str(pair[1])) > 96
                    for pair in self.metadata)):
            raise ValueError("hud_capture_metadata_invalid")

    @property
    def bounds(self):
        return (0, 0, self.width, self.height)


@dataclass(frozen=True)
class Footprint:
    eye: int
    rect: tuple  # Native capture pixels, x0/y0 inclusive and x1/y1 exclusive.
    margin_px: int


SYNTHETIC_PROVENANCE = "synthetic_fixture"
CANDIDATE_PROVENANCE = "observed_unqualified"
# Session tokens a calibration pins; ``HudMask.check_session`` compares them with the capture context.
SESSION_TOKENS = ("session_id", "runtime_id", "timebase_id", "tracking_origin", "recenter_epoch")
# View fields a calibration also pins. A source may declare, or a frame report, each of them; undeclared
# means the calibration's own full, upright frame and HUD configuration.
VIEW_FIELDS = ("crop_xyxy", "orientation_degrees", "hud_config_sha256")


@dataclass(frozen=True, init=False)
class Calibration:
    """A runtime mask mapping, bound to the acquisition context and lifetime it describes.

    Only two factories issue one: ``runtime.synthetic.fixture_calibration`` for
    generated frames and ``MappingCandidate.calibration()`` for a schema-checked
    candidate record. ``Calibration(...)`` and ``dataclasses.replace`` raise
    ``TypeError``, so no caller sets ``validated``, edits a token or extends
    ``expires_ns``. ``observed_ns`` and ``expires_ns`` are ``time.monotonic_ns()``
    values in ``timebase_id``, the clock of ``Frame.observed_ns``.
    """
    source_id: str
    capture_format: CaptureFormat
    capture_layout: str
    footprints: tuple
    config: HudConfig
    provenance: str
    session_id: str
    runtime_id: str
    timebase_id: str
    tracking_origin: str
    recenter_epoch: int
    crop_xyxy: tuple
    orientation_degrees: int
    hud_config_sha256: str
    observed_ns: int
    expires_ns: int

    def __init__(self, *args, **kwargs):
        raise TypeError("hud_calibration_factory_required")

    @classmethod
    def _issue(cls, **values):
        """The two factories' constructor (a test enforces that no other module calls it)."""
        if set(values) != {field.name for field in fields(cls)}:
            raise ValueError("hud_calibration_fields_invalid")
        calibration = object.__new__(cls)
        for name, value in values.items():
            object.__setattr__(calibration, name, value)
        calibration.validate()
        return calibration

    @property
    def validated(self):
        """True only for the synthetic fixture; no hardware mapping is validated in this checkout."""
        return self.provenance == SYNTHETIC_PROVENANCE

    def validate(self):
        """The record's own consistency. ``HudMask`` adds approval, geometry and the current time."""
        if self.provenance not in (SYNTHETIC_PROVENANCE, CANDIDATE_PROVENANCE):
            raise ValueError("hud_calibration_provenance_invalid")
        if (not all(token_valid(getattr(self, name)) for name in ("source_id", *SESSION_TOKENS[:-1])) or
                type(self.recenter_epoch) is not int or not 0 <= self.recenter_epoch < 2**63):
            raise ValueError("hud_calibration_context_invalid")
        if not isinstance(self.config, HudConfig) or self.hud_config_sha256 != config_digest(self.config):
            raise ValueError("hud_config_changed")
        if not isinstance(self.capture_format, CaptureFormat):
            raise ValueError("hud_capture_format_invalid")
        self.capture_format.validate()
        viewports(self.capture_format, self.capture_layout)
        # The runtime mask's frame is the full, upright capture.
        if type(self.crop_xyxy) is not tuple or self.crop_xyxy != self.capture_format.bounds:
            raise ValueError("hud_runtime_crop_unsupported")
        if type(self.orientation_degrees) is not int or self.orientation_degrees != 0:
            raise ValueError("hud_runtime_orientation_unsupported")
        if (type(self.observed_ns) is not int or type(self.expires_ns) is not int or
                not 0 <= self.observed_ns < self.expires_ns <= self.observed_ns + MAX_MAPPING_LIFETIME_NS):
            raise ValueError("hud_calibration_lifetime_invalid")

    def context(self):
        """The version 2 candidate ``context`` this calibration describes, format metadata included.

        A version 1 record's calibration has no metadata, so its context is the
        record's with an empty ``native_format.metadata`` object.
        """
        return {"source_id": self.source_id, **{name: getattr(self, name) for name in SESSION_TOKENS},
                "native_format": self.capture_format.record(),
                "crop_xyxy": list(self.crop_xyxy), "orientation_degrees": self.orientation_degrees,
                "capture_layout": self.capture_layout, "hud_config_sha256": self.hud_config_sha256}


NO_DIRECTION = None  # ``HudRow.direction`` of a names-only row: the tile draws neither an arrow nor a dot.
ROW_LABEL_CHARS = 20  # Longest label a row shows.


@dataclass(frozen=True)
class HudRow:
    """One HUD line: a sanitized name and an approximate view direction, never a position."""
    label: str
    confidence: float
    direction: tuple | None  # (dx, dy), each -1, 0 or 1 relative to the view centre, or ``NO_DIRECTION``.

    def as_dict(self):
        return {"label": self.label, "confidence": self.confidence,
                "direction": None if self.direction is None else list(self.direction)}


def row_label(label):
    """The label a row may show: ASCII letters, digits, space, ``_`` and ``-``, at most ``ROW_LABEL_CHARS``.

    Returns ``""`` when nothing printable remains; such a detection gets no row.
    """
    return "".join(c for c in label if c.isascii() and (c.isalnum() or c in " _-"))[:ROW_LABEL_CHARS].strip()


def select_rows(rows, limit):
    """The row hygiene every selector shares: order, the ``(label, direction)`` dedupe and the rows cap.

    Rows are ordered by descending confidence, then label, then direction; the
    first of each ``(label, direction)`` pair is kept, up to ``limit`` rows.
    """
    selected, seen = [], set()
    for row in sorted(rows, key=lambda row: (-row.confidence, row.label, row.direction or ())):
        key = (row.label, row.direction)
        if key not in seen:
            seen.add(key)
            selected.append(row)
        if len(selected) == limit:
            break
    return tuple(selected)


# ---- the box panel (work-order item B1, 2026-11-24) ---------------------------------------------------------------
# A second geometry beside the strip. Nothing above changes with it and nothing selects it by default. Since item B3
# the generated native header carries it (``sightcircuit.hud.native``) and the bridge's ``--fixed-hud`` mode can be
# launched with it as a named layout (``FIXED_LAYOUTS``, below); no stage or command names it (the layout of
# ``camera_hud`` is item B5's second part), and real output with it needs a scope record that names it.
# docs/reference/box-panel.md has the reasons for every number.

BOX_PANEL_PIXELS = "box_panel_pixels"  # The coordinate space of ``PanelBox.box_xyxy``.
# The head-fixed placement a box panel may have, the bridge's panel limits of today (``overlay.PANEL_LIMITS``;
# a test keeps the two equal, since ``overlay`` imports this module).
BOX_PANEL_LIMITS = (("panel_width_m", .25, 1.5), ("distance_m", .5, 3), ("x_m", -1, 1), ("y_m", -1, 1),
                    ("opacity", .2, 1))
MAX_PANEL_BOXES = 16  # The most boxes any box-panel geometry may allow.


@dataclass(frozen=True)
class BoxPanelConfig:
    """``head-fixed-box-panel-v1``: a transparent panel fixed in front of the head, boxes and names only.

    Placement is head-fixed like the strip's (metres, in the head's frame):
    centred in the view (``x_m`` and ``y_m`` zero), ``distance_m`` ahead and
    ``panel_width_m`` wide; the panel is square, so as tall. Every pixel that
    is not part of an outline or a name plate is fully transparent, 0 with
    RGB 0; the others are opaque, 255, but for the boxes of step ``LIVE``,
    which can be less (``box_neon``). Colours are ``(R, G, B)``. Names are
    drawn from the project's own glyph bitmaps (``box_font``) at a whole
    ``name_scale``, and ``name_font_sha256`` pins those glyphs. The physical
    size is a design choice, not a calibration: the camera's field of view
    is unmeasured, and the wearer's alignment (item B2) absorbs scale and
    offset.

    A configuration is checked when it is built (``box_panel_config_invalid``),
    so the selector and the renderer rely on one rule: sizes within the
    bridge's ``MAX_SIDE`` and large enough for a smallest box with a
    one-character name plate above it, the placement within
    ``BOX_PANEL_LIMITS``, the font the one this checkout holds, and colours
    that are never the transparent pixel's.
    """
    layout_id: str = "head-fixed-box-panel-v1"
    width_px: int = 512
    height_px: int = 512
    max_boxes: int = 5
    panel_width_m: float = 0.9
    distance_m: float = 0.75
    x_m: float = 0.0
    y_m: float = 0.0
    opacity: float = 1.0
    outline_px: int = 2  # The bright core of a box's outline,
    casing_px: int = 1  # and the dark line on each side of it.
    min_box_px: int = 12  # A box is drawn at least this wide and tall.
    name_font: str = box_font.FONT_ID
    name_font_sha256: str = box_font.FONT_SHA256
    name_scale: int = 2  # Panel pixels per glyph cell.
    name_pad_px: int = 3  # Between a name and the edge of its plate.
    name_max_px: int = 190  # Widest name drawn (sixteen characters); a longer one is cut to the prefix that fits.
    outline_rgb: tuple = (130, 230, 70)
    casing_rgb: tuple = (16, 16, 16)
    plate_rgb: tuple = (16, 16, 16)
    name_rgb: tuple = (235, 235, 235)

    def __post_init__(self):
        integers = (self.width_px, self.height_px, self.max_boxes, self.outline_px, self.casing_px, self.min_box_px,
                    self.name_scale, self.name_pad_px, self.name_max_px)
        colours = (self.outline_rgb, self.casing_rgb, self.plate_rgb, self.name_rgb)
        if (not token_valid(self.layout_id, 64) or any(type(value) is not int or value < 1 for value in integers) or
                any(type(getattr(self, name)) is not float or not low <= getattr(self, name) <= high
                    for name, low, high in BOX_PANEL_LIMITS) or
                self.name_font != box_font.FONT_ID or self.name_font_sha256 != box_font.FONT_SHA256 or
                any(type(colour) is not tuple or len(colour) != 3 or
                    any(type(part) is not int or not 0 <= part <= 255 for part in colour) or not any(colour)
                    for colour in colours)):
            raise ValueError("box_panel_config_invalid")
        one_character = box_font.text_width("W", self.name_scale)
        if (self.max_boxes > MAX_PANEL_BOXES or max(self.width_px, self.height_px) > MAX_SIDE or
                # A smallest box keeps a transparent inside.
                self.min_box_px <= 2 * self.outline_band_px or
                not one_character <= self.name_max_px or
                # Room for a name plate that never covers its own box's outline: a box too tall for a plate above
                # or below it and too wide for one beside it has an inside that holds one (box_render.layout).
                self.width_px < 2 * (self.name_max_px + 2 * self.name_pad_px) + 2 * self.outline_band_px +
                one_character + 2 * self.name_pad_px or
                self.height_px < 3 * self.name_plate_height_px + 2 * self.outline_band_px or
                min(self.width_px, self.height_px) < self.min_box_px):
            raise ValueError("box_panel_config_invalid")

    @property
    def update_bytes(self):
        """RGBA bytes of one panel image: what one update carries to the bridge."""
        return self.width_px * self.height_px * RGBA_BYTES

    @property
    def outline_band_px(self):
        """Width of a box's outline: the core and the casing on each side of it."""
        return self.outline_px + 2 * self.casing_px

    @property
    def name_plate_height_px(self):
        """Height of every name plate: the glyph cell at ``name_scale`` and the padding above and below."""
        return box_font.CELL_HEIGHT * self.name_scale + 2 * self.name_pad_px


BOX_PANEL_CONFIG = BoxPanelConfig()

# The fixed geometries the bridge can be pinned to at launch (``--layout <layout_id>``, work-order item B3), the
# strip first: it is the layout of a bridge started without the argument. Each has a ``layout_id``, a pixel size
# and a head-fixed placement, and the generated header carries exactly these, so the bridge and its clients know
# the same set. Being listed here permits nothing: which layout may be driven as real output is decided where
# real output is (``sightcircuit.observed_frames``).
FIXED_LAYOUTS = (HUD_CONFIG, BOX_PANEL_CONFIG)


def fixed_layout(layout_id):
    """The fixed geometry named ``layout_id``; ``ValueError("fixed_layout_unknown")`` for any other value."""
    for config in FIXED_LAYOUTS:
        if type(layout_id) is str and config.layout_id == layout_id:
            return config
    raise ValueError("fixed_layout_unknown")


@dataclass(frozen=True)
class PanelBox:
    """One box of the box panel: a sanitized name, a score and a rectangle in panel pixels.

    ``box_xyxy`` is integers in ``BOX_PANEL_PIXELS``: origin top left, x0 and
    y0 inclusive, x1 and y1 exclusive, ``0 <= x0 < x1 <= width_px`` and
    ``0 <= y0 < y1 <= height_px``. A side that lies on the panel's edge
    means the box may continue beyond it; the renderer leaves that side open.
    """
    label: str
    confidence: float
    box_xyxy: tuple

    def as_dict(self):
        return {"label": self.label, "confidence": self.confidence, "box_xyxy": list(self.box_xyxy)}


def panel_box_valid(box, config):
    """Whether ``box`` is a ``PanelBox`` the panel of ``config`` can draw: the one rule the renderer and selector share."""
    if not isinstance(box, PanelBox):
        return False
    rect, score, label = box.box_xyxy, box.confidence, box.label
    return (type(rect) is tuple and len(rect) == 4 and all(type(value) is int for value in rect) and
            0 <= rect[0] < rect[2] <= config.width_px and 0 <= rect[1] < rect[3] <= config.height_px and
            type(score) in (int, float) and math.isfinite(score) and 0 <= score <= 1 and
            type(label) is str and bool(label) and row_label(label) == label)


def select_boxes(boxes, limit):
    """The box hygiene: order, the exact-duplicate dedupe and the cap. Returns ``(kept, duplicates, over_cap)``.

    Boxes are ordered by descending confidence, then label, then rectangle,
    so the order never depends on the detector's. A box with the same label
    and rectangle as an earlier one is a duplicate, whatever the cap; the
    first ``limit`` of the rest are kept and the others counted as over the
    cap.
    """
    kept, seen, duplicates, over_cap = [], set(), 0, 0
    for box in sorted(boxes, key=lambda box: (-box.confidence, box.label, box.box_xyxy)):
        key = (box.label, box.box_xyxy)
        if key in seen:
            duplicates += 1
            continue
        seen.add(key)
        if len(kept) == limit:
            over_cap += 1
        else:
            kept.append(box)
    return tuple(kept), duplicates, over_cap


@dataclass(frozen=True)
class HudChecks:
    """One frame's exclusion telemetry, never presented.

    ``boxes_native`` holds every valid detection at or above the threshold in
    native pixels, including those dropped for touching a masked region
    (``mask_overlap_rejections``) or for not lying inside exactly one eye
    (``eye_crossing_rejections``). ``unmasked_footprint_px`` counts footprint
    pixels still non-zero after the zeroing step, before the neutral fill and
    the resize, which is 0 unless masking failed.
    ``frame_sequence`` is the frame the stage masked, so a result cannot be
    paired with another frame unnoticed.
    """
    boxes_native: tuple = ()
    mask_overlap_rejections: int = 0
    eye_crossing_rejections: int = 0
    unmasked_footprint_px: int = 0
    frame_sequence: int | None = None


@dataclass(frozen=True)
class HudOutput:
    """What one result contributes to the fixed HUD, the layout it was drawn for and its ``HudChecks``."""
    rows: tuple
    config: HudConfig
    checks: HudChecks | None = None

    @property
    def labels(self):
        return [row.label for row in self.rows]


def viewports(fmt, layout):
    """Eye rectangles of a full, uncropped capture; the runtime mask's frame."""
    return eye_viewports(fmt.bounds, layout)
