# Row L30: what can click the camera guide's Stop during a run

Coordinator's study, 2026-12-08, cloud reading only (no device step). Code read at
main 18393cd; `sightcircuit/commands/camera_guide.py` and `sightcircuit/camera/guide.py`
are unchanged since 779f0e7, the build on the Frame.

## The event (E115, Part D)

`monitor-canary-01`: status `stopped`, reason `stop_requested`, `guide.ended_by:
stop_button`, `helper_end: stop_signal`, helper elapsed 26.569 s of 30, 133 frames.
The reader was ready 363.6 ms after the Start click, and the `in_view` mark came
14,405.0 ms after Start. The owner answered "It ended by itself" by a click. Asked
afterwards in chat whether they could have pulled the trigger, they typed "No, I didn't
press the trigger". The presenter's receiver was on the lab PC, which drove the monitor.

## What the code allows

1. **Only `clicked` sets `stop_button`.** `ENDED_STOP` is set at one place,
   `stop_button.clicked` → `guarded(stop_run(ENDED_STOP))`. The other routes to
   `stop_run` set other reasons: the window's close gives `window_closed`
   (`closeEvent`), a signal gives `signal` (`tick`). The validation clicker
   (`QTest.mouseClick` in the flow class) runs only in `--validate`, offscreen, and
   never in a device run.
2. **No key reaches it.** `PointerButton` ignores `keyPressEvent` and `keyReleaseEvent`.
   The button has `Qt.NoFocus` and is not auto-default, "Stop" has no `&` mnemonic, and
   the module has no `QShortcut`.
3. **Only a left-button press and release on Stop itself.** `QAbstractButton` emits
   `clicked` only for the left mouse button, and only when the press began on that
   button and the release ends on it. A right or middle click does nothing. A press
   begun on Start (another page and another band, see 4) cannot end as a click on
   Stop. A press made while Stop was disabled is ignored. Under Qt, touch input that
   is not accepted as touch is turned into exactly such a left press and release, so
   a tap or a pinch delivered as touch or as a mouse would also count.
4. **Stop is not where Start was.** Consecutive screens alternate their buttons
   between an upper and a lower band (`show_phase`, `Page.place`), so the run
   screen's row is in the other band from the notice page's [Start, Cancel]. In the
   canary the step button has no text and is hidden but keeps its room, so Stop is
   the only visible button, in the right half of its row.
5. **The guard does not cover it.** Stop is dead for `GUARD_MS` = 1,200 ms after the
   run screen appears and live from then on, except while stopping. It stays live
   after the script has finished, until the helper ends, because the wearer must
   always be able to stop.
6. **What the screen said then.** The canary's two steps go by the clock: 14,000 ms
   out of view, then 10,000 ms in view. The script therefore finished about
   24.4 s after Start (363.6 + 14,041.3 + 10,000 ms). From then on the run screen
   shows `TEXT_FINISHED`, "That is all. The run ends by itself", with Stop still live
   and red beside it. The Stop came about 26.2 s after Start (helper elapsed 26.57 s,
   less the time before the reader was ready), **about 1.8 s after that text
   appeared**. The 12 s after the cue that E115 gives is the same moment.
7. **Nothing records the click itself.** The report has `ended_by` and, from the
   helper, its elapsed time and `stop_signal`. It has no click time, no mouse button,
   no device or source of the event, no position and no press length. The run-screen
   log (`run_screen_log`) is kept only for the validation checks and is not in the
   report.

## Candidate causes, ranked

| Rank | Cause | For | Against or unknown |
|------|-------|-----|--------------------|
| 1 | A left click through the controller that the wearer did not notice or remember: the trigger, or another control that the gamescope session's Steam Input layout binds to the left mouse button. The wearer may have lowered the controller with the ray still on the window when the screen said "That is all". | Only a left press and release on Stop can give the result (points 1 to 3). It came 1.8 s after the screen said the run was over, with Stop the only button. The wearer held the controller in one hand throughout (card: "the controller in the other hand"). | The owner typed that they did not press the trigger. Which other controls the Frame's gamescope layout binds to a left click has not been read. |
| 2 | Hand-tracking or gaze input delivered as a pinch or tap (touch or synthesized mouse), from the hand holding the presenter or the controller. | Point 3: Qt turns such input into the same left press and release. Pressing a presenter button with the thumb is close to a pinch. | Not known whether the Frame offers hand-tracking or gaze selection in the gamescope session, or whether it was on. No log of it has been read. |
| 3 | Another pointer device on the Frame: a paired Bluetooth mouse, touch surface or remote. | Any such device gives a left click. | None is known. The presenter's receiver was on the lab PC, since the monitor answered its presses, so the presenter is excluded. |
| 4 | A software route other than `clicked`. | — | Excluded by reading (point 1): every other route records another `ended_by`. |
| 5 | A key: presenter, keyboard or controller bound to a key. | — | Excluded by reading (point 2). |

Cause 1 is the most likely by the code and the timing. Nothing recorded so far
separates 1, 2 and 3.

## What the acceptance card should say

1. **Before the sitting, read-only (the owner's word, in the Frame manager's
   session):** which controller inputs the gamescope session binds to the left mouse
   button for the window's process (Steam Input's active layout), and whether hand
   tracking or gaze selection is on. List any paired Bluetooth input device.
   Nothing is changed.
2. **In the run's briefing:** "After you click Start, point the controller down and
   away from the window and keep your fingers off its buttons until the window says
   the run has ended. 'That is all. The run ends by itself' is not the end: Stop is
   still there until the result page." This is a briefing line on the card, not a
   change to the window's words.
3. **After the run, one more question in the after-dialog:** "After Start, did you
   click or touch anything in the window, or did a button press happen that you
   did not mean?" with "No" / "Yes" / "Not sure".
4. **How the result is read:** a run that ends `stop_button` after its last step's
   recording is complete is read on its counts. The record states the stop, as E115
   did. A run that ends `stop_button` before then does not pass that step.

## A code change, as a plan only (needs its own row, review and the owner's word on any rebuild)

The smallest change that would name the source next time records the click, with no
pixels:

- In `PointerButton`, override `mousePressEvent` and `mouseReleaseEvent`, calling the
  base class first so the behaviour is unchanged. Keep the last press and release of
  each consequential button (Start, the step button, Stop, Cancel): `clock()` at
  each, `event.button()`, `event.source()` (Qt's `MouseEventNotSynthesized`,
  `SynthesizedBySystem`, `SynthesizedByQt`), `event.pointingDevice().type()` and
  `.name()` (mouse, touchscreen, touchpad or other), and the position in the window,
  as fractions of its width and height and rounded to 0.01.
- In the report's `guide` block, add `stop_click` when `ended_by` is `stop_button`:
  milliseconds after the Start click and after the reader was ready, the run-screen
  state at the click (`waiting`, `recording` or `finished`), the press-to-release
  milliseconds, the button, source, device type and name, and the position. This
  raises the guide block's own schema version.
- Tests: an offscreen `QTest.mouseClick` on Stop fills `stop_click` with
  `MouseEventNotSynthesized` and a mouse device. A synthesized touch tap
  (`QTest.touchEvent`) gives the touchscreen type. A key press on Stop still does
  nothing. Every existing test still passes.
- The device type and name tell whether the click was mouse-like (the controller via
  Steam Input), touch (hand tracking or a touch surface) or another named device.
  The state and timing tell whether it fell after "That is all".

This is a change to the window's code and its report, so it needs a rebuild on the
Frame before the acceptance sitting would carry it. Whether to make it now, or to rely
on the card's points 1 to 3, is the owner's decision.
