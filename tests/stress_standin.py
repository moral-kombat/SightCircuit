"""Stop the presence watcher's stand-in many times at random moments and count the ones that never leave (not a test).

The loop behind the counts of the stand-in's stop handler
(docs/reference/development-checks.md#the-validation-stand-ins-stop-handler-2026-12-25).
``unittest discover`` ignores it (no ``test_`` prefix); run it by hand:

    python3 tests/stress_standin.py --trials 3000
    python3 tests/stress_standin.py --trials 3000 --tree /path/to/another/checkout

Each trial starts ``sightcircuit.camera.presence_standin.main`` of ``--tree``
(this checkout by default) in a process of its own, with the stand-in's
heartbeat period set to ``--period`` seconds (0.2 ms by default, where the
stand-in's own is 100 ms: it is then inside its wait's critical section far
more often, so a fault of one stop in tens of thousands shows in thousands),
waits for its ``ready`` line, sends SIGTERM after a random delay of up to
``--spread`` seconds and gives it ``--patience`` seconds to leave. One that
does not is asked where it is (SIGUSR1, on which ``faulthandler`` writes its
Python traceback), killed and counted; the first ``--show`` tracebacks are
printed. The last line is the count; the exit status is 0 when every
stand-in left with exit 0 after its ``stop_signal`` line, and 130 when the loop
was stopped (it then prints the count so far). The count moves with what else
the machine does, and a busy machine hides the fault (main's stand-in of
8374d02: 72 never left of 1,500 with two free cores to itself, 2 of 2,500 with
those cores kept busy), so a count of none means something only beside a run
of a stand-in known to lock up, such as that one, in the same session. Nothing
here needs SteamVR or a camera, and the counts are runner-CPU observations on
whatever machine runs them, never Frame measurements.
"""
import argparse
from pathlib import Path
import random
import signal
import subprocess
import sys
import threading
import time

ROOT = Path(__file__).resolve().parents[1]
STANDIN = "sightcircuit/camera/presence_standin.py"
CHILD = ("import faulthandler, signal, sys\n"
         "faulthandler.register(signal.SIGUSR1, all_threads=True)\n"
         "sys.path.insert(0, {tree!r})\n"
         "from sightcircuit.camera import presence_standin\n"
         "if presence_standin.__file__ != {standin!r}:\n"
         "    sys.exit('not the stand-in of --tree: ' + presence_standin.__file__)\n"
         "presence_standin.HEARTBEAT_SECONDS = {period!r}\n"
         "sys.exit(presence_standin.main(['--watch', '--seconds', '60']))\n")


def trial(tree, period, spread, patience):
    """One stand-in, stopped once: ``(left, clean, traceback)``; ``clean`` is exit 0 after its ``stop_signal`` line."""
    child = CHILD.format(tree=str(tree), standin=str(tree / STANDIN), period=period)
    process = subprocess.Popen([sys.executable, "-c", child], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    ready, last = threading.Event(), [""]

    def drain():  # Its heartbeats must be read, or it blocks in a write and not in its wait.
        for line in process.stdout:
            last[0] = line
            ready.set()
    reader = threading.Thread(target=drain, daemon=True)
    reader.start()
    try:
        deadline = time.monotonic() + 30
        while not ready.wait(0.05):
            if process.poll() is not None or time.monotonic() > deadline:  # It died, or it never said it was ready.
                process.kill()
                raise RuntimeError("the stand-in wrote no ready line: " + process.stderr.read()[-400:])
        time.sleep(random.random() * spread)
        process.send_signal(signal.SIGTERM)
        try:
            code = process.wait(patience)
        except subprocess.TimeoutExpired:
            process.send_signal(signal.SIGUSR1)
            time.sleep(0.2)
            process.kill()
            return False, False, process.stderr.read()
        reader.join(5)
        return True, code == 0 and '"stop_signal"' in last[0], ""
    finally:
        if process.poll() is None:
            process.kill()
        process.wait()
        process.stdout.close()
        process.stderr.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tree", type=Path, default=ROOT, help="the checkout whose stand-in is stopped (default: this one)")
    parser.add_argument("--trials", type=int, default=3000)
    parser.add_argument("--period", type=float, default=0.0002, help="the stand-in's heartbeat period, seconds")
    parser.add_argument("--spread", type=float, default=0.01, help="SIGTERM comes up to this long after ready, seconds")
    parser.add_argument("--patience", type=float, default=1.5, help="how long a stand-in has to leave, seconds")
    parser.add_argument("--show", type=int, default=2, help="how many tracebacks of stand-ins that never left to print")
    args = parser.parse_args(argv)
    tree = args.tree.resolve()
    if not (tree / STANDIN).is_file():  # Else the stand-in of the directory this runs in would be stopped instead.
        parser.error(f"--tree has no {STANDIN}: {tree}")
    # SIGTERM as Ctrl-C: the stand-in of the trial in hand is ended on the way out (one that is locked up never leaves).
    signal.signal(signal.SIGTERM, signal.default_int_handler)
    began, stuck, clean, done, stopped = time.monotonic(), 0, 0, 0, False
    try:
        for index in range(args.trials):
            left, ended_clean, traceback = trial(tree, args.period, args.spread, args.patience)
            done, clean = done + 1, clean + ended_clean
            if not left:
                stuck += 1
                if stuck <= args.show:
                    print(f"never left, trial {index}; where it is:\n{traceback[-1500:]}", flush=True)
    except KeyboardInterrupt:  # Ctrl-C or SIGTERM: the stand-in in hand is ended (``trial``), the count so far stands.
        stopped = True
    print(f"{tree / STANDIN}, period {args.period} s: {stuck} never left of {done}; {clean} left with exit 0 "
          f"and their stop_signal line; {time.monotonic() - began:.0f} s"
          + (f"; stopped after {done} of {args.trials}" if stopped else ""), flush=True)
    return 130 if stopped else 0 if stuck == 0 and clean == done else 1


if __name__ == "__main__":
    sys.exit(main())
