# E111: Camera provider on Frame, the socket was there only while the provider held its lease, each application update during a lease ended it, and it came back when the application was started

[Status and compatibility anchor](../status.md#e111-camera-provider-on-frame-the-socket-was-there-only-while-the-provider-held-its-lease-each-application-update-during-a-lease-ended-it-and-it-came-back-when-the-application-was-started)

Device report, read only, recorded by the coordinator from the Frame project
manager's reports of 2026-12-06: the system journal of ten boots, 2026-11-13
to 2026-12-06, the Frame manager's own dated notes and listings, an
independent reader's verdicts on five of its claims, and the Frame manager's
record of the owner's two openings of the Arcturus application on
2026-12-06. The Frame manager checked the published entry against its
records on 2026-12-06; its corrections are marked "corrected after
publication". An independent reader then asked about one sentence of the
published entry, and the Frame manager answered from the journal the same day
with one narrowing, three added facts and a correction of its own count of
lines; those changes are marked "after publication, by" (or "from") "the Frame
manager's answer to an independent reader's question". Nothing in this record
was verified from the cloud. No run of SightCircuit is part of it; the camera
checks that followed are [E113](e113.md), an entry added in the same change.
It matters because the camera helper connects to the camera provider's
socket: with the socket absent, no camera step can run.

## Words

- **Service**: the background camera service, under the identifier
  CameraSwitch until 2026-11-18 and CameraControl after; since the service's
  restart from the application's bundle on 2026-12-06 (a re-install by the
  Frame manager's inference) the provider's lines carry the identifier "sh"
  (the socket's listener still shows as CameraControl).
- **Application**: the Arcturus application's own output, which Steam relays
  under the identifier steam_output.
- **Grant**: the journal line "Granted the provider's pipeline lease
  (generation N)". **Release**: "Provider released its pipeline lease".
- Times are EST. Dates without a year are 2026.

## What was read, and how

As the Frame manager reports it:

- The system journal of the retained boots, by text search and, for the
  service, by process id and identifier: the provider host's lines, the
  application's state and update lines, the service's start and stop lines,
  crash lines (process, signal and time only), the SteamVR launcher's and
  unit's lines, and the headset's standby lines. The journal held ten boots
  when it was extracted (03:30 and 11:52:58 on 2026-12-06; the second
  extract's own header gives the journal's last entry as 11:52:56;
  corrected after publication, by the Frame manager's check of
  the published entry: the entry had "11:55", the Frame manager's earlier
  figure). The oldest,
  4109c91c, rotated out of the journal at about noon that day, so its lines
  now exist only in the Frame manager's extract; one checker read it just
  before it went.
- Listings (names, sizes, dates) of the installed service's folder and of
  the application's folder; the two version files (the installed service's
  and the one the application's bundle carries); Steam's record for the
  application, as text.
- The process table; the service process's map list (a count of matching
  lines only, no content read); a test for the socket file; the boot id.
- The service's unit file and the application's start script, read by the
  independent reader for claims 3 and 5.
- The SDK copy's notes and headers on the device (source revision 536217eb…,
  agreement of 2026-11-08), read by a separate reading session. By the
  coordinator's reading of the Frame manager's account, the notes describe a
  first setup in which the camera service is installed from the application
  and developer access to the camera is turned on, and they do not say what
  to do after an ordinary update of the application.
- The Frame manager's own dated notes for the socket sightings, the sitting's
  log for those of 2026-12-06, and the independent reader's result. Two
  checkers went through the Frame manager's draft against the journal and the
  notes; their corrections are marked "corrected" or "added" below as the
  Frame manager marks them. Later that day four independent checkers
  compared the Frame manager's four reports of the day with the raw files
  and the journal (726 numbers checked); the corrections it sent after that
  comparison are marked "corrected later" below, once for each.
- For the openings of 2026-12-06: the journal, file listings and the process
  table only; version ids only; no vendor file opened beyond the version
  file.

Not done: no vendor binary was run or searched for text; no core file or
crash dump was opened; no screenshot was taken; nothing was written outside
the Frame manager's notes. By the Frame manager, the reading was read only
and nothing was run for it.

## The leases, boot by boot

Dates are given where a time is not on the boot's first day.

| Boot | Started; last entry | Grants and releases (process, generation, the release's cause as the journal shows it) | Stretches with no lease | Notes |
| --- | --- | --- | --- | --- |
| 4109c91c | 11-13 16:01:46; 11-15 10:13:50 (how it ended was not read before it rotated out) | Grant 16:01:57, service 2534, generation 1; release 16:02:37: the application was started (running 16:02:35 to 16:02:46). Grant 16:02:47, service 2534, generation 2; release 20:39:32: the SteamVR session was being stopped. Grant 20:39:59, a new service process 61281, generation 1; no release line in that boot | none given beyond the seconds between release and grant | Corrected: the 20:39:32 release came as the session was being stopped, not crashing: "Received Quit Event from SteamVR" 20:39:31.65, steamvr.service's control process exited 20:39:31.95; steamvr.service failed 20:39:44 and gamescope-session's process was killed 20:39:55 after its stop timed out (corrected after publication, by the Frame manager's check of the published entry: the entry had "the service unit failed" and "the session's process"; the unit that failed is steamvr.service, not the camera service this record calls "service"). No "terminated abnormally" line on 11-13. Who asked for the stop was not found |
| 48ff458c | 11-15 10:13:54; 10:25:09 | No grant | the whole boot | XRService aborted repeatedly (signal 6, 10:14:06 to 10:14:26 and 10:24:16 to 10:24:36); the application ran 10:21:29 to 10:21:55; vrcompositor ended with signal 24 at 10:24:02 and signal 11 at 10:25:05 |
| d350d1e4 | 11-15 10:25:25; 11-19 19:59:41 | Grant 10:25:40, service 2573, generation 1; release 10:33:17: the application was started (10:33:15). Grant 10:33:19, the application, generation 1; no release line. Grant 10:41:24, service 2573, generation 2; release 11-17 05:18:41: an application update finished at 05:18:40 (build 26721582). Grant 11-18 19:32:03, the application (started 19:32:00), generation 1; release 19:33:54 (see the timeline of 2026-11-18). Grant 11-18 19:34:02, a new service process 441701, generation 1; release 11-19 19:03:45: the application was started (19:03:43, running to 19:03:51). Grant 11-19 19:03:52, service 441701, generation 2; no release line | 11-17 05:18:41 to 11-18 19:32:03 | Corrected: Steam put the application into "Terminating" at 10:41:20.7; its process (AVCameraMainThr, pid 7680) ended with signal 11 at 10:41:22.1 while being closed; state back to installed 10:41:23.1. Corrected: the journal does not show a reboot at the boot's end. It stops at 19:59:41 with no shutdown line, while a SteamOS update download was at 9 % and the provider was still logging; the next boot starts 52 s later. An abrupt end; the cause is not in the journal |
| b161e342 | 11-19 20:00:33; 20:04:17 | No grant | the whole boot | XRService aborted repeatedly (signal 6, 20:00:46 to 20:01:06 and 20:03:25 to 20:03:45); vrcompositor ended with signal 11 at 20:04:14 |
| 920c854a | 11-19 20:04:32; 11-24 19:49:29 | Grant 20:04:49, service 3398, generation 1; release 11-20 01:44:54: an application update finished at 01:44:53 (build 26802190). 11-24 18:47:15 to 18:50:57: see the timeline of 2026-11-24. Grant 11-24 18:50:57, a new service process 416471, generation 1; release 19:48:44: XRService ended with signal 6 at 19:48:40.9. Grant 19:48:54, service 416471, generation 2; release 19:49:22: the service was stopped for the reboot | 11-20 01:44:54 to 11-24 18:47:28 | Three more updates arrived in the stretch with no lease: 11-20 07:18:33 (26806732), 11-20 16:15:43 (26818692), 11-21 00:11:11 (26826366). Added: the headset was put on in that stretch with no grant following, at 11-20 21:37:20, 21:37:35, 21:57:37 and 21:57:52, and at 11-24 18:33:03 and 18:33:37. Added: the XRService end of 19:48:40.9 was 0.9 s after a headset-on event at 19:48:40.05 |
| e7f9160a | 11-24 19:49:46; 20:24:06 | Grant 19:50:10, service 3272, generation 1; no release line | none | The journal stops with no shutdown line; the Frame manager's note of that evening records a power loss. The application ran 19:51:16 to 19:51:30 in this boot with no release or grant line |
| 419b6a79 | 11-24 20:24:46; 11-27 01:01:39 | Grant 20:25:09, service 3346, generation 1; release 20:27:55: vrcompositor ended with signal 24 at 20:27:52. Grant 20:28:34, a new service process 11597, generation 1; release 11-25 07:06:12: XRService ended with signal 6 at 07:06:07; no update was involved | 11-25 07:06:12 to the boot's end | The application had run 20:25:53 to 20:26:08 with no release or grant line; the compositor's crash came 1 min 44 s after it ended |
| 90650a6e | 11-27 01:02:03; 11-28 14:10:33 | Grant 01:03:38, service 3335, generation 1 (the service had started 01:02:19; provider initialised 01:03:37); release 11-28 14:10:23: the service was stopped for the reboot | until the grant at 01:03:38 | The lease came back in this boot although it had been released on 11-25 07:06:12 (see the reader's verdict 4) |
| f31b4b51 | 11-28 14:10:50; 12-03 19:13:43 | Grant 19:56:34, service 3308, generation 1; release 20:22:12: vrcompositor ended with signal 7 at 20:22:11. Grant 20:22:53, a new service process 41800, generation 1; release 12-01 05:17:51: an application update finished at 05:17:50 (build 27049788) | until the headset was put on at 19:56:29 (grant 19:56:34); 12-01 05:17:51 to the boot's end | By the Frame manager, the crash of 20:22:11 is E109's by the time, pid 2477 and signal; it did not compare it with the E109 record. The coordinator's comparison: [E109](e109.md) gives "Process 2477 (vrcompositor) … terminated abnormally with signal 7/BUS" at 20:22:11.557 and the cameras reconnected by 20:22:53; time, pid and signal agree. Two more updates arrived: 12-02 01:31:15 (27078150), 12-03 18:58:05 (27127636). Added: the headset was put on at 12-03 18:53:39 with no provider line following |
| ca8b1f76 | 12-03 19:14:00; running | No grant and no provider line until 12-06. Grant 12-06 12:25:11.6, a new service process 238694, generation 1, five seconds after the owner started the application; still held at 13:30 | 12-03 19:14:00 to 12-06 12:25:11.6 | One more update: 12-05 05:57:11 (27155510). The headset was put on at 12-03 19:15:19 and on 12-06 at 01:35:31, 01:35:43, 11:49:30, 11:56 and 12:12:52 with no provider line following |

## Application updates

Nine update lines in the journal (the count is the Frame manager's, from the
journal):

| Finished | Build | A lease held? |
| --- | --- | --- |
| 11-17 05:18:40 | 26721582 | yes: released 05:18:41 |
| 11-20 01:44:53 | 26802190 | yes: released 01:44:54 |
| 11-20 07:18:33 | 26806732 | no |
| 11-20 16:15:43 | 26818692 | no |
| 11-21 00:11:11 | 26826366 | no |
| 12-01 05:17:50 | 27049788 | yes: released 05:17:51 |
| 12-02 01:31:15 | 27078150 | no |
| 12-03 18:58:05 | 27127636 | no |
| 12-05 05:57:11 | 27155510 | no |

Three arrived during a lease and each ended it one second later; six arrived
with none held.

Added by the checkers: Steam also runs short "update queued, update running"
steps that end with no new build. By the later checkers, these queued update
steps, here, in the two timelines below and in the record of the first opening,
are Steam's shader-cache jobs ("Shader Swarm download job"), and the
application's build did not change (corrected later). One ran 3 to 4 s before
the application started on 11-18 (19:31:56.447 to 19:31:57.620, running
19:32:00.721). On 11-24 the step and the start are in the same second
("Update Queued" 18:47:15.088, running 18:47:15.839, 0.75 s later), as at the
first start on 12-06 (12:25:05.046, running
12:25:06.171) (corrected after publication, by the Frame manager's check of
the published entry: its earlier report, and this entry after it, had the
step 3 to 4 s before the start on 11-24 too); the
second start of 12-06, 13:12:48.4, has none: Steam logged only "App Running"
and, at 13:12:55.9, installed (corrected: the Frame manager had first written
that one ran at each start that day). The record of the first opening also
notes two update runs while the application's state went back to installed,
between 12:26:05.5 and 12:26:07.1 (corrected later: the Frame manager had
written one). Others: 11-24 18:49:47 to 18:49:48, 19:50:11 to 19:50:14 and
20:25:44 to 20:25:45; 11-27 01:03:18 to 01:03:19, which is 18 s before the
provider initialised in that boot; 11-28 14:11:49 to 14:11:51; and 11-28
20:22:50 to 20:22:53, ending 0.3 s before the 20:22:53.4 grant. The Frame
manager: "I draw nothing from it."

## The two starts after which the provider came back

### 2026-11-18 (the lease gone since the update of 11-17 05:18)

| Time | Event |
| --- | --- |
| 19:30:10 | headset put on; no provider line followed |
| 19:31:56 to 19:31:57 | a queued update step |
| 19:32:00 | the application running |
| 19:32:03 | the application's own provider initialised, loaded and granted the lease |
| 19:32:39 to 19:32:40 | the service stopping, stopped (under its old unit name) |
| 19:32:40 to 19:32:41 | the service starting, started, from a new install folder with version id d4b4911b5426 (the Frame manager's baseline note of that evening gives the old id as 24a17800f58c; the journal's only lines naming it are in boot 48ff458c) |
| 19:33:47.1 | the application logged a stereo calibration finished |
| 19:33:50.5 | the calibration saved |
| 19:33:53.31 | the application logged that it was requesting a SteamVR restart to apply the calibration; the service stopping |
| 19:33:53.34 | "Stopping SteamVR Launcher" |
| 19:33:53.70 | XRService "Received Quit Event" |
| 19:33:54.23 | the application's lease released |
| 19:33:54.49 | the application's scope ended |
| 19:33:54.79 | vrcompositor (pid 2409) ended with signal 11 |
| 19:33:58.18 | the launcher stopped |
| 19:33:58.70 to 19:34:00.09 | the launcher starting, started |
| 19:34:00 | the service started (new process 441701), provider initialised and loaded |
| 19:34:02.6 | lease granted to the service |

The restart of SteamVR was asked for by the application (corrected by the
Frame manager's checkers; the first finding of that morning had the
compositor crashing and the session restarting when the application
closed). The crash line falls inside a stop already under way, as at the
reboots of 11-24 19:49:25, 11-28 14:10:27 and 12-03 19:13:38. Steam logged no
state line for the application's end.

### 2026-11-24 (the lease gone since the update of 11-20 01:44)

| Time | Event |
| --- | --- |
| 18:33:03 and 18:33:37 | headset put on; no provider line followed |
| 18:47:15 | a queued update step, then the application running |
| 18:47:25 | the service stopping and stopped |
| 18:47:26 | the service starting and started, from a new install folder with version id b70c3ebb2650 (the old one d4b4911b5426) |
| 18:47:27 | the new service (pid 398614) initialised and loaded the provider |
| 18:47:28 | lease granted to it |
| 18:48:25 | the application's own provider initialised and loaded; the service released; the application was granted the lease |
| 18:49:39.6 | the application logged "Camera calibration complete" |
| 18:49:40.07 | its lease released; XRService "Restarting cameras from tracking thread" (again 18:49:41.7) |
| 18:49:41 to 18:49:47 | the service granted and released the lease three times |
| 18:49:46.2 | vrcompositor (pid 2440) ended with signal 6 |
| 18:49:47.0 | XRService "Received Quit Event" |
| 18:49:47.3 | steamvr.service's control process exited |
| 18:49:47 | the application no longer running |
| 18:49:48 | vrcompositor started again (pid 411903) |
| 18:49:48.5 | steamwebhelper (pid 2970) ended with signal 11 |
| 18:49:50 | the service stopping |
| 18:49:50.0 | steamvr.service failed |
| 18:50:03.6 | XRService (pid 411884) ended with signal 6 |
| 18:50:05 | the service stopped; "Stopped SteamVR Launcher" 18:50:05.4 |
| 18:50:16.9 to 18:50:18.1 | the launcher starting, started |
| 18:50:17 | vrcompositor started again (pid 416367) |
| 18:50:18 | the service started |
| 18:50:35 to 18:50:47 | the application ran once more |
| 18:50:56 | the service (new process 416471) initialised and loaded the provider |
| 18:50:57 | lease granted to it |

No restart was asked for on this day (corrected by the Frame manager's
checkers). Here the session failed after the compositor's abort.

### Other application starts in the journal

11-13 16:02:35 (11 s); 11-15 10:21:29 (26 s, no lease in that boot); 11-15
10:33:15 (to 10:41:23, see boot d350d1e4); 11-19 19:03:43 (8 s); 11-24
19:51:16 (14 s); 11-24 20:25:53 (15 s; the compositor's signal 24 followed
1 min 44 s after it ended); and on 12-06 12:25:06 (59 s) and 13:12:48
(7.5 s), neither followed by a crash.

### 2026-11-19 against E100

[E100](e100.md) records that the owner ran the Arcturus application at
19:03:51 that evening, "which recreated the provider socket". By the
journal, the lease was already held by service 441701: 19:03:43 the
application running; 19:03:45.5 the service released; 19:03:51 the
application no longer running; 19:03:52.8 the service was granted the lease
again (generation 2, same process). No crash line between 18:55 and 19:15.
By the Frame manager, that start was not a recovery: the lease was already
held by service 441701 (granted 11-18 19:34:02). The coordinator notes that
E100's 19:03:51 is, by the journal, when the application stopped running (it
ran from 19:03:43).

## Socket sightings against the leases

Each sighting is a look at whether the socket file existed, some with the
listening process; from the Frame manager's notes and, for 12-06, the
sitting's log.

**Absent:**

- 11-11 19:14 to 19:24 (a Phase A run ended `provider_unreachable`, exit 1,
  the socket not existing; before the journal's first retained boot, so it
  cannot be matched);
- 11-17 06:54; 11-18 19:25;
- 11-20 about 21:41, 21:59 and about 22:05; 11-21 06:48; then reported
  unchanged at 11-21 18:48, 11-22 06:48 and 18:48, 11-23 06:48; 11-23 18:48;
- 11-24 before 18:47, and again between the application's exit at 18:49:47
  and the session's restart (the Frame manager's notes of that evening: the
  socket "vanished with the app" and was "gone only between the app's exit at
  18:49:47 and the restart");
- 11-26 06:49 and 18:48;
- 11-28, noted in the entry of 19:00 to 19:15, before the headset was worn
  (corrected: the Frame manager had written "about 14:12"; no look is
  recorded then);
- 12-01 06:48 and 18:48; 12-02 06:48 and 18:48; 12-03 06:48, 18:48, 19:18 and
  23:10;
- 12-06 01:53:57, 03:33:38, 11:49 to 11:51 and 12:24:52 (corrected: the Frame
  manager had written 01:41 and 03:26, which are not in either file).

**Present:**

- 11-18 about 20:09 (listener the service, pid 441701, "back since 19:34");
- 11-19 06:48; 11-19 19:13; and a note that day, "socket recreated 19:03",
  the one note close to a boundary (journal: release 19:03:45.5, grant
  19:03:52.8);
- 11-24 18:48 (listener the application, pid 398410); 11-24 about 18:51
  (listener the service, pid 416471, "came back at 18:50"; journal grant
  18:50:57); 11-24 about 20:35 (listener the service, pid 11597);
- 11-25 06:47 (listener the service, pid 11597; added, missed at first: 19
  minutes before the release of 07:06:12);
- 11-27, in the entry of 01:50 to 02:45 (listener the service, "since
  01:03");
- 11-28 from 19:56 (listener the service, pid 3308); 11-28 20:28 and 23:49
  (listener the service, pid 41800); 11-29 06:48 and 18:48; 11-30 06:48 and
  18:48;
- 12-06 from 12:26:08 (listener the service, pid 238694).

By the Frame manager, every sighting falls inside a lease when present and
outside one when absent. Two of its notes were wrong and are corrected in its
log: one called 11-25 an application update (it was the XRService abort of
07:06:07), and one, written 11-20 at 21:41, said the socket had been absent
"since the boot" of 11-19 20:04 (the absence at 21:41 is right; a lease had
been held from 20:04:49 to 11-20 01:44:54). The coordinator's comparison: the
returns that [E105](e105.md) (after the reboot of 11-27) and [E107](e107.md)
(when the headset was put on at 11-28 19:56:29) record fall on the grants of
01:03:38 and 19:56:34, and the absence [E110](e110.md) records at 12-03
19:05:19 and 19:08:17 falls in the stretch with no lease after 12-01
05:17:51.

## The independent reader's verdicts

A separate reading session, told to refute, on the claims as the Frame
manager gave them to it:

1. "The socket is present exactly while the lease is held": **holds with a
   caveat.** No sighting is within seconds of a grant or release except
   11-24 18:47 to 18:51, where the note says "came back at 18:50" and the
   grant is 18:50:57; and the notes cannot tell "lease held" from "provider
   host initialised". It added that "Provider pipeline stopped and drained"
   is not a reliable end marker (it is also printed when a service process
   exits long after its release) and that passthrough being off does not
   remove the socket.
2. "Each update that arrived during a lease ended it within about a second":
   **holds, three of three.** The reader wrote "ten in all" and "the other
   seven" while listing six; the Frame manager points out that the journal
   has nine update lines, three during a lease and six not, and that the
   count of nine is its own.
3. "After an update-ended lease it never came back through a reboot or the
   headset being put on, only when the application was started, which also
   re-installed the service": **holds with caveats.** No counter-example in
   eleven headset put-ons. "Not by a reboot" rests on the one reboot of
   12-03, which also applied a SteamOS update. The re-install is inferred: no
   journal line names the installer; it shows as the service's stop and
   start and a new binary path. A restart of only the service or the session
   after an update has no case either way. On the wearer's camera switch
   (from its notes on other explanations): no case either way.
4. "When the lease was still held at shutdown, it came back in the next boot
   once SteamVR was up and the headset was on (boots of 11-19 20:04, 11-24
   19:49, 11-24 20:24, 11-27 01:02, 11-28 14:10)": **refuted.** The premise
   is false for 11-27: that lease had been released on 11-25 07:06:12 and
   still came back at 01:03:38. The other four boots fit. Its conclusion: the
   lease's state at shutdown cannot be what decides it; what separates 11-27
   from 12-03 is that no update had arrived since the service's install. It
   also noted that the boot directly after 11-19's cut-off (20:00:33) did not
   bring the lease back in 3.5 minutes; the next one (20:04) did.
5. "In the current boot the service runs from the install of 11-24, has
   requested nothing and holds no lease, although the headset was put on; the
   bundle carries another version": **holds with caveats.** Why it stayed
   idle is not in the logs; the two version ids differ but carry no order.
   Corrected wording: the service logged no line under its own identifier or
   pid before its stop (narrowed after publication, by the Frame manager's
   answer to an independent reader's question: the entry had "no line of its
   own") and no provider or lease line. The vrclient_CameraSwitch line
   below is the service's own SteamVR client log: its words come from inside
   the service's process and reached the journal through the SteamVR log
   forwarder (process 1980), under another identifier and process id. Seven
   lines name its pid 3390 in the second 12-03 19:14:16 (corrected after
   publication, by the Frame manager's answer to an independent reader's
   question, which corrects the Frame manager's own correction from its check
   of the published entry: the entry first had "two lines of 12-03 19:14:16
   from other identifiers name its pid", the Frame manager's earlier wording,
   which that check corrected to "five lines" with "three of vrserver (.472,
   .476, .476)"; the Frame manager and its checker had missed two of
   vrserver's, where the pid stands at the end of the line after the
   program's path); with the journal's times, "…" standing for the service's
   program path, which the Frame manager leaves out: vrclient_CameraSwitch
   "CameraSwitch 2.19.5 startup with PID=3390, …" (19:14:16.457910); five of
   vrserver (.472 three times, .476 twice): "New Connect message from …
   (VRApplication_Overlay) (Args: --background) 3390" (19:14:16.472107),
   "Creating Builtin AppInfo for … (VRApplication_Overlay). , , 3390"
   (19:14:16.472113), "AppInfoManager.ProcessConnected BEGIN 3390 … 2
   system.generated.cameracontrol" (19:14:16.472117), "SetApplicationPid
   appkey=system.generated.cameracontrol pid=3390, external transition"
   (19:14:16.475684) and "SetApplicationPid: Setting app
   system.generated.cameracontrol PID to 3390" (19:14:16.475699); and
   vrcompositor "External connection from … 3390" (19:14:16.741903). None
   after that until the stop of 12-06 12:25:09 (added after publication, by
   the Frame manager's check of the published entry); the next are six at the
   stop, 12-06 12:25:09.110 to 12:25:09.113: the service's own entry below,
   two of vrcompositor ("Process CameraControl (3390) disconnected", "Lost
   pipe connection from CameraControl (3390)") and three of vrserver
   ("AppInfoManager.ProcessDisconnected …") (added after publication, from the
   Frame manager's answer to an independent reader's question: a search of the
   journal from 12-03 19:14:17 to 12-06 12:25:11 for the number standing
   alone). Added after publication, from the same answer (a query by the
   journal's process-id field): the service wrote exactly one journal entry of
   its own in this boot, at its stop: 12-06 12:25:09.109996, identifier
   arcturus-camera-preview, unit arcturus-camera-control.service, "Camera
   Control profiling history saved to" a file under /tmp; none before it, so
   "no line under its own identifier or pid" holds from the boot until the
   stop. Its SteamVR client log has lines in this boot: 143 in the journal
   (vrclient_CameraSwitch), from 12-03 19:14:16.457 to its last, "VR_Shutdown
   called" at 12-06 12:25:09.111; 70 on 12-03, 1 on 12-04, 1 on 12-05 and 71
   on 12-06 (added after publication, from the same answer). For comparison,
   the present service (238694) writes its own entries under two identifiers:
   sh (180 by the time of that answer: the provider's lines) and
   arcturus-camera-control (2, at its start) (added after publication, from
   the same answer).

## The state before the owner's opening on 2026-12-06

As read that morning, and how:

- The service: pid 3390, started 12-03 19:14:14 (the process table; the
  journal's own "Started Camera Control" is 19:14:16.36; corrected after
  publication, by the Frame manager's check of the published entry: two
  sources, not an error). No line
  under its own identifier or pid since the boot (journal text search and a
  query by pid).
- The provider library was not mapped in that process (a count of matching
  lines in the process's own map list; no content read).
- Installed service version id b70c3ebb…, install folder dated 11-24 18:47
  (the installed version file and a folder listing). The bundle's version id
  f8011c83… (the bundle's version file). The provider library in the
  application's folder dated 12-03 18:58 (a file listing).
- The application: build 27155510, feedback branch, Steam's update setting 0,
  which the Frame manager takes as automatic updates on (not verified beyond
  the value); last-played stamp 11-24 20:26:08, which by the journal is when
  its last run ended (corrected: the Frame manager had called it "last
  started").
- Socket absent (a test for the file); boot ca8b1f76; vrserver 2273,
  vrcompositor 2394.

## The two openings on 2026-12-06

The Frame manager recorded both under the coordinator's card for an opening
(items 1 to 16), which held it to observing and recording, proposing,
starting, stopping and changing nothing; by its records nothing of
SightCircuit ran from the pause run until the coordinator answered.

### The first opening, 12:25:06 to 12:26:07

The owner opened the application without telling the Frame manager first, so
the "before" reading is marked late: it was taken at 12:24:52 to 12:24:56,
9 to 13 s before the application's first state line (12:25:05.046) and 10
to 14 s before "App Running" (corrected later: the Frame manager had given
10 to 14 s before the first state line), as the "after" baseline of the
pause run ([E112](e112.md)). Nothing of SightCircuit was running at the
opening: the pause run ended 12:16:12, its watch 12:16:42.

| Item | Before (12:24:52 to 12:24:56) | After (reading 12:35:00 to 12:35:21; owner's answers to 12:40:43) |
| --- | --- | --- |
| Processes | boot ca8b1f76; vrserver 2273 (started 12-03 19:14:09), vrcompositor 2394 (12-03 19:14:10), service 3390 (12-03 19:14:14); these three start times are the process table's, and the journal's own lines for the same three are about two seconds later: vrserver "startup" 19:14:11.15, vrcompositor 19:14:11.72, "Started Camera Control" 19:14:16.36 (corrected after publication, by the Frame manager's check of the published entry: two sources, not an error) | the same boot, vrserver 2273 and vrcompositor 2394; service 238694 (started 12:25:09) |
| Service version | installed b70c3ebb… (install folder dated 11-24 18:47); the bundle f8011c83… | f8011c83… (the bundle's version file); the unit file not rewritten, but its path now a symbolic link into the application's own bundle, created 12:25:09.19, so the service now starts from the bundle; the old install folder (b70c3ebb…) no longer exists |
| Socket and lease | socket absent; no lease line since boot | socket present, listener CameraControl, pid 238694; lease held, no release line since the grant |
| Counts (stable over 15 s) | IPE 5, colour 1/0, ownership 0, iova faults 0, ICP IRQ 0, suspend exits 0, failed recoveries 0 | at 12:35:17 (in the sitting's log) and again at 12:40:43 (from the Frame manager's shell, not in the sitting's log; corrected later), the same both times: IPE 5, colour connects 1 / disconnects 1 (was 1/0), ownership requests 1 (was 0), iova faults 0, ICP IRQ 0, suspend exits 0, failed recoveries 0 |
| Power, load, heat | battery 73 % charging, charger online; load 4.81 4.65 3.82; hottest CPU zone 92 C | battery 80 % charging; load 1.28 2.75 3.50; hottest 69 C |
| The application | build 27155510, feedback branch, Steam's update setting 0 (taken by the Frame manager as automatic updates on) | no process of the application runs; the baseline tool's record changed only in the last-played stamp (11-24 20:26:08 to 12-06 12:26:05) |
| Passthrough | the owner: "On: colour and steady" (12:13:37) and "Unchanged" for the pause run and its watch (12:24:34) | see the owner's words below |
| LEDs | not asked | see below |

The journal for the opening:

| Time | Event |
| --- | --- |
| 12:25:05.045 | Steam ran a queued update step |
| 12:25:06.169 | "Game process added" |
| 12:25:06.171 | the application running |
| 12:25:07.524 | the service stopping |
| 12:25:09.110 | the old service's one journal entry of its own in that boot (pid 3390, identifier arcturus-camera-preview): "Camera Control profiling history saved to" a file under /tmp (added after publication, from the Frame manager's answer to an independent reader's question) |
| 12:25:09.119 | stopped |
| 12:25:09.19 | the unit file's path made a symbolic link into the bundle |
| 12:25:09.21 | "Reload requested from client PID 238674 ('systemctl')", finished 09.89; the PID lies between two of the application's tracked child processes |
| 12:25:09.943 | starting |
| 12:25:10.083 | started: new process 238694 |
| 12:25:10.317 | "[CameraPlaybackLEDs] Initializing LED controller", from the new camera service |
| 12:25:10.478 | passthrough interface initialised (the provider's lines carry the identifier "sh" with pid 238694) |
| 12:25:10.553 | the same LED controller line from the application |
| 12:25:10.572 | provider loaded |
| 12:25:10.573 | "Failed to connect to socket: Connection refused" (once) |
| 12:25:10.576 | XRService "External camera ownership requested" |
| 12:25:10.600 | the same LED controller line again from the application |
| 12:25:10.773 | "Connected to socket" |
| 12:25:11.526 | XRService "Color passthrough cameras disconnected, switching Room View to use tracking cameras" |
| 12:25:11.531 | "Color passthrough requested: 0" |
| 12:25:11.599 | "Granted the provider's pipeline lease (generation 1)" |
| 12:25:11.655 | the provider: "Opened LED fault file for monitoring" |
| 12:25:12.958 | "Color passthrough requested: 1" |
| 12:25:13.009 | "Passthrough cameras resumed" |
| 12:26:04.851 and 12:26:04.956 | at the application's close, the provider's cameras paused and resumed |
| 12:26:05.500 to 12:26:07.154 | the application's state back to installed (two update runs in between, Steam's shader-cache jobs by the checkers); about 59 s in all |

No crash line, no SteamVR launcher or session line and no core file from
12:25:00 (checked to the reading of 12:35:17 to 12:35:21, the one in the
sitting's log; corrected after publication, by the Frame manager's check of
the published entry: the entry had "checked to 12:40:43", a reading from the
Frame manager's shell that is not in the sitting's log); no reboot. The
journal itself has no crash, launcher or session line from 12:25:00 to
13:35:00. The journal names no installer; that
the service was re-installed is inferred by the Frame manager from the stop,
the unit's path made a symbolic link and the new process (corrected later: the
Frame manager had written that the unit file was rewritten and had not named
the reload line). By its corrected account, the reload line names a systemctl
process whose PID lies between two of the application's tracked child
processes, "so the application doing it is better supported than I said". There
were three LED controller lines, one from the new camera service and two from
the application, with the application's "camera-playback-leds" helper process
(pid 238796, tracked by Steam until 12:26:05.5; no start time given) and the
provider's LED fault file line (corrected later: the Frame manager had reported
one such line); the journal has no LED request line after 12:25:12, which
stands. The headset was on from 12:12:52; off and on between 12:30:26 and
12:31:12; in standby from 12:31:18.8; the provider pauses and resumes its
cameras with it. The after reading was taken five minutes after the owner said
it was closed (12:29:57) and 8 min 55 s after the journal's close. The only
process running from the application's folder was the camera service itself,
which now runs from the bundle.

While the application was open, by the Frame manager's corrections (left
out of its earlier report): the provider logged "Applying appearance preset
12 (Prefer Low Noise with Stationary Detail) at 2464x2464" at 12:25:57.4 and
"[StereoCalib] Stereo applied; front alignment waiting" at 12:26:02.99; two
ASSERT lines at 12:25:15.97 ("Somebody locked a non-leaf shared memory …");
and at 12:26:04.8 "Process called VR_Shutdown … but still has 1
reference(s) … Behavior is undefined". By the Frame manager, none is a crash
line; the journal does not show who caused the preset line, and the owner
said they pressed nothing. The journal has three more lines of the same
kinds, which neither the Frame manager's reports nor this entry gave
(corrected after publication, by the Frame manager's check of the published
entry: added): a third ASSERT with the same text at 12:25:06.259
(vrclient_vrwebhelper_keyboard); "Process called VR_Init or xrCreateInstance
2 times without a matching VR_Shutdown or xrDestroyInstance. Behavior is
undefined." at 12:25:10.268; and "Applying appearance preset 9 (Experimental
ANR - Balanced (single-pass TF + sharpening)) at 2464x2464" at 12:25:13.065,
before the preset 12 line of 12:25:57.400. By the Frame manager's answer of
the same day, none of these three is a crash line either: they are log
messages only, an ASSERT text from a client library
(vrclient_vrwebhelper_keyboard), a "Behavior is undefined" warning
(xrclient_ArcturusVisionCamera) and an information line about an appearance
preset (the camera service); it checked the journal again then: from 12:25:00
to 12:26:10 it has no "terminated abnormally", no core-dump line, no "Main
process exited" and no "Failed with result" line, and no core file is listed
for this boot.

**The owner's words**, by dialog in the Frame manager's session (labels they
picked; a free answer was possible):

- 12:28:47: whether it was them and whether it was closed: "Yes, me; it's
  still open"; what they did: "Re-installed camera service"; what they saw
  when it closed and passthrough now: "Went dark briefly; normal now"; the
  LEDs, wearing the headset: "Can't see them while wearing".
- 12:29:57, after the Frame manager said the process table showed no
  application process and asked what they still saw open: "Nothing; it is
  closed".
- 12:40:43: what they pressed, in order: "Opened it and closed it only" (the
  other choices: "Opened it, pressed re-install, closed it" and "Opened it,
  changed other settings"). Developer camera access: "On: it was already
  on". The LEDs, headset off: "Red off, white off".
- By 12:40:43 (the record gives this answer no time of its own), Steam's
  update setting for the application: "No, not yet"; the setting still
  reads 0.

So the owner's two answers conflict: at 12:28:47 they answered that they
had re-installed the camera service, and at 12:40:43 that they had only
opened and closed the application. The Frame manager's "by their words they
pressed nothing" rests on the later answer, and the journal's support for
it is the timing: the service's restart came 1.4 s after the application
started (corrected later: the Frame manager had not said that the answers
conflict or what its reading rests on). The Frame manager reads that
restart as the application's own doing, and its re-install as inferred. By
the Frame manager, the outcome is the card's fourth case: no process of the
application running, the socket present with the camera service listening,
no crash or restart, and passthrough normal by the owner.

### The second opening, 13:12:48 to 13:12:56

The owner opened the application again to check Developer camera access.

| Time | Event |
| --- | --- |
| 13:12:21.658 | headset put on |
| 13:12:48.430 | "Game process added" |
| 13:12:48.431 | the application running (no queued update step) |
| 13:12:49.48 to 13:12:55.89 | the same two LED controller lines from the application as at the first opening, and a "camera-playback-leds" helper process (pid 257373); added later |
| 13:12:55.818 | the provider's "Passthrough cameras paused" |
| 13:12:55.871 | "resumed" |
| 13:12:55.886 | state back to installed; about 7.5 s |

The service did not restart: the same process 238694, the same version id
f8011c83…. No release and no grant line; the lease of 12:25:11.6 still held.
Socket present, listener CameraControl 238694. No crash line, no session
line, no core file; vrserver 2273 and vrcompositor 2394 unchanged at
13:13:56; boot ca8b1f76. No process of the application ran when the Frame
manager next read the process table. The Frame manager's "before" reading
for the probe at 13:13:32 (36 s after that close, taken before it knew of
it): the baseline tool's record changed only in the last-played stamp
(12:26:05 to 13:12:55); the counts stable over 15 s and the same as at 12:35
(IPE 5, colour 1/1, ownership 1, the rest 0); battery 97 %, charger online;
load 2.53 1.61 1.63; hottest CPU zone 78 C.

The owner, by dialog: at 13:13:15, before the Frame manager had seen the
second opening, headset "On: colour and steady" and Developer camera access
"Yes, it is on"; about 13:15, asked about the opening, "Me: checking
Developer access", and what they saw when it closed, "Went dark for a
moment" (choices: "Nothing changed", "Went dark for a moment", "Something
else changed"). Corrected later: the Frame manager's earlier report, and
the positions card's second issue after it, had "about 13:17".

### Journal lines per minute around the openings

Left out of the Frame manager's earlier reports and given in its
corrections; its usual counts do not include these kinds. Lines per minute
of four kinds: kernel "qcom-camss acb8000.isp" such as "Active estimator 4,
Large drop detected. Running switch now"; XRService "ISP to kernel offset
has changed … It is possible some frame times were incorrect"; "We will
drop" or "Large drop detected"; "not in-sync". The rows for the openings:

| Minute | camss | ISP offset | drop | not in-sync | What was happening |
| --- | --- | --- | --- | --- | --- |
| 12:25 | 0 | 0 | 8 | 1 | application opened; new service takes the lease |
| 12:26 to 12:31 | 0 | 0 | 0 | 3 | application closed; headset off |
| 13:12 | 0 | 0 | 0 | 1 | headset on 13:12:21; application 13:12:48 to 13:12:56 |

The Frame manager: "I draw nothing from this."

## What this record shows

As reported, and not checked from the cloud:

- By the Frame manager's comparison, which the independent reader found to
  hold with a caveat, at every dated look that the journal can be matched
  against the socket was present while the provider held its lease and
  absent while it did not (the caveat: no sighting is within seconds of a
  boundary except 11-24 18:47 to 18:51, and the notes cannot tell a held
  lease from an initialised provider host).
- Three of three application updates that arrived during a lease ended it,
  one second later (11-17, 11-20, 12-01).
- After an update-ended lease, the provider came back in three cases
  (11-18, 11-24, 12-06), each time when the application was started, and
  each time with the service stopped and started from another version (new
  install folders d4b4911b5426 and b70c3ebb2650, then the bundle's
  f8011c83…). It did not come back in any of eleven headset put-ons without
  the application (the reader's count; by the coordinator's count of the
  table it runs to 12-06 01:35:43, and the table also has 11:49:30, 11:56
  and 12:12:52 that day with no provider line following).
- On 2026-12-06 it came back with no crash line, no session line and no
  reboot in the journal, and was still there after a second opening of the
  application, with the same service process and lease, still held at
  13:30, the last time read.
- On 2026-11-18 the SteamVR restart was asked for by the application after a
  calibration, and the compositor's crash line fell inside that stop; of the
  two starts, only on 2026-11-24 did the session fail after the compositor's
  abort without such a request.

## What it does not show

- Why the service stays idle after an update. The logs do not say, and the
  two version ids carry no order.
- That a reboot cannot bring the provider back after an update: there was
  one reboot in that state (12-03), and it also applied a SteamOS update.
  By the reader, the boot of 11-27 had the lease come back after a reboot
  when no update had arrived since the service's install.
- What a restart of only the service or of the session would do after an
  update, or the wearer's camera switch: no case either way.
- That the re-install is what brings the provider back. It is inferred from
  the stop, the new start and the new version id; no journal line names an
  installer, and on 12-06 the owner, by their later answer, pressed nothing
  about the service.
- That the provider stays up. An update may end the lease again, and Steam's
  setting for the application still read 0, taken as automatic, at 12:40
  EST.
- Anything about the camera path itself: the camera checks that followed are
  [E113](e113.md).

## What it means for the route

The coordinator's reading, against route step 4 and decisions 5 and 8 of
[Stable version 1](../live-capture.md#stable-version-1):

- **Decision 5.** Asked in the coordinator's session on 2026-12-06 how to
  bring the camera link back, the owner answered "I re-install it
  (Recommended)", and answered "Yes, even after a crash (Recommended)" on
  whether the two camera checks reopened on 2026-12-04 may follow in the
  same sitting ([scope](../poc-scope.md), row "The camera provider and the
  camera checks after a re-install (2026-12-06)"). The question said that
  both earlier times SteamVR's compositor crashed and the session restarted
  when the application closed; this record corrects that (corrected by the
  Frame manager's checkers): on 2026-11-18 the application itself asked for
  the SteamVR restart. The provider then came back at the application's
  start, with the service restarted from the bundle and, by the owner's
  later answer, nothing pressed about it. Whether the owner's answer on the
  same sitting also covers this return without a re-install is the owner's
  to confirm in the Frame manager's session before any check (scope row).
- **Route step 4.** Its line that the socket came back before 2026-12-01 "when
  the owner opened the Arcturus application" ([E100](e100.md)) reads, by this
  record, as a start during a held lease, ended and renewed within seconds, not
  a recovery; its line that closing the application was followed on 2026-11-18
  by a SteamVR restart already carries this record's correction (the restart
  was the application's own request and the compositor's crash line fell inside
  that stop). Once the provider is back, the step has the two camera checks run
  again, each on the owner's word, before any camera step is proposed; they are
  [E113](e113.md).
- **Decision 8.** Asked in the coordinator's session on 2026-12-06 whether
  to hold the application's updates in Steam until the stable version is
  tagged, the owner answered "Yes, hold until the tag (Recommended)", which
  reverses the choice of 2026-11-07 to leave its automatic updates on
  ([E85](e085.md)); asked about SteamOS and SteamVR, "Yes, hold them
  (Recommended)" (scope row "Updates held until the tag (2026-12-06)"). The
  setting is the owner's to change; by their answer "No, not yet" and the
  value still 0, it had not been changed by 12:40 EST that day.

The read-only check the owner asked for was set up in the Frame manager's
session at 13:53 EST on the owner's confirmation there ("Yes, set it up in
this session"); it runs there at about 06:48 and 18:48, messages the
coordinator only when something changed, lives only as long as that
session and expires after 30 days.

No acceptance row is accepted by this record and no gate opens.
