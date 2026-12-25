# Shared-memory reader reference

The shared-memory reader is a small diagnostic. It reads gray pictures from a file in shared memory,
where a community camera program can publish them. This page is for whoever changes or tests it without
a headset.

**It has no part in the camera path in use today.** It was made for the
[capture provider](capture-provider.md), which is paused. It is separate from recognition, Qt, OpenVR,
Vulkan and the headset's display.

Everything below uses generated pictures. A pass never proves how a real program writes, or which camera
its pictures come from. Reading a real file on the headset is in the
[device checks](capture-device-checks.md#check-existing-luma-shared-memory).

<a id="isolated-luma-reader-and-synthetic-producer"></a>

## Build and test the reader

```bash
bash scripts/build_shm_reader.sh
python3 -m unittest discover -s tests -p test_shm_capture_check.py -v
```

The build needs Linux on x86_64 or ARM64 and a C++17 compiler. It makes the reader and a **fixture**
that writes generated pictures, in `artifacts/shm-reader/`. It downloads and installs nothing, activates
no layer and starts neither program.

The native tests skip if the programs are not built. CI builds them first. With PyAV installed, one test
also decodes the saved picture. An earlier version of these tests passed on the headset
([E23](../evidence/e023.md)); the checks in the cloud are in [E9](../evidence/e009.md).

## Try it with generated pictures

1. Start the fixture in one terminal. It runs for 10 seconds:

   ```bash
   mkdir -p artifacts/shm-check
   artifacts/shm-reader/sightcircuit-shm-fixture \
     --create artifacts/shm-check/new-synthetic.shm --seconds 10 --mode split
   ```

2. While it runs, read from it in a second terminal, in the same checkout:

   ```bash
   python3 scripts/shm_capture_check.py --read \
     --source artifacts/shm-check/new-synthetic.shm --camera 1 --seconds 3
   ```

The report should say `"status": "captured"`.

The fixture fills two slots with gray pictures of 64 × 48. Each slot has a brightness of its own. In
`split` mode it pauses in the middle of each picture. It leaves its file for you to look at.

**Use a new file name for each run.** The fixture refuses a file that exists. It also refuses
`/dev/shm/mrhand-pt`, the file of the community program.

Other modes make the faults that the reader must notice: `odd` (never finished), `stale` (five seconds
old), `one` (one picture, then no more), `truncate`, `replace` and `restart`. `--help` lists all
options. Without arguments, either program prints `not_run` and ends with exit 3.

## File layout and reading rules

The pinned [protocol header](../../third_party/mrhand/README.md) defines the file: a header of 96 bytes
with two slots of 32 bytes, then one gray picture for each slot in use. One or two slots are allowed,
and at most 16 MiB a picture.

The reader opens the file read-only and copies at most ten times a second. A copy counts only if:

- the slot's sequence number is even, and the same before and after the copy;
- its time is not older than `--max-age-ms`, and at most 100 ms in the future;
- the file is still the same one, with the same size and header.

**Writing order.** The writer sets an odd sequence number, then a full memory barrier, then writes the
picture, then publishes the next even number. The reader uses acquire loads and a barrier before its
last check. The community program's writer has not been checked for this on ARM64. It needs a review or
a fix before a trial with a real provider.

**Restarts.** The file has no generation number. A counter that goes backwards is reported as
`source_restarted`. A restart that catches up between two reads is not noticed.

## Safety

- The reader is a child process of the Python command. If it crashes, for example because the file was
  cut short, the command reports it. After a deadline the reader is terminated, then killed.
- If the command itself dies, Linux kills the reader.
- Neither process may leave a core file, because it could hold a picture. If that cannot be prevented,
  `--read` is refused: `core_files_not_prevented`, exit 1.
- No picture is saved unless you ask with `--preview NEW.png`. It is written after the source is closed,
  and never replaces a file.
