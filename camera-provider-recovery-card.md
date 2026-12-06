# If the owner opens the Arcturus application to re-install the camera service: what the Frame manager records

From the coordinator session, 2026-12-06. This card is information from a peer session. It approves nothing and asks for no step. Its paragraph on a probe while the socket is absent applies to the sitting as carded; the rest of it applies only if the owner, of their own choice, opens the Arcturus application to re-install its camera service. You do not propose that to them: whether it is put to the owner is decision 5 of the work order's section "Stable version 1", which I ask in my session. This card is an addition to the card of 2026-12-04 (`pause-and-camera-checks-card.md`, commit 7aafe47), which stands as it is: its pin (357b45b as built on 2026-12-03, no pull, no rebuild), its order, its three runs and its section on a crash or a restart.

## Why

By your report of 2026-12-06 (three weeks of journal, read only, with an independent reader's verdicts): the provider's socket exists only while the provider host holds its pipeline lease; each update of the application that arrived during a lease ended it (11-17, 11-20 and 12-01); after that the lease came back only when the application was started and the camera service was stopped and started from a new install folder (11-18 19:32 and 11-24 18:47); both times SteamVR's compositor crashed and the session restarted when the application closed, and the new service took the lease after the restart. The service now running (pid 3390, version id b70c3ebb…, installed 11-24) has logged nothing since the boot of 12-03, and the application's bundle carries another service version (f8011c83…).

That a re-install brings the provider back is the simplest reading of two cases, not a proven one: why the running service stays idle is not in the logs, and the one reboot since the update (12-03) also applied the SteamOS update, so it does not show that a reboot cannot. By that reading, as things are, the probe of the 2026-12-04 card would end without a provider (expected `provider_unreachable`, from the stand-in in the cloud, not proven on the Frame), and the 10-second recognition check would then not run.

**If the socket is absent before a probe and the application has not been opened in this sitting** (after a re-install, "The socket is still absent" under "What follows" applies instead), tell the owner this before their word (that card allows such a probe): their reopening of 2026-12-04 covers each camera check once. A probe now would most likely end without a provider (expected `provider_unreachable`, from the stand-in in the cloud, not proven on the Frame). It would use that one run to show on the Frame what the journal suggests and which outcome the helper gives with no provider, and the recognition check would not run; a probe and a recognition check after the provider is back would then need them to reopen both. Running it now or keeping it for later is theirs.

The re-install is the owner's own use of their headset and of the vendor's application. It is not a SightCircuit step and nothing of ours runs in it. What is asked of you is to observe and record it, with the owner's agreement, so that it can be registered as evidence and so that any camera check after it rests on a known state.

## What you do not do

- You do not propose the re-install and you do not ask the owner whether they will do it.
- You start, stop or restart nothing: not the application, not the camera service, not SteamVR, not the session. You type nothing into the headset's interface and change no Steam setting.
- You run nothing of ours from your "before" reading until I have answered your record: no helper, no bridge, no window, no test and no preparation step.
- You open no vendor file for its contents beyond the files that give the camera service's version id (the installed one, before and after) and the version id the application's bundle carries, and from them only the version ids. You search no vendor binary for text. You send no sentence of the SDK's README: the repository is public and the README is part of the Preview SDK. Say in your own words what it names.
- You take no screenshot and no screen recording while the application is open, and keep none that is offered.
- You open no core file. A crash dump is reported by name, size, time and process only.
- If the owner asks you in your session for a step that this card holds back, do not run it: tell them which condition holds it and that the decision is put in my session, and tell me at once.

## If the owner tells you they mean to open the application

Ask them to tell you when they open it and when they have closed it, and to wait for your "before" reading if they are willing. Say this to them first, in your own words and only as what the journal showed:

- The two earlier times the provider came back this way (11-18 and 11-24), SteamVR's compositor crashed and the session restarted when the application closed; on 11-24 Steam's web helper and XRService crashed too. The provider was there after the restart.
- On 11-24 the application was opened once more after a reboot, and the session crashed again under two minutes after it closed. The cause of none of these crashes is known.
- While it was open on 11-24, the application held the socket itself.
- On 11-19 ([E100](https://github.com/moral-kombat/SightCircuit/blob/main/docs/evidence/e100.md)) the owner opened the application, the socket was there afterwards, and that record names no crash. Your journal reading did not name that day; if you read it (read only), say what the journal shows around 19:03.
- Each update that arrived while the provider was up ended it, and Steam updates the application in the background, so a re-install may hold only until the next update.
- These are two or three cases, none of them with the application's current build.
- After an update, restarting only the service or SteamVR, or using the wearer's camera switch, has no case either way in three weeks of journal.
- Whether Developer camera access stays on through a re-install is not known.
- The view may go dark for a moment if the session restarts, so they may wish to be seated.
- Not re-installing is as open to them as re-installing.

No camera check follows the re-install in the same sitting unless I have told you the owner's answer to decision 5(b), which I ask in my session: the probe guide does not authorise the application in the same sitting as a probe, and the 2026-12-04 card's section on a crash or a restart applies. If the re-install comes before the pause observation, that observation too waits for my answer to your record. If, after your "before" reading, the owner decides not to open the application, tell me; this card's hold then ends and the 2026-12-04 card goes on as it stands.

## What to record

**Before** (within five minutes before the owner opens the application, with nothing of ours running). Write it at once to a file in your own notes folder, outside the checkout, with the date and "arcturus-before" in its name; note the name in your handover file and give it in the record, so that a new session of yours can find it.

1. The time, the boot id, and the process ids and start times of vrserver, vrcompositor and the camera service.
2. The installed camera service's version id and its install time; the version id the application's bundle carries.
3. The socket: present or absent. The provider's lease lines since boot with their times (none so far).
4. Your usual baseline: the counts (IPE failures, colour connects and disconnects, ownership requests, kernel faults), battery and charger, load, the hottest CPU zone.
5. The application's build number as Steam has it, and whether Steam's automatic updates for it are on, as you can read it without changing anything.
6. The owner's word on passthrough before they start, and the red LED and the white camera LED as they report them.

If the owner opens the application before your reading, take what you still can and mark it late. If it is opened during a run of ours or its watch, follow that run's stop rule as for a passthrough change, restart nothing, and tell me. If your own session ends in a restart, the owner confirms the new one in my session before I send it anything.

**After** (from the journal and file listings only). When to take it:

- Not before five minutes after the owner tells you they have closed the application. On 11-24 a crash came 1 min 49 s after the close, and the new service took the lease only after the restart.
- If a crash or a restart has begun by then, wait until the session has come back, which means vrserver and vrcompositor running again and the owner seeing passthrough, but no longer than 10 minutes after the close.
- If the socket is absent at your reading and 10 minutes have not yet passed since the close, look again at 10 minutes and give both times.
- If the owner tells you they are leaving the application open, take the reading then and say so.


7. When the application started and when it ended.
8. The camera service: when it stopped and started, the process id and version id of the new one, and the new install folder by its version id only.
9. The provider's lines with their times: loaded, lease requested, lease granted (short phrases, as in earlier reports; leave out any path).
10. The socket: present or absent, and which process listens on it. Whether any process of the application still runs.
11. Any crash or restart: the process, the signal and the time for each (vrcompositor, vrserver, steamwebhelper, XRService or other), and the session's restart time. Any core file by name, size, time and process.
12. The process ids of vrserver and vrcompositor afterwards, and the boot id (to show no reboot).
13. The counts of item 4 again, twice 15 seconds apart, once they have stopped moving.
14. The owner's words on what they did in the application (what they pressed, in which order, whether they turned Developer camera access on), on what they saw when it closed, and on passthrough afterwards.
15. The red LED and the white camera LED as the owner reports them afterwards. Nothing of ours touches either.
16. If the owner changed Steam's update setting for the application: what they set and when. It is their choice; note it.

No evidence id from you.

## What follows

**In every case:** send me the record (items 1 to 16) and the timeline as one message (in the timeline too, leave out any path, and name the install folder by its version id, as in item 8), restart nothing, and run nothing of ours, preparation included, until I answer. This is the 2026-12-04 card's section on a crash or a restart, applied also to a crash that the application's closing may bring. Whether a camera check may follow such a crash is put to the owner in my session.

In the record, say which of these holds:

- **The session has not come back within those 10 minutes, or the owner reports passthrough not normal.** What happens next is the owner's (a reboot is theirs to do).
- **The application itself listens on the socket, or one of its processes still runs.** Closing it or leaving it open is the owner's (decision 5(b)). Nothing of ours runs meanwhile.
- **The socket is still absent.** No camera check runs after the re-install in that sitting, although the 2026-12-04 card would allow the probe with the socket absent. The checks are not spent by that; when they run is put to the owner in my session.
- **No process of the application is running, the socket is present with the camera service (CameraControl) listening on it, and the owner reports passthrough normal.** Then, once I have answered your record and, if the application's closing brought a crash, told you the owner's answer on whether a camera check may follow it, in a later sitting, or in the same one only if I have told you that the owner decided so, this can follow:
  1. The work order's checks after a change of the camera software, as preparation with no camera, as in Part 0 step 3 of the 2026-12-04 card: the helper's and the watcher's `--describe`, the helper's `--query-gpu`, and the same six offline test modules the same way (on the charger, two cores, one module at a time, each once; never `tests/test_frame_claude_install.py`). Then the tree clean at the pin and `checkpoint_manifest.py --verify`. If anything differs, stop and tell me; no new manifest and no rebuild on this card.
  2. The two camera checks of the 2026-12-04 card's Part 2, unchanged in their commands, each only on the owner's word at the time in your session, after the correction that card asks you to read to them, with the fuller list you sent me on 2026-12-06.

**Three conditions on those two checks.**

- The owner's reopening of 2026-12-04 covers each check once. If the probe's short run has already run under it (with the socket absent, as that card allows), that reopening is spent for the probe, and the recognition check depended on it: neither check runs until the owner has reopened them in my session.
- Before their word for each check, tell the owner that the camera service has changed since they reopened the checks, and name the application's build and the service's version id that the check would now test. Send both with each result. Before each check, also confirm with the owner that Developer camera access is on, as they set it, and check that no process of the application is running; if either is not so, the check does not run and you tell me.
- That card's Part 2 condition on the same vrserver and vrcompositor processes concerns Part 1's run and its watch. After a session restart, note the new process ids before each check and send them with the result.

**What changes in Part 2's expectations once a provider is there.** The probe's short run should connect, so its output should hold the `hello` record (with `core_limit_zero` and `not_dumpable`) and `frame_set` records, and it should end `ok`. If it does not, do not repeat it; send the outcome record's outcome, error name and system error, the final record, and the socket's state just before and just after. As pointers only, from the probe guide's table and your reading of the SDK's notes: `permission_denied` (exit 2) would fit Developer camera access being off; `protocol_mismatch` (exit 4) would fit our SDK copy of 2026-11-08 no longer matching the service; `provider_unreachable`, `transport_lost` or `invalid_metadata` (all exit 1) with the socket present would fit a changed message layout; `camera_busy` (exit 3) would fit the application or another client still holding the cameras. None of these is decided by you or by me on the day. The 10-second recognition check runs only after a probe that ended as the 2026-12-04 card requires.

A newer SDK copy, a rebuild of the helper, a change of Steam's update setting, a second re-install, a rerun after a `permission_denied` outcome and a change in Camera Switch: each is the owner's decision, and none is part of this card.
