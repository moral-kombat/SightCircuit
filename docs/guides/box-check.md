# Check how well the app's boxes sit (`box_check`)

SteamVR publishes the wearer's view, the room with our boxes in it, as a
virtual video device: the "mirror". `box_check`, the seventeenth command,
looks at that picture for up to a minute while the app is running, and says in
numbers how well the boxes are drawn. The owner asked for it on 2026-12-24:
"Can't we use that display now to troubleshoot and assess how well the boxes
are drawn as a troubleshooting and diagnostic tool?"

It is a second program beside the app, at lower priority, and it only reads.
It changes nothing in the app and shows nothing in the headset. It saves no
picture and has no option to. The mirror does not become the app's input again
([scope](../poc-scope.md#architecture-decisions-2026-11-07)).

**This guide is a procedure, not an approval.** The mirror shows the owner's
room. Reading it on the headset needs the owner's own click in the Frame
manager's session, like every device step. Keeping a picture would need a
separate one.

**Nothing of it has run on the Frame.** It has been checked in the cloud only.

[How it measures, and the report](../reference/mirror.md#checking-the-apps-boxes) ·
[The app, step `LIVE`](camera-hud.md#step-live-the-running-program) ·
[Current work](../live-capture.md#the-running-program-2026-12-22)

## What it tells

- How often a box is **on** its thing (the thing's middle is inside the box),
  only **touching** it, or **off** it: with the head still, and with the head
  turning.
- How far off the boxes are straight ahead, in degrees: sideways, and up or
  down. One degree is about a little finger's width at arm's length.
- How much too far out or in they are toward the edges, in percent.
- How late they are when the head turns, in milliseconds.
- The colour of our lines as the stream shows it, beside the colour we drew.
- The alignment that would put the boxes where the things are, if you tell it
  the run's own.

It does not say whether the names are right.

## Before you start

1. **The owner's click**, in the Frame manager's session, for a check that
   reads the mirror. A click for the app's run alone is not enough.
2. **The app is running in step `LIVE`, and its boxes are up.** The check
   looks for that step's cyan lines; the other steps draw green ones. It
   starts neither the app nor SteamVR.
3. **There are things to look at**: at least three different ones that get a
   cyan box and stay where they are, some straight ahead and some toward the edges,
   high and low. A row of alike things, or a person walking about, is no help.

The commands run on the headset, in the app's folder, in the environment the
app runs in.

## Run it

First look whether the mirror is there. This opens nothing:

```bash
.venv-replay/bin/python scripts/box_check.py
```

Expect `status: discovery_only` and one candidate, so far `/dev/video99`.
Then, with the boxes up:

```bash
.venv-replay/bin/python scripts/box_check.py --capture --device /dev/video99 \
  --seconds 30 --alignment 1.05,1.1,0,0.055,0
```

- `--seconds`: 1 to 60; 30 if left out.
- `--alignment`: the five numbers the app's run was started with. Those above
  are session 2's. Without them it names no better ones; the rest is the same.
- `--detector`: the recognizer that looks for the things, `yolox-nano` if left
  out. It need not be the app's.

While it looks, the wearer keeps the head still for a few seconds, then looks
around at an easy pace, from side to side and up and down, and does both
again. So the things pass through all of the view. The check ends by itself;
Ctrl+C ends it early.

**If the room turns green, grey or black, or freezes, the wearer presses the
app's Stop at once**, as in every run.

## Read the result

Expect `status: checked` and exit 0. The numbers are JSON on stdout. The plain
sentences are in it too, and also come on stderr, so they stay on the screen
when the JSON goes into a file (`> artifacts/NAME.json`). The numbers in this
table are made up:

| It says | It means |
| --- | --- |
| Head still: on the thing in 112 of 120 looks, typically 0.9 degrees apart. | In 112 of 120 comparisons the thing's middle was inside its box. In half of them the two middles were less than 0.9 degrees apart |
| Head turning: on the thing in 90 of 140 looks, typically 2.1 degrees behind. | The same while the head turned, and how far the box trailed |
| Straight ahead the boxes sit in the middle sideways, 0.8 degrees too low up and down. | Every box is off by this much, wherever it is in the view |
| Toward the left and right edge they are 6 % too far out. | Nothing in the middle, and more the further out: 20 degrees from the middle, about 1 degree |
| When the head turns they are drawn about 180 ms late. | A box gets to where its thing is that much later |
| Too few comparisons to say what is wrong. | It saw too little: look longer, at more things |
| Not enough was seen near the upper and lower edge to say how the boxes sit there. | The same for one number alone. It says so rather than guess, and then names no alignment to try |
| Alike things stand side by side: it cannot be told which box belongs to which. | Each box could belong to the thing beside it. Look at other things, or put something else between them |
| Too few different things had a box to say where the boxes sit. | It needs three or more with a cyan box: a white one counts as none. Look at more of them |
| Most of what had a box moved by itself. | A person walking about, for example. It says nothing more then. Look at things that stay where they are |
| The head turned too little to say how late they are. | Turn the head slowly from side to side during the check |
| When the head turns they are drawn 600 ms late or more. | Later than it can measure. The other numbers still count |
| Most of the pictures were the same as the one before: the stream may stand still. | SteamVR did not give new pictures. The other numbers are from the few it gave; run the check again, and if it says so again, send the report to the coordinator |

In the JSON each number under `boxes.fit` has its `error` beside it, and
whether it is `known`, that is, whether it can be relied on. Act on a number
that is known and at least twice its error.

## What to do with it

- **On their things with the head still:** leave the alignment as it is.
- **Too high or low, or too far out or in:** `boxes.alignment.to_try` has the
  five numbers for the next run. Leave `offset_x`, the sideways one, as it was
  (the first limit below says why). The Frame manager puts them in the next
  run's record, and the wearer says whether it is better. The wearer's word
  decides.
- **Late when the head turns:** no alignment helps. It is the number to
  compare when the app gets faster.
- **Many things without a box** (a white box counts as none: a run with
  `--one-colour` tells whether that is all), **or a colour far from ours:**
  send the report to the coordinator. It holds numbers and no picture.

## Limits

- **The picture is one eye's.** The panel hangs 0.75 m ahead. Beside a far
  thing that eye sees a box up to about 2.4 degrees to one side, and the other
  eye as much to the other side, however well it is placed. Until it is known
  which eye it is, the sideways number cannot be taken as it is.
- **The mirror has never been read while the camera and the app were
  running.** Whether that slows the app or changes the view is not known.
- **It does not see all of the panel.** The picture covers about 83 by 53
  degrees, the panel 62 by 62: about 5 degrees at its top and at its bottom
  are missing.
- **It cannot tell that a side is missing.** It knows our boxes by their four
  sides. One without a bottom line, say, is not taken for ours and not
  counted; it shows only as a thing without a box (`clear_things` against
  `clear_things_with_a_box`). And the panel's lower edge, where the wearer
  missed that line in session 2, is outside the picture.
- **It finds the cyan boxes, not the white ones.** The app draws a box white
  [when it is not sure of its name](../reference/box-panel.md#sure-and-unsure-boxes),
  and to the check such a box is none. The others are enough: in made-up rooms
  the numbers were nearly as good. For the most exact ones, run the app with
  `--one-colour`.
- **Whether the stream is smoothed is not known.** If it is, the numbers for a
  turning head are the stream's, not the wearer's.
- **One comparison is uncertain by half a degree or more**, since the
  recognizer's own boxes shake. The numbers need many: one says little, a
  hundred say a lot.
