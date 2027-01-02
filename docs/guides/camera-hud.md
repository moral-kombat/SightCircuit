<a id="show-camera-derived-names-on-the-fixed-hud-camera_hud"></a>

# Show camera boxes in the headset (`camera_hud`)

This guide is for the Frame manager, the agent session on the headset. `camera_hud` draws a box with a name around
each object that the left camera sees, over the wearer's normal view. Here are the commands in order, what each should
print, what the wearer sees, and when to stop. The [glossary](../glossary.md) explains the words.

This guide is a procedure, not an approval.

- **Something is wrong now:** [what to do](#when-something-goes-wrong), [what a refusal means](#what-a-refusal-means).
- **Before a session:** [what is allowed now](#what-is-allowed-now), [prepare the build](#prepare-the-build).
- **In a session:** [run it](#run-it), [the rules for every displayed run](#rules-for-every-displayed-run),
  [the report](#the-report).
- **The app opened by the wearer:** [from its icon](#the-app-from-its-icon). It is installed since session 7.
- **The older steps with a script** are suspended. They have [a page of their own](camera-hud-steps.md).

<a id="gate-statement"></a>

## What is allowed now

**Everything is stopped.** No camera run and no displayed step starts before the owner's click at the start of the
next session. The click is given in the Frame manager's session, and a typed message is not that click. The click
holds for that one session with the headset and for the runs its text names ([the rules of a
session](../live-capture.md#the-running-program-2026-12-22)). One exception, by the owner's decision of 27 December:
in [the app opened from its icon](#the-app-from-its-icon) the wearer's press on Start approves the one run it starts.
The owner was asked to leave that app closed until its new version is on the headset.

- **Preparation may go on,** because it opens no camera and shows nothing: a pull, a build, the offline tests, a
  manifest, `--validate`. Each pull and each build on the headset needs the
  [owner's word](../glossary.md#people-and-sessions), which is a clicked choice too.
- **Every displayed run needs a one-run record of its own,** staged after the owner's approval. Staging a record means
  writing it on the headset. While the steps are stopped, no record is staged for them. A cloud session never stages a
  record or starts a run.
- **A run that the click does not name needs a new approval.** So does a repeat after a failure, unless the click's
  text already allows it, as session 2's did ([E119](../evidence/e119.md)). A repeat gets a new record. Only if the
  old one is [still unspent](#is-the-record-spent) is that one used again, on the owner's word.

**Every gate stays closed.** This command opens none, and the four gate claims in each report are `false`. No option,
environment variable or typed answer opens a gate or makes a record. Only the app opened from its icon writes a record
itself, for the one run of each press on Start. The record guards against mistakes. It is a control of procedure, not
a cryptographic one. The authority is the owner's approval.

Camera boxes have been shown in the headset on seven days: first light on 28 November 2026
([E109](../evidence/e109.md)), session 1 on 22 December 2026 ([E118](../evidence/e118.md)), sessions 2 and 3 on 24
December 2026 ([E119](../evidence/e119.md), [E120](../evidence/e120.md)), session 4 on 25 December
([E121](../evidence/e121.md)), session 5 on 26 December ([E122](../evidence/e122.md)), session 6 on 28 December
([E123](../evidence/e123.md)) and session 7 on 1 January 2027 ([E124](../evidence/e124.md)). The app, step `LIVE`, has
made twenty runs, the longest 7 min 54 s ([E119](../evidence/e119.md), [E120](../evidence/e120.md),
[E121](../evidence/e121.md), [E122](../evidence/e122.md), [E123](../evidence/e123.md), [E124](../evidence/e124.md)).
None of it is accepted.

**Never seen on the headset:** a run of 10 minutes or more. A duration on this page was measured on the headset only if
an evidence record is named beside it.

## The modes

- **`--validate`** checks the programs with stand-ins. No camera opens and nothing is shown.
- **`--camera --step LIVE`** shows camera boxes until the wearer stops them, for at most 1,800 seconds. [For now it
  ends after 100](#set-the-time-limit).
- **`--app`** is what the [app's icon](#the-app-from-its-icon) opens: a launch screen, and one `LIVE` run for each
  press on Start.
- The other modes belong to the [acceptance steps](camera-hud-steps.md#what-each-step-does).

For a camera run:

- **Name the layout.** `camera_hud --camera` draws the older edge strip, with names and no boxes, unless
  `--layout head-fixed-box-panel-v1` is given.
- **Everything recognised gets a box,** not only a bottle. At most five are shown at a time: the most certain ones,
  but in step `LIVE` a box that is up already keeps its place.
- `--fps` is how often the camera is looked at: 8 times a second in step `LIVE` and 5 times in the other steps, unless
  you give another number. The most is 10.
- `--pictures-per-second` belongs to step `LIVE` on the box panel. It is how many pictures a second are drawn at most
  while the boxes glide: 30, unless you give a number from 0 to 60. Pictures in which [nothing can be seen to have
  changed](../reference/box-panel.md#fewer-pictures) are left out. With 0 each result is drawn once, as before #207,
  and every box is cyan.
- `--glide` belongs there too. It says how softly the boxes glide: 1.5 is softer than the usual 1, and 0.7 brisker. It
  takes 0.25 to 4. The softer, the further the boxes trail.
- `--one-colour` belongs there as well. It draws every box in cyan. The app's first page then says so, as it does with
  `--pictures-per-second 0`. A checkout from before #213 still says "cyan is sure, white is not": tell the wearer that
  this does not hold. Without either option, a box is [white when the recognizer is not sure of its
  name](../reference/box-panel.md#sure-and-unsure-boxes).
- `--no-strength` belongs there too. Without it, each name has [the strength of its
  match](../reference/box-panel.md#the-strength-of-a-match) after it in per cent, as in "CAT 87%". With it, or with
  `--pictures-per-second 0`, the name stands alone.
- `--detector` names the recognizer. Without it step `LIVE` uses `yolox-nano`, which knows 80 kinds of things, and the
  other steps `mobilenet-ssd`. The lowest score (`--threshold`) is 0.5.
- Only the left camera is used, and only the three programs that the manifest lists are started. No option names
  another.

<a id="before-a-device-step"></a>

## Prepare the build

Nothing in this section shows anything in the headset, and only the camera check after an update opens the camera.

### The operator's rebuild

A helper built from an earlier revision must be rebuilt before its next use, unless nothing that it is built from has
changed since. The same holds for the overlay bridge and the presence watcher. The coordinator's page for the session
names what to build anew. A new revision always needs a new manifest.

1. **Check out the approved revision,** with a clean tree.
2. **Build the programs.** `DIR` is your own copy of the camera SDK, outside the checkout
   ([how to check it](camera-probe.md#preparation)).

   ```bash
   bash scripts/build_camera_helper.sh --sdk DIR
   bash scripts/build_camera_helper.sh --fake   # the fake build, which --validate needs (step 5)
   bash scripts/build_overlay_bridge.sh
   bash scripts/build_shm_reader.sh             # for other checks on the headset; no run with boxes uses it
   bash scripts/build_presence_watcher.sh
   ```

3. **Check the helper.**

   ```bash
   artifacts/camera-helper/sightcircuit-camera-helper --describe
   git rev-parse HEAD
   grep kContractDigest tools/camera_export_protocol.hpp
   ```

   `build_commit` must be what `git rev-parse HEAD` prints, or the earlier commit it was built from if it did not have
   to be rebuilt. `build_dirty` must be `false`, and `contract_digest` must be the value of `kContractDigest`. If one
   is not right, rebuild, and write no manifest until all three are.

   Nobody but you checks the first two. The third is checked before every camera run: a helper built from another
   contract text is refused by name until it is rebuilt (`contract_digest_mismatch`).

   Then ask for the GPU's answer: `artifacts/camera-helper/sightcircuit-camera-helper --query-gpu` must exit 0. It opens
   no camera.
4. **Write the manifest,** the list of checksums that every record is tied to.

   ```bash
   mkdir -p artifacts/camera-hud
   .venv-replay/bin/python scripts/checkpoint_manifest.py \
     --write artifacts/camera-hud/checkpoint-manifest.json --camera-hud
   ```

   Expect `"status": "written"`, `"dirty": false` and an empty list of `problems`. The exit code is 0 even with
   problems. Every step needs `--camera-hud`. An existing file is never overwritten, so move the old manifest aside
   first.
5. **Validate** with the last two lines of the block in the [next section](#validate-in-the-cloud-or-on-the-frame). Leave
   out its first line: it would build the bridge again, and the manifest holds the checksum of the bridge from step 2.

<a id="after-an-update"></a>

**After an update** of SteamOS, SteamVR, Mesa or the Arcturus application, four checks come before any other camera run or
displayed step:

1. the helper's `--describe`, as in step 3;
2. its GPU query, as in step 3;
3. a new manifest, as in step 4. After an update of SteamOS or SteamVR the old one no longer verifies (`differs`,
   exit 1);
4. one [10-second camera check](camera-recognize.md#the-10-second-camera-check), which needs the owner's click.

The manifest does not notice everything, for example a change of Mesa, the Arcturus application or PySide6
([what it compares](../reference/hud-development.md#checkpoint-artifact-manifest)).

**A second checkout** needs its own environment, models, built programs, manifest and records.
`bash scripts/setup_window.sh` makes the environment and fetches the models
([more](../development.md#choose-an-environment)). The coordinator's page for the session must say where this checkout
lies; no other page does. Run every command of this section from its root. Leave out `cd "$HOME/sightcircuit"` in the
blocks of other guides: that is the first checkout, whose build stays as it is.

**Offline tests on the headset** run on the charger, with the battery at 50 % or more, one test module per process, on
two cores and at low priority ([E102](../evidence/e102.md)).

### Validate in the cloud or on the Frame

```bash
bash scripts/build_overlay_bridge.sh && bash scripts/build_camera_helper.sh --fake
.venv-replay/bin/python scripts/evaluate_detectors.py --fetch > /dev/null   # the seed images, checksum-pinned
.venv-replay/bin/python scripts/camera_hud.py --validate
```

Expect `report_kind: camera_hud_validation`, `status: validated` and exit 0. It needs no approval. On the headset the
Frame manager runs it, never a cloud session.

| It says | What to do |
| --- | --- |
| `seed_images_missing_run_evaluate_detectors_fetch` | Run the second line of the block, which fetches the test pictures |
| `validate_requires_fake_helper` | Use the fake build of the helper. `--helper PATH` names another fake build, for `--validate` only |
| Any other name in `reason` | Stage nothing. Tell the coordinator the name. In a checkout from before #214 it can be [chance](../reference/development-checks.md#the-validation-stand-ins-stop-handler-2026-12-25), and the coordinator may ask for a second validation |

<a id="step-live-the-running-program"></a>

## Camera boxes until the wearer stops them

This is step `LIVE`. The wearer looks around. The headset draws a box with a name around each thing the detector
finds, until the wearer presses Stop or takes the headset off. The run asks nothing and gives no cues.

In a session you work from the coordinator's one page, which names [the runs to make](../live-capture.md#what-comes-next).
This guide is the full text behind it.

### Set the time limit

Every run also ends by itself. Its limit stands in the record and in the command:

| Limit | `--max-seconds`, in the record | `--seconds`, in the run | `--valid-minutes` |
| --- | --- | --- | --- |
| 100 seconds | 100 | 100 | 60 |
| 10 minutes | 600 | 600 | 60 |
| 30 minutes, the longest | left out | 1800 | 60, and start within 30 minutes of staging |

- **For now a run ends after 100 seconds, whatever its record allows.** That holds while the box pictures go to
  SteamVR as copies, which is the standard. So write 100 in both places, so that the notice names the time the run
  takes. Only the other ways let a run last longer, and with each of them old boxes stuck in the wearer's view: with
  [shared pictures](../reference/overlay.md#shared-pictures-work-order-item-l42-2026-12-25) in sessions 5 and 6
  ([E122](../evidence/e122.md), [E123](../evidence/e123.md)), with [Vulkan
  pictures](../reference/overlay.md#vulkan-pictures-2026-12-28) in session 7 ([E124](../evidence/e124.md)). Use one of
  them only if the session's click names it. Then put `SIGHTCIRCUIT_PICTURES=vulkan` (or `shared`, or `shared-shown`)
  into the environment of the command in step 2 of [Run it](#run-it). If the bridge falls back to copies, the 100
  seconds count from then.
- **The first run of a build that draws or sends the boxes in a new way is one of 100 seconds** ([session rule
  7](../live-capture.md#the-running-program-2026-12-22)). The build of session 8 is such a build. The program does not
  enforce the rule.
- **Read how much memory SteamVR's compositor and server use** before the session's click and every few minutes of a
  long run ([the plan](../live-capture.md#what-comes-next)). How SteamVR takes the many box pictures of a long run is
  [not known](../live-capture.md#risks).
- `--valid-minutes` must be longer than the run, and at most 240. The whole run must fit into that time.
- **The numbers in the blocks are examples.** They are for a run of ten minutes: put the limit of your run, from this
  table, into `--max-seconds` and `--seconds`. The coordinator's page for the session names the region, the rotation
  and the alignment. [Sessions 2 to 5 had other numbers](../live-capture.md#what-comes-next) than the blocks.
- **The record and the run must name the same numbers.** They are compared only with each other: if both have the same
  wrong number, nothing refuses it.
- **The recognizer stands only in the command,** not in the record. The app uses `yolox-nano` unless the command says
  otherwise. If the session's click names `mobilenet-ssd`, add `--detector mobilenet-ssd` in step 2 of [Run
  it](#run-it). Nothing refuses a wrong one. The report names the recognizer in `command.detector`.

### Run it

First go through [the list before the wearer puts the headset on](#before-the-wearer-puts-the-headset-on). Run every
command from the root of the checkout that holds this build. The blocks are for a run of ten minutes: first put [the limit
of your run](#set-the-time-limit) into `--max-seconds` and `--seconds`.

1. **Stage the record,** after the owner's approval. `OWNER-APPROVAL-IDENTIFIER` is a short name for that approval, never
   free text: 1 to 64 letters, digits, `_`, `.`, `:` or `-`, starting with a letter or digit.

   ```bash
   # Examples only: take both values from the coordinator's page.
   REGION=0.07,0.33,0.93,0.97
   ALIGNMENT=1.093121,0.874402,0.012310,-0.031077,0
   .venv-replay/bin/python scripts/checkpoint_manifest.py \
     --verify artifacts/camera-hud/checkpoint-manifest.json &&
   .venv-replay/bin/python scripts/stage_scope_record.py --step LIVE \
     --layout head-fixed-box-panel-v1 --presence-watch required \
     --region "$REGION" --rotation 90 --alignment "$ALIGNMENT" \
     --max-seconds 600 \
     --approval OWNER-APPROVAL-IDENTIFIER --valid-minutes 60 \
     --checkpoint-manifest artifacts/camera-hud/checkpoint-manifest.json \
     --out artifacts/camera-hud/scope-LIVE-panel.json
   ```

   Expect `verified`, then `"status": "written"`. If it says `differs`, the checkout, a program or the platform has
   changed since the manifest was written, and nothing is staged. Go back to [the rebuild](#the-operators-rebuild), on
   the owner's word. If it says "Scope record not written" and a name, there is no record.
   `scope_record_path_invalid` mostly means that the file name is taken
   ([the other names](../reference/one-run-record.md#how-a-record-is-written)).
2. **Open the window.** The wearer has the headset on.

   ```bash
   # Examples only: take both values from the coordinator's page.
   REGION=0.07,0.33,0.93,0.97
   ALIGNMENT=1.093121,0.874402,0.012310,-0.031077,0
   .venv-replay/bin/python scripts/camera_hud.py --camera \
     --allow-camera-input --allow-hud-output \
     --scope-record artifacts/camera-hud/scope-LIVE-panel.json \
     --manifest artifacts/camera-hud/checkpoint-manifest.json \
     --step LIVE --seconds 600 --fps 8 \
     --layout head-fixed-box-panel-v1 \
     --region "$REGION" --rotation 90 --alignment "$ALIGNMENT" \
     --window --watch-seconds 10 --hold-start artifacts/camera-hud/live-window-panel.go \
     --report artifacts/camera-hud/live-window-panel.json
   ```

   [The app's window](#what-the-wearer-sees), "SightCircuit", opens on the headset's desktop. If the command ends at
   once with exit code 2 instead, no record is spent: see [What a refusal means](#what-a-refusal-means).
3. **The wearer answers and reads.** The last notice must show the approved limit. When that is ten minutes, it says
   "it ends by itself after 10 minutes" and "Bounds: 4800 frames, 600 seconds, 8 frames a second, cameras 0." If it
   shows another limit, the wearer presses Cancel, which costs no record. [Try
   again](#try-again-with-an-unspent-record) with the right limit.
4. **Release Start on the owner's word.** That is the session's click, if it names this run. The wearer cannot press Start
   before you do this:

   ```bash
   touch artifacts/camera-hud/live-window-panel.go
   ```

5. **The wearer presses Start** and looks around. Stop ends the run, and so does taking the headset off for about ten
   seconds.
6. **The wearer watches the view** for as long as `--watch-seconds` says, answers and presses Close. The report is
   saved and printed as the last page opens. The command ends after Close.
7. **Ask the [five questions](#the-questions-after-close)**, read the [report](#the-report) and take the readings
   again. Only then is anything else staged.

**For the next run,** give the record, the report and the release file new names.

<a id="the-apps-window"></a>

### What the wearer sees

Step `LIVE` opens the app: a window called "SightCircuit", with pages made for the wearer. It worked on the headset in
session 2, with both stops and "Start again" ([E119](../evidence/e119.md)). The wearer said nothing about how the
window reads there.

1. **Home** says what the colours of the boxes mean: "cyan is sure, white is not". If every box is cyan, it says "all
   in cyan, sure or not" ([since #213](#the-modes)). Then it asks "Does the room look normal: in colour and steady?"
   "Yes, it looks normal" goes on. "No" ends the attempt, with nothing launched.
2. **The camera** and **The boxes** are the two approved notices, word for word. The wearer reads each to its end, the
   left column first; there is normally nothing to scroll. Cancel ends the attempt. Start is on the second page and
   waits for your release.
3. **The run** shows the time under "BOXES ON", a large Stop and one line: "Press Stop at once if the room turns
   green, grey or black, or freezes."
4. **One question** comes only when the app could not confirm that the boxes are gone. If the wearer answers "No, I
   still see them", they take the headset off at once.
5. **Look around** is the watch after the run: "It looks the same" or "Something changed", which is asked once more.
   After a headset-off end the app waits, without a time limit, until the wearer has the headset on again and presses
   "Headset is back on".
6. **The last page** says what happened, which names were shown and what to do, such as "The boxes are gone from your
   view." or "Ask the Frame manager for a new approval." By "approval" the app means the one-run record. What a repeat
   needs stands under [Is the record spent?](#is-the-record-spent). The report is saved as this page opens. The small
   line at the bottom is for you: how the run ended.

- **If the small line also says `tracking_restarted`,** the tracking service was restarted during the run or the watch
  after it. [Discard that run](#a-killed-tracking-service). The app offers "Start again" all the same, so the wearer
  waits until the owner has clicked that the view looks normal.
- **A box is cyan when the recognizer is sure of its name, and white when it is not**
  ([how](../reference/box-panel.md#sure-and-unsure-boxes)). In session 4 the wearer could tell them apart, and saw the
  boxes flicker ([E121](../evidence/e121.md)), as in session 6 with copies ([E123](../evidence/e123.md)). In session 7
  they saw the labels flicker a little ([E124](../evidence/e124.md)). The names are plain words in capitals, each with
  the strength of its match, such as "TV 87%" ([how](../reference/box-panel.md#the-strength-of-a-match)); the numbers
  are new and have not been seen on the headset. Where two boxes overlap, the larger one's line turns magenta where it runs through the smaller one. Nothing the
  app draws is green. The report keeps the detector's names.
- **Cyan means sure, not certain.** On photographs seen as by a moving head, 1 in 100 of `yolox-nano`'s cyan boxes had
  a wrong name, and 18 in 100 of its white ones. When a box changes its colour, one colour melts into the other in a
  third of a second.
- **Every box has four sides,** also at the panel's edge.
- **The boxes glide** from one place to the next, setting off and settling gently
  ([how](../reference/box-panel.md#how-the-apps-boxes-move)). A box comes up when its thing has been found twice in a
  row, or a few times more when the detector is less sure. A name that turns up only once does not show.
- **A box goes** 0.6 to 0.7 seconds after the last picture in which its thing was found, and at the latest after one
  second. It fades before it goes. The first two numbers come from the cloud.
- **A box sits right only while the head is still.** In a fast turn it trails.
- **A button works only with a click,** never with a key. A new one does nothing for the first 1.2 seconds.
- During a run the app warns of heat, a missing charger or a battery under 20 %. That stops nothing.

### Start again

After a run that went as planned, the last page can offer the button "Start again". It comes only if you prepared the
further runs before you opened the window. The session's click says how many runs the window may start. For each further
run stage one more record, like the first but with a name of its own. Add these records to the command in step 2 of [Run
it](#run-it), in the order of use, at most nine:

```bash
  --next-record artifacts/camera-hud/scope-LIVE-2-panel.json \
  --next-record artifacts/camera-hud/scope-LIVE-3-panel.json \
```

- Each further run has Home, both notices and its own Start. Its record is spent at that Start, not before. The
  deadline counts from the staging, so a later record can run out during the session. Give each one enough
  `--valid-minutes` for the runs before it too, at most 240. With 60, no run of 30 minutes can follow one that took
  its full 30.
- The watch after it takes 10 seconds, and its Start waits for no release file.
- Its report is saved beside the first, as `live-window-panel-2.json`, then `-3` and so on. A name that is taken is
  refused before the window opens.
- All runs of one window have the same limit, region, rotation, alignment, recognizer and `--glide`: only the record
  changes. So runs of 100 seconds and of 30 minutes need two commands, and so does a run with another alignment or
  another `--glide`.
- Between these runs the app takes the readings of [session
  rule 6](../live-capture.md#the-running-program-2026-12-22) itself. Each report has them under `window.headset`, without
  process numbers: `compositor_same`, `server_same` and `tracking_same` say whether each is still the same process. You
  take the readings before the first run and after the last, and whatever the reports leave out.
- The exit code is the highest of all the runs.

The button is offered only while all of this holds:

- the boxes are confirmed gone, the wearer answered "It looks the same", and the report is saved;
- the next record would be accepted now, and the next report's name is free;
- SteamVR's compositor and server are the same processes as when the app opened;
- the headset is not slowing itself down, and the charger is not off.

Otherwise the page says why. Once the headset has cooled down, or the charger is connected again, the button comes
back by itself. If SteamVR has restarted since the app opened, no run can start from this window any more: start
nothing, and tell the coordinator.

### How a run ends

| The end | `status` | `reason` | Exit code |
| --- | --- | --- | --- |
| Stop. **This is the planned end** | `cancelled` | `stop_button` | 1 |
| The headset comes off | `presence_ended` | `standby` or `headset_removed` | 0 |
| The limit | `completed` | `output_bound`, or another limit's name | 0 |
| Ctrl-C in the terminal | `cancelled` | `signal` | 130, which is 128 plus the signal's number |
| [A refusal or an error](#what-a-refusal-means) | `refused`, `error` or `presence_watch_lost` | The cause | 1 |
| A usage error, before anything started | No report | On the terminal | 2 |

- Exit 0 also needs a clean end (`cleanup.ok`). A run that ends while the camera helper is still starting does not count
  as a clean end, although nothing was shown.
- SteamVR notices 5 to 8 seconds after the headset comes off ([E101](../evidence/e101.md),
  [E106](../evidence/e106.md)). On 22 December a short lift ended nothing ([E118](../evidence/e118.md)).
- A Stop in the last second can come out as `completed`, with `window.ended_by: stop_button`.
- If the headset's desktop goes away, for example because SteamVR crashed, the window counts that as a hang-up: it
  stops the run, asks nothing and saves its report. The exit code is 129 if that ended the run.
- If the command itself is killed or crashes, there is no report. If only the window's display process dies, the window
  still saves one. Either way the overlay bridge takes the panel down by itself. If the bridge was killed too, only
  SteamVR can remove the panel, and [nobody has seen it do that](../live-capture.md#risks). Then the wearer takes the
  headset off.

### The plain window

The [acceptance steps](camera-hud-steps.md) have this window. A build from before #202 opens it for step `LIVE` too, as
"SightCircuit display step LIVE":

| Page | What it says | What the wearer does |
| --- | --- | --- |
| Question | "What do you see in the headset right now?" | "Colour, stable" goes on. "Something else" ends the attempt; nothing is launched |
| "Notice 1 of 2". L-D3 has only the next one, as "Notice 1 of 1" | What the camera does | Scrolls to the end, then Next. Cancel ends the attempt |
| "Notice 2 of 2" | What is shown, and when the run ends | Scrolls to the end, waits for your release, presses Start |
| The run | "Starting the display" and a few words more, then "The run is on." | In `LIVE` looks around, in an acceptance step does what the screen says. Stop is always there |
| The end | "Stopping. Please wait" | Answers "It is gone" or "It is still there", only if asked about the panel |
| The step's questions, not in `LIVE` | "Before the watch: what did you see?" | Answers, then Next |
| The watch after the run | "Look around. Is the view through the headset the same as before the run?" | "Passthrough unchanged" once the count is over, or "Something changed" at any time, which is asked once more. "Taking the headset off" pauses the count |
| Result | "The run was stopped with Stop. The display was taken down." | Close, after 3 seconds |

- After a headset-off end it says "The camera stopped or the headset came off." If the step itself asked for the headset
  to come off (L-D4, L-D5), it says "The run asked you to take the headset off." It waits, without a time limit, until
  the wearer has the headset on again and presses "Headset back on".
- The report is saved and printed only after Close.
- The boxes are green, with plain names in small letters, such as "tv". A build from before #202 writes the detector's
  own names, such as `tvmonitor`.

<a id="the-app-from-its-icon"></a>

## The app from its icon

The wearer opens SightCircuit from the headset's application menu, chooses, and presses Start. **That press is the
approval of the one run it starts,** by the [owner's decision of 27 December](../poc-scope.md#approvals-and-sessions).
Nothing is staged, and nobody else has to be there. The runs are those of [step
`LIVE`](#step-live-the-running-program): the gates stay closed, each run has a one-run record of its own, the presence
watch is held, and no picture is saved.

**It ran on the headset for the first time in session 7** ([E124](../evidence/e124.md)): the wearer opened it, started
six runs and ended one with Stop. What item L48 has added since has been tested in the cloud only.

### Install the icon

Installing needs the owner's click in the Frame manager's session, like building and updating. First the programs are
built from this checkout, and the manifest is written and verified ([the rebuild](#the-operators-rebuild)). Then, as
the headset's own user and not as root:

```bash
REGION=0.07,0.33,0.93,0.97
ALIGNMENT=1.093121,0.874402,0.012310,-0.031077,0
.venv-replay/bin/python scripts/checkpoint_manifest.py \
  --verify artifacts/camera-hud/checkpoint-manifest.json &&
bash scripts/install_app_icon.sh \
  --region "$REGION" --rotation 90 --alignment "$ALIGNMENT"
```

The numbers are examples: take those of the last session. All settings stay until the script runs again, which
replaces them.

| Option | Meaning |
| --- | --- |
| `--pictures copies`, `copies-in-turn`, `copies-in-room`, `copies-by-box`, `shared`, `shared-shown` or `vulkan` | How the box pictures go to SteamVR. Without it, as copies. [In turn](../reference/overlay.md#copies-in-turn-2027-01-01) means copies on two panels, against the flicker; it has not run on the headset yet. [In the room](../reference/overlay.md#copies-in-room-2027-01-01) means that the boxes stay on their things in a turn of the head; it has not run on the headset yet. [By box](../reference/overlay.md#copies-by-box-2027-01-02) means that each box has a panel of its own as well, so that far fewer pictures are handed over; it has not run on the headset yet. Both [shared ways](../reference/overlay.md#shared-pictures-work-order-item-l42-2026-12-25) left old boxes in view in session 6 ([E123](../evidence/e123.md)), and [Vulkan pictures](../reference/overlay.md#vulkan-pictures-2026-12-28) did in session 7 ([E124](../evidence/e124.md)) |
| `--longest SECONDS` | The longest run on offer. With copies of any kind 100, and the script refuses more. With any other way 1,800, or the smaller number you give |

- The script starts nothing and needs no network. It writes the settings, the icon and the menu entry "SightCircuit"
  under Utilities. It leaves a file that is not its own alone.
- **After an update of the checkout write a new manifest.** Without it every Start is refused. The icon has to be
  installed again only if the checkout has moved or a setting changes.
- `bash scripts/install_app_icon.sh --remove` takes the three files away again. The runs' reports stay.
- `bash scripts/start_app.sh`, typed in a terminal on the headset's desktop, opens the app exactly as the icon does.

### The launch screen

| Choice | What it does |
| --- | --- |
| TIME: 100 SEC, 5 MIN, 10 MIN, OPEN | How long the run lasts. OPEN is until the wearer stops it, 30 minutes at most. With copies only 100 SEC is there. With any other way the longest on offer is chosen when the app opens |
| COLOURS: CYAN + WHITE, ALL CYAN | Cyan for a sure name and white for an unsure one, or [every box in cyan](../reference/box-panel.md#sure-and-unsure-boxes) |
| MOVES: SNAPPY, SMOOTH, DREAMY | How softly the boxes glide: `--glide` 0.5, 1 and 2. The softer, the further they trail. SNAPPY is chosen when the app opens, as the owner liked it best ([E124](../evidence/e124.md)) |
| NAMES: CAT 87%, CAT | What stands on a box: the name and [how strong the match is](../reference/box-panel.md#the-strength-of-a-match), or the name alone |
| NAMES: 80 THINGS | No choice, but a list: what the recognizer, `yolox-nano`, knows. Anything else gets no box, or the name of something like it |

- The choices stay until the app is closed. The charger and the battery stand at the top.
- Under Start stand two lines in place of the notices: "To stop: press Stop, or take the headset off for ten seconds."
  and "The camera is on while boxes are on. No pictures are saved." No question comes before Start.
- Start works 0.6 seconds after the page appears. A press before that starts the wait anew, so that a press meant for
  the page before starts no run.
- A missing charger does not hold Start back.
- **The app does not look for the Arcturus application.** If it was open, close it and wait five minutes first
  ([session rule 5](../live-capture.md#the-running-program-2026-12-22)).
- QUIT closes the app. Only one can be open.

### The run and the page after it

1. **"GET READY"** shows three steps. While the first says CHECKING, nothing has been launched, and CANCEL leads back
   to the choices. Once it says CHECKED, the run is launched, and Stop stands in place of CANCEL.
2. **The run's page** comes with the camera's first picture: the time and a large Stop, as in [the app's
   window](#the-apps-window). The run ends at Stop, when the headset comes off, or when its time is over. **Press Stop
   at once if the room turns green, grey or black, or freezes.**
3. **After a run that ended in one of these ways, with its boxes confirmed gone,** one page shows the time and what
   was seen the longest, and asks "The boxes are gone from your view. Does the room look normal?" There is no timed
   look around.

   | Answer | What follows |
   | --- | --- |
   | YES, PLAY AGAIN | The launch screen again. The next run is approved by its own Start. If none may follow now, the last page says why |
   | YES, QUIT | The app closes |
   | NO | The last page. The wearer tells the Frame manager now what changed. No further run is offered |

4. **After any other end** (a fault, boxes not confirmed gone, or boxes that never came on) the pages are those of
   [the app's window](#the-apps-window), with a look around of 5 seconds.

The answers do not lie where Stop was and wait a moment, so that a press meant for Stop answers nothing.

### When the app ends the run itself

Nobody watches beside an app that was opened by its icon. So during a run it watches two things itself:

- **the kernel's messages,** for the display driver's "vblank timeout". Such errors came before SteamVR's compositor
  was killed on 25 December ([E121](../evidence/e121.md)). In session 7 the app ended two runs at one, half a second
  after the message ([E124](../evidence/e124.md));
- **the free memory,** every 5 seconds, against its value at the run's start.

At the first such message, or when the free memory has fallen by more than 1 GB, the run ends as at Stop. If the boxes
had come on and are confirmed gone, one page headed STOPPED EARLY says why, suggests resting the headset for a few
minutes, and asks whether the room looks normal. The three answers are the same as above.

**After a display error Start rests for two minutes,** because the next error often came soon after the last
([E121](../evidence/e121.md), [E124](../evidence/e124.md)). YES, PLAY AGAIN still leads to the launch screen. Start is
dark there, a line says why, and it lights up again by itself. Leave the app open for that: one that is opened anew
knows nothing of the rest.

- If the run had just come to its own end, the ordinary page stands, with one line more on what the headset reported.
- If the kernel's messages cannot be followed, the run goes on, and its report says that it was not watched
  ([reference](../reference/camera-hud-command.md#what-the-app-watches-itself)).
- **Press Stop yourself all the same when the room changes.** The app does not see the room.

### When the app says something

The launch screen shows it in amber above the choices. What stops the app from opening comes as a dialog or a
notification on the desktop.

| It says | What to do |
| --- | --- |
| "SteamVR stopped during the last run. Press Stop at once if the view changes." | Tell the Frame manager when you can. Start works; if it happens again, stop using the app and tell the Frame manager |
| "The last run ended without a report. Press Stop at once if the view changes." | The same: something ended the app together with that run |
| "SteamVR has restarted since the app opened. Press Quit and open the app again." or "The app could not check SteamVR. ..." | Press QUIT and open the app again |
| "The headset is hot. Rest it off your head until it has cooled." | Rest it, then press Start again |
| "The display had a problem and rests now. Start lights up again within two minutes." | Wait. What is chosen stays. If it happens in every run, tell the Frame manager |
| "That was too quick for the app. Press Start once more." or "The app could not get the run ready. ..." | Press Start once more; if the second stays, tell the Frame manager |
| "The app's files are not the ones that were checked. Ask the Frame manager to check the app." | The checkout, a program or the manifest has changed. The Frame manager writes a new manifest, on the owner's click |
| "SightCircuit is already open." | Look for its window; only one can be open |
| "The app's settings are missing. ..." or "The app's settings cannot be used ..." | The Frame manager installs the icon again |
| "The app's programs are not installed. ..." or "The record of the checked programs is missing. ..." | The Frame manager sets up the checkout again, or writes the manifest |
| "The app cannot write its files, so it did not start." or "The app could not open. Ask the Frame manager to look at its log." | The Frame manager looks at the newest log (below) |

A refused or cancelled Start has shown nothing and turned no camera on. The next press makes a record of its own. For
the Frame manager, `artifacts/camera-hud/app/` holds each run's record and report, and the last two logs,
`app-TIME-PROCESS.log`. A report that could not be saved stands in the log
([reference](../reference/camera-hud-command.md#the-app-from-its-icon)).

## Rules for every displayed run

They hold for step `LIVE` and for every [acceptance step](camera-hud-steps.md).

### The Frame manager's staging and the record

- **Stage the record after the owner's approval, never before.** The name after `--approval` is not the approval. The
  commands stand with [step `LIVE`](#run-it) and with [each other step](camera-hud-steps.md).
- The record is bound to the commit, the manifest, the step, the layout, the longest time and a deadline. For a camera
  step it is also bound to the region, the rotation, the alignment and the presence watch. If one of them does not fit any
  more, the record is refused. So is a second run.
- The staging command of a camera step needs `--presence-watch required`. There is no default, and `none` is refused.
- **The record is spent at Start,** or at the typed `yes` in a terminal, before anything is launched
  ([what costs a record](#is-the-record-spent)).

### The layout and the view

| Option | Meaning |
| --- | --- |
| `--layout head-fixed-box-panel-v1` | The box panel: transparent, fixed in front of the head, with a box and a name for each object |
| `--region X0,Y0,X1,Y1` | The part of the picture that is searched, in fractions of the picture as the camera delivers it. Without it, the whole picture |
| `--rotation` | Turns that part clockwise afterwards: 0, 90, 180 or 270. For the left camera 90 is upright ([E105](../evidence/e105.md)) |
| `--alignment` | Five numbers that place the boxes: stretch across, stretch up-down, move across, move up-down, turn |

The alignment has no default. `1,1,0,0,0` changes nothing. An alignment belongs to the region it was judged in.
[What each number does](../reference/box-panel.md#the-alignment).

### Before the wearer puts the headset on

- **G2 recovery ready.** The [recovery procedure](../evidence/e079.md#recovery-procedure-and-rehearsal) for a green
  view is at hand. The cause of a green view is unknown. At any green view the wearer presses Stop at once.
- **No screen showing the Frame's desktop, the replay window or the SteamVR mirror may be in the cameras' view**
  during a run.
- **The camera is free.** The Arcturus application is closed. If it was open, it has been closed for five minutes and
  the owner has said that the view looks normal ([session
  rule 5](../live-capture.md#the-running-program-2026-12-22)). The camera service's socket is there ([how to
  check](camera-probe.md#before-a-probe)).
- **SteamVR is running.** If it is not, stage nothing more, release no Start and tell the coordinator. Do not start or
  restart SteamVR yourself.
- **The wearer is seated and the charger is connected.**
- **You have the readings** of [session rule 6](../live-capture.md#the-running-program-2026-12-22): temperature,
  throttling, battery, charger, and the process numbers and start times of SteamVR's compositor, server and tracking
  service. On the headset the tracking service's main thread is named `XRServiceLoopTh`, so a search for `XRService`
  alone can miss it. While the headset is slowing itself down, no run starts.
- **Paired gamepads and keyboards are off.** The controller points at the window only to answer or to press Stop. A
  click of unknown origin has pressed Stop before ([E115](../evidence/e115.md)). Nothing has been changed since, and
  which inputs can click the window is unknown. Keys cannot.
- **`XDG_RUNTIME_DIR`** is set to your own runtime directory: an absolute path without a slash at the end, mode 0700.
  Otherwise the command says `helper_runtime_dir_missing` or `helper_runtime_dir_invalid`.
- **Your terminal belongs to the headset's graphical session:** `DISPLAY` or `WAYLAND_DISPLAY` is set. Otherwise no
  window opens, and the command stops without a report. The record is unspent.
- **You stay for the whole run.**

The white service LED on the headset should be lit while the camera is read. The wearer is asked about it afterwards. They
are not asked about the red LED: no software path in this checkout touches it.

### The informed start

**The headset is on and awake before Start.** The notices come first, and the wearer reads both.

At a terminal the command waits for `yes`, typed exactly. A pipe, an option or any other answer starts nothing.

Start, or the `yes`, starts this one run. It is not an approval, it creates no record and it opens nothing. [The app
opened from its icon](#the-app-from-its-icon) is the exception: two lines under Start stand in place of the notices,
and the press approves that one run and writes its record.

<a id="the-headset-window-item-l20-part-1"></a>

### The headset window

- **Start stays off** until the last notice has been read to its end and has been up for 5 seconds. With
  `--hold-start` it also waits until you create that file with `touch`. Without the file the attempt ends ten minutes
  after the window opened, with nothing launched.
- **Release only the window that is open.** The file must not exist beforehand. It must lie in a directory that others
  cannot write to, and outside the checkout or in a directory that git ignores, such as `artifacts/`.
- **The window always saves its report,** also after a Cancel. So the next attempt needs new names.
- **Your own stop is Ctrl-C** in the terminal that started the window. The run stops, the report is written and the
  window closes without the watch after the run (`watch_skipped`). Ask the wearer about the view yourself. A second
  Ctrl-C ends the window's display process.
- Closing the window during a run also stops it (`window_closed`).
- A run that does not end after Stop is told again after 15 seconds and killed 15 seconds later
  (`window_worker_unresponsive`). The bridge then takes the panel down by itself.

### The presence watch

The **presence watcher** is a small program that hears SteamVR's signal that the headset is off. The signal ends the run
and takes the boxes down at once. The program reads nothing of the camera, and SteamVR must already be running
([more about it](camera-recognize.md#the-presence-stop---presence-watcher)). A run holds the **presence watch** while the
watcher listens for it. The watch is "armed" once the watcher says that it is ready.

Every `--camera` run holds the presence watch, on either layout. `camera_hud` has no option that turns it on or off.

**The record is spent first, and only then is the presence watch armed.** A run whose watch cannot be armed has therefore
spent its record, and it shows nothing. The likely cause is a headset that nobody wears.

The camera helper also stops when frames stop coming. Do not count on it: on the headset they kept coming with the
headset off ([E100](../evidence/e100.md)). The program never resumes a run or tries it again.

**To see beforehand whether it can be armed,** without a one-run record:

```bash
.venv-replay/bin/python scripts/camera_recognize.py --allow-camera-input \
  --helper artifacts/camera-helper/sightcircuit-camera-helper \
  --presence-watcher artifacts/presence-watcher/sightcircuit-presence-watcher \
  --seconds 2 --max-frames 5 --fps 5 --cameras 0
```

It must say `presence_watch.armed: true`. Otherwise `presence_watch.refusal` says why. **This is a camera run of its
own,** of at most 2 seconds, with its own `yes`. The session's click must name it. It proves only that moment, so the
headset stays on and awake until the displayed run.

### The passthrough watch

This is the wearer looking at the normal view, during the run and after it. It is not the presence watch.

- **How long after a run:** 10 seconds, or 30 for a displayed step without a clean run since 2 December 2026. `LIVE`
  had its first clean run on 24 December, so its block passes `--watch-seconds 10`. Only 10 and 30 are accepted.
- **What counts as a change:** only the view itself. It freezes, turns black, grey or green, changes colour, judders,
  or is no longer "Colour, stable". Boxes that appear, move or go away do not count.
- **After the headset came off,** the watch waits until it is back on, and its seconds count from then.
- **At any change, at any green view, or when the wearer asks:** press Stop in the window, or Ctrl-C at the terminal.
  Then go to [When something goes wrong](#when-something-goes-wrong).

## When something goes wrong

**First stop the run.** The wearer presses Stop. If they cannot see it, the headset comes off and you press Ctrl-C in
the terminal that started the window. Do both: SteamVR takes some seconds to notice that the headset is off, and a
step without the camera does not notice it at all. Keep the report. Start nothing else, and restart nothing.

| What you see | What to do | What follows |
| --- | --- | --- |
| The view turns green, freezes, stays black for more than a minute, or changes in another way nobody can explain | Stop. If it does not come back, see below | The session ends. Everything is stopped until the owner reopens it |
| Black, then the headset's own black-and-white view, then the normal view | Stop: the run may not end by itself. [The tracking service was killed](#a-killed-tracking-service) | The run is discarded. The session goes on once the owner clicks that the view looks normal |
| The view goes black and SteamVR restarts: its compositor or server crashed | Restart nothing | The session ends. Everything is stopped until the owner reopens it. Send the journal, see below |
| The headset is off for ten seconds and the run goes on | Press Ctrl-C, or the wearer puts the headset back on and presses Stop | Start no run over 100 seconds. Tell the coordinator |
| Boxes are still there after the end | Ask the wearer whether they are gone. If not, the headset comes off | Tell the coordinator |
| SteamVR is not running | Stage nothing more. Release no Start. Do not start it yourself | Tell the coordinator |

**If the view or the tracking does not come back to normal,** the owner follows the
[recovery procedure](../evidence/e079.md#recovery-procedure-and-rehearsal), these steps and no others:

1. In Camera Switch, change to the grey tracking view and wait at least 10 seconds.
2. Change back to colour and watch for 30 seconds.
3. If the green stays or returns, change to grey again and take the headset off.

Nothing else is tried: no restart of SteamVR and no reboot. Note each step with its time. Recovery does not make the run a
pass.

**After a crash,** send the run's report and the journal's timeline: what the headset's system log says from the run's
last frame until SteamVR runs again. Leave SteamVR's cores and minidumps unopened. [E109](../evidence/e109.md) is an
example.

### A killed tracking service

- The journal says `SIGXCPU handler called on thread TrackingCamPoll`.
- SteamVR starts the service again by itself after about 15 seconds. The compositor and the server stay the same
  processes.
- Discard the run in progress. If the kill came during the watch after a run, discard that run. Either way its record
  is spent. Unless the session's click already allows making that run again, ask the owner about that too, in the
  dialog that asks whether the view looks normal.
- It has happened four times around our sessions, never during a run ([E116](../evidence/e116.md),
  [E117](../evidence/e117.md), [E118](../evidence/e118.md)), and not at all in sessions 2, 3 and 5 to 7. Before
  session 4 the service crashed twice with nothing of ours running ([E121](../evidence/e121.md)). The cause is unknown.

### What a refusal means

Read `command.refusal` in the report first, then `reason`. With `presence_watch_not_armed` the cause is in
`presence_watch.refusal`. `presence_watch_lost` is a `status`. If there is a `command.remedy`, do that first. A usage
error stands on the terminal only, with exit code 2.

The table says when a new record or a new manifest is needed. **A new approval** is needed only for what the session's
click does not name: another run, or the repeat of a run whose record is [spent](#is-the-record-spent).

| It says | What to do | Record |
| --- | --- | --- |
| `scope_step_mismatch`, `scope_layout_mismatch`, `scope_region_mismatch`, `scope_rotation_mismatch`, `scope_alignment_mismatch`, `scope_duration_over_record` | The command does not fit the record. Correct the command | Unspent |
| `scope_record_expired`, `scope_run_would_pass_deadline` | Too late for this record. New record | No more use |
| `scope_run_id_used` | An earlier run used this record. New record | Spent |
| `scope_revision_mismatch`, or a name that begins `scope_manifest_` | The checkout, a file or the platform changed after staging. Verify, rebuild, new manifest, new record | No more use |
| `contract_digest_mismatch`, `presence_watcher_range_too_short` | The helper or the presence watcher comes from another build. [Rebuild](#the-operators-rebuild) on the owner's word, new manifest, new record. At a terminal the second one reads `presence_watch_not_armed` with `watcher_error:usage` | In a window unspent: exit code 2, no window opens, no report. At a terminal spent |
| `helper_digest_mismatch`, `presence_watcher_digest_mismatch` | The file was replaced while the run was starting. Tell the coordinator. Then rebuild, new manifest, new record. At a terminal the second one reads `presence_watch_not_armed` with `watcher_not_pinned` | In a window unspent: exit code 2, no window opens, no report. At a terminal spent |
| `--report: … already exists`, or `--hold-start needs a path where nothing exists yet` | Take the next free name | Unspent |
| `camera_path_prime_failed` | The picture code failed at its first use. Nothing was launched. Validate again | Unspent |
| `presence_watch_not_armed` with `headset_in_standby_at_start` | The headset was off or asleep. Next time it is on first | Spent |
| `presence_watch_not_armed` with `watcher_error:vrserver_not_running` | SteamVR is not running, see above | Spent |
| `sdk_error`, and `source.helper_exit_code` is 3 | Another program has the camera, usually the Arcturus application. The owner closes it. Wait as [session rule 5](../live-capture.md#the-running-program-2026-12-22) says | Spent |
| `sdk_error`, and `source.helper_exit_code` is 2 | Camera access is off. The owner turns on Developer camera access in Camera Switch | Spent |
| `sdk_error`, and `source.helper_exit_code` is 1 | The camera service is missing, or the connection to it failed. [Check the service](camera-probe.md#before-a-probe). Only the owner opens the Arcturus application | Spent |
| `presence_watch_lost` | The presence watcher failed, and the run was stopped. Report it | Spent |
| `cleanup.bridge_ok` is `false`, with `retirement_hide_unconfirmed` in `bridge.final_report.cleanup_failure_reason`; or `window_worker_unresponsive` | The panel may still be up. Ask the wearer. If it is, the headset comes off | Spent |
| "Report not written" | Copy the report from the terminal at once | As that report says |

At any other name keep the report, start no further run and tell the coordinator. The reference pages explain
[the record's names](../reference/one-run-record.md#how-it-is-checked), [the checks before
it](../reference/camera-hud-command.md#the-order-of-a-displayed-run) and [how a run
ended](../reference/camera-hud.md#how-a-run-ended).

### Is the record spent?

`scope_record.consumed` in the report says so. "Nothing was shown" does not mean "not spent".

**Spent, even when nothing was shown:**

- SteamVR was not running.
- The headset was off or asleep.
- The presence watcher did not start.
- At a terminal only: a helper built from another contract text, or a presence watcher that cannot run long enough.

**Not spent:**

- The command does not fit the record, or the record is refused for its own content.
- A usage error, exit 2.
- "No" on the app's first page ("Something else" in the plain window), Cancel, or a Start that you did not release.
- In the window only: a helper built from another contract text, or a presence watcher that cannot run long enough.
- A program rebuilt after the manifest (`scope_manifest_not_verified`), a missing program, or `camera_path_prime_failed`.

What follows from `scope_record.consumed`:

- **`true`:** to repeat that run takes a new record, and a new approval unless the session's click already allows the
  repeat. The next run that the click names needs only a new record.
- **`false`:** once the cause is fixed, the record can be used until its deadline, on the owner's word. After a new
  manifest it cannot, and a new record is needed. With `scope_run_id_used` an earlier run spent it.
- **No `scope_record` in the report:** if Start was not pressed, the record is unspent. After Start, count it as spent.

**The order inside a run:** the picture code's first use; the record is checked and spent; the checksums of the presence
watcher and the helper; the presence watch; the bridge; the helper. The window checks the programs before it opens, if
the record fits. If it does not fit, the window opens all the same, and Start refuses. That costs nothing.

### Try again with an unspent record

1. Stage nothing more, tell the coordinator, and wait for the owner's word.
2. Use the same record and the same manifest, under the same names.
3. Give new names to the files that the run writes and to the release file. Add `-2` before the ending of `--report`,
   `--camera-report` and `--hold-start`, for example `live-window-panel-2.json`. A third try takes `-3`.
4. Keep and send the reports of all attempts.

<a id="reading-the-result"></a>

## The report

**Read the report before anything else is staged.** The result page and the exit code do not show everything. A run can
end `completed` with exit 0 although the wearer answered No or saw the view change.

| Read first | It tells you |
| --- | --- |
| `status`, `reason` | [How the run ended](#how-a-run-ends) |
| `command.refusal`, `scope_record.consumed` | Why it was refused, and whether the record is spent |
| `cleanup.ok` | Whether everything ended cleanly. If `cleanup.bridge_ok` is `false` after a run, ask the wearer whether the panel is still up. After a refusal both are `false`, although nothing was started |
| `presence_watch.armed`, `presence_watch.ended_run` | Whether the presence watch was held, and whether it ended the run |
| `window.ended_by`, `window.watch.answer`, `window.final_answers` | Who ended the run, what the wearer said about the view, and their answers to a step's questions |
| `labels.rows` | How long each name was shown, how often, and its longest gap |

The reference shows [what a clean headset-off end looks
like](../reference/camera-hud-report.md#a-clean-end-when-the-headset-comes-off).

The report is also printed on the terminal. Without a window, a run that was declined, or refused before its record was
read, writes no file. A report holds counts, names, times and format data, never a pixel, a still, a preview or a
calibration value.

**Send after a `LIVE` run:** `artifacts/camera-hud/live-window-panel.json`, the reports of further runs and attempts
(`-2`, `-3`), the wearer's answers, and your readings before and after the run. After a crash also the journal's
timeline. The device report template has no block for `LIVE`, so it is not filled in: write the answers in your message
to the coordinator, under the field names of the [five questions](#the-questions-after-close). The
[other steps](camera-hud-steps.md#what-to-send) need the template.

**What may leave the headset:** the report files, the wearer's answers, the filled template, your readings, the names
and checksums of staged files, and after a crash the journal's timeline. Never the linked helper, the SDK, a core file
or a minidump. Take any path outside the checkout out of what you send, and say so ([the
rule](camera-probe.md#what-leaves-the-device-and-what-does-not)).

**A clean exit is not acceptance,** and no result opens a gate. A failed or stopped run stays on record, and is looked
into before a changed run is proposed ([what counts](../live-capture.md#edge-hud-acceptance-gates)).

### The questions after Close

Ask the wearer these questions, in these words, right after Close and before anything else is staged. At a terminal, ask
them right after the watch. After several runs of one window there is only one Close: the coordinator's page for the
session must say whether you ask once or for each run.

| Question | Field in `wearer_observations.every_step` |
| --- | --- |
| "During the run, apart from what the run itself showed, did the passthrough stay as it was (no freeze, black, grey, green, colour change or judder)?" | `passthrough_unchanged_during_the_run` |
| "During the run and the watch after it, did tracking stay normal?" | `tracking_normal_during_and_after` |
| "Did the Arcturus input itself turn green at any time (the boxes' green outlines do not count)?" | `green_input` |
| "Did you see the white service light on the headset?" | `white_service_led_seen` |
| "After the run ended, did anything the run showed stay in view?" | `nothing_seen_after_the_run_ended` |

- **Record a Yes as `true`.** The fifth is the other way round: a No is `true`.
- **What the run shows does not count:** the boxes, whose outlines are green in every step but `LIVE`, or the picture
  of horses. If an answer is about those, say so and ask again in the same words.
- **If the report says `neon` in `config.box_look`,** ask the third without its brackets. Nothing the app draws is
  green, so any green over the room counts. But for a fraction of a second, while a box comes or goes, its thin line
  can look greenish in front of something of a strong yellow. That is the box and not the room: ask which of the two
  it was.
- **Ask the fourth only after a run that used the camera.** Its answer is recorded, not acted on.
- **A No to the first or a Yes to the third** is a change of the view:
  [see what to do](#when-something-goes-wrong).
- **After any other answer you did not expect,** or when in doubt: record it, stage nothing more, restart nothing and tell
  the coordinator at once. That includes a No to the second and a Yes to the fifth.

<details>
<summary>Moved to the acceptance steps</summary>

- <a id="the-same-steps-on-the-box-panel"></a>[The same steps on the box panel](camera-hud-steps.md)
- <a id="the-synthetic-step-l-d3-no-camera"></a>[Synthetic boxes, L-D3](camera-hud-steps.md#l-d3-synthetic-boxes)
- <a id="the-headset-window-part-2-a-camera-run-beside-the-display"></a>[A camera run beside the
  display](camera-hud-steps.md#a-camera-run-beside-the-display)
- <a id="the-canarys-picture-step-l-d2-nothing-camera-derived-displayed"></a>[The canary's picture,
  L-D2](camera-hud-steps.md#the-canary-by-window-l-d2-row-g8)
- <a id="the-canary-by-window-l-d2-row-g8"></a>[The canary by
  window](camera-hud-steps.md#the-canary-by-window-l-d2-row-g8)
- <a id="the-check-at-the-canarys-monitor"></a>[The check at the canary's
  monitor](camera-hud-steps.md#the-check-at-the-canarys-monitor)
- <a id="the-alignment-targets-step-b4-nothing-camera-derived-displayed"></a>[The alignment targets,
  B4](camera-hud-steps.md#the-alignment-targets-by-window-b4)
- <a id="the-alignment-targets-by-window-b4"></a>[The alignment targets by
  window](camera-hud-steps.md#the-alignment-targets-by-window-b4)
- <a id="which-solution-stages-l-d4"></a>[Which solution stages L-D4](camera-hud-steps.md#which-solution-stages-l-d4)
- <a id="a-camera-step-l-d4"></a>[The first camera boxes, L-D4](camera-hud-steps.md#l-d4-the-first-camera-boxes)
- <a id="the-removal-sub-step"></a>[Taking the headset off at the end](camera-hud-steps.md#l-d4-the-first-camera-boxes)
- <a id="the-acceptance-run-on-the-panel-l-d5-by-window"></a>[The acceptance run,
  L-D5](camera-hud-steps.md#l-d5-the-acceptance-run)
- <a id="step-l-d3-on-the-strip-synthetic-rows"></a><a id="step-l-d3-synthetic-rows-row-g9"></a>[L-D3 on the edge
  strip](camera-hud-steps.md#the-edge-strip)
- <a id="steps-l-d4-and-l-d5-the-left-camera"></a>[L-D4 and L-D5 on the edge strip](camera-hud-steps.md#the-edge-strip)

</details>

The page as it was before, with the story behind the rules, is in the
[snapshot](../history/camera-hud-guide-2026-12-24.md).
