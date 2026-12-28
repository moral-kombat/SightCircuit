# Check how well the app's boxes sit (`box_check`)

This guide is for the Frame manager. `box_check` looks at the wearer's view for up to a minute while the app
is running, and says in numbers how well the boxes sit on the things. SteamVR publishes that view, the room
with our boxes in it, as a virtual video device called the **mirror**.

It is a second program beside the app, at lower priority, and it only reads. It changes nothing in the app
and shows nothing in the headset. It saves no picture and has no option to.

- **This guide is a procedure, not an approval.** The mirror shows the owner's room. So every check on the
  headset needs the owner's click for it, in the Frame manager's session. A click for the app's run alone is
  not enough. Keeping a picture would need yet another one.
- **It has not measured anything on the headset yet.** In session 4 it ran beside the app for 60 seconds and
  got one picture ([E121](../evidence/e121.md)). Why is not known. Everything else here comes from the
  cloud.

[How it measures, and the report](../reference/mirror.md#checking-the-apps-boxes) · [The app, step
`LIVE`](camera-hud.md#step-live-the-running-program) · [Current work](../live-capture.md#what-comes-next)

## What it tells

- How often a box is **on** its thing (the thing's middle is inside the box), only **touching** it, or
  **off** it. It says this for a still head and for a turning head.
- How far off the boxes are straight ahead, in degrees: sideways, and up or down. One degree is about a
  little finger's width at arm's length.
- How much too far out or in they are toward the edges, in percent.
- How late they are when the head turns, in milliseconds.
- The colour of our lines as the mirror shows it, beside the colour we drew.
- The alignment that would put the boxes where the things are, if you give it the run's own.

It does not say whether the names are right.

## Before you start

1. **The owner has clicked** for a check that reads the mirror.
2. **The checkout has the command.** It came with #208.
3. **The app is running in step `LIVE`, and its boxes are up.** The check looks for that step's cyan lines;
   the other steps draw green ones. It starts neither the app nor SteamVR.
4. **There are things to look at:** at least three different ones that stay where they are and get a cyan
   box, because the check [does not find white ones](#limits). Some should be straight ahead and some toward
   the edges, high and low. A row of alike things, or a person walking about, is no help.

## Run it

The commands run on the headset, in the app's folder, in the environment that the app runs in.

First look whether the mirror is there. This opens nothing:

```bash
.venv-replay/bin/python scripts/box_check.py
```

Expect `status: discovery_only` and one candidate, so far `/dev/video99`. Then, with the boxes up:

```bash
.venv-replay/bin/python scripts/box_check.py --capture --device /dev/video99 \
  --seconds 30 --alignment 1.05,1.1,0,0.055,0
```

| Option | Meaning |
| --- | --- |
| `--seconds` | 1 to 60; 30 if left out |
| `--alignment` | The five numbers that the app's run was started with. Those above are the ones of sessions 2 to 5. Without them it names no better ones; the rest is the same |
| `--detector` | The recognizer that looks for the things: `yolox-nano` if left out. It need not be the app's |

While it looks, the wearer keeps the head still for a few seconds. Then they look around at an easy pace,
from side to side and up and down. They do both again. So the things pass through all of the view. The check
ends by itself. For a shorter one, give fewer `--seconds`. Ctrl+C also ends it early, but that can cost the
numbers: they are worked out only after the look, and a stopped check has a second and a half for that.

**If the room turns green, grey or black, or freezes, the wearer presses the app's Stop at once,** as in
every run.

## Read the result

Expect `status: checked` and exit 0. The numbers are JSON on stdout. The plain sentences are in it too. They
also come on stderr, so they stay on the screen when the JSON goes into a file (`> artifacts/NAME.json`).
The numbers in this table are made up:

| It says | It means |
| --- | --- |
| Head still: on the thing in 112 of 120 looks, typically 0.9 degrees apart. | In 112 of 120 comparisons the thing's middle was inside its box. In half of them the two middles were less than 0.9 degrees apart |
| Head turning: on the thing in 90 of 140 looks, typically 2.1 degrees behind. | The same while the head turned, and how far the box trailed |
| Straight ahead the boxes sit in the middle sideways, 0.8 degrees too low up and down. | Every box is off by this much, wherever it is in the view |
| Toward the left and right edge they are 6 % too far out. | Nothing in the middle, and more the further out: 20 degrees from the middle, about 1 degree |
| When the head turns they are drawn about 180 ms late. | A box gets to where its thing is that much later |
| Too few comparisons to say what is wrong. | It saw too little. Look longer, at more things |
| Not enough was seen near the upper and lower edge to say how the boxes sit there. | The same for one number alone. It then names no alignment to try |
| Alike things stand side by side: it cannot be told which box belongs to which. | Each box could belong to the thing beside it. Look at other things, or put something else between them |
| Too few different things had a box to say where the boxes sit. | It needs three or more with a cyan box. A white one counts as none. Look at more of them |
| Most of what had a box moved by itself. | A person walking about, for example. Look at things that stay where they are |
| The head turned too little to say how late they are. | Turn the head slowly from side to side during the check |
| When the head turns they are drawn 600 ms late or more. | Later than it can measure. The other numbers still count |
| Most of the pictures were the same as the one before: the stream may stand still. | SteamVR did not give new pictures. The other numbers are from the few it gave. Run the check again, and if it says so again, send the report to the coordinator |

In the JSON each number under `boxes.fit` has its `error` beside it, and whether it is `known`, that is,
whether it can be relied on. Act only on a number that is known and at least twice its error.

## What to do with it

| The result | What to do |
| --- | --- |
| On their things with the head still | Leave the alignment as it is |
| Too high or low, or too far out or in | Take the five numbers of `boxes.alignment.to_try`, but leave `offset_x`, the sideways one, as it was ([why](#limits)). They go into the next run's record, never into the running one. The wearer says whether it is better, and their word decides |
| Late when the head turns | No alignment helps. Keep the number, to compare when the app gets faster |
| Many things without a box | A white box counts as none: a run of the app with `--one-colour` tells whether that is all. Send the report to the coordinator. It holds numbers and no picture |
| A colour far from ours | Send the report to the coordinator |

## Limits

- **The picture is one eye's.** The panel hangs 0.75 m ahead. Beside a far thing one eye sees a box up to
  about 2.4 degrees to one side, and the other eye as much to the other side, however well it is placed.
  Which eye the mirror shows is not known, so the sideways number cannot be used as it is.
- **The mirror has been read only once while the camera and the app were running,** in session 4, and it
  gave one picture in 60 seconds ([E121](../evidence/e121.md)). Whether the check slows the app or changes
  the view is not known.
- **It does not see all of the panel.** The picture covers about 83 by 53 degrees, the panel 62 by 62. About
  5 degrees at the panel's top and at its bottom are missing.
- **It cannot tell that a side of a box is missing.** It knows our boxes by their four sides. A box without
  one is not counted; its thing then shows as a thing without a box (`clear_things` against
  `clear_things_with_a_box`). And the panel's lower edge, where the wearer missed the bottom line in session
  2, is outside the picture. The check cannot say whether that line is there now.
- **It finds the cyan boxes, and not the white ones.** A box is white when the app is [not sure of its
  name](../reference/box-panel.md#sure-and-unsure-boxes). To the check such a box is none. The cyan ones are
  enough: in made-up rooms the numbers were nearly as good. For the most exact ones, run the app with
  `--one-colour`.
- **Whether the mirror is smoothed is not known.** If it is, the numbers for a turning head are the
  mirror's, not the wearer's.
- **One comparison is uncertain by half a degree or more,** because the recognizer's own boxes shake. One
  says little, a hundred say a lot.
