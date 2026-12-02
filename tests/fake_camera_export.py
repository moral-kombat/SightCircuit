"""The stand-in for ``sightcircuit-camera-helper --export-frames``: a producer of valid and invalid export streams.

Run with ``--describe`` alone it writes the helper's describe record, whose
``contract_digest`` is this checkout's unless ``install`` was given another
(or None, for a helper built before ``--describe`` carried it).
Run as a program with the helper's export arguments (``--export-frames --fps F
--max-seconds S --max-frames M --cameras 0,1 --parent-confirmed``; without the
confirmation flag it refuses with exit 5 as the helper does) it writes a camera export v3
stream on stdout and JSON diagnostic lines on stderr, paced at ``fps`` with
real host clocks, ending on the frame or time bound (or on SIGTERM/SIGINT
with reason ``stop_signal`` and exit 130, as the helper does). ``--fake-scenario``
selects a misbehaviour: ``invalid:<name>`` writes one stream of
``sightcircuit.camera.fake_export.INVALID`` (every framing violation, every
field violation, out-of-order kinds, oversize headers and payloads, a
truncated stream, a stream with no end), ``no_end`` exits after the frames
without an end packet, ``hang`` keeps the stream open until a stop signal,
``hang_deaf`` ignores stop signals, ``refuse`` exits 5 with a diagnostic line
and no packet, ``silent_exit`` exits 2 with nothing, ``wrong_limits`` echoes
other limits in ``ready``, ``stderr_noise`` adds non-JSON and many JSON lines
on stderr, ``exit_failure`` ends normally but exits 1, ``headset_removed``
ends early with that reason, ``stale_clock`` stamps every frame five
seconds in the past, ``undecided`` writes a ready with pixel path
``undecided`` and an end of reason ``watchdog`` with no frame, ``end:<reason>`` ends after
two frames with that contract end reason (``after_end:<reason>`` then writes one
more frame packet), ``right_camera`` and
``both_cameras`` export camera 1 or both whatever ``--cameras`` asked for, and
``unprotected`` says in its ``protection`` line that it could leave a core file (every other
scenario applies ``coredump.forbid_core_files`` and says what holds, before any packet, as the helper does),
``hello_noise`` adds diagnostic lines shaped like the helper's hello
record (calibration digest and size, and an invented intrinsics entry) that no
source report may repeat. Four options shape how the stand-in leaves, so a
test can tell the end packet from the process's exit: ``--fake-linger S`` stays
alive up to S seconds after its last packet (a stop signal ends the wait),
``--fake-close-stdout`` closes its stdout first, ``--fake-term-delay S`` takes S
seconds to honour a stop signal, and ``--fake-exit N`` exits N whatever else
happened; ``--fake-report-pid`` puts the process id in ``ready.build``;
``--fake-first-frame-delay S`` waits S seconds between ``ready`` and the first
frame (a stop signal in that wait ends the run with no frame).
``--fake-clock virtual``
is the time control: the pacing and the time bound are counted in frame
periods (``1 / fps`` each) without sleeping, so a 100-second run at 5 frames a
second writes its 500 frames and ends ``max_seconds`` in well under a second;
frames are still stamped with the real host clock. The tests install it as an executable file
outside the checkout and point ``camera_helper.run_export`` at it. Never a
camera, never the SDK.
"""
import argparse
import json
import os
from pathlib import Path
import signal
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from sightcircuit.camera import fake_export  # noqa: E402
from sightcircuit.runtime import coredump  # noqa: E402

EXIT_CANCELLED, EXIT_REFUSED, EXIT_INVALID_ARGUMENTS = 130, 5, 64
SHEBANG_INSTALL = "#!{python}\nimport sys\nsys.path.insert(0, {root!r})\nfrom tests.fake_camera_export import main\nsys.exit(main())\n"
# The same, for a stand-in whose ``--describe`` states another contract digest (or none).
SHEBANG_INSTALL_DIGEST = ("#!{python}\nimport sys\nsys.path.insert(0, {root!r})\nfrom tests import fake_camera_export\n"
                          "fake_camera_export.DESCRIBED_DIGEST = {digest!r}\nsys.exit(fake_camera_export.main())\n")
CHECKOUT_DIGEST = "checkout"  # ``install``'s default: ``--describe`` states this checkout's contract digest.
DESCRIBED_DIGEST = CHECKOUT_DIGEST  # Set by the installed file; None leaves the digest out, as an older helper did.


def install(directory, python=sys.executable, *, contract_digest=CHECKOUT_DIGEST):
    """Write the executable stand-in into ``directory`` (outside the checkout); return its path.

    ``contract_digest`` is what its ``--describe`` states: this checkout's by
    default, another string for a helper built from another contract text, or
    None for one built before ``--describe`` carried the digest.
    """
    path = Path(directory) / "sightcircuit-camera-helper-fake"
    template = SHEBANG_INSTALL if contract_digest == CHECKOUT_DIGEST else SHEBANG_INSTALL_DIGEST
    path.write_text(template.format(python=python, root=str(ROOT), digest=contract_digest))
    path.chmod(0o755)
    return path


def describe():
    """``--describe``: the build facts on stdout, as the helper writes them; no connect, no camera, exit 0."""
    # Its backend is named for what it is: the validate modes, which require the compiled fake, still refuse it.
    record = {"report_kind": "sightcircuit_camera_helper", "event": "describe", "backend": "stand_in",
              "build_commit": fake_export.BUILD["commit"]}
    if DESCRIBED_DIGEST is not None:
        record["contract_digest"] = (fake_export.BUILD["contract_digest"] if DESCRIBED_DIGEST == CHECKOUT_DIGEST
                                     else DESCRIBED_DIGEST)
    sys.stdout.write(json.dumps(record) + "\n")
    sys.stdout.flush()
    return 0


def note(event, **fields):
    sys.stderr.write(json.dumps({"report_kind": "sightcircuit_camera_helper", "event": event, **fields}) + "\n")
    sys.stderr.flush()


def emit(data):
    sys.stdout.buffer.write(data)
    sys.stdout.buffer.flush()


class Stopper:
    """Stop signals blocked and collected between writes, as the helper collects them between SDK calls.

    Blocking (not handling) them means no window in which a SIGTERM reaches
    the default disposition, interpreter shutdown included. A ``deaf``
    stopper blocks them and never looks, so only SIGKILL ends it.
    """
    STOPS = {signal.SIGTERM, signal.SIGINT, signal.SIGHUP, signal.SIGQUIT}  # The helper's stop signals.

    def __init__(self, deaf=False):
        self.signal = None
        self.deaf = deaf
        signal.pthread_sigmask(signal.SIG_BLOCK, self.STOPS)

    def poll(self):
        if not self.deaf and self.signal is None:
            info = signal.sigtimedwait(self.STOPS, 0)
            if info is not None:
                self.signal = info.si_signo
        return self.signal is not None

    def wait(self, seconds):
        """Wait up to ``seconds``; True when a stop signal arrived (and was consumed)."""
        if self.deaf:
            time.sleep(seconds)
            return False
        if self.poll():
            return True
        info = signal.sigtimedwait(self.STOPS, seconds)
        if info is not None:
            self.signal = info.si_signo
        return self.signal is not None


def parse(argv):
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--export-frames", action="store_true")
    parser.add_argument("--fps", type=int)
    parser.add_argument("--max-seconds", type=int)
    parser.add_argument("--max-frames", type=int)
    parser.add_argument("--cameras", default="0,1")
    parser.add_argument("--parent-confirmed", action="store_true")
    parser.add_argument("--fake-scenario", default="valid")
    parser.add_argument("--fake-clock", choices=("real", "virtual"), default="real")
    parser.add_argument("--fake-linger", type=float, default=0)
    parser.add_argument("--fake-term-delay", type=float, default=0)
    parser.add_argument("--fake-first-frame-delay", type=float, default=0)
    parser.add_argument("--fake-close-stdout", action="store_true")
    parser.add_argument("--fake-exit", type=int, default=None)
    parser.add_argument("--fake-report-pid", action="store_true")
    parser.add_argument("--width", type=int, default=fake_export.WIDTH)
    parser.add_argument("--height", type=int, default=fake_export.HEIGHT)
    parser.add_argument("--stride", type=int, default=None)
    try:
        return parser.parse_args(argv)
    except SystemExit:
        return None


class Leaving:
    """How the stand-in leaves: the slow stop (once), then the closed stdout, the linger and the exit code."""

    def __init__(self, args, stopper):
        self.args, self.stopper, self.delayed = args, stopper, False

    def slow_stop(self):
        if self.stopper.signal is not None and self.args.fake_term_delay and not self.delayed:
            self.delayed = True
            time.sleep(self.args.fake_term_delay)

    def leave(self, code):
        if self.args.fake_close_stdout:
            sys.stdout.flush()
            os.close(1)
        if self.args.fake_linger:
            self.stopper.wait(self.args.fake_linger)
        self.slow_stop()
        return code if self.args.fake_exit is None else self.args.fake_exit


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if list(argv) == ["--describe"]:
        return describe()
    args = parse(argv)
    if args is None or not args.export_frames or None in (args.fps, args.max_seconds, args.max_frames):
        note("final", reason="invalid_arguments", exit_code=EXIT_INVALID_ARGUMENTS)
        return EXIT_INVALID_ARGUMENTS
    scenario = args.fake_scenario
    if os.environ.get("FAKE_CAMERA_LAUNCH_FILE"):  # A test's hold: launched, not yet ready (nor armed), for a while.
        Path(os.environ["FAKE_CAMERA_LAUNCH_FILE"]).write_text(str(os.getpid()))
        time.sleep(float(os.environ.get("FAKE_CAMERA_LAUNCH_HOLD_SECONDS", "8")))
    # As the helper: no core file, said on stderr before any record or packet (``silent_exit`` writes nothing at all).
    if scenario != "silent_exit":
        note("protection", **(dict.fromkeys(coredump.FIELDS, False) if scenario == "unprotected"
                              else coredump.forbid_core_files()))
    # As the helper, stop signals are collected, never delivered to the default disposition; the deaf scenario ignores
    # them. The mask changes this process: run as a program only (the tests exec the installed file).
    stopper = Stopper(deaf=scenario == "hang_deaf")
    leaving = Leaving(args, stopper)
    limits = {"fps": args.fps, "max_seconds": args.max_seconds, "max_frames": args.max_frames}
    cameras = tuple(int(item) for item in args.cameras.split(","))
    cameras = {"right_camera": (1,), "both_cameras": (0, 1)}.get(scenario, cameras)  # Not what was asked for.
    end_after_two = scenario.split(":", 1)[1] if scenario.startswith(("end:", "after_end:")) else None
    stride = args.stride or args.width * 3 + 8
    if scenario.startswith("invalid:"):
        emit(fake_export.INVALID[scenario.split(":", 1)[1]][0]())
        note("final", reason="fake_invalid_stream", scenario=scenario)
        return leaving.leave(0)
    if scenario == "refuse" or not args.parent_confirmed:  # As the helper: no informed start, no export.
        note("final", reason="confirmation_required", exit_code=EXIT_REFUSED)
        return EXIT_REFUSED
    if scenario == "silent_exit":
        return 2
    if scenario == "undecided":
        emit(fake_export.undecided_stream(limits=limits, cameras=cameras))
        note("final", reason="watchdog", exported=0, exit_code=0)
        return 0
    note("ready", backend="fake", limits=limits)
    if scenario == "hello_noise":
        note("hello", camera_count=2, offline_cal_source="fake", offline_cal_size=4321, offline_cal_sha256="c" * 64,
             intrinsics={"fx": 1234, "fy": 1235, "cx": 617, "cy": 618})
    echoed = dict(limits, max_frames=limits["max_frames"] + 1) if scenario == "wrong_limits" else limits
    build = dict(fake_export.BUILD, fake_pid=os.getpid()) if args.fake_report_pid else dict(fake_export.BUILD)
    emit(fake_export.encode(fake_export.ready_header(limits=echoed, cameras=cameras, build=build)))
    if os.environ.get("FAKE_CAMERA_READY_FILE"):  # A test's marker: the ready packet is out, the export under way.
        Path(os.environ["FAKE_CAMERA_READY_FILE"]).write_text(str(os.getpid()))
    if scenario == "stderr_noise":
        sys.stderr.write("plain text the helper should never write\n")
        sys.stderr.write("x" * 9000 + "\n")
        for index in range(300):
            note("outcome", call="acquire", outcome="ok", pass_number=index)
    virtual = args.fake_clock == "virtual"
    elapsed_periods = 0  # Virtual clock: frame periods counted instead of slept.
    started = time.monotonic()
    deadline = started + limits["max_seconds"]
    exported, reason = 0, "max_frames"
    stopped_before_frames = bool(args.fake_first_frame_delay) and stopper.wait(args.fake_first_frame_delay)
    if stopped_before_frames:
        reason = "stop_signal"
    while exported < limits["max_frames"] and not stopped_before_frames:
        if elapsed_periods >= limits["max_seconds"] * limits["fps"] if virtual else time.monotonic() >= deadline:
            reason = "max_seconds"
            break
        if stopper.poll():
            reason = "stop_signal"
            break
        exported += 1
        stale = 5_000_000_000 if scenario == "stale_clock" else 0  # Acquired five seconds ago: older than the input limit.
        header = fake_export.frame_header(exported, width=args.width, height=args.height, stride=stride,
                                          camera_index=cameras[(exported - 1) % len(cameras)],
                                          frame_set_sequence=fake_export.frame_set_of(exported, cameras),
                                          monotonic_ns=time.monotonic_ns() - stale)
        emit(fake_export.encode(header, fake_export.pixels(exported, args.width, args.height, stride)))
        if scenario == "headset_removed" and exported == 2:
            reason = "headset_removed"
            break
        if end_after_two is not None and exported == 2:
            reason = end_after_two
            break
        elapsed_periods += 1
        if stopper.poll() if virtual else stopper.wait(1 / limits["fps"]):
            reason = "stop_signal"
            break
    if scenario == "no_end":
        note("final", reason="fake_no_end")
        return 0
    if scenario in ("hang", "hang_deaf"):
        note("hanging")
        while not stopper.wait(3600):
            pass
        reason = "stop_signal"
    if reason != "stop_signal" and stopper.signal is not None:
        reason = "stop_signal"
    leaving.slow_stop()
    emit(fake_export.encode(fake_export.end_header(exported, reason=reason)))
    if scenario.startswith("after_end:"):  # A packet after the end: the reader refuses it.
        emit(fake_export.frame_packet(exported + 1, camera_index=cameras[0]))
    note("final", reason=reason, exported=exported, exit_code=0)
    if reason == "stop_signal":
        return leaving.leave(EXIT_CANCELLED)
    return leaving.leave(1 if scenario == "exit_failure" else 0)


if __name__ == "__main__":
    sys.exit(main())
