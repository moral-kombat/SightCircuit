# canary-monitor.html: fix report

Final page: `canary-monitor.html`, 196,450 bytes, SHA-256
`3ef54b4f3ae1dea3e17d298664189c98da8dd9222d6f18a39a07466d6df3ffa8`.
Before: 195,707 bytes, SHA-256 `257491911805842c0a1c338ec4510cb93afed3664f3c0e2ff1167a0185b16353`.
Embedded picture, decoded from the final file (strict base64): 133,495 bytes, SHA-256
`c8f0a677a1356569e2ce71d2fa88c1030c0ae57ecf5e14170e02d9a86a20dcb4` (pinned value), byte-identical to
darknet-horses.jpg (whose own SHA-256 was checked: same value). No external reference in the source outside the base64.

All changes are in `template.html`; the page was rebuilt with `node build_page.js`. No script logic changed.

## Checked first, then applied
- F1 (must fix), reproduced on the old page: forced colours + light gave body and #show rgb(255,255,255).
  Applied the tester's line `html, body, #show, #picture { forced-color-adjust: none; }`. Now rgb(0,0,0).
- S1: replaced "Extra presses at the start or at the end do nothing." with the tester's wording (one early press
  black, two put the picture on). Behaviour confirmed by test.
- S2 (page part): added "A mouse cannot move the show: use the presenter or the keyboard."
- S3: new first Start item: own window, no other tabs, on the monitor that faces the seat; second item now
  "Press Enter to start. This monitor turns black."
- S4 (page part): replaced "Every other key ... do nothing" with the tester's text, with one change: "Use only the
  presenter's next and previous buttons" became "Use only the next and previous buttons or keys", since the page
  also allows a keyboard.
- S5: first sentence now says "after the person in the headset presses "next" three times".
- N5 (note): added `<meta name="color-scheme" content="dark">` against a white flash at load.

## Not applied, and why
- S2 and S4, procedure parts (K3: keyboard instead of mouse, tape over extra presenter buttons; K4: check the
  show is still full screen after the presses): they belong in ../final.md, outside this task's write area.
  The coordinator should make them. The owner note already tells the owner both things.
- S4 page-side option (re-request full screen on a press): the tester advised against it without a real browser;
  it would put the browser's notice on the monitor at the cue.
- N7 (ArrowDown/ArrowUp as next/previous): a behaviour change not required by the show in section K; K4's dry
  run with the real presenter catches a presenter that sends them. Left for the coordinator.
- N6 (translate="no"): optional, cosmetic, outside full screen. N1, N2, N3, N4, N8, N9: no change needed or
  outside the page's control (N3's "do nothing until the run is over" is in the owner note).

## Tests
- `test_page.js`, extended with 18 checks (section 8): forced colours light and dark: backgrounds black, slides 1
  and 2 pure #000, slide 3 bars pure #000, previous x10 pure #000; the colour-scheme meta; S1 to S5 text;
  S1 behaviour (one early next black, two put the picture on). Result: 66/66 passed (48 old + 18 new), exit 0.
  The same extended tests run against the pre-fix page: 55/66, failing exactly the 11 F1/N5/S1-S5 checks.
- Tester's `attack/attack.js` rerun: 43/44 as expected (was 42/44). The forced-colours check now passes
  (slide 1 non-black 0 of 2,073,600; slide 3 picture box 145..1774 x 0..1079). The one remaining "FAIL" is N1
  (Numpad3/Numpad6 with Num Lock off arrive as PageDown/ArrowRight), which the tester judged correct.
  Old outputs kept as attack/attack-output.before-fix.txt and attack/attack-results.before-fix.json.
- Still untested here (as the tester listed): real full screen and real Escape/F11/F5, a real presenter,
  Firefox/Safari/Edge, a real contrast theme, real cursor, sleep and wake lock, system keys.

Also regenerated: setup-text.txt and shot-setup.png from the fixed page. Written: owner-note.md (22 lines).
