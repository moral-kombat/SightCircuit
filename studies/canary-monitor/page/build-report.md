# canary-monitor.html: build report

Built 2026-12-06 in a cloud session. Nothing in any repository was changed; everything is in
`S/canary/page/`.

## Files

| File | What it is |
|---|---|
| `canary-monitor.html` | The page handed to the owner (195,707 bytes, SHA-256 `257491911805842c0a1c338ec4510cb93afed3664f3c0e2ff1167a0185b16353`). |
| `template.html` | The page without the picture; `build_page.js` inserts the picture's base64 at `__PICTURE_BASE64__`. |
| `build_page.js` | `node build_page.js`: checks the picture's SHA-256 in Node, then writes `canary-monitor.html`. |
| `test_page.js` | `node test_page.js`: the Playwright tests; writes `test-results.json`, `setup-text.txt` and three screenshots. |
| `test-output.txt`, `test-results.json` | Output of the last run (48/48 passed). |
| `shot-setup.png`, `shot-slide3-1920x1080.png`, `shot-tampered.png` | Screenshots at 1920x1080, deviceScaleFactor 1. |

The picture: `<checkout>/.cache/sightcircuit/evaluation/darknet-horses.jpg`, 133,495 bytes, JPEG
773 x 512, SHA-256 `c8f0a677a1356569e2ce71d2fa88c1030c0ae57ecf5e14170e02d9a86a20dcb4` (checked with `sha256sum`
and again in `build_page.js`). The embedded base64 decodes to exactly these bytes (test 1).

## How the page works

- The picture is a base64 block inside `<script type="application/octet-stream">` (not run). On load the page
  decodes it, hashes it with `crypto.subtle.digest("SHA-256")`, or with a plain JavaScript SHA-256 where WebCrypto is
  missing or fails, and compares with the pinned value. Only if it matches does it make a `blob:` URL from **the same
  checked bytes** and load it into the one `<img>`; it also requires the decoded size to be 773 x 512. Until then
  Enter does nothing. Mismatch or any failure: red warning, the page refuses to start.
- State: `showing` (false on the set-up screen) and `slide` (1 to 10). Rendering is only a class on `<html>`: slides
  1 and 2 hide the image (display none) over a `#000` full-viewport layer; slides 3 to 10 show it
  (`position:absolute; inset:0; width/height:100%; object-fit:contain`, black background). No transitions,
  animations or timers anywhere in the page.
- Enter (not repeated, no Ctrl/Alt/Meta) on the set-up screen starts at slide 1 and calls `requestFullscreen`
  (with `webkitRequestFullscreen` fallback) and `navigator.wakeLock.request("screen")`, each in try/catch with the
  promise's rejection caught. The wake lock is asked for again when the page becomes visible after the browser
  dropped it; that never touches the slide.
- During the show a capture-phase `keydown` handler calls `preventDefault` for every key except F11 (so Space, Tab,
  F5, arrows etc. cannot scroll, move focus or reload where the browser lets a page block them), ignores
  `event.repeat`, ignores keys with Ctrl/Alt/Meta, and handles: ArrowRight/PageDown/Space next (stops at 10),
  ArrowLeft/PageUp previous (stops at 1), Escape: keeps the last three Escape times and returns to the set-up
  screen when the three lie within 2,000 ms (also leaves full screen and releases the wake lock). Every other key
  does nothing.
- Mouse/touch: `mousedown`, `mouseup`, `click`, `dblclick`, `auxclick`, `contextmenu`, `selectstart`,
  `dragstart`, `pointerdown/up`, `touchstart/move/end`, `gesturestart` and `wheel` are cancelled and stopped in the
  capture phase (non-passive) during the show. `cursor:none`, `user-select:none`, `touch-action:none`,
  `overflow:hidden` on html/body; a scroll listener puts the page back at 0,0 if anything ever scrolled it.
- Visibility, focus, resize and `fullscreenchange` have no handler that changes the slide.
- A `Content-Security-Policy` meta tag (`default-src 'none'; img-src data: blob:; connect-src 'none'; ...`) blocks
  any network load as a second line of defence; the source has no URL, link, font, script source or storage call.

## Test results (Chromium 153.0.8010.12 headless, Playwright 1.63.0, file:// URL)

Last run: 48 of 48 passed (`test-output.txt`).

| # | Test | Result | Detail |
|---|---|---|---|
| 1 | embedded bytes hash to the pinned value (Node) | PASS | sha256 c8f0a677a1356569e2ce71d2fa88c1030c0ae57ecf5e14170e02d9a86a20dcb4, 133495 bytes, identical to the file: true |
| 2 | page source holds no external reference and no storage use | PASS | matches: [] |
| 3 | page computes the pinned SHA-256 with WebCrypto and says so | PASS | webcrypto: c8f0a677a1356569e2ce71d2fa88c1030c0ae57ecf5e14170e02d9a86a20dcb4; status "Picture checked: it is the public picture. Press Enter to start." |
| 4 | before Enter no picture element is visible (set-up screen shown) | PASS | picture visible: false, set-up visible: true |
| 5 | set-up screen screenshot taken | PASS | shot-setup.png |
| 6 | next keys on the set-up screen do not start the show | PASS |  |
| 7 | without WebCrypto the JavaScript SHA-256 gives the pinned value | PASS | ok javascript c8f0a677a1356569e2ce71d2fa88c1030c0ae57ecf5e14170e02d9a86a20dcb4 |
| 8 | 1920x1080 slide 1 (data-slide 1) every pixel #000 | PASS | 1920x1080, non-#000 pixels: 0 |
| 9 | 1920x1080 slide 2 (data-slide 2) every pixel #000 | PASS | 1920x1080, non-#000 pixels: 0 |
| 10 | 1920x1080 slide 3 (data-slide 3) shows the picture unstretched, whole and centred | PASS | non-black box 1630x1080 at (145,0); expected 1630.5x1080.0; aspect 1.5093 vs 1.5098, width error 0.55 px; box(>16) [145,0,1774,1079]; object-fit contain; element 1920x1080; natural 773x512 |
| 11 | 1920x1080 show holds no text and only the picture element | PASS | text "", children 1 |
| 12 | 2560x1440 slide 1 (data-slide 1) every pixel #000 | PASS | 2560x1440, non-#000 pixels: 0 |
| 13 | 2560x1440 slide 2 (data-slide 2) every pixel #000 | PASS | 2560x1440, non-#000 pixels: 0 |
| 14 | 2560x1440 slide 3 (data-slide 3) shows the picture unstretched, whole and centred | PASS | non-black box 2174x1440 at (193,0); expected 2174.1x1440.0; aspect 1.5097 vs 1.5098, width error 0.06 px; box(>16) [193,0,2366,1439]; object-fit contain; element 2560x1440; natural 773x512 |
| 15 | 2560x1440 show holds no text and only the picture element | PASS | text "", children 1 |
| 16 | 1280x1024 slide 1 (data-slide 1) every pixel #000 | PASS | 1280x1024, non-#000 pixels: 0 |
| 17 | 1280x1024 slide 2 (data-slide 2) every pixel #000 | PASS | 1280x1024, non-#000 pixels: 0 |
| 18 | 1280x1024 slide 3 (data-slide 3) shows the picture unstretched, whole and centred | PASS | non-black box 1280x848 at (0,88); expected 1280.0x847.8; aspect 1.5094 vs 1.5098, width error 0.28 px; box(>16) [0,88,1279,935]; object-fit contain; element 1280x1024; natural 773x512 |
| 19 | 1280x1024 show holds no text and only the picture element | PASS | text "", children 1 |
| 20 | 3840x2160 slide 1 (data-slide 1) every pixel #000 | PASS | 3840x2160, non-#000 pixels: 0 |
| 21 | 3840x2160 slide 2 (data-slide 2) every pixel #000 | PASS | 3840x2160, non-#000 pixels: 0 |
| 22 | 3840x2160 slide 3 (data-slide 3) shows the picture unstretched, whole and centred | PASS | non-black box 3262x2160 at (289,0); expected 3261.1x2160.0; aspect 1.5102 vs 1.5098, width error 0.91 px; box(>16) [289,0,3550,2159]; object-fit contain; element 3840x2160; natural 773x512 |
| 23 | 3840x2160 show holds no text and only the picture element | PASS | text "", children 1 |
| 24 | Enter starts the show at slide 1 | PASS |  |
| 25 | next three times from slide 1 lands on a picture slide | PASS | slide 4 |
| 26 | after one stray next the screen is still black (slide 2) | PASS | 1920x1080, non-#000 pixels: 0 |
| 27 | one stray next plus three lands on a picture slide | PASS | slide 5 |
| 28 | three at the cue with one lost (two arrive) lands on a picture slide | PASS | slide 3 |
| 29 | previous ten times from each of slides 1 to 10 lands on slide 1 | PASS | all ten |
| 30 | after previous ten times from slide 10 the screen is black | PASS | 1920x1080, non-#000 pixels: 0 |
| 31 | presses past either end do nothing (no hidden count) | PASS | prev x5 at 1 -> 1; next x25 -> 10; then prev x9 -> 1 |
| 32 | held keys (auto-repeat) count once | PASS | hold right -> 2; synthetic repeat events -> 2; hold left -> 1 |
| 33 | PageDown, Space, PageUp and Left arrow work | PASS | PageDown x2 -> 3, Space -> 4, PageUp -> 3, Left -> 2 |
| 34 | every other key does nothing (incl. F5, Tab, Enter, b, period, Home/End) | PASS | slide 4, page not reloaded: true |
| 35 | mouse clicks, double click, right/middle click and wheel do nothing; context menu and wheel are cancelled | PASS | {"slide":2,"scrollX":0,"scrollY":0,"cursor":"none","selection":"","userSelect":"none","ctxCancelled":true,"wheelCancelled":true,"prevented":true} |
| 36 | cursor hidden and text selection off during the show | PASS | cursor none, user-select none |
| 37 | after the mouse tests slide 2 is still black | PASS | 1920x1080, non-#000 pixels: 0 |
| 38 | visibility, focus, resize, other tab and leaving full screen do not change the slide | PASS | slide after leaving full screen 4, at the end 4; full screen was granted in headless Chromium: true |
| 39 | a single Escape does nothing | PASS | slide 5 |
| 40 | three Escapes spread over more than two seconds do nothing | PASS | slide 5 |
| 41 | Escape three times within two seconds returns to the set-up screen | PASS | {"slide":"0","showing":false,"fs":false,"setupBack":true,"picBack":false} |
| 42 | Enter after returning starts again at slide 1 (black) | PASS |  |
| 43 | full screen and wake lock refused: the show still runs | PASS | slide 4 |
| 44 | full screen request that throws: the show still runs | PASS | slide 4 |
| 45 | touch taps do nothing; touchstart is cancelled | PASS | slide 2, cancelled true |
| 46 | a tampered copy (one byte of the picture changed) refuses to start | PASS | bytes changed: 1; status "Warning: the picture inside this page is not the public picture it should be. The page will not start. Use a fresh copy of the page."; after Enter slide 0, picture visible false |
| 47 | the page makes zero network requests | PASS | requests seen: 21 (page document loads and in-page data/blob: 10); kinds ["the page file","blob:","the tampered copy file"]; outside the page: 0 [] |
| 48 | no console errors or page errors in any test | PASS | [] |

Notes on the tests:

- Pure black: every pixel of the screenshot read back through a canvas; "non-#000" counts any pixel with a channel
  above 0 or alpha below 255. Zero at every viewport for slides 1 and 2, and after the stray press, after ten
  previous from slide 10, and after the mouse tests.
- Unstretched: the bounding box of non-black pixels in the slide-3 screenshot. Its width differs from
  height x 773/512 by 0.55, 0.06, 0.28 and 0.91 px at the four viewports (limit 1 px); it is centred within 1 px and
  matches the contain size within 1 px (fitted by height on 16:9, by width on 1280x1024, black bars elsewhere).
- Network: Playwright saw 21 requests over all tests: the page file itself (and the tampered copy) and the in-page
  `blob:` URL of the checked picture; nothing else, no http(s), no data fetches.
- Tampered copy: one base64 character in the middle of the picture changed, which changes exactly one byte of the
  decoded picture; the copy shows the red warning and Enter does nothing. The copy was deleted after the test.
- Held keys: Playwright's repeated `keyboard.down` sends `repeat: true` events, and synthetic `repeat: true` events
  were dispatched as well; neither advanced.
- Escape: one press does nothing; three presses at 0, 1.1 and 2.2 s do nothing; three quick presses return to the
  set-up screen (picture hidden, not full screen), and Enter then starts again at slide 1, black.
- Headless Chromium granted the full-screen request. Refused full screen (rejected promise, and a thrown
  exception) and a refused wake lock were simulated by stubs: the show ran normally, no console error.
- Visibility/focus: synthetic `blur`, `focus`, `visibilitychange`, `resize`, `pageshow`, a second tab brought to
  front and back, `exitFullscreen()` and two viewport resizes: the slide stayed at 4.
- No console errors or page errors in any test.
- The set-up screen fits without scrolling at 1280x720, 1366x768, 1024x768 and 1920x1080 (separate probe); on a
  smaller window it scrolls (the show itself never scrolls).

## What could not be tested here

- **Firefox and Safari** were not run (not installed; nothing may be installed). The page avoids features that are
  missing in current versions: `inset`, `object-fit`, Blob URLs, `atob`, Promises; full screen falls
  back to the `webkit` prefix; WebCrypto is used where present and the JavaScript SHA-256 otherwise (tested in
  Chromium with `crypto.subtle` removed); the wake lock is feature-detected (Firefox has it from 126, Safari from
  16.4; general knowledge). Whether each browser treats `file://` as a secure context for WebCrypto does not matter
  because of the fallback.
- **The real Escape key in real full screen.** Browsers use Escape to leave full screen and usually do not pass that
  press to the page. Playwright's keys are synthetic and do not take that path (a probe showed one Escape did not
  leave headless full screen). So on a real browser in full screen the wearer's or owner's first Escape probably
  only leaves full screen (the slide does not change, as tested), and three more quick presses return to the
  set-up screen. The page's text says so.
- **Browser shortcuts that a page cannot block**: F11, Ctrl+W, Ctrl+R/Cmd+R, Alt+F4, Alt+Tab, Cmd+Q. F5 is cancelled
  by the page and the test shows no reload, but Playwright's F5 is synthetic, so whether a real F5 reloads in each
  browser is general knowledge only (Chromium and Firefox honour `preventDefault` on F5). Relevant if a presenter's
  "start show" button sends F5, Shift+F5 or Escape: a reload would bring back the set-up screen (text on a dark
  grey screen). Its "black screen" button (often B or period) does nothing. The procedure's K4 dry run with the
  actual presenter catches this.
- **The cursor**: `cursor:none` takes effect once the pointer is over the page; some systems show the pointer until
  the mouse moves. P3's "cursor hidden or off the screen" still applies.
- **Wake lock** in headless is refused or absent; only the refusal path was tested. The device's own sleep and
  screen-saver settings (P3) remain the real safeguard.
- **A real monitor and presenter**, focus after other windows popped up, and the 15-minute idle press (K4) are for
  the owner's dry run. If the browser window loses keyboard focus, presses go elsewhere; the page text says to click
  once on the screen (a click changes nothing).

## The page's own text (set-up screen, exactly as rendered)

```
Monitor picture for the camera check

This page keeps this monitor black, shows a public picture of horses when the person in the headset presses "next", and goes black again when they press "previous".

Picture checked: it is the public picture. Press Enter to start.

This page uses no network and stores nothing. It works without an internet connection.

Start
Press Enter to start. The screen turns black.
If the page does not fill the whole screen after starting, press F11 (or the browser's full-screen key; on a Mac, Control + Command + F).
Keys during the show
Next: Right arrow, Page Down or Space.
Previous: Left arrow or Page Up.
Every other key, mouse clicks and the mouse wheel do nothing. Holding a key down counts as one press.
If the keys do nothing, click once on the screen: a click does not change the screen.
What happens
The show has ten screens. The first two are plain black. The other eight show the picture.
At the cue in the headset, press next three times. The picture appears.
When the camera part ends, press previous ten times. The screen is black again.
Extra presses at the start or at the end do nothing.
Leaving
Press Escape three times within two seconds to come back to this screen. If the page is in full screen, the first press may only leave full screen; then press Escape three times.
Pressing Enter here starts again from the first black screen.

Picture: darknet-horses.jpg, 773 x 512 pixels. Expected SHA-256: c8f0a677a1356569e2ce71d2fa88c1030c0ae57ecf5e14170e02d9a86a20dcb4
```

The status line is replaced by one of (exact strings in the page):

- `Checking the picture...` (while hashing; Enter does nothing)
- `Picture checked: it is the public picture. Press Enter to start.`
- `Warning: the picture inside this page is not the public picture it should be. The page will not start. Use a fresh copy of the page.`
- `Warning: the picture inside this page could not be checked. The page will not start. Use a fresh copy of the page.`

The browser tab title is "Monitor picture for the camera check". The show itself has no text.
