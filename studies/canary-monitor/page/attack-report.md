# canary-monitor.html: attack report

Page tested: `canary-monitor.html`, 195,707 bytes, SHA-256
`257491911805842c0a1c338ec4510cb93afed3664f3c0e2ff1167a0185b16353` (unchanged by this review). Tested
2026-12-06 in a cloud session: headless Chromium through Playwright, file:// URL, deviceScaleFactor 1.
Script: `attack/attack.js` (`node attack.js` from `attack/`); output in `attack/attack-output.txt` and
`attack/attack-results.json`; screenshots in `attack/`. 42 of 44 checks came out as expected. The two others are
the forced-colours failure (F1) and a numeric-keypad result that turned out to be correct behaviour (N1).

## Picture bytes

- I decoded the base64 block from the file myself (Python and Node, whitespace removed, strict decoding). It gives
  133,495 bytes with SHA-256 `c8f0a677a1356569e2ce71d2fa88c1030c0ae57ecf5e14170e02d9a86a20dcb4`, the pinned value.
  The bytes are identical to `<checkout>/.cache/sightcircuit/evaluation/darknet-horses.jpg`, which has
  the same hash (`sha256sum`). The page file is exactly `template.html` with the base64 inserted at the marker.
- The page's own check really hashes these bytes. Four tampered copies were each tried with WebCrypto and with the
  page's JavaScript SHA-256 (`crypto.subtle` removed): one byte flipped in the middle, one flipped near the end, one
  byte appended, one byte cut. All eight showed the red warning (`data-check="bad"`), left the `<img>` with no
  `src`, and stayed on the set-up screen after Enter and three nexts. The untampered page through the JavaScript
  fallback reports the pinned hash and starts. The `<img>` gets a `blob:` URL made from the same checked
  `Uint8Array`, and its size must be 773 x 512.

## Findings

### must_fix

**F1. With Windows "contrast themes" (forced colours) set to a light theme, every black slide is pure white.**
- Reproduce: `page.emulateMedia({ forcedColors: 'active', colorScheme: 'light' })`, then Enter. All 2,073,600
  pixels at 1920x1080 are non-black. The computed `background-color` of `body` and `#show` is
  `rgb(255, 255, 255)`, and the picture's letterbox bars on slides 3 to 10 are white too (screenshot
  `attack/shot-forced-colors-light-slide1.png`). With a dark contrast theme the slides stay black. Without forced
  colours they are black in both light and dark colour schemes.
- Why it matters: the page exists to make slides 1 and 2 black. A white screen is not the "dark screen" the study
  tested (section 0.5), and a bright frame round the picture differs from the procedure's picture "on black".
  Any owner who uses a light contrast theme for accessibility would get it, and the page cannot tell them.
- Exact correction: in the `<style>` block of `template.html`, before `html, body {`, add
  `html, body, #show, #picture { forced-color-adjust: none; }` and rebuild. I checked this on a patched copy
  (`attack/patched-forced-colors.html`, identical apart from that line). Under the same emulation, `body`, `#show`
  and the picture's background are `rgb(0, 0, 0)`. Repeat the build's pixel tests with forced colours active.

### should_fix

**S1. The set-up text "Extra presses at the start or at the end do nothing." can be read as "stray presses before
the cue are harmless".**
- A careful non-technical reader can take "at the start" to mean "before the cue". In fact one early "next" moves
  to slide 2 (still black), and two early presses put the horses on screen. This is exactly the failure that section
  1 (K) says is not tolerated.
- Exact correction: replace that `<li>` with: `Pressing previous on the first black screen, or next on the last
  picture screen, does nothing. Pressing next before the cue is not harmless: one early press still leaves the
  screen black, two early presses put the picture on.`

**S2. The page ignores mouse clicks, but procedure K3 allows a mouse as a last resort.** So the page does not
"behave exactly like that show" for a mouse user.
- Reproduce: start the show, then left-click, double-click and use the wheel. The slide stays at 1 (by design;
  build test 35, and this script's section 11). In a slide program a left click is "next".
- Why it matters: an owner who follows K3 with a mouse loses the positive control. The set-up page does say that
  clicks do nothing, but the procedure says otherwise.
- Exact correction (preferred, no change to the page's behaviour): in K3, used with this page, replace "A mouse only
  if nothing else is at hand, and then with the program's "menu on right click" option off and the wheel not
  touched." with "A keyboard if no presenter is at hand (right arrow next, left arrow previous); a mouse cannot be
  used with this page." In the page's "Keys during the show" list, add: `A mouse cannot move the show: use the
  presenter or the keyboard.`

**S3. The set-up screen does not say which screen the page must be on, or that it should be alone in its window.**
- `requestFullscreen` makes the page full screen on the display that holds the browser window. If the window is on
  the laptop's own screen when Enter is pressed, the laptop goes black and the monitor shows the desktop. If the page
  later drops out of full screen, other tabs' titles and the browser frame appear.
- Exact correction: make this the first item under "Start", before "Press Enter": `Open this page in its own browser
  window with no other tabs, and move that window onto the monitor that faces the seat.` Change the second item to
  start: `Press Enter to start. This monitor turns black.`

**S4. "Every other key ... do nothing" overstates what the page controls. A presenter's extra buttons can take the
monitor out of the show.**
- The page cannot block keys that the browser or the operating system handles first: Escape in real full screen
  (the browser leaves full screen; the page keeps its slide, tested with `exitFullscreen()`), F11, the Windows or
  Command key (the Start menu opens over the show), Alt+Tab, Alt+Space, Ctrl+W, Alt+F4 and Cmd+Q. Many wireless
  presenters have a "start/stop show" button that sends F5 or Shift+F5 and Escape in turn, and a "blank" button that
  sends B or ".". F5, B and "." do nothing (tested; synthetic events). The Escape from such a button leaves full
  screen. Then the "black" monitor shows the browser frame, the tab strip and the taskbar. On a picture slide, the
  picture shrinks into the window, which may make it smaller than the distance window assumes.
- Exact correction, page text: replace `Every other key, mouse clicks and the mouse wheel do nothing.` with `Every
  other key, mouse clicks and the mouse wheel do not change the screen. Escape and the computer's own keys (for
  example the Windows key, Alt+Tab, Ctrl+W, F11) can take the page out of full screen or away from the screen. Use
  only the presenter's next and previous buttons.`
- Exact correction, procedure K3 and K4: add to K3 `If the presenter has a start/stop, blank-screen or laser
  button, cover it with tape.` and to K4 `Check that the show is still full screen after the presses (no browser
  frame or taskbar on the monitor).`
- A page-side option, not recommended without a check on a real browser: on a next or previous press while
  `showing` and not full screen, call `requestFullscreen()` again (the key press counts as user activation). The
  cost is that the browser's "Press Esc to exit full screen" notice appears on the monitor each time, possibly at
  the cue.

**S5. The first sentence suggests that one press shows the horses.**
- `shows a public picture of horses when the person in the headset presses "next"`. Replace with: `shows a public
  picture of horses after the person in the headset presses "next" three times`.

### note

- **N1. On the numeric keypad with Num Lock off, keys 3 and 6 act as next and 9 and 4 as previous.** The browser
  reports them as `PageDown`, `ArrowRight`, `PageUp` and `ArrowLeft` (seen: `Numpad3=PageDown`,
  `Numpad6=ArrowRight`, `Numpad9=PageUp`). This is correct: they are those keys. A keyboard user pressing by touch
  should know it. No change needed.
- **N2. Escape presses do not have to be consecutive.** Escape, next, Escape, previous, Escape within 2 s returns to
  the set-up screen. The other presses still move the slide. This is harmless and matches the text loosely; it
  could say "three Escape presses within two seconds".
- **N3. A reload, or a closed tab reopened, brings back the set-up screen.** It is lit: dark grey with white text and
  a green box. Next and previous then do nothing until Enter (tested: three nexts after reload leave `data-slide=0`).
  No horse can appear, but the positive control is lost and the monitor is not black. F5, Shift+F5, Ctrl+R, Alt+Left
  and Backspace did not reload or navigate in this test (synthetic). Back after navigating away also gave the set-up
  screen (no back-forward cache for file://). Possible addition to the set-up text: `If this screen appears during
  the run, do nothing until the run is over.`
- **N4. Enter pressed while the picture is still being checked is ignored and not remembered.** Tested with the hash
  delayed by 800 ms. The owner has to press Enter again after "Picture checked". In practice the check takes
  milliseconds. Shift+Enter also starts the show (only Ctrl, Alt and Meta are excluded); harmless.
- **N5. A possible light flash while loading.** The black background comes from the `<style>` in `<head>`; before
  the first paint the browser may show its default white canvas briefly. I could not catch it in headless
  screenshots. It happens only at load or reload, never between slides. Adding
  `<meta name="color-scheme" content="dark">` in `<head>` makes Chromium's first canvas dark. The set-up screen has
  explicit colours, so it would not change.
- **N6. A browser in another language may offer to translate the page** (a bubble near the address bar, outside
  full screen). Optional: `<html lang="en" translate="no">` and `<meta name="google" content="notranslate">`.
- **N7. ArrowDown and ArrowUp are ignored.** A slide program treats them as next and previous, and a few presenters
  send them. K4's dry run with the real presenter catches this. Adding them to `NEXT_KEYS` and `PREVIOUS_KEYS` would
  match a slide program and adds no new way to jump. Home, End, digits plus Enter, N, P, Backspace, B, "." and W are
  ignored; that is safer than a slide program, where End jumps to the last slide (the picture).
- **N8. The browser's own full-screen notice** ("Press Esc to exit full screen", near the top) appears for a few
  seconds after Enter. The page cannot control it. The show is started before the headset goes on, so it has gone
  by the run. Some browsers also show an exit button when the pointer reaches the top edge.
- **N9. The cursor.** `cursor: none` applies under `html.showing`, but some systems keep showing a stationary pointer
  until the mouse moves. Headless screenshots do not draw a cursor, so this is untested. P3 ("cursor hidden or off
  the screen") still applies.

## What held (no finding)

- **No early picture.** A per-animation-frame monitor (computed `display` of `#picture` and `#show` against
  `data-slide`, on every frame) never saw the picture while the slide was below 3. It ran through rapid presses,
  20 auto-repeats of a held PageDown (`repeat: true`), ArrowRight held while Space went down (two presses: slide 3,
  as documented), a viewport resize during a held key, synthetic blur, focus, visibility and resize events, another
  tab brought to the front and back, and leaving full screen.
- **No other key moves the show from slide 1, and none reloads it.** Checked one at a time: F5, Shift+F5, Ctrl+R,
  b, B, ".", ",", w, Home, End, Tab, Shift+Tab, Enter, Backspace, ArrowDown, ArrowUp, n, p, 3, "3" then Enter,
  Ctrl+= / Ctrl+- / Ctrl+0, Alt+Left/Right, Ctrl+Right, Meta+Right, Escape once and twice, F1, F3, F6, F7, F12,
  Ctrl+F, Ctrl+A, "/", "'", ContextMenu, media keys, Insert, Delete, NumpadEnter. A marker variable survived, so
  there was no reload.
- **Black slides stay pure #000 apart from F1:** after a text selection and Tab presses on the set-up screen, and
  after a right click, a double click and the wheel on slide 1. With every attack on slides 1 and 2, the screen
  showed no focus ring, scroll bar, selection or tooltip.
- **Fit.** At 1080x1920 the picture is 1080x716 at y 602 to 1317. At 3440x1440 it is 2174x1440 at x 633 to 2806.
  At 1920x1200 it is 1812x1200, and at 800x600 it is 800x530. Each is whole, centred and within 1 px of the
  unstretched fit. It stays fitted after a resize to 400x100 and back (`attack/shot-1080x1920-slide3.png`,
  `attack/shot-3440x1440-slide3.png`).
- **Ends.** Previous ten times (mixing ArrowLeft and PageUp) from each of slides 1 to 10 gives slide 1, all pixels
  #000. 40 nexts stop at slide 10 with the picture shown.
- **Refusals do not break the show.** A wake lock and `requestFullscreen` and `exitFullscreen` that throw
  synchronously: the show runs, Escape x3 leaves, no console error. A wake lock granted after the show had stopped
  is released without error.
- **Offline, and no requests.** In a Playwright context with `offline: true` the picture shows. The only requests
  are the page file and the in-page `blob:` URL. The source, with the base64 removed, has no `http(s):`, `ws:`,
  `//host`, `<link>`, `<iframe>`, `<a>`, `url(`, `@import`, `fetch`, XHR, beacon, WebSocket, storage, cookie,
  service worker or navigation call. A CSP meta tag (`default-src 'none'; connect-src 'none'`) blocks any network
  load as a second line of defence.

## Could not test here

- Real full screen on a desktop browser: whether a real Escape is passed to the page, how F11 and element full
  screen interact, and the full-screen notice. Playwright's keys are synthetic and skip the browser's own key
  handling. For the same reason, whether a real F5 or Ctrl+R reloads is general knowledge only (Chromium and Firefox
  honour `preventDefault`).
- A real wireless presenter: which keys its buttons send, whether a held button sends repeats or separate presses,
  and whether a press after a long idle is lost.
- Firefox, Safari and Edge (not installed; nothing may be installed). Windows contrast themes were only emulated
  (F1), as was the high-contrast mode in other browsers.
- A real monitor, a real cursor, a sleeping or dimming display, and the wake lock being granted (headless only shows
  the refusal and stub paths). OS-level keys (the Windows key, Alt+Tab, notifications taking focus).
