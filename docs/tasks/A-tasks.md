# Role A task cards: Sensing engineer (ESP32 firmware + Python sensing pipeline)

> How to use: read `docs/00-SHARED-CONTRACT.md`, `docs/01-ROLE-A-SENSING.md` and the card you were given. Follow the pickup protocol in `docs/tasks/README.md` and the git workflow in `docs/WORKFLOW.md`.
> One card = one worktree `../wt/<ID>` = one branch `<issue#>-<ID>-<slug>` = one PR with `Closes #<issue#>`. The contract wins over the role file; these cards win over both where they pick a concrete name or number.
> Firmware cards have an **agent part** (write code, make `idf.py build` pass) and **HUMAN steps** (flash, wire, watch serial). If `idf.py` is not installed where you run, finish the code and mark the build as a HUMAN step.

## Conventions used by every card

- **Python**: 3.12, must import on Linux (R3). Tests: `pytest` from the repo root (root `pytest.ini` is created by B0.1). Test dirs: `backend/tests/`, `tools/tests/`.
- **Time rule for sensing code**: sensing classes never call `time.time()` themselves. They use the `now` / `recv_ts` argument they are given. This makes them replayable and testable.
- **Event dicts emitted by A** (no `id`/`ts`, B fills them): `{"type", "layer": "physical", "severity": "info", "source": "sensing", "title", "zone", "data"}`.
- **Link ids** are smaller node first: `0-1`, `1-2`, `2-3`, `0-3`, `0-2`, `1-3`. Fixed vector order (from `config/room.yaml` `links`): `["0-1","1-2","2-3","0-3","0-2","1-3"]`.
- **Serial line formats** are in contract §10.2. **Commands** are in §10.3.
- **Module layout (new names, all A-owned)**: `backend/bvl/ingest/{__init__,parser,csi_decode,serial_source,replay_source,recorder,pipeline}.py`; `backend/bvl/sensing/{__init__,csi,calibration,zones,door,occupancy,engine,synth,debug_ws}.py`; `backend/bvl/rules/tamper.py`. Create an empty `__init__.py` in a package folder if it is missing.
- **Imports in tests**: `from bvl.ingest.parser import parse_line` (the root `pytest.ini` from B0.1 should contain `pythonpath = backend .`; if the line is missing, add it and say so in the PR). Test files under `tools/tests/` start with `import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))` so `import tools.eval...` works. **Test file basenames must be unique in the whole repo** (pytest default import mode, no `__init__.py` in test folders): every test file name in this file is already unique, do not rename.
- **Synthetic data**: from card A2.7 on, tests build input with `bvl.sensing.synth` (`synth_lines`, `drive`, `Segment`). Synthetic data proves the code paths only; real accuracy numbers come from A7.
- **Test helpers**: `backend/tests/fakes_a.py` (created by A4.1) has `FakeState` and `FakeCtx` for rule tests. Cards before A4.1 that need an `emit` use a plain `events = []; emit = events.append`.
- **Windows commands** (ESP-IDF PowerShell, "ESP-IDF 5.x PowerShell" shortcut from the installer): `cd firmware` then `idf.py set-target <chip>` (once; chip = `esp32`, `esp32s3`, ... from A0.1), `idf.py build`, `idf.py -p COM5 flash`, `idf.py -p COM5 monitor` (exit with `Ctrl+]`), or all in one: `idf.py -p COM5 flash monitor`.

## Index

| ID | Title | Priority | Size | Milestone | Depends on | Hardware? |
|---|---|---|---|---|---|---|
| A0.1 | Toolchain, drivers, hardware inventory, cables | must | M | C1 | none | yes |
| A0.4 | esp-csi smoke test (csi_send / csi_recv) | must | M | C1 | A0.1 | yes |
| A0.5 | Sensing channel + `config/room.yaml` | must | S | C1 | B0.1 (repo tree) | yes (channel scan) |
| A2.1 | Serial line parser | must | M | C1 | B0.1 | no |
| A2.7 | Synthetic CSI generator + fixtures (new) | must | M | C1 | A2.1 | no |
| A1.1 | Firmware skeleton + Kconfig | must | S | C1 | A0.1, A0.4 | build only |
| A1.2 | `bvl_io`: output queue, console commands, node id | must | M | C1 | A1.1 | yes |
| A1.3 | Wi-Fi + ESP-NOW init, fixed channel, fixed PHY rate, probe TX | must | M | C1 | A1.2 | yes |
| A1.4 | CSI capture + node MAC table (`CSI,...` lines; covers A1.4 + A1.5) | must | L | C1 | A1.3 | yes |
| A1.6a | Probe scheduling, free-running with jitter + `RATE` | must | S | C1 | A1.4 | yes |
| A1.7 | `HB` heartbeat line | must | S | C1 | A1.4 | yes |
| A2.2 | Serial source (multi-port, reconnect, commands) | must | M | C1 | A2.1 | partly |
| A2.3 | CSI decode (hex to 52 subcarrier amplitudes) | must | S | C1 | A2.1, A2.7 | no |
| A2.6 | `IngestPipeline` (record routing + R1 hooks) | must | M | C1 | A2.1, A2.2 | no |
| A1.8 | `CH` command (runtime channel change) | must | S | C2 | A1.2, A1.3 | yes |
| A3.1 | Per-link motion score (`csi.py`) | must | M | C2 | A2.3, A2.7 | no |
| A3.2a | z-score + link hysteresis (`calibration.py`, part 1) | must | S | C2 | A3.1 | no |
| A3.2b | Empty-room calibration + `data/calibration.json` (part 2) | must | M | C2 | A3.2a | no |
| A3.6a | `SensingEngine` core: links, nodes, calibration, `state_fragment` | must | L | C2 | A3.1, A3.2b, A2.6 | no |
| A1.10 | Serial throughput check, 4 nodes | must | M | C2 | A1.6a, A2.2, A3.6a | yes |
| A5.1 | `sensing.html`: per-link z chart, rate, RSSI | must | L | C2 | B1.7 (or `?mock=1`) | no |
| A5.2 | `sensing.html`: calibration wizard | must | M | C2 | A5.1, A3.6a | no |
| A4.1 | Tamper rule part 1: node offline + silent blinding | must | M | C2 | A3.6a, B1.5 (or stub) | no |
| A4.2 | Tamper rule part 2: shielded blinding + restored | must | M | C3 | A4.1 | no |
| A4.3 | Foil test: measure dB, set threshold, time 5 tries | must | M | C3 | A4.2, A1.10 | yes |
| A3.3a | Zone classifier (`zones.py`) with geometry templates | must | M | C3 | A3.2a | no |
| A3.3b | Zone calibration (learned templates) | must | M | C3 | A3.3a, A3.6a | no |
| A3.4 | Door state machine (`door.py`) | must | L | C3 | A3.2a | no |
| A3.5 | Occupancy + presumed (`occupancy.py`) | must | M | C3 | A3.3a, A3.4 | no |
| A3.6b | `SensingEngine` full: zones, door, occupancy, events | must | L | C3 | A3.3b, A3.4, A3.5 | no |
| A6.1 | Raw recorder (`RawRecorder`, `tools/record_raw.py`) | must | M | C3 | A2.2 | partly |
| A2.5 | `ReplaySource` | must | S | C3 | A6.1, A2.6 | no |
| A6.2 | `tools/replay.py` CLI | must | M | C3 | A6.1, B1.7 | no |
| A6.4 | Replay always flagged as REPLAY | must | S | C3 | A2.6, A2.5, A6.2 | no |
| A1.9 | Integrate D's `bvl_badge` and `bvl_radiowatch` | must (badge), should (radiowatch) | M | C3 | A1.4, D1.2, D4.1a | yes |
| A1.6b | Round-robin transmit scheduling | should | M | C3 | A1.6a, A1.10 | yes |
| A6.3 | Recordings of every scenario (HUMAN) | must | L | SUN10 | A6.1, A6.2, A3.6b | yes |
| A5.3 | `sensing.html`: subcarrier heatmap + `/ws/sensing` | should | M | SUN10 | A5.1, A3.6a, B1.7 | no |
| A7.1 | `label_session.py` | should | M | SUN10 | A6.1 | partly |
| A7.2 | `evaluate.py` + report | should | L | SUN10 | A3.6b, A6.1, A7.1 | no |
| A7.3 | Evaluation runs (HUMAN) | should | L | SUN10 | A7.1, A7.2, A4.3 | yes |
| A7.4 | Hardware cost per room | should | S | SUN10 | A0.1 | no |
| A3.3c | scikit-learn zone classifier (stretch) | stretch | L | SUN10 | A7.2, A7.3 | no |
| A5.4 | `sensing.html`: live confusion view (stretch) | stretch | M | SUN10 | A5.1, A3.6b | no |
| A1.11 | Relay delivery over ESP-NOW | stretch / if C1 = (b) | L | C3 | A1.4, A1.8, A1.10; C1 delivery decision = (b) | yes |
| A1.12 | LD2410 mmWave `MMW` lines | stretch | M | SUN10 | A1.2, A2.6 | yes |

---

## A0.1 · Toolchain, drivers, hardware inventory, cables
**Role:** A (Sensing) · **Priority:** must · **Size:** M · **Milestone:** C1 · **Hardware:** yes
**Depends on:** none · **Blocks:** A0.4, A1.1, A7.4
**Covers (old IDs):** A0.1, A0.2, A0.3
**Read first:** role A §A-0; contract §4.2, §21

### Goal
ESP-IDF is installed, every board is identified and labelled, and `docs/hardware.md` records chips, MACs, cables and the delivery-option facts needed at C1.

### Files
- Create: `docs/hardware.md`
- Modify: none
- Do NOT touch: anything else

### Interface (exact)
`docs/hardware.md` has exactly these sections: `## Boards` (table), `## Cables and hub`, `## Delivery option` (filled at C1), `## Foil measurements` (empty table, filled by A4.3), `## Cost per room` (empty table, filled by A7.4).
Boards table columns: `Label | Chip | Flash/PSRAM | USB bridge (CP210x/CH340/native) | MAC | COM port | Notes`. Labels: `N0`, `N1`, `N2`, `N3`, `SPARE`.

### Steps
1. (Agent) Create `docs/hardware.md` with the five sections and empty tables as above.
2. (HUMAN) Download and run the **ESP-IDF v5.3 or v5.4 Windows installer** (Espressif "ESP-IDF Tools Installer", offline or online). Start this first, it is a large download. Choose "ESP-IDF PowerShell" shortcut.
3. (HUMAN) If a board uses CP210x or CH340, install the matching USB-UART driver (Silicon Labs CP210x VCP / WCH CH34x).
4. (HUMAN) For each board, plug in alone and in the ESP-IDF PowerShell run: `python -m esptool chip_id` (or `esptool.py --port COM5 chip_id`). Write chip, MAC, COM port into the table. Put a sticker `N0..N3`, `SPARE` on the board.
5. (HUMAN) Check cables: 4 **data-capable** USB cables of 2 to 3 m and a **powered** USB hub. Note lengths and whether the hub is powered in `## Cables and hub`.
6. (HUMAN) Decide the 4 square boards: they must be **identical chips**. If chips are mixed, write that in the Boards table Notes (the parser/decoder then needs one layout per chip, see A2.3).
7. (HUMAN, at C1) Fill `## Delivery option` with the team decision: (a) USB hub to SOC laptop, or (b) power banks + relay over ESP-NOW to node 0 (requires `RATE` ≤ 25, see A1.11). Default is (a) if cables reach. There is no Wi-Fi/UDP option: the ESP32s never join a network (contract §4.2, §6.2).

### Acceptance criteria (all must pass)
- [ ] `docs/hardware.md` exists with the five section headings.
- [ ] Every present board has a row with chip and MAC (HUMAN).
- [ ] `idf.py --version` in the ESP-IDF PowerShell prints `ESP-IDF v5.3...` or `v5.4...` (HUMAN).
- [ ] `## Delivery option` states a or b with the date (HUMAN, at C1).

### How to test without hardware
Not applicable; only step 1 is agent work. Check `grep -c "^## " docs/hardware.md` prints 5 (or more if a title line exists; the five required headings must be present).

### HUMAN steps (if any)
Steps 2 to 7 above. Observe: `chip_id` prints chip type and MAC for every board.

### Out of scope
Building firmware (A1.1), esp-csi test (A0.4), the channel choice (A0.5).

### Gotchas
Classic ESP32 CSI layout differs from C5/C6 (role A §A-0). Cheap CH340 boards may fail at 921600 baud (A1.10). Cables that only charge look like "no device".

### If blocked
Installer fails: use the offline installer, or install ESP-IDF from git per Espressif docs. Too few boards: tell the team at once, a 3-node square cannot give 6 links.

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A0.1`, branch `<issue#>-A0.1-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A0.4 · esp-csi smoke test (csi_send / csi_recv)
**Role:** A (Sensing) · **Priority:** must · **Size:** M · **Milestone:** C1 · **Hardware:** yes
**Depends on:** A0.1 · **Blocks:** A1.1, A1.3, A1.4
**Covers (old IDs):** A0.4
**Read first:** role A §A-0, §A-1 (design); Espressif repo `esp-csi`, folder `examples/get-started/csi_send` and `csi_recv`

### Goal
Proof that toolchain, drivers and CSI work on our chips, and a saved note of which esp-csi APIs to copy (PHY rate API, CSI config struct) for A1.3 and A1.4.

### Files
- Create: `docs/hardware.md` section `## esp-csi notes` (append), nothing else in the repo (the esp-csi clone lives OUTSIDE the repo, e.g. `C:\work\esp-csi`)
- Do NOT touch: `firmware/`

### Interface (exact)
`## esp-csi notes` records: ESP-IDF version used; chip; the exact function used by `csi_send` to set the ESP-NOW PHY rate (`esp_now_set_peer_rate_config` or `esp_wifi_config_espnow_rate`); the `wifi_csi_config_t` fields used by `csi_recv`; one sample `CSI_DATA` line with its `len`.

### Steps
1. (HUMAN) `git clone https://github.com/espressif/esp-csi C:\work\esp-csi` (outside this repo).
2. (HUMAN) ESP-IDF PowerShell: `cd C:\work\esp-csi\examples\get-started\csi_send`, `idf.py set-target esp32` (use the chip from A0.1), `idf.py build`, `idf.py -p COM5 flash`.
3. (HUMAN) Same in `...\csi_recv` with the second board: `idf.py -p COM6 flash monitor`.
4. (HUMAN) Observe CSI lines printing in the monitor with a non-empty data array.
5. (Agent or HUMAN) Read `csi_send` source: write down the PHY-rate API call. Read `csi_recv`: write down the CSI config struct fields. Append both to `docs/hardware.md`.

### Acceptance criteria (all must pass)
- [ ] (HUMAN) `csi_recv` monitor shows lines starting with `CSI_DATA,` at several per second.
- [ ] `docs/hardware.md` contains `## esp-csi notes` with the four items listed under Interface.

### How to test without hardware
Needs hardware. The agent part is only step 5 (reading source) and the note.

### HUMAN steps (if any)
Steps 1 to 4. Expected serial line shape (exact columns vary by IDF version): `CSI_DATA,<id>,<mac>,<rssi>,<rate>,...,<len>,"[...]"`.

### Out of scope
Our own firmware (A1.x). Do not copy GPL code (ESPectre); esp-csi is Apache-2.0 and may be copied (contract §8).

### Gotchas
The PHY-rate API name differs between ESP-IDF versions (role A A1.3). The CSI config struct differs for C5/C6.

### If blocked
Toolchain broken: use the esp-csi examples unchanged and only change the output format later (role A "When you are blocked").

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A0.4`, branch `<issue#>-A0.4-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A0.5 · Sensing channel + `config/room.yaml`
**Role:** A (Sensing) · **Priority:** must · **Size:** S · **Milestone:** C1 · **Hardware:** yes (scan)
**Depends on:** B0.1 (repo tree) · **Blocks:** A1.1, A3.1, B2.3
**Covers (old IDs):** A0.5
**Read first:** contract §9, §15; role A §A-0

### Goal
`config/room.yaml` exists with the contract geometry plus all sensing keys with defaults, and the chosen channel is written into it.

### Files
- Create: `config/room.yaml`, `backend/tests/test_room_yaml.py`
- Do NOT touch: other config files

### Interface (exact)
`config/room.yaml` content (contract §15 plus the extra keys marked NEW; keep all keys, B and A code reads them):
```yaml
room: {name: "Demo Lab", side_m: 3.0}
nodes:
  0: {name: NW, pos: [0.0, 0.0], door_node: true}
  1: {name: NE, pos: [3.0, 0.0]}
  2: {name: SE, pos: [3.0, 3.0]}
  3: {name: SW, pos: [0.0, 3.0]}
links: ["0-1", "1-2", "2-3", "0-3", "0-2", "1-3"]
door:
  link: "0-3"
  side: "left"
  outside_to_inside_s: 3.0     # NEW: IN = outside signature then inside activity within this
  inside_to_quiet_s: 4.0       # NEW: OUT = door active then everything quiet within this
  inside_memory_s: 4.0         # NEW: how long "inside activity" counts as recent
  refractory_s: 2.0            # NEW: ignore new door edges after an OUT
  tailgate_window_s: 8.0       # NEW (named in role A A-3.4): second IN window after an IN
  long_crossing_s: 2.5         # NEW: door link active longer than this => long_crossing=true
zones:
  door:  {label: "Entrance",          polygon: [[0,0],[1.5,1.5],[0,3]]}
  desk:  {label: "Desk (DESK-01)",    polygon: [[0,0],[3,0],[1.5,1.5]]}
  workbench: {label: "Workbench",     polygon: [[3,0],[3,3],[1.5,1.5]]}
  rack:  {label: "Server rack",       polygon: [[0,3],[3,3],[1.5,1.5]], restricted: true}
sensing:
  channel: 11                  # A0.5 sets the real value: 1, 6 or 11
  probe_rate_hz: 50
  window_s: 1.0
  z_on: 5.0
  z_off: 3.0
  z_on_s: 0.3                  # NEW: z must exceed z_on this long to become active
  z_off_s: 1.5                 # NEW: z must stay below z_off this long to become inactive
  eps: 0.001                   # NEW: floor for the robust spread s in z = (score-b)/max(s,eps)
  hampel: false                # NEW: optional Hampel filter (A3.1)
  presume_hold_s: 120
  zone_gate_sum: 8.0           # NEW: sum of clipped positive z below this = no motion
  zone_min_similarity: 0.7     # NEW: cosine similarity needed to name a zone
  zone_hold_s: 0.5             # NEW: a zone must win this long before zone.enter
  node_online_s: 2.0           # NEW: node counts as online if a line arrived this recently
```

### Steps
1. (HUMAN) On a laptop use any Wi-Fi analyser app (e.g. WiFi Analyzer, NetSpot, `netsh wlan show networks mode=bssid`) in the demo spot. Count networks per 2.4 GHz channel for 1, 6, 11. Pick the least crowded.
2. (Agent) Create `config/room.yaml` as above with the chosen channel (default 11 if not yet scanned; HUMAN edits later).
3. (Agent) Write `backend/tests/test_room_yaml.py`: load with `yaml.safe_load`, assert keys `room, nodes, links, door, zones, sensing` exist; `links == ["0-1","1-2","2-3","0-3","0-2","1-3"]`; `door["link"] == "0-3"`; zone ids are exactly `{"door","desk","workbench","rack"}`; `sensing["channel"] in (1,6,11)`; `z_on > z_off`.

### Acceptance criteria (all must pass)
- [ ] `pytest backend/tests/test_room_yaml.py -q` passes.
- [ ] `python -c "import yaml;print(yaml.safe_load(open('config/room.yaml'))['sensing']['channel'])"` prints 1, 6 or 11.
- [ ] (HUMAN) The note "channel scan result" is added as a YAML comment above `channel:`; re-check on Sunday morning.

### How to test without hardware
Steps 2 and 3 need no hardware.

### HUMAN steps (if any)
Step 1: scan and choose. Observe a table of networks per channel.

### Out of scope
Reading the file in firmware (channel is a Kconfig default plus NVS, A1.1/A1.8). Changing the contract geometry.

### Gotchas
Link ids always smaller node first. Do not add unlisted keys the code does not read; every key above is read by a card in this file.

### If blocked
No analyser available: keep channel 11 and revisit on Sunday (contract §4.2).

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A0.5`, branch `<issue#>-A0.5-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A2.1 · Serial line parser
**Role:** A (Sensing) · **Priority:** must · **Size:** M · **Milestone:** C1 · **Hardware:** no
**Depends on:** B0.1 (repo tree, root `pytest.ini`) · **Blocks:** A2.2, A2.3, A2.6, A2.7, A3.1
**Covers (old IDs):** A2.1
**Read first:** contract §10.1, §10.2; role A §A-2

### Goal
`parse_line(str)` turns one serial line into a typed record or `None`, with counters for ignored and malformed lines. Every other ingest and sensing card builds on it.

### Files
- Create: `backend/bvl/ingest/__init__.py` (empty, if missing), `backend/bvl/ingest/parser.py`, `backend/tests/test_parser.py`
- Modify: `pytest.ini` only if `pythonpath = backend .` is missing (add that one line, mention it in the PR)
- Do NOT touch: anything else

### Interface (exact)
```python
# backend/bvl/ingest/parser.py
from dataclasses import dataclass
@dataclass(frozen=True)
class CsiRecord:      node:int; src:int; seq:int; rssi:int; noise_floor:int; rate:int; sig_mode:int; mcs:int; cwb:int; channel:int; ts_us:int; first_word_invalid:int; len:int; hex:str
@dataclass(frozen=True)
class HbRecord:       node:int; ts_us:int; uptime_s:int; free_heap:int; tx_ok:int; tx_fail:int; rx_probe:int; channel:int; chip:str; fw:str
@dataclass(frozen=True)
class BadgeRecord:    node:int; ts_us:int; uid_hex:str
@dataclass(frozen=True)
class MgmtRecord:     node:int; ts_us:int; subtype:str; rssi:int; addr1:str; addr2:str; addr3:str; reason:int
@dataclass(frozen=True)
class MgmtSumRecord:  node:int; ts_us:int; deauth:int; disassoc:int; dropped:int
@dataclass(frozen=True)
class MmwRecord:      node:int; ts_us:int; state:int; move_cm:int; move_energy:int; still_cm:int; still_energy:int
@dataclass(frozen=True)
class LogRecord:      node:int; level:str; text:str
Record = CsiRecord | HbRecord | BadgeRecord | MgmtRecord | MgmtSumRecord | MmwRecord | LogRecord

def parse_line(line: str) -> Record | None
STATS: dict[str, int]      # keys "ok", "ignored", "malformed"
def reset_stats() -> None
```
Field order is exactly contract §10.2 (the formats of CSI, HB, BADGE, MGMT, MGMTSUM, MMW, LOG). Used by A2.2, A2.3, A2.6, A3.6a, A6.x.

### Steps
1. Strip `\r\n` and surrounding spaces. Empty line: return `None`, `STATS["ignored"] += 1`.
2. `rtype = line.split(",", 1)[0]`. If not one of `CSI HB BADGE MGMT MGMTSUM MMW LOG`: `ignored += 1`, `logging.getLogger("bvl.parser").debug(...)`, return `None` (boot messages and ESP-IDF logs land here).
3. Split with `line.split(",")` (for `LOG` use `split(",", 3)` so the text may contain commas). Check the field count; convert ints with `int()`. Any `ValueError` or wrong count: `malformed += 1`, return `None`. Never raise.
4. Validation: `node` must be 0 to 3; `src` must be -1 or 0 to 3; for CSI `len(hex) == 2 * len` and `hex` is all hex digits (accept upper and lower case); `MGMT.subtype` in `{"DEAUTH","DISASSOC"}`; `LOG.level` in `{"I","W","E"}`; `uid_hex` is uppercase hex (do not change case, just require hex digits). Violation = malformed.
5. On success `ok += 1` and return the dataclass. `reset_stats()` sets all three to 0.
6. Write `backend/tests/test_parser.py` (inline strings, no fixture files). Use these exact lines:
   - `CSI,1,0,1234,-45,-92,11,1,0,0,11,5000123,0,8,0102030405060708` -> `CsiRecord(node=1, src=0, seq=1234, rssi=-45, noise_floor=-92, rate=11, sig_mode=1, mcs=0, cwb=0, channel=11, ts_us=5000123, first_word_invalid=0, len=8, hex="0102030405060708")`
   - `CSI,2,-1,-1,-60,-92,11,1,0,0,11,1,1,2,ff7f` -> src -1, seq -1, first_word_invalid 1
   - `HB,2,5000000,17,180000,900,3,2700,11,esp32,0.1.0` -> `HbRecord(node=2, ts_us=5000000, uptime_s=17, free_heap=180000, tx_ok=900, tx_fail=3, rx_probe=2700, channel=11, chip="esp32", fw="0.1.0")`
   - `BADGE,0,123456,04A1B2C3`; `MGMT,1,123456,DEAUTH,-60,aa:bb:cc:dd:ee:ff,11:22:33:44:55:66,11:22:33:44:55:66,7`; `MGMTSUM,1,123456,12,0,3`; `MMW,0,123456,2,0,0,85,40`; `LOG,2,I,ACK CH 11`
   - `LOG,1,W,a,b` -> `text == "a,b"`
   - returns `None` + stats: `I (123) wifi: boot` (ignored), `""` (ignored), `CSI,1,0` (malformed), `CSI,9,0,1,-45,-92,11,1,0,0,11,1,0,2,0102` (node 9, malformed), `CSI,1,0,1,-45,-92,11,1,0,0,11,1,0,4,0102` (len mismatch, malformed), `MGMT,1,1,FOO,-60,a,b,c,7` (malformed), `HB,1,2,3` (malformed).
   - a line ending in `\r\n` parses like one without.

### Acceptance criteria (all must pass)
- [ ] `pytest backend/tests/test_parser.py -q` passes and includes every case listed in step 6.
- [ ] `python -c "from bvl.ingest.parser import parse_line; print(parse_line('PING'))"` run from `backend/` prints `None`.
- [ ] `pytest` (whole repo) still passes.

### How to test without hardware
All inputs are strings; no hardware.

### HUMAN steps (if any)
none (real captured lines are added to `backend/tests/fixtures/` by A2.7's HUMAN note once boards exist).

### Out of scope
Decoding the hex (A2.3). Hashing MAC addresses or UIDs (D's hooks do that). Routing records (A2.6).

### Gotchas
`len` shadows a builtin as a field name: keep the dataclass field `len` but do not use `len(...)` inside the dataclass body. The `LOG` text has no commas by contract but be tolerant. First-word-invalid is kept as a field; do not drop lines for it here.

### If blocked
If `import bvl` fails in pytest, the `pythonpath` line is missing in `pytest.ini` (see Files).

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A2.1`, branch `<issue#>-A2.1-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A2.7 · Synthetic CSI generator + fixtures (new)
**Role:** A (Sensing) · **Priority:** must · **Size:** M · **Milestone:** C1 · **Hardware:** no
**Depends on:** A2.1 · **Blocks:** A2.3, A3.1, every later Python sensing card
**Covers (old IDs):** new (design decision: all sensing code is tested on synthetic data first)
**Read first:** contract §10.2, §9; role A §A-3.1

### Goal
A deterministic generator of fake `CSI`/`HB` lines (empty room, person at the door, in a zone, walking in or out, tailgating) plus a `drive()` helper that feeds them into an engine on simulated time. Lets every Python card be tested with no board.

### Files
- Create: `backend/bvl/sensing/__init__.py` (empty for now, if missing), `backend/bvl/sensing/synth.py`, `backend/tests/test_synth.py`, `backend/tests/fixtures/csi_lines.txt`, `backend/tests/test_fixture_lines.py`
- Do NOT touch: anything else

### Interface (exact)
```python
# backend/bvl/sensing/synth.py
LINKS = ["0-1", "1-2", "2-3", "0-3", "0-2", "1-3"]
@dataclass(frozen=True)
class Segment:  t0: float; t1: float; pattern: str      # seconds relative to start
PATTERNS: dict[str, dict[str, float]] = {               # link id -> motion depth (0 = quiet)
  "quiet": {}, "outside": {"0-3": 0.20},
  "door":      {"0-3": 0.20, "0-2": 0.12, "1-3": 0.12},
  "desk":      {"0-1": 0.20, "0-2": 0.12, "1-3": 0.12},
  "workbench": {"1-2": 0.20, "0-2": 0.12, "1-3": 0.12},
  "rack":      {"2-3": 0.20, "0-2": 0.12, "1-3": 0.12}}
def synth_lines(segments: list[Segment], duration_s: float, *, rate_hz: float = 50.0, seed: int = 0,
                start_ts: float = 1000.0, noise: float = 0.01, nodes=(0,1,2,3),
                mute: dict[int, tuple[float, float]] | None = None) -> list[tuple[float, str]]
def drive(engine, timed_lines: list[tuple[float, str]], *, tick_s: float = 0.1, until: float | None = None) -> float
SCENARIOS: dict[str, tuple[list[Segment], float]]       # name -> (segments, duration_s)
def write_jsonl(timed_lines, path, port="SYNTH") -> None   # {"t","port","line"} per line (A6.1 format)
```
- Overlapping segments: per link the depth is the **max** of the active segments.
- `mute={n: (t0,t1)}`: node `n` emits no line and is not heard as `src` during that interval (simulates an unplugged board).
- `drive`: for each `(t, line)`: first call `engine.tick(tick_time)` for every tick time `first_t + k*tick_s` (use an integer counter, not float accumulation) that is `<= t`, then `rec = parse_line(line)`, then `engine.on_record(rec, t)` if `rec`. After the last line, tick until `until` (or the last line time). Returns the last tick time.
- `SCENARIOS` (times in s): `empty` = `[]`, 40; `in` = outside(5,5.6), door(5.6,6.2), desk(6.2,14), 25; `in_out` = outside(5,5.6), door(5.6,6.2), desk(6.2,15), outside(15,15.6), 30; `zone_desk` = desk(5,25), 30 (same for `zone_door`, `zone_workbench`, `zone_rack` with their pattern); `tailgate_gap` = outside(5,5.6), door(5.6,6.2), desk(6.2,30), outside(10,10.6), door(10.6,11.2), 40; `tailgate_merge` = outside(5,5.6), door(5.6,6.2), outside(6.2,6.8), door(6.8,7.4), desk(7.4,30), 40.
- CLI: `python -m bvl.sensing.synth --scenario in --out recordings/synth-in.jsonl [--seed 0]`; `python -m bvl.sensing.synth --fixture` rewrites `backend/tests/fixtures/csi_lines.txt`.

Signal model (so results are reproducible; use `numpy.random.default_rng(seed)`):
- Directed streams: every ordered pair `(src, node)` with `src != node` among `nodes` (12 streams), each at `rate_hz`, timestamps `t = start_ts + k/rate_hz + stream_index/(12*rate_hz)`.
- Useful subcarrier positions `P = [1..26] + [38..63]` (52). Per stream and `p in P`: `base = 60 + 25*sin(0.37*p + 1.3*stream_index)`, fixed phase `theta[p]` drawn once per stream from `rng.uniform(0, 2*pi)`.
- Amplitude at time `t`: `amp = base * (1 + depth*sin(2*pi*1.5*t + 0.9*p)) * (1 + noise*rng.standard_normal())`, where `depth` = the pattern depth of the undirected link at `t` (0 if none).
- `real = round(amp*cos(theta))`, `imag = round(amp*sin(theta))`, clipped to [-127,127]. Bytes order per position `p`: `imag, real` (2 bytes). Positions 0 and 27..37 (DC and guard) are zero bytes. 64 positions = 128 bytes = 256 hex chars (lowercase, two's complement `format(b & 0xFF, "02x")`).
- Line: `CSI,<node>,<src>,<k>,<rssi>,-92,11,1,0,0,11,<ts_us>,0,128,<hex>` with `rssi = -40 - 2*abs(node-src) + rng.integers(-1, 2)` and `ts_us = int((t-start_ts)*1e6) & 0xFFFFFFFF`.
- `HB` per node every 1.0 s: `HB,<node>,<ts_us>,<uptime_s>,180000,<tx_ok>,0,<rx_probe>,11,esp32,0.1.0` with `tx_ok = int(uptime*rate_hz)`, `rx_probe = 3*tx_ok`.
- Return list sorted by time.

`backend/tests/fixtures/csi_lines.txt` (written by `--fixture`, committed, 13 lines): 3 CSI lines from `synth_lines([], 0.2, seed=1)` (take the first 3), one CSI with `first_word_invalid=1`, one `HB`, `BADGE,0,123456,04A1B2C3`, `MGMT,...` (the A2.1 example), `MGMTSUM,1,123456,12,0,3`, `MMW,0,123456,2,0,0,85,40`, `LOG,2,I,PONG`, and 3 junk lines: `rst:0x1 (POWERON_RESET)`, `CSI,1,0` and `CSI,9,0,1,-45,-92,11,1,0,0,11,1,0,2,0102`.

### Steps
1. Implement `synth.py` exactly as above. Use `from bvl.ingest.parser import parse_line` in `drive`.
2. `test_synth.py`: `synth_lines([], 2.0)` returns about `12*50*2 = 1200` CSI lines (+8 HB): assert `1100 <= count <= 1300`; every CSI line parses to a `CsiRecord` with `len == 128`; same seed gives identical output, different seed differs; `mute={2:(0.0,1.0)}` leaves no line with node 2 or src 2 before t=1.0 (relative); `drive` on a dummy engine object (records calls) calls `tick` about every 0.1 s: for a 2 s run `19 <= ticks <= 21`.
3. Write the fixture with the CLI; `test_fixture_lines.py` parses every line of the file: exactly 10 records are non-`None` (3 CSI, 1 CSI with first_word_invalid, HB, BADGE, MGMT, MGMTSUM, MMW, LOG) and the 3 junk lines give `None`.

### Acceptance criteria (all must pass)
- [ ] `pytest backend/tests/test_synth.py backend/tests/test_fixture_lines.py -q` passes.
- [ ] `python -m bvl.sensing.synth --scenario in --out /tmp/x.jsonl` run from `backend/` writes a file whose first line parses as JSON with keys `t`, `port`, `line`.
- [ ] Output is deterministic: two runs with the same seed produce byte-identical files.

### How to test without hardware
This card is the "without hardware" tool.

### HUMAN steps (if any)
After A1.4 works: capture 20 real lines from a board (`python -m bvl.ingest.serial_source`, A2.2) and append them to `backend/tests/fixtures/real_csi_lines.txt`; do this once, it is optional for this PR.

### Out of scope
Realistic physics. The generator is binary (quiet or moving); accuracy claims come from real data (A7).

### Gotchas
Amplitude peak is about 105 so int8 never clips; if you change `base`, keep `base_max * (1+depth) * 1.03 < 127`. Do not call `time.time()` anywhere here.

### If blocked
none

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A2.7`, branch `<issue#>-A2.7-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A1.1 · Firmware skeleton + Kconfig
**Role:** A (Sensing) · **Priority:** must · **Size:** S · **Milestone:** C1 · **Hardware:** build only
**Depends on:** A0.1, A0.4 · **Blocks:** A1.2, A1.3
**Covers (old IDs):** A1.1
**Read first:** contract §7 (tree), §10.4; role A §A-1; `docs/hardware.md` (chip from A0.1)

### Goal
`firmware/` is an ESP-IDF project that builds for our chip, with empty components `bvl_io` and `bvl_csi` and all Kconfig options defined.

### Files
- Create: `firmware/CMakeLists.txt`, `firmware/sdkconfig.defaults`, `firmware/main/CMakeLists.txt`, `firmware/main/main.c`, `firmware/main/Kconfig.projbuild`, `firmware/components/bvl_io/{CMakeLists.txt,include/bvl_io.h,bvl_io.c}`, `firmware/components/bvl_csi/{CMakeLists.txt,include/bvl_csi.h,bvl_csi.c}`
- Do NOT touch: `firmware/components/bvl_badge/`, `firmware/components/bvl_radiowatch/` (D)

### Interface (exact)
`firmware/CMakeLists.txt`:
```cmake
cmake_minimum_required(VERSION 3.16)
include($ENV{IDF_PATH}/tools/cmake/project.cmake)
project(bvl_node)
```
`firmware/main/Kconfig.projbuild` (menu `"Body-vs-Logs"`): `BVL_DEFAULT_CHANNEL` int, default 11, range 1 13; `BVL_DEFAULT_RATE_HZ` int, default 50, range 1 200; `BVL_CSI_OUT_BYTES` int, default 128, range 16 384; `BVL_ENABLE_BADGE` bool, default n; `BVL_ENABLE_RADIOWATCH` bool, default n; `BVL_FW_VERSION` string, default `"0.1.0"`.
`sdkconfig.defaults`: `CONFIG_ESP_CONSOLE_UART_BAUDRATE=921600`, `CONFIG_LOG_DEFAULT_LEVEL_WARN=y`, `CONFIG_FREERTOS_HZ=1000`, `CONFIG_ESP_WIFI_CSI_ENABLED=y`. (Verify each name with `idf.py menuconfig` search; the baud only matters on UART boards, native-USB chips ignore it.)
Headers (stubs now, filled by later cards):
```c
// bvl_io.h
esp_err_t bvl_io_start(void);
void      bvl_out_line(const char *line);   // contract §10.4, line WITHOUT '\n'
uint8_t   bvl_node_id(void);
// bvl_csi.h
esp_err_t bvl_csi_start(void);
```
`main.c`: `void app_main(void){ bvl_io_start(); bvl_csi_start(); }`. Stub implementations return `ESP_OK`; `bvl_node_id()` returns 0; `bvl_out_line` does nothing.

### Steps
1. Agent: create the files above. Component `CMakeLists.txt`: `idf_component_register(SRCS "bvl_io.c" INCLUDE_DIRS "include" REQUIRES nvs_flash esp_wifi esp_timer)`; same pattern for `bvl_csi` (`REQUIRES bvl_io nvs_flash esp_wifi esp_netif esp_event esp_timer`). `main/CMakeLists.txt`: `idf_component_register(SRCS "main.c" INCLUDE_DIRS "." PRIV_REQUIRES bvl_io bvl_csi)`.
2. Agent: `cd firmware`, `idf.py set-target <chip>` (chip from `docs/hardware.md`, e.g. `esp32`), `idf.py build`. If `idf.py` is not installed: mark the build as a HUMAN step and say so in the PR.
3. HUMAN: run the same three commands in the ESP-IDF PowerShell and confirm `Project build complete`.

### Acceptance criteria (all must pass)
- [ ] `idf.py build` ends with `Project build complete` (HUMAN if no toolchain on the agent machine).
- [ ] `grep -E "BVL_(DEFAULT_CHANNEL|DEFAULT_RATE_HZ|CSI_OUT_BYTES|ENABLE_BADGE|ENABLE_RADIOWATCH|FW_VERSION)" firmware/main/Kconfig.projbuild | wc -l` prints at least 6.
- [ ] `firmware/build/`, `firmware/sdkconfig`, `firmware/sdkconfig.old` are not committed (`.gitignore` has `firmware/build/` and `firmware/sdkconfig.old`; add `firmware/sdkconfig` only if B agrees; otherwise leave it untracked).

### How to test without hardware
Build only; no board needed.

### HUMAN steps (if any)
Step 3. Observe: build completes without errors.

### Out of scope
Any real behaviour (A1.2 onward). D's components.

### Gotchas
Do not use `ESP_LOG` output in release paths (contract §10.1); default level WARN. IDF API names are from memory: check them on the installed version.

### If blocked
Toolchain broken: write the code anyway, flag the build as HUMAN, use esp-csi examples unchanged for the hardware (role A "When you are blocked").

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A1.1`, branch `<issue#>-A1.1-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A1.2 · `bvl_io`: output queue, console commands, node id
**Role:** A (Sensing) · **Priority:** must · **Size:** M · **Milestone:** C1 · **Hardware:** yes
**Depends on:** A1.1 · **Blocks:** A1.3, A1.7, A1.8, A1.9, A1.12; D's badge/radiowatch components call `bvl_out_line`
**Covers (old IDs):** A1.2
**Read first:** contract §10.1, §10.3, §10.4; role A §A-1 (design + pitfalls)

### Goal
Thread-safe line output (`bvl_out_line`), a console command parser (`ID`, `PING`, `REBOOT` here; `CH`/`RATE` are registered by later cards), and a persistent node id.

### Files
- Modify: `firmware/components/bvl_io/include/bvl_io.h`, `firmware/components/bvl_io/bvl_io.c`, `firmware/main/main.c` (only if needed)
- Do NOT touch: `bvl_csi` internals, D's components

### Interface (exact)
```c
// bvl_io.h (adds to the A1.1 stubs)
#define BVL_LINE_MAX 384            // max chars per line incl. NUL
typedef void (*bvl_cmd_handler_t)(const char *arg);   // arg = text after the command word, "" if none
esp_err_t bvl_io_register_command(const char *name, bvl_cmd_handler_t h);   // up to 8 commands; used by A1.6a (RATE) and A1.8 (CH)
void      bvl_reply_ack(const char *cmdline);          // emits LOG,<node>,I,ACK <cmdline>
void      bvl_reply_nak(const char *cmdline, const char *reason);  // emits LOG,<node>,E,NAK <cmdline> <reason>
uint32_t  bvl_io_dropped(void);                       // lines dropped because the queue was full
```
- Queue: FreeRTOS queue of 64 items, each a `char[BVL_LINE_MAX]`. `bvl_out_line` copies (truncates at `BVL_LINE_MAX-1`) and calls `xQueueSend(q, buf, 0)`; if full, increments an atomic counter and returns. It must be safe to call from Wi-Fi callbacks and must never block or print.
- Output task (priority just below the Wi-Fi task, 4 KB stack): `xQueueReceive` then writes `line` + `\n` to the console with `fputs`/`fputc` (or `uart_write_bytes`). When the dropped counter grew since last time, it first emits `LOG,<node>,W,dropped <n>`.
- Node id: NVS namespace `"bvl"`, key `"node_id"` (u8). If unset: use `(last byte of base MAC) % 4` and emit once `LOG,<node>,W,node_id not set using mac default`.
- Console task: reads one line at a time from the console (UART: `uart_driver_install` on the console UART then `uart_read_bytes`; native USB chips: `usb_serial_jtag_read_bytes`; pick with `#if CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG`), trims `\r\n`, splits the first word (command) from the rest (`arg`).
- Commands handled here (case-sensitive, upper case): `PING` -> `LOG,<node>,I,PONG`; `REBOOT` -> ACK, wait 200 ms, `esp_restart()`; `ID <n>` with n in 0..3 -> write NVS, ACK, wait 200 ms, `esp_restart()`; bad value -> `NAK ID bad_arg`. Unknown word -> `bvl_reply_nak(line, "unknown")`. Registered commands are looked up in a table.

### Steps
1. Implement queue, output task, `bvl_out_line`, `bvl_io_dropped`.
2. Implement NVS node id (`nvs_flash_init` is done in `bvl_io_start`; tolerate `ESP_ERR_NVS_NO_FREE_PAGES` by erase + init).
3. Implement the console task and the command table, `PING`, `REBOOT`, `ID`, ACK/NAK helpers.
4. In `bvl_io_start()` emit `LOG,<node>,I,boot fw=<CONFIG_BVL_FW_VERSION>` through the queue.
5. `idf.py build` (agent, or HUMAN if no toolchain).
6. HUMAN: flash and test (below).

### Acceptance criteria (all must pass)
- [ ] `idf.py build` passes.
- [ ] (HUMAN) `PING` + Enter in the monitor prints `LOG,<n>,I,PONG`.
- [ ] (HUMAN) `ID 2` prints `LOG,2,I,ACK ID 2`, the board reboots, and after reboot the boot line says `LOG,2,I,boot fw=0.1.0`.
- [ ] (HUMAN) `ID 9` prints `LOG,<n>,E,NAK ID bad_arg`; `FOO` prints `...NAK FOO unknown`.
- [ ] No `printf`/`ESP_LOGx` call exists in code that can run in a Wi-Fi callback (reviewer grep: `grep -n "printf\|ESP_LOG" firmware/components/bvl_csi firmware/components/bvl_io`, only in start-up code).

### How to test without hardware
Build only. Behaviour needs a board.

### HUMAN steps (if any)
```
cd firmware
idf.py -p COM5 flash monitor        # Ctrl+] exits the monitor
```
Type `PING`, `ID 2`, `FOO`, `ID 9`. Expected serial lines as in the acceptance list. (Monitor sends the line when you press Enter.)

### Out of scope
`CH`/`RATE` handlers (A1.8, A1.6a), Wi-Fi (A1.3), HB (A1.7).

### Gotchas
Never print inside Wi-Fi callbacks (queue only). The IDF monitor also prints its own boot text; the backend ignores lines that do not start with a known type. Console APIs differ per chip and IDF version: verify. If a CH340 board fails at 921600, try 460800 (A1.10).

### If blocked
No native-USB/UART console API fits: read the console with `getchar()` after `setvbuf` as a last resort and say so in the PR.

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A1.2`, branch `<issue#>-A1.2-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A1.3 · Wi-Fi + ESP-NOW init, fixed channel, fixed PHY rate, probe TX
**Role:** A (Sensing) · **Priority:** must · **Size:** M · **Milestone:** C1 · **Hardware:** yes
**Depends on:** A1.2 · **Blocks:** A1.4, A1.8
**Covers (old IDs):** A1.3
**Read first:** role A §A-1 (probe payload, A1.3); `docs/hardware.md` `## esp-csi notes` (PHY-rate API, from A0.4)

### Goal
Each node runs Wi-Fi STA (not connected), ESP-NOW with a broadcast peer, a fixed channel and PHY rate, and sends and counts probes.

### Files
- Modify: `firmware/components/bvl_csi/bvl_csi.c`, `firmware/components/bvl_csi/include/bvl_csi.h`
- Do NOT touch: `bvl_io` (except calling it), D's components

### Interface (exact)
```c
// bvl_csi.h
typedef struct __attribute__((packed)) {
    char     magic[4];   // "BVL1"
    uint8_t  node_id;
    uint32_t seq;
    uint32_t cycle;      // 0 if free-running (A1.6b uses it)
    uint8_t  flags;      // bit0 = sync master (A1.6b)
} bvl_probe_t;
esp_err_t bvl_csi_start(void);
uint32_t bvl_csi_tx_ok(void); uint32_t bvl_csi_tx_fail(void); uint32_t bvl_csi_rx_probe(void);
uint8_t  bvl_csi_channel(void);
void     bvl_csi_set_rate(uint16_t hz);       // used by A1.6a
```
Start-up sequence in `bvl_csi_start()`: `esp_netif_init`, `esp_event_loop_create_default`, `esp_wifi_init(&WIFI_INIT_CONFIG_DEFAULT())`, `esp_wifi_set_storage(WIFI_STORAGE_RAM)`, `esp_wifi_set_mode(WIFI_MODE_STA)`, `esp_wifi_start()`, `esp_wifi_set_ps(WIFI_PS_NONE)`, `esp_wifi_set_bandwidth(WIFI_IF_STA, WIFI_BW_HT20)`, `esp_wifi_set_channel(CONFIG_BVL_DEFAULT_CHANNEL, WIFI_SECOND_CHAN_NONE)`, `esp_now_init()`, add peer `FF:FF:FF:FF:FF:FF` (ifidx `WIFI_IF_STA`, channel 0, encrypt false). Never call `esp_wifi_connect`.
PHY rate: HT20, MCS0, long GI. Use the API recorded in `docs/hardware.md` `## esp-csi notes`: `esp_now_set_peer_rate_config(peer, &(esp_now_rate_config_t){.phymode=WIFI_PHY_MODE_HT20,.rate=WIFI_PHY_RATE_MCS0_LGI,...})` on newer IDF, or `esp_wifi_config_espnow_rate(WIFI_IF_STA, WIFI_PHY_RATE_MCS0_LGI)` on older. Guard with `#if ESP_IDF_VERSION >= ESP_IDF_VERSION_VAL(...)` only if needed; otherwise use the one that compiles.
TX task: every `1000/CONFIG_BVL_DEFAULT_RATE_HZ` ms (fixed, no jitter yet) fill a `bvl_probe_t` (`magic "BVL1"`, own `bvl_node_id()`, `seq++`, `cycle 0`, `flags 0`) and `esp_now_send(broadcast, ...)`. Send callback increments tx ok/fail counters only. Receive callback: if `len == sizeof(bvl_probe_t)` and magic matches, increment rx probe counter; nothing else (A1.4 adds the MAC table). Temporary debug line once per second through `bvl_out_line`: `LOG,<node>,I,probe tx_ok=<n> tx_fail=<n> rx=<n>` (A1.7 replaces this with `HB`; remove it there).

### Steps
1. Implement the start-up sequence and TX task. Copy the structure from `esp-csi` `csi_send` (Apache-2.0).
2. Implement the receive and send callbacks (counters only; no print, no `bvl_out_line` inside them).
3. Add the 1 s debug LOG from a normal task.
4. `idf.py build`.
5. HUMAN: flash two boards (set different ids first with `ID 0` and `ID 1`) and observe.

### Acceptance criteria (all must pass)
- [ ] `idf.py build` passes.
- [ ] (HUMAN) Both boards print `LOG,<n>,I,probe tx_ok=...` once a second with `rx` growing by about 50 per second and `tx_fail` small.
- [ ] (HUMAN) The ESP-NOW PHY rate call returns `ESP_OK` (a `LOG,<n>,E,...` line appears otherwise).

### How to test without hardware
Build only.

### HUMAN steps (if any)
```
cd firmware
idf.py -p COM5 flash monitor        # board 1, type: ID 0
idf.py -p COM6 flash monitor        # board 2, type: ID 1
```
Expected: `LOG,0,I,probe tx_ok=50 tx_fail=0 rx=49` (numbers approximate) on the first board, symmetric on the second.

### Out of scope
CSI callback and MAC table (A1.4), jitter and RATE (A1.6a), channel command (A1.8).

### Gotchas
The PHY-rate API differs between IDF versions. Do not connect to any AP. ESP-NOW broadcast on a fixed channel needs the channel set after `esp_wifi_start`. Verify every API name against the installed ESP-IDF.

### If blocked
Rate API missing: copy exactly what `csi_send` in the installed esp-csi does.

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A1.3`, branch `<issue#>-A1.3-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A1.4 · CSI capture + node MAC table (`CSI,...` lines)
**Role:** A (Sensing) · **Priority:** must · **Size:** L · **Milestone:** C1 · **Hardware:** yes
**Depends on:** A1.3 · **Blocks:** A1.6a, A1.7, A1.9, A1.11
**Covers (old IDs):** A1.4, A1.5
**Read first:** contract §10.2 (`CSI` record), §18.5; role A §A-1 (A1.4, A1.5, pitfalls)

### Goal
Every node prints `CSI,...` lines for probes heard from the other known BVL nodes, with correct `src` and `seq`, and drops frames from unknown MACs.

### Files
- Modify: `firmware/components/bvl_csi/bvl_csi.c`, `firmware/components/bvl_csi/include/bvl_csi.h`
- Do NOT touch: `bvl_io`, D's components

### Interface (exact)
Line format (contract §10.2), built by a formatter task, **not** in the callback:
```
CSI,<node>,<src>,<seq>,<rssi>,<noise_floor>,<rate>,<sig_mode>,<mcs>,<cwb>,<channel>,<ts_us>,<first_word_invalid>,<len>,<hex>
```
- `node` = `bvl_node_id()`. `src` = node id found for `info->mac`, never -1 for accepted frames. `seq` = last probe `seq` seen from that node (table), or -1. `rssi, noise_floor, rate, sig_mode, mcs, cwb, channel, ts_us` from `info->rx_ctrl` (`rssi`, `noise_floor`, `rate`, `sig_mode`, `mcs`, `cwb`, `channel`, `timestamp`); fields the chip lacks are 0. `first_word_invalid` from `wifi_csi_info_t`. `len = min(info->len, CONFIG_BVL_CSI_OUT_BYTES)`; `hex` = lowercase hex of the first `len` bytes of `info->buf` (2 chars per byte).
- Node MAC table: `struct { uint8_t mac[6]; bool known; uint32_t last_seq; } nodes[4]`, indexed by node id. Learned in the ESP-NOW receive callback from `recv_info->src_addr` + `bvl_probe_t.node_id` (accept only `node_id` 0..3 and not our own id; magic must be `"BVL1"`). Write `last_seq = probe.seq`.
- CSI config on classic ESP32 / S3 (`wifi_csi_config_t`): `lltf_en = true`, `htltf_en = true`, `stbc_htltf2_en = true`, `ltf_merge_en = true`, `channel_filter_en = false`, `manu_scale = false`, `shift = 0`. On C5/C6 the struct differs: copy from `esp-csi` `csi_recv` (see `docs/hardware.md`). Then `esp_wifi_set_csi_config`, `esp_wifi_set_csi_rx_cb(cb, NULL)`, `esp_wifi_set_csi(true)`.
- Callback: look up `info->mac` in the table; unknown -> `drop_unknown++` and return. Known -> copy the fields and the first `CONFIG_BVL_CSI_OUT_BYTES` bytes into a static item, `xQueueSend(csi_q, &item, 0)` (queue depth 32; if full `drop_queue++`), return immediately. A separate task `csi_fmt` (priority below Wi-Fi) receives items, formats the line with `snprintf` into a `char[BVL_LINE_MAX]` and calls `bvl_out_line`. Every 5 s, if a drop counter grew, the formatter task emits `LOG,<node>,W,csi_drop unknown=<n> queue=<n>`.

### Steps
1. Add the MAC table and fill it in the ESP-NOW receive callback (extends A1.3's callback: still no printing there).
2. Add the CSI config, callback, queue and formatter task.
3. Remove nothing else; keep the A1.3 debug LOG until A1.7.
4. `idf.py build`.
5. HUMAN: with 2 boards (then 4) check the lines.

### Acceptance criteria (all must pass)
- [ ] `idf.py build` passes.
- [ ] (HUMAN) Each board prints about 50 `CSI,...` lines per second per peer; `src` is a valid id (0 to 3, never -1) after the first second; `len` is 128 and `hex` has 256 characters.
- [ ] (HUMAN) A foreign Wi-Fi device (phone hotspot nearby on the same channel) never produces CSI lines (only `LOG ... csi_drop unknown=` counts rise).
- [ ] (HUMAN) The backend parser accepts the lines: `python -m bvl.ingest.serial_source` (A2.2, once done) shows `ok` growing and `malformed` staying 0.

### How to test without hardware
Build only. Line format correctness is checked on the Python side by A2.1 with the same format.

### HUMAN steps (if any)
```
cd firmware
idf.py -p COM5 flash monitor
```
Expected line (values vary): `CSI,1,0,1234,-45,-92,11,1,0,0,11,5000123,0,128,<256 hex chars>`. Wave a hand between two boards and watch the hex change (A5.1 later plots this).

### Out of scope
Jitter/`RATE` (A1.6a), `HB` (A1.7), channel command (A1.8), badge/radiowatch (A1.9).

### Gotchas
Never print or format inside the CSI callback. `first_word_invalid=1` means the first 4 bytes are garbage: keep the flag in the line, Python handles it (A2.3). First frame from a peer is dropped until its probe teaches the table: that is fine. CSI config struct differs for C5/C6. Verify field names against the installed IDF.

### If blocked
No CSI lines: run `csi_recv` from esp-csi unchanged to prove hardware, then diff the config.

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A1.4`, branch `<issue#>-A1.4-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A1.6a · Probe scheduling, free-running with jitter + `RATE`
**Role:** A (Sensing) · **Priority:** must · **Size:** S · **Milestone:** C1 · **Hardware:** yes
**Depends on:** A1.4 · **Blocks:** A1.6b, A1.10
**Covers (old IDs):** A1.6 (free-running part)
**Read first:** contract §10.3; role A §A-1 (A1.6)

### Goal
Probe transmit interval is `1000/RATE` ms with +-20 % random jitter, and the `RATE <hz>` command changes it at runtime.

### Files
- Modify: `firmware/components/bvl_csi/bvl_csi.c`
- Do NOT touch: anything else

### Interface (exact)
- Interval for each probe: `period_ms = 1000.0 / rate_hz`, `delay_ms = period_ms * (0.8 + 0.4 * r)` where `r = esp_random() / 4294967295.0`. Use `vTaskDelay(pdMS_TO_TICKS(...))`; with `CONFIG_FREERTOS_HZ=1000` 1 ms resolution; round to at least 1 tick.
- `RATE <hz>`: registered with `bvl_io_register_command("RATE", handler)`. `hz` in 1..200 -> `bvl_csi_set_rate(hz)`, `bvl_reply_ack("RATE <hz>")`. Out of range or not a number -> `bvl_reply_nak("RATE <arg>", "bad_arg")`. Not stored in NVS (default stays `CONFIG_BVL_DEFAULT_RATE_HZ`).

### Steps
1. Replace the fixed delay in the TX task with the jittered delay (rate read from a `volatile uint16_t`).
2. Add the `RATE` handler and register it in `bvl_csi_start()`.
3. `idf.py build`; HUMAN flash and test.

### Acceptance criteria (all must pass)
- [ ] `idf.py build` passes.
- [ ] (HUMAN) `RATE 20` -> `LOG,<n>,I,ACK RATE 20` and the peers' `CSI` lines drop to about 20 per second per peer; `RATE 50` restores about 50.
- [ ] (HUMAN) `RATE 0` and `RATE x` -> `NAK RATE ... bad_arg`.

### How to test without hardware
Build only.

### HUMAN steps (if any)
Two flashed boards, `idf.py -p COM5 monitor`, type `RATE 20` then `RATE 50`; count `CSI` lines for 5 s (`python -m bvl.ingest.serial_source` once A2.2 exists, or the monitor).

### Out of scope
Round-robin (A1.6b).

### Gotchas
Do not use `rand()`; use `esp_random()`. The per-link target at 4 nodes is >= 40 packets/s (checked in A1.10).

### If blocked
none

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A1.6a`, branch `<issue#>-A1.6a-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A1.7 · `HB` heartbeat line
**Role:** A (Sensing) · **Priority:** must · **Size:** S · **Milestone:** C1 · **Hardware:** yes
**Depends on:** A1.4 · **Blocks:** A2.2 (port to node mapping), A3.6a (node info)
**Covers (old IDs):** A1.7
**Read first:** contract §10.2 (`HB`); role A §A-1 (A1.7)

### Goal
Each node prints one `HB` line per second; the backend shows the node online with chip and firmware version.

### Files
- Modify: `firmware/components/bvl_csi/bvl_csi.c` (or a new `firmware/components/bvl_csi/bvl_hb.c` added to the component `SRCS`)
- Do NOT touch: anything else

### Interface (exact)
```
HB,<node>,<ts_us>,<uptime_s>,<free_heap>,<tx_ok>,<tx_fail>,<rx_probe>,<channel>,<chip>,<fw>
```
`ts_us = (uint32_t)esp_timer_get_time()`; `uptime_s = esp_timer_get_time()/1000000`; `free_heap = esp_get_free_heap_size()`; `tx_ok, tx_fail, rx_probe` = cumulative counters from `bvl_csi_tx_ok()` etc.; `channel = bvl_csi_channel()`; `chip = CONFIG_IDF_TARGET` (string, e.g. `esp32`); `fw = CONFIG_BVL_FW_VERSION`. Example: `HB,2,5000000,17,180000,900,3,2700,11,esp32,0.1.0`.

### Steps
1. Add a task that every 1000 ms formats the line and calls `bvl_out_line`.
2. Delete the temporary A1.3 `LOG ... probe tx_ok=` line.
3. `idf.py build`; HUMAN flash.

### Acceptance criteria (all must pass)
- [ ] `idf.py build` passes.
- [ ] (HUMAN) One `HB` line per second, 11 comma-separated fields, `chip` equals the real chip, `fw` equals Kconfig `BVL_FW_VERSION`.
- [ ] Python check (agent): `python -c "from bvl.ingest.parser import parse_line; print(parse_line('HB,2,5000000,17,180000,900,3,2700,11,esp32,0.1.0'))"` (from `backend/`) prints an `HbRecord`.

### How to test without hardware
Build plus the parser one-liner.

### HUMAN steps (if any)
`idf.py -p COM5 flash monitor`; expected one `HB,...` line every second.

### Out of scope
Anything not in the `HB` format.

### Gotchas
`chip` and `fw` contain no commas. `ts_us` wraps at 2^32 µs (71 min): it is node-local, never compared across nodes.

### If blocked
none

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A1.7`, branch `<issue#>-A1.7-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A2.2 · Serial source (multi-port, reconnect, commands)
**Role:** A (Sensing) · **Priority:** must · **Size:** M · **Milestone:** C1 · **Hardware:** partly
**Depends on:** A2.1 · **Blocks:** A2.6, A6.1, A1.10
**Covers (old IDs):** A2.2
**Read first:** contract §10.1, §10.3; role A §A-2 (A2.2)

### Goal
Read every connected ESP32 serial port in its own thread, deliver lines to the asyncio loop with a receive timestamp, reconnect when a board is replugged, and send commands to all boards.

### Files
- Create: `backend/bvl/ingest/serial_source.py`, `backend/tests/test_serial_source.py`
- Do NOT touch: `parser.py`, `pipeline.py`

### Interface (exact)
```python
ESP_VIDS = {0x10C4, 0x1A86, 0x303A, 0x0403}   # CP210x, CH340, Espressif native, FTDI

class SerialSource:
    def __init__(self, loop: asyncio.AbstractEventLoop,
                 on_line: Callable[[float, str, str], None],   # (recv_ts, port, line), called IN the loop thread
                 *, baud: int = 921600, vids: set[int] = ESP_VIDS, only_ports: list[str] | None = None,
                 list_ports=serial.tools.list_ports.comports, opener=serial.Serial, poll_s: float = 2.0): ...
    def start(self) -> None            # starts the discovery thread
    def stop(self) -> None             # stops all threads, closes ports
    def broadcast_command(self, cmd: str) -> int     # writes cmd + "\n" to every open port, returns number of ports written
    def send_to_node(self, node: int, cmd: str) -> bool
    def node_for_port(self, port: str) -> int | None
    def status(self) -> dict[str, dict]              # port -> {"open": bool, "node": int|None, "lines": int}
```
Rules:
- Discovery thread: every `poll_s` call `list_ports()`; open every port with `p.vid in vids` (or in `only_ports` when given) that is not yet open; one reader thread per port: `opener(port, baud, timeout=0.5)`, loop `readline()`, decode `utf-8` with `errors="replace"`, strip `\r\n`, skip empty lines, `recv_ts = time.time()`, `loop.call_soon_threadsafe(on_line, recv_ts, port, line)`.
- `serial.SerialException` / `OSError` in a reader: close the port, mark it not open, thread ends; the discovery thread reopens it when it shows up in `list_ports()` again (this is how an unplugged board becomes a tamper signal: lines stop).
- Port to node: from the first line of each port starting with `CSI,` or `HB,` or `BADGE,` take field 1 as int; store it. Re-learn if it changes.
- Writes are guarded by a per-port `threading.Lock`. `broadcast_command("CH 11")` writes `b"CH 11\n"`.
- `python -m bvl.ingest.serial_source [--seconds 10] [--port COM5]` prints every received line prefixed by port and then the `parser.STATS`; a tool for HUMAN checks.

### Steps
1. Implement the class and the `__main__` helper.
2. Tests in `backend/tests/test_serial_source.py` with fakes (no real serial): `FakeSerial` (queue of byte lines; `readline()` returns next or `b""` after `timeout`; when `fail=True` raises `serial.SerialException`; `write(b)` records bytes; `close()`), `fake_list_ports` returning objects with `.device` and `.vid` (use a mutable list), `poll_s=0.05`. Run an asyncio loop for 0.5 s with `loop.run_until_complete(asyncio.sleep(0.5))`.
3. Test cases: (a) two fake ports with 3 lines each: `on_line` receives 6 tuples, each `recv_ts` is a float and increasing per port; (b) port to node: after `HB,2,...` on `COM7`, `node_for_port("COM7") == 2`; (c) `broadcast_command("CH 11")` returns 2 and each fake got `b"CH 11\n"`; (d) unplug: set `fail=True` on one fake and remove it from the list: `status()["COM7"]["open"]` becomes False; add it back with a new fake: lines flow again; (e) a port with an unknown `vid` (e.g. `0x1234`) is never opened; (f) `stop()` returns within 2 s.

### Acceptance criteria (all must pass)
- [ ] `pytest backend/tests/test_serial_source.py -q` passes with cases (a) to (f).
- [ ] `python -c "import bvl.ingest.serial_source"` works on Linux (no Windows-only import at module level).
- [ ] (HUMAN) With a flashed board: `python -m bvl.ingest.serial_source --seconds 5` prints `CSI,...`/`HB,...` lines and `ok` count > 0; unplug and replug the cable while it runs and lines resume without restarting.

### How to test without hardware
Fakes as in step 2.

### HUMAN steps (if any)
Plug a board, run `.venv\Scripts\python.exe -m bvl.ingest.serial_source --seconds 20` (run from `backend`, or with `PYTHONPATH=backend`), unplug and replug. Observe lines stopping then resuming.

### Out of scope
Parsing beyond the node id (A2.1), routing (A2.6).

### Gotchas
COM numbers change: identify boards only by the `node` field (contract §10.1). One slow `on_line` must never block a reader thread (it only schedules). Opening a port may toggle DTR/RTS and reset the board on some adapters: that is normal, the board reboots and `HB` returns.

### If blocked
`list_ports` shows no vid on a board: pass `only_ports=["COM5", ...]`.

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A2.2`, branch `<issue#>-A2.2-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A2.3 · CSI decode (hex to 52 subcarrier amplitudes)
**Role:** A (Sensing) · **Priority:** must · **Size:** S · **Milestone:** C1 · **Hardware:** no
**Depends on:** A2.1, A2.7 · **Blocks:** A3.1
**Covers (old IDs):** A2.3
**Read first:** contract §10.2 (`hex` field); role A §A-2 (A2.3), §A-0 (mixed chips)

### Goal
Turn a `CSI` record's hex string into a fixed vector of 52 amplitudes for classic ESP32 / S3 layout.

### Files
- Create: `backend/bvl/ingest/csi_decode.py`, `backend/tests/test_csi_decode.py`
- Do NOT touch: anything else

### Interface (exact)
```python
USEFUL_POS: np.ndarray   # positions 1..26 and 38..63 -> 52 entries
def decode_csi(hex_str: str, first_word_invalid: int = 0, chip: str = "esp32") -> np.ndarray | None
#   returns float32 array shape (52,) of |h|, or None if the data cannot be decoded
```
Layout (classic ESP32 and S3, LLTF only, 128 bytes = 64 positions): bytes are int8 two's complement; for position `p` (0..63) the pair is `(imag, real) = (b[2p], b[2p+1])`. Positions 0..31 are subcarriers 0..31, positions 32..63 are subcarriers -32..-1. Keep positions `USEFUL_POS` = `[1..26] + [38..63]` (drops DC at 0, the upper guard 27..37). Amplitude = `hypot(real, imag)`.
Rules: `chip` not in `{"esp32", "esp32s3"}` -> return `None` (C5/C6 layouts are not supported yet; document in the docstring). Fewer than 128 bytes -> `None`. More than 128 bytes -> use the first 128. Odd or non-hex string -> `None`. `first_word_invalid == 1`: the first 4 bytes (positions 0 and 1) are garbage; position 0 is not kept anyway, so replace the amplitude of position 1 with the amplitude of position 2 (keeps the vector length 52).

### Steps
1. Implement with `numpy.frombuffer(bytes.fromhex(hex_str), dtype=np.int8)`.
2. Tests (`test_csi_decode.py`), using `bvl.sensing.synth`: (a) a line from `synth_lines([], 0.5)` decodes to shape `(52,)`, dtype float32, all values > 0 and < 127*1.5; (b) hand vector: build 128 bytes where position 5 has `imag=3, real=4` -> `decode_csi(...)[4] == 5.0` (position 5 is `USEFUL_POS` index 4); (c) guard positions: all-zero guard (27..37) never appear in the output (`len(USEFUL_POS) == 52`, no entry in 27..37 or 0); (d) `first_word_invalid=1` changes only index 0 of the output (position 1) and equals output index 1 (position 2); (e) 100-byte input -> `None`; `chip="esp32c6"` -> `None`; `"zz"` -> `None`; (f) negative bytes: `real=-4, imag=-3` still gives 5.0.

### Acceptance criteria (all must pass)
- [ ] `pytest backend/tests/test_csi_decode.py -q` passes with cases (a) to (f).
- [ ] `pytest` passes.

### How to test without hardware
Synthetic lines from A2.7 and hand-built vectors.

### HUMAN steps (if any)
Optional: after A1.4, plot `decode_csi` of one real line (matplotlib or A5.3 heatmap): guard positions should be near zero, useful ones smooth. Report in the PR if the real layout contradicts the assumption; then fix `decode_csi` and the doc here.

### Out of scope
Normalisation and scores (A3.1). Support for C5/C6.

### Gotchas
The pair order is (imag, real) on classic ESP32/S3 (contract §10.2); if real data shows the opposite, amplitudes are unchanged (hypot is symmetric), so this only matters for phase, which we do not use. Lowering `BVL_CSI_OUT_BYTES` below 128 makes this decoder return `None`: to save serial bandwidth, lower `RATE` instead (role A A1.10).

### If blocked
Mixed chips: decode only for the chip family of the 4 square boards (A0.1).

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A2.3`, branch `<issue#>-A2.3-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A2.6 · `IngestPipeline` (record routing + R1 hooks)
**Role:** A (Sensing) · **Priority:** must · **Size:** M · **Milestone:** C1 · **Hardware:** no
**Depends on:** A2.1, A2.2 · **Blocks:** A3.6a, A2.5, A6.4, B1.7 (uses it)
**Covers (old IDs):** A2.6
**Read first:** contract §10, §11 (emit), §12.1 (`POST /api/ingest/lines`); role A §A-2 (A2.6, stale hook name), §A-3.6

### Goal
One object that takes raw serial lines (from serial, replay or `POST /api/ingest/lines`), parses them and routes each record: CSI/HB/MMW to the sensing engine, BADGE and MGMT* to D's hooks, LOG to the logger.

### Files
- Create: `backend/bvl/ingest/pipeline.py`, `backend/tests/test_pipeline.py`
- Do NOT touch: D's rule files (`backend/bvl/rules/badge_vs_body.py`, `radio.py`)

### Interface (exact)
```python
class IngestPipeline:
    def __init__(self, sensing, emit: Callable[[dict], None], *,
                 badge_hook=None, mgmt_hook=None, mgmtsum_hook=None): ...
    def feed_line(self, recv_ts: float, port: str, line: str, origin: str = "live") -> Record | None
    def feed_lines(self, lines: list[str], *, origin: str = "live", recv_ts: float | None = None, port: str = "api") -> int  # number of parsed records
    counts: dict[str, int]       # keys: csi hb badge mgmt mgmtsum mmw log ignored
    port_nodes: dict[str, int]
    recent_logs: collections.deque   # last 200 LogRecord
    recorder: object | None          # set by A6.1; if not None, recorder.write(recv_ts, port, line) is called first for every line
```
R1 hook names (resolved lazily with `importlib`, first use only; if the module or function does not exist, log one warning and use a no-op):
- `BadgeRecord` -> `bvl.rules.badge_vs_body.handle_badge_record(rec, emit) -> None`
- `MgmtRecord` -> `bvl.rules.radio.handle_mgmt_record(rec, emit) -> None`
- `MgmtSumRecord` -> `bvl.rules.radio.handle_mgmtsum_record(rec, emit) -> None`
`emit` takes an event dict without `id`/`ts` (contract §11). The constructor arguments override the lazy lookup (used by tests).
Routing: `CsiRecord`, `HbRecord`, `MmwRecord` -> `sensing.on_record(rec, recv_ts)`. After every parsed record with a `node`, record `port_nodes[port] = node` and call `sensing.set_node_port(node, port)` if the sensing object has that method (`getattr`). `LogRecord` -> `logging.getLogger("bvl.fw")` (`I`=info, `W`=warning, `E`=error, message `node <n>: <text>`) and append to `recent_logs`. Unparseable lines: `counts["ignored"] += 1`. An exception inside a hook or in `sensing.on_record` is caught, logged with `logger.exception`, and never propagates (ingest must not die).
`origin == "replay"` is handled by A6.4 (leave a `# A6.4` comment where it will go).

### Steps
1. Implement the class and lazy hook resolution (`_resolve(module, name)`).
2. Tests in `backend/tests/test_pipeline.py` with fakes: `FakeSensing` (records `(rec, ts)` calls, has `set_node_port`), fake hooks that append to lists. Feed the A2.1 sample lines (inline).
3. Cases: (a) a CSI, an HB and an MMW line reach `FakeSensing.on_record` with the given `recv_ts`; (b) a BADGE line reaches only the badge hook with a `BadgeRecord` and the same `emit` object; MGMT and MGMTSUM reach their own hooks; (c) a LOG line is logged (use `caplog`) and appears in `recent_logs`; (d) junk lines raise nothing and `counts["ignored"]` grows; (e) a hook that raises does not stop the next line being processed; (f) `port_nodes["COM5"] == 1` after a line from node 1 on COM5 and `FakeSensing.set_node_port` was called with `(1, "COM5")`; (g) with no hook arguments and no D module installed, a BADGE line is a silent no-op (one warning logged); (h) `feed_lines(["HB,...", "junk"])` returns 1.

### Acceptance criteria (all must pass)
- [ ] `pytest backend/tests/test_pipeline.py -q` passes with cases (a) to (h).
- [ ] `grep -rn "on_badge_record" backend/` prints nothing (stale name must not appear).
- [ ] `pytest` passes.

### How to test without hardware
Fakes only.

### HUMAN steps (if any)
none

### Out of scope
Replay flagging (A6.4), recorder (A6.1), interpreting BADGE/MGMT (D), the sensing engine (A3.6a).

### Gotchas
The hook names are fixed in contract §10.4 (`on_badge_record` is an old name). D's hooks may not exist yet when this card is merged: the no-op path is required. Hooks run in the event-loop thread: they must not block.

### If blocked
D's hook signature changed: read `docs/tasks/D-tasks.md` card D2.2 and D4.2a, and align the lazy lookup.

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A2.6`, branch `<issue#>-A2.6-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A1.8 · `CH` command (runtime channel change)
**Role:** A (Sensing) · **Priority:** must · **Size:** S · **Milestone:** C2 · **Hardware:** yes
**Depends on:** A1.2, A1.3 · **Blocks:** A1.11
**Covers (old IDs):** A1.8
**Read first:** contract §10.3 (`CH`); role A §A-1 (A1.8)

### Goal
`CH <c>` changes the sensing channel at runtime on a node, stores it in NVS and keeps the links alive when sent to all four nodes; the saved channel is used at boot.

### Files
- Modify: `firmware/components/bvl_csi/bvl_csi.c`
- Do NOT touch: `bvl_io`

### Interface (exact)
- Handler registered with `bvl_io_register_command("CH", handler)`. `c` integer 1..13 else `bvl_reply_nak("CH <arg>", "bad_arg")`.
- On valid `c`: `esp_wifi_set_channel(c, WIFI_SECOND_CHAN_NONE)`, store in NVS namespace `"bvl"`, key `"channel"` (u8), update `bvl_csi_channel()`, `bvl_reply_ack("CH <c>")`.
- At boot `bvl_csi_start()` uses NVS `channel` if present, else `CONFIG_BVL_DEFAULT_CHANNEL`.

### Steps
1. Add the handler and the NVS read at boot.
2. `idf.py build`; HUMAN: flash 2 boards, send `CH 6` to both (typing in two monitors, or `python -c` with pyserial), verify probes continue and `HB` field `channel` shows 6. Reboot: still 6. Send `CH 11` to restore.
3. Python side (agent): nothing new; `SerialSource.broadcast_command("CH 11")` from A2.2 is the backend path (B's `/api/control/channel` calls it).

### Acceptance criteria (all must pass)
- [ ] `idf.py build` passes.
- [ ] (HUMAN) `CH 6` -> `LOG,<n>,I,ACK CH 6`; both boards still exchange `CSI` lines after the switch; `HB` shows channel 6; after a reboot it is still 6.
- [ ] (HUMAN) `CH 99` -> `NAK CH 99 bad_arg`.

### How to test without hardware
Build only.

### HUMAN steps (if any)
As in step 2. Switching only one board of two breaks the link (expected): send to both within about a second.

### Out of scope
Backend endpoint (B1.7).

### Gotchas
All nodes must be on the same channel; a node left behind looks "offline" to the others (its lines stop, links drop).

### If blocked
none

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A1.8`, branch `<issue#>-A1.8-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A3.1 · Per-link motion score (`csi.py`)
**Role:** A (Sensing) · **Priority:** must · **Size:** M · **Milestone:** C2 · **Hardware:** no
**Depends on:** A2.3, A2.7 · **Blocks:** A3.2b, A3.6a, A5.3
**Covers (old IDs):** design section A-3.1
**Read first:** role A §A-3.1; contract §9 (link ids)

### Goal
`CsiLinkTracker` turns decoded CSI packets into one motion score per undirected link, plus packet rate and RSSI per link and receive rate per node.

### Files
- Create: `backend/bvl/sensing/csi.py`, `backend/tests/test_csi_scores.py`
- Do NOT touch: `calibration.py`, `engine.py`

### Interface (exact)
```python
def link_id(a: int, b: int) -> str            # smaller node first: link_id(3, 0) == "0-3"
class CsiLinkTracker:
    def __init__(self, links: list[str], *, window_s: float = 1.0, hampel: bool = False,
                 rate_window_s: float = 2.0, min_packets: int = 10): ...
    def add(self, src: int, node: int, t: float, amps: np.ndarray, rssi: int) -> None   # amps shape (52,) from decode_csi
    def scores(self, now: float) -> dict[str, float | None]      # undirected link id -> score, None if no data
    def link_stats(self, now: float) -> dict[str, dict]           # {"rate_hz": float, "rssi": float | None}
    def node_rx_rate(self, node: int, now: float) -> float        # packets per second heard by this node
    def last_amps(self, link: str) -> np.ndarray | None            # latest normalised 52-vector (mean of the two directions if both exist)
```
Algorithm (role A §A-3.1), per **directed** stream `(src, node)`:
1. `a = amps / amps.mean()` (per-packet normalisation, removes AGC jumps); skip the packet if `amps.mean() <= 0`.
2. If `hampel`: per subcarrier, with the last 4 normalised vectors plus the new one (5 values), `med = median`, `mad = median(|x - med|)`; where `|new - med| > 3 * 1.4826 * mad` and `mad > 0`, replace the new value by `med`.
3. Keep `(t, a)` samples whose `t >= now - window_s` (trim on `add` and in `scores`).
4. Directed score = `mean over subcarriers of (std over time of a)` (`np.std`, `ddof=0`), or `None` if fewer than `min_packets` samples in the window.
5. Undirected score = mean of the directed scores that are not `None`; `None` if both are `None`.
6. `rate_hz` of a link = mean over its two directions of `(packets in the last rate_window_s) / rate_window_s`; `rssi` = mean RSSI of all packets of both directions in `rate_window_s`, `None` if none. `node_rx_rate` = packets with that `node` in the last `rate_window_s`, divided by `rate_window_s`.
7. Packets with `src` not in 0..3, `src == node`, or a link id not in `links` are ignored. Never call `time.time()`.

### Steps
1. Implement the class.
2. Test helper in the test file: `feed(tracker, timed_lines)` does `parse_line` -> `decode_csi(rec.hex, rec.first_word_invalid)` -> `tracker.add(rec.src, rec.node, t, amps, rec.rssi)` for CSI records.
3. Tests with `synth_lines` (A2.7), `seed=0`, `links = LINKS`:
   - (a) 3 s `[]` (quiet): all six `scores(now=end)` between 0.005 and 0.02.
   - (b) 3 s with `Segment(0,3,"desk")`: `scores["0-1"]` between 0.07 and 0.20; `scores["0-2"]` and `["1-3"]` between 0.04 and 0.12; `scores["1-2"]`, `["2-3"]`, `["0-3"]` between 0.005 and 0.02.
   - (c) AGC invariance: feed the same quiet packets once as is and once with `amps * rng.uniform(0.5, 2.0)` per packet: scores differ by less than 15 %.
   - (d) `link_stats`: `rate_hz` of every link within 50 +- 5; `rssi` between -50 and -38; `node_rx_rate(0)` within 150 +- 15.
   - (e) only 5 packets added to one stream and none to the other: `scores` for that link is `None`.
   - (f) Hampel: add 60 quiet packets, then one packet where one subcarrier is multiplied by 5: with `hampel=True` the score is lower than with `hampel=False`.
   - (g) `link_id(3, 0) == "0-3"`, `link_id(1, 2) == "1-2"`.
   - (h) `last_amps("0-1")` has shape `(52,)` and mean about 1.0.

### Acceptance criteria (all must pass)
- [ ] `pytest backend/tests/test_csi_scores.py -q` passes with cases (a) to (h).
- [ ] 12 streams x 150 packets (3 s) process in under 5 s on a laptop (print the time in the test, soft check `< 10`).
- [ ] `pytest` passes.

### How to test without hardware
Synthetic only (A2.7).

### HUMAN steps (if any)
none

### Out of scope
z-scores and hysteresis (A3.2a), calibration (A3.2b), threading/engine (A3.6a). The hand-derived ranges above come from the model in A2.7; if a range is off by a small margin, fix the range in the test and say so in the PR, do not change the algorithm.

### Gotchas
`window_s` is `sensing.window_s` (1.0 s, about 50 packets). Real data will have a larger quiet score than synthetic: that is why calibration (A3.2b) exists. `first_word_invalid` is already handled by `decode_csi`.

### If blocked
none

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A3.1`, branch `<issue#>-A3.1-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A3.2a · z-score + link hysteresis (`calibration.py`, part 1)
**Role:** A (Sensing) · **Priority:** must · **Size:** S · **Milestone:** C2 · **Hardware:** no
**Depends on:** A3.1 · **Blocks:** A3.2b, A3.3a, A3.4
**Covers (old IDs):** A3.2 (z-score and hysteresis part)
**Read first:** role A §A-3.2; `config/room.yaml` `sensing` block (A0.5)

### Goal
Pure functions and a state machine that convert a link score into a z-score and an active/inactive state with on/off timers.

### Files
- Create: `backend/bvl/sensing/calibration.py` (this card writes the first half), `backend/tests/test_hysteresis.py`
- Do NOT touch: anything else

### Interface (exact)
```python
def robust_baseline(samples: list[float]) -> tuple[float, float]     # (median, 1.4826 * MAD)
def zscore(score: float, b: float, s: float, eps: float = 0.001) -> float   # (score - b) / max(s, eps)
class LinkHysteresis:
    def __init__(self, z_on: float = 5.0, z_off: float = 3.0, on_s: float = 0.3, off_s: float = 1.5): ...
    active: bool
    def update(self, z: float | None, now: float) -> bool
class HysteresisBank:
    def __init__(self, links: list[str], **cfg): ...        # one LinkHysteresis per link
    def update(self, zs: dict[str, float | None], now: float) -> dict[str, bool]
```
Config keys read from `room.yaml` `sensing`: `z_on`, `z_off`, `z_on_s`, `z_off_s`, `eps`.
`LinkHysteresis.update` rules (time comparisons use `>= duration - 1e-9`):
- inactive: if `z > z_on` start (or keep) `above_since = now`; when `now - above_since >= on_s` become active and clear timers. If `z <= z_on`, `above_since = None`.
- active: if `z < z_off` start (or keep) `below_since = now`; when `now - below_since >= off_s` become inactive and clear timers. If `z >= z_off`, `below_since = None`.
- `z is None` (no data): state unchanged, both timers reset to `None`.

### Steps
1. Implement the functions and classes (numpy allowed, `statistics.median` fine).
2. Tests in `test_hysteresis.py` (use times `round(0.1 * k, 3)`):
   - `robust_baseline([1,2,3,4,100]) == (3.0, pytest.approx(1.4826))`.
   - `zscore(0.05, 0.01, 0.002) == pytest.approx(20.0)`; `zscore(0.05, 0.01, 0.0001) == pytest.approx(40.0)` (eps floor); negative z allowed.
   - Turn-on: `z=6` at t = 0.0, 0.1, 0.2 -> still False; at 0.3 -> True.
   - A glitch: `z=6` at 0.0 and 0.1, `z=1` at 0.2, then `z=6` again from 0.3: not active until 0.6.
   - Turn-off: active, `z=2` from t=1.0: False-to-be at 2.5 (still True at 2.4, False at 2.5).
   - Turn-off interrupted: active, `z=2` from 1.0 to 2.0, `z=4` at 2.1 (between z_off and z_on: stays active, timer reset), `z=2` from 2.2: inactive only at 3.7.
   - `z=None` keeps the state and resets timers.
   - Between thresholds (z=4) never changes state from inactive.
   - `HysteresisBank` returns a dict with all six link ids.

### Acceptance criteria (all must pass)
- [ ] `pytest backend/tests/test_hysteresis.py -q` passes with all cases above.
- [ ] `pytest` passes.

### How to test without hardware
Pure maths.

### HUMAN steps (if any)
none

### Out of scope
Collecting baselines and the JSON file (A3.2b).

### Gotchas
Use the 1e-9 tolerance: `0.3 - 0.0` style float issues break exact comparisons. Defaults must equal `room.yaml` (5.0 / 3.0 / 0.3 / 1.5).

### If blocked
none

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A3.2a`, branch `<issue#>-A3.2a-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A3.2b · Empty-room calibration + `data/calibration.json` (part 2)
**Role:** A (Sensing) · **Priority:** must · **Size:** M · **Milestone:** C2 · **Hardware:** no
**Depends on:** A3.2a, A3.1 · **Blocks:** A3.3b, A3.6a
**Covers (old IDs):** A3.2 (calibration part)
**Read first:** role A §A-3.2; contract §11.2 (`sensing.calibrated`), §14 (`calibration`)

### Goal
Collect per-link baselines during an empty-room window and persist them, with zone templates, in `data/calibration.json`.

### Files
- Modify: `backend/bvl/sensing/calibration.py` (append), create `backend/tests/test_calibration_store.py`
- Do NOT touch: anything else

### Interface (exact)
```python
@dataclass
class LinkBaseline: b: float; s: float; rate_hz: float | None; rssi: float | None
class CalibrationError(Exception):
    missing_links: list[str]
class EmptyCalibrator:
    def __init__(self, links: list[str], seconds: float, *, ticks_per_s: float = 10.0, min_ratio: float = 0.5): ...
    def start(self, now: float) -> None
    def add(self, now: float, scores: dict[str, float | None], stats: dict[str, dict]) -> None
    def is_done(self, now: float) -> bool            # now - start >= seconds
    def finish(self) -> dict[str, LinkBaseline]       # raises CalibrationError if a link has fewer than min_ratio * seconds * ticks_per_s non-None scores
class CalibrationStore:
    def __init__(self, path: str | Path = "data/calibration.json"): ...
    empty_at: float | None
    baselines: dict[str, LinkBaseline]
    zone_templates: dict[str, list[float]]     # zone id -> 6 floats in room.yaml `links` order, unit length
    zone_meta: dict[str, dict]                 # zone id -> {"at": ts, "seconds": n}
    def is_calibrated(self) -> bool            # baselines for all links present
    def set_empty(self, baselines, now: float, seconds: float) -> None
    def set_zone_template(self, zone: str, vec: list[float], now: float, seconds: float) -> None
    def z(self, link: str, score: float | None, eps: float = 0.001) -> float | None   # None if no baseline or score None
    def load(self) -> bool                     # False if the file is missing or invalid (never raises)
    def save(self) -> None                     # atomic: write tmp then os.replace; creates parent folder
```
JSON schema (`version` 1):
```json
{"version": 1, "empty_at": 1765010900.0, "seconds": 30,
 "links": {"0-1": {"b": 0.0102, "s": 0.0004, "rate_hz": 49.8, "rssi": -41.0}},
 "zones": {"desk": {"template": [0.6, 0.1, 0.1, 0.1, 0.6, 0.6], "at": 1765011000.0, "seconds": 20}}}
```
`finish()`: per link `b, s = robust_baseline(scores)`, `rate_hz` = median of the `rate_hz` values, `rssi` = median of non-None rssi (else None). Recalibrating the empty room keeps the zone templates.

### Steps
1. Implement `EmptyCalibrator`, `CalibrationStore`, `CalibrationError`.
2. Tests (`tmp_path` for the file):
   - Feed a calibrator with `seconds=10`, 100 ticks of `scores = {link: 0.01 + 0.001 * sin(k)}`: `finish()` gives `b` within 0.0005 of 0.01 and `s > 0`.
   - Link `"2-3"` always `None`: `finish()` raises `CalibrationError` whose `missing_links == ["2-3"]`.
   - 40 samples out of 100 expected (below 50 %) raises.
   - `is_done` false at `start+9.9`, true at `start+10.0`.
   - Store round trip: `set_empty`, `set_zone_template("desk", [...], ...)`, `save`, new `CalibrationStore(path).load()` is True and equal; corrupt file (write `"{"`) -> `load()` False, no exception; missing file -> False.
   - `z("0-1", 0.05)` equals `(0.05-b)/max(s, 0.001)` with the stored values; `z("0-1", None)` is None; unknown link None.
   - `save()` leaves no `.tmp` file behind.

### Acceptance criteria (all must pass)
- [ ] `pytest backend/tests/test_calibration_store.py -q` passes with all cases.
- [ ] `data/` is in `.gitignore` (contract §7); `git status` shows no `data/calibration.json` after tests (tests use `tmp_path`).
- [ ] `pytest` passes.

### How to test without hardware
Pure data.

### HUMAN steps (if any)
none

### Out of scope
Wiring to the engine and the 30 s async API (A3.6a), zone templates learning (A3.3b).

### Gotchas
Do not write inside the repo during tests. Use real `now` values passed in, never the wall clock. `min_ratio * seconds * ticks_per_s` for 30 s = 150 samples.

### If blocked
none

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A3.2b`, branch `<issue#>-A3.2b-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A3.6a · `SensingEngine` core: links, nodes, calibration, `state_fragment`
**Role:** A (Sensing) · **Priority:** must · **Size:** L · **Milestone:** C2 · **Hardware:** no
**Depends on:** A3.1, A3.2b, A2.6 · **Blocks:** A3.6b, A1.10, A4.1, A5.1, A5.2, A3.3b
**Covers (old IDs):** A3.6 (interface part 1)
**Read first:** role A §A-3.6, §A-3.2; contract §11.2 (`sensing.calibrated`), §14 (room state keys)

### Goal
The `SensingEngine` object B wires into the backend: it ingests CSI/HB records, computes link z-scores and active flags, handles empty-room calibration, and returns the sensing part of the room state. Zones, door and occupancy are placeholders until A3.6b.

### Files
- Create: `backend/bvl/sensing/engine.py`, `backend/tests/test_engine_core.py`
- Modify: `backend/bvl/sensing/__init__.py` (add `from .engine import SensingEngine`)
- Do NOT touch: B's `backend/bvl/core/engine.py` (that is the rule engine; this one is the sensing engine)

### Interface (exact)
```python
class SensingEngine:
    def __init__(self, room_cfg: dict, emit: Callable[[dict], None], *, calibration_path: str | Path = "data/calibration.json"): ...
    def on_record(self, rec, recv_ts: float) -> None          # CsiRecord, HbRecord, MmwRecord (others ignored)
    def tick(self, now: float) -> None                         # B calls every 100 ms
    def state_fragment(self) -> dict
    async def calibrate_empty(self, seconds: int) -> dict      # returns {"kind": "empty", "seconds": seconds}
    async def calibrate_zone(self, zone: str, seconds: int) -> dict   # implemented in A3.3b (raise NotImplementedError here)
    def reset_count(self) -> None                              # A3.6b fills in; here sets occupancy 0
    # additions (new names)
    def begin_calibrate_empty(self, seconds: int) -> None      # sync; starts on the next tick; finishes inside tick()
    def set_node_port(self, node: int, port: str) -> None
    def set_replay(self, flag: bool) -> None                   # state "sensing" becomes "replay" while True (A6.4)
    def load_calibration(self, path: str | Path | None = None) -> bool
    def debug_amplitudes(self, link: str) -> list[float] | None   # last_amps of the tracker (A5.3)
```
`room_cfg` = parsed `config/room.yaml` dict. Read `room_cfg["links"]` (ordered link list), `room_cfg["nodes"]` (keys 0..3), `room_cfg["sensing"]` with defaults: `window_s 1.0, z_on 5.0, z_off 3.0, z_on_s 0.3, z_off_s 1.5, eps 0.001, hampel False, node_online_s 2.0`.

`emit` is called with `{"type": "sensing.calibrated", "layer": "physical", "severity": "info", "source": "sensing", "title": "Empty-room calibration done", "zone": None, "data": {"kind": "empty", "seconds": <int>}}`.

`state_fragment()` returns exactly these keys (contract §14; string keys for nodes and links):
```python
{"sensing": "uncalibrated" | "calibrating" | "ok" | "replay",
 "occupancy": 0,
 "zones": {"door": Z, "desk": Z, "workbench": Z, "rack": Z},   # Z = {"occupied": False, "presumed": False, "last_motion": None, "score": 0.0}
 "links": {"0-1": {"z": 0.0, "active": False, "rate_hz": 0.0, "rssi": None}, ...},   # all 6 links, z rounded to 2 decimals, rssi int or None
 "nodes": {"0": {"online": False, "last_seen": None, "chip": None, "fw": None, "rx_rate": 0.0, "port": None, "channel": None}, ...},  # all 4 nodes; channel from the last HB line (contract §14)
 "calibration": {"empty_at": None, "zones": [], "baseline": {"0-1": {"rate_hz": 49.8, "rssi": -41.0}}, "templates": {}}}
```
`calibration.baseline` and `calibration.templates` are **extensions** of contract §14 (A4.2's tamper rule and A5.2's wizard read them). `sensing` priority: `replay` > `calibrating` > `uncalibrated` (no empty calibration yet) > `ok`. `blinded` is set by the tamper rule (A4.1), not here.
Behaviour:
- `on_record(CsiRecord)`: skip if `rec.src < 0`; `amps = decode_csi(rec.hex, rec.first_word_invalid)`; skip if `None`; `tracker.add(...)`; set the node's `last_seen = recv_ts`. `HbRecord`: store `chip`, `fw`, `channel`, `last_seen`. `MmwRecord`: only `last_seen` (A1.12 adds events).
- `tick(now)`: `scores`, `stats` from the tracker; z per link via the `CalibrationStore` (None without baseline or while calibrating); `HysteresisBank.update`; cache for `state_fragment`. If a calibration is armed and has no start time, start it at this `now`; feed the calibrator every tick; when `is_done(now)`: `finish()`, `store.set_empty`, `store.save()`, emit `sensing.calibrated`, resolve the future. On `CalibrationError` the future gets the exception and the state returns to its previous value.
- `online` of a node = `last_seen is not None and now_last_tick - last_seen <= node_online_s`.
- `calibrate_empty(seconds)`: `begin_calibrate_empty`, then `await` a future created with `asyncio.get_running_loop().create_future()`. A second calibration while one runs raises `RuntimeError("calibration already running")`.
- The constructor calls `load_calibration()` (so a restart keeps the baseline).

### Steps
1. Implement the class using `CsiLinkTracker` (A3.1), `HysteresisBank`, `EmptyCalibrator`, `CalibrationStore` (A3.2a/b).
2. Update `__init__.py`.
3. Tests in `test_engine_core.py` (config from `yaml.safe_load(open("config/room.yaml"))`, `calibration_path=tmp_path/"cal.json"`, `events = []`), data from `synth_lines` + `drive`:
   - (a) fresh engine: `sensing == "uncalibrated"`, 6 links, 4 nodes, all `online False`, `occupancy 0`, 4 zones.
   - (b) after `drive(engine, synth_lines([], 5))`: all four nodes `online True` with `chip == "esp32"`, `fw == "0.1.0"`; each link `rate_hz` within 50 +- 5; `rx_rate` of node 0 within 150 +- 15; `sensing` still `uncalibrated`.
   - (c) calibration (async test with `asyncio.run`): `task = asyncio.create_task(engine.calibrate_empty(10)); await asyncio.sleep(0)`, then `drive(engine, synth_lines([], 14))`, `await task` returns `{"kind": "empty", "seconds": 10}`; `sensing == "ok"`; `calibration.empty_at` is a float; the file exists and loads in a second `SensingEngine` (`sensing == "ok"` right after construction); one `sensing.calibrated` event with `data == {"kind": "empty", "seconds": 10}`; during the run `state_fragment()["sensing"] == "calibrating"` (check from a custom tick wrapper or by calling `begin_calibrate_empty` and `drive(..., until=5)`).
   - (d) after (c), continue with segments `[Segment(2, 6, "outside")]` (relative to a new `synth_lines(..., start_ts=<end of previous>)`): `links["0-3"]["active"]` is True some time between 2.3 and 3.5 s after the start and the other five links stay False throughout; 1.5 s plus margin after the segment end, `links["0-3"]["active"]` is False again.
   - (e) `set_replay(True)` -> `sensing == "replay"`; `set_replay(False)` -> back to `ok`.
   - (f) calibration with node 2 muted for the whole run (`mute={2:(0,20)}`): the future raises `CalibrationError`.
   - (g) a second `calibrate_empty` while one is running raises `RuntimeError`.

### Acceptance criteria (all must pass)
- [ ] `pytest backend/tests/test_engine_core.py -q` passes with cases (a) to (g).
- [ ] The `state_fragment()` key set equals the set listed above (assert it in a test).
- [ ] `python -c "from bvl.sensing import SensingEngine"` works from `backend/`.
- [ ] `pytest` passes.

### How to test without hardware
Synthetic drive (A2.7). Hand-derived time windows in (d) may need a small widening after the first run: widen the test window, do not change thresholds, and say so in the PR.

### HUMAN steps (if any)
none (live check is in A1.10 and A5.1).

### Out of scope
Zones, door, occupancy and their events (A3.6b), zone calibration (A3.3b), tamper (A4.x), HTTP routes (B1.7).

### Gotchas
Never call `time.time()` in this class (time comes from `recv_ts` and `now`). `calibrate_*` must be awaited on the same event loop that runs `tick`. The window for `calibrate_empty` is 30 s in production (`POST /api/control/calibrate_empty {seconds: 30}`); tests use 10.

### If blocked
none

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A3.6a`, branch `<issue#>-A3.6a-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A1.10 · Serial throughput check, 4 nodes
**Role:** A (Sensing) · **Priority:** must · **Size:** M · **Milestone:** C2 · **Hardware:** yes
**Depends on:** A1.6a, A2.2, A3.6a · **Blocks:** A1.6b, A4.3, A1.11
**Covers (old IDs):** A1.10
**Read first:** role A §A-1 (A1.10); contract §21 (serial bandwidth)

### Goal
Prove that 4 boards on the hub deliver about 50 packets/s on every directed link through the real serial path, and have a repeatable script to measure it.

### Files
- Create: `tools/serial_stats.py`, `tools/tests/test_serial_stats.py`
- Do NOT touch: firmware (unless a limit is found; then raise it in the PR)

### Interface (exact)
```python
# tools/serial_stats.py
def summarise(items: list[tuple[float, str, str]], seconds: float) -> dict
#   items = [(recv_ts, port, line)]; returns
#   {"per_node": {node: {"lines_per_s": float, "csi_per_s": float, "hb": int}},
#    "per_link_directed": {"0->1": rate_hz, ...},   # CSI lines with node=1, src=0 counted per second
#    "malformed": int, "ok": int, "fw_dropped_logs": int}   # fw_dropped_logs = LOG lines whose text starts with "dropped" or "csi_drop"
def verdict(summary: dict, min_rate: float = 40.0, max_malformed_pct: float = 1.0) -> tuple[bool, list[str]]
#   False + reasons if any of the 12 directed links is below min_rate, or malformed > max_malformed_pct %, or fw_dropped_logs > 0
# CLI: python tools/serial_stats.py --seconds 30 [--min-rate 40] [--baud 921600] [--port COM5 ...]
```
CLI uses `SerialSource` (A2.2) in a thread-safe collector, waits `--seconds`, prints a table (per node lines/s, the 12 directed rates, malformed) and `PASS` or `FAIL <reasons>`; exit code 0 / 1. Header of the script inserts the repo `backend` folder in `sys.path`.

### Steps
1. Agent: write the script and tests (`tools/tests/test_serial_stats.py`, start with the `sys.path` insert line from the conventions): synthetic `synth_lines([], 10)` (all 12 directed links at 50 Hz) -> `summarise(items, 10)` gives every directed rate within 50 +- 3 and `verdict(...)[0] is True`; muting node 2 (`mute={2:(0,10)}`) -> `verdict` False and the reasons mention `2`; 5 junk lines add to `malformed` and 5/ (total) over 1 % fails.
2. HUMAN: flash all 4 boards (`ID 0..3`, `CH` consistent), plug into the powered hub, run `.venv\Scripts\python.exe tools\serial_stats.py --seconds 30` from the repo root.
3. HUMAN: if any link is below 40: lower `RATE` to 30 (type `RATE 30` on each board). Do **not** lower `BVL_CSI_OUT_BYTES` below 128: the decoder (A2.3) needs 128 bytes, lower `RATE` instead. On CH340 boards that fail at 921600, set baud 460800 in `sdkconfig.defaults` and use `--baud 460800` and `RATE 30`.
4. HUMAN: paste the table into `docs/hardware.md` under a new `## Throughput` heading.

### Acceptance criteria (all must pass)
- [ ] `pytest tools/tests/test_serial_stats.py -q` passes.
- [ ] (HUMAN) `serial_stats.py` prints `PASS` on 4 boards with the hub; all 12 directed rates >= 40 at `RATE 50`, or a documented lower RATE with `PASS` at `--min-rate 0.8 * RATE`.
- [ ] (HUMAN) The backend's `state.links[*].rate_hz` (from `sensing.html` or `GET /api/state`) is within 20 % of RATE.

### How to test without hardware
Step 1 uses synthetic items.

### HUMAN steps (if any)
Steps 2 to 4. Expected output: table plus `PASS`. Budget: 12 streams x 50 Hz x about 300 chars = 180 KB/s over 4 ports = 45 KB/s per port, under 92 KB/s at 921600 baud.

### Out of scope
Round-robin (A1.6b), relay (A1.11).

### Gotchas
Brown-outs on an unpowered hub reset boards randomly (look for `boot` LOG lines and `uptime_s` resets in HB). Keep the 4 nodes at the same height.

### If blocked
Cannot reach 40/s: fall back to 30 Hz and `--min-rate 24`; tell the team (role A A1.10).

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A1.10`, branch `<issue#>-A1.10-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A5.1 · `sensing.html`: per-link z chart, rate, RSSI
**Role:** A (Sensing) · **Priority:** must · **Size:** L · **Milestone:** C2 · **Hardware:** no
**Depends on:** B1.7 (`/ws/ui`) or `?mock=1` · **Blocks:** A5.2, A5.3, A5.4
**Covers (old IDs):** A5.1
**Read first:** role A §A-5; contract §12.2 (`/ws/ui`), §14 (`links`, `nodes`)

### Goal
A plain HTML/JS/SVG page at `/sensing.html` with six live charts of link z-score (last 30 s) with the `z_on`/`z_off` lines, plus packet rate, RSSI and node status. It works with a mock data generator so it can be built before the backend exists.

### Files
- Create: `dashboard/sensing.html`, `dashboard/sensing.js`, `tools/tests/test_sensing_page.py`
- Do NOT touch: `dashboard/index.html`, `app.js`, `style.css` (B's)

### Interface (exact)
- No build step, no CDN: no `http://` or `https://` in any `src`/`href` (B6.3 fails the PR otherwise). One inline `<style>`; `sensing.js` loaded with `<script src="sensing.js"></script>`.
- Data: WebSocket `ws(s)://<location.host>/ws/ui`; handle messages `{"kind":"state","state":{...}}` (5 Hz, contract §14) and ignore the others. `?mock=1` replaces the socket with a local generator: every 200 ms builds a state with the 6 links, z following slow sine waves plus a spike on `0-3` every 10 s, `rate_hz` about 50, `rssi` about -45, 4 nodes online.
- DOM ids (tests check them): `top-status` (shows `state.sensing`, `occupancy`, and `MOCK` or the WebSocket state), one `<svg>` per link with id `chart-0-1`, `chart-1-2`, `chart-2-3`, `chart-0-3`, `chart-0-2`, `chart-1-3`; a text element per link `stats-<link>` showing `rate <hz> Hz  rssi <dBm>`; a node strip `node-0` ... `node-3` (green when `online`, red otherwise, shows chip, fw and rx_rate).
- Each chart: width 300, height 120 viewBox; y range 0 to 20 (z clipped at 20, a label "z"); a polyline of the last 150 samples (30 s at 5 Hz); horizontal dashed lines at `z_on = 5` and `z_off = 3` (constants; override from `GET /api/config/room` -> `sensing.z_on/z_off` if that call succeeds); polyline colour red while the link `active`, grey otherwise; the link id as title.
- If `state.sensing == "replay"` show a loud orange banner `REPLAY`; if `"blinded"` or `"uncalibrated"` show a red banner with the word.
- Token: `const TOKEN = window.BVL_TOKEN || new URLSearchParams(location.search).get("token") || ""` (used by A5.2).

### Steps
1. Write `sensing.html` (layout: 3x2 grid of charts, node strip on top, banner area).
2. Write `sensing.js`: `connect()`, `onState(state)`, `renderChart(link)`, mock generator, helpers `pushSample(link, z)` (ring of 150).
3. `tools/tests/test_sensing_page.py`: reads both files; asserts every id listed above is present in the HTML or created by the JS (search the string in either file), no `http://`/`https://` in `src=`/`href=` of the HTML, `sensing.js` contains `/ws/ui` and `mock`. If `node` exists on the machine (`shutil.which("node")`), run `node --check dashboard/sensing.js` and assert exit code 0 (else skip that part).

### Acceptance criteria (all must pass)
- [ ] `pytest tools/tests/test_sensing_page.py -q` passes.
- [ ] `node --check dashboard/sensing.js` prints nothing and exits 0 (CI runs it for every dashboard js, B6.3).
- [ ] (HUMAN) Open `dashboard/sensing.html?mock=1` in a browser (double click works for mock): six charts move, spikes on `0-3` turn that chart red, node strip is green.
- [ ] (HUMAN, after B1.7) `http://localhost:8000/sensing.html` shows live data from the backend.

### How to test without hardware
`?mock=1`.

### HUMAN steps (if any)
Open the page, check the above. When A1.10 hardware is live, wave a hand near one link and watch its chart.

### Out of scope
Calibration buttons (A5.2), heatmap (A5.3), confusion view (A5.4).

### Gotchas
Does not need `window.BVL_TOKEN` for reading (only for POSTs in A5.2). B serves `index.html` through a template that injects the token; `sensing.html` is static: the token comes from `?token=`. Tell B (PR note) that serving `sensing.html` with the same injection would remove that need. Keep the page readable at projector size (font >= 14 px).

### If blocked
No backend yet: `?mock=1` only.

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A5.1`, branch `<issue#>-A5.1-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A5.2 · `sensing.html`: calibration wizard
**Role:** A (Sensing) · **Priority:** must · **Size:** M · **Milestone:** C2 · **Hardware:** no
**Depends on:** A5.1, A3.6a · **Blocks:** none
**Covers (old IDs):** A5.2
**Read first:** role A §A-5 (A5.2); contract §12.1 (`calibrate_empty`, `calibrate_zone`), §14 (`calibration`)

### Goal
A wizard panel on `sensing.html`: an "Empty room (30 s)" button with countdown, then a "Walk in zone X (20 s)" button per zone with progress and the learned template shown as a bar chart.

### Files
- Modify: `dashboard/sensing.html`, `dashboard/sensing.js`, `tools/tests/test_sensing_page.py` (add checks)
- Do NOT touch: B's dashboard files

### Interface (exact)
- DOM ids: `wizard`, `btn-empty`, `btn-zone-door`, `btn-zone-desk`, `btn-zone-workbench`, `btn-zone-rack`, `wizard-msg`, `wizard-progress`, and for each zone a small SVG `tpl-<zone>` (6 bars in `links` order `0-1,1-2,2-3,0-3,0-2,1-3`).
- `btn-empty` -> `POST /api/control/calibrate_empty` with body `{"seconds": 30}`, header `Authorization: Bearer <TOKEN>`, `Content-Type: application/json`. Zone buttons -> `POST /api/control/calibrate_zone` with `{"zone": "<id>", "seconds": 20}`.
- Behaviour: on click disable all buttons, show a countdown from 30 (or 20) in `wizard-progress` using the browser clock; `wizard-msg` shows `Stay OUTSIDE the square and keep still` for empty and `Walk around inside the <label> zone` for zones. When the fetch resolves OK, show `Done`, enable buttons; on error show the HTTP status and body text in red.
- Template bars come from `state.calibration.templates[zone]` (6 floats, unit length; contract extension from A3.6a/A3.3b); a zone with no template shows `not calibrated`. A tick next to the zone button when its id is in `state.calibration.zones`. `state.calibration.empty_at` shown as `Empty calibration: HH:MM:SS` or `none`.
- In mock mode the buttons run a fake countdown and set a fake template (no POST).
- The empty-room button is hidden if `state.sensing == "replay"`.

### Steps
1. Add the panel markup and JS (`startWizardStep(kind, zone, seconds)`, `renderTemplate(zone, vec)`).
2. Extend `test_sensing_page.py`: the ids above exist; `sensing.js` contains `calibrate_empty`, `calibrate_zone`, `Authorization`, `Bearer`.
3. `node --check dashboard/sensing.js`.

### Acceptance criteria (all must pass)
- [ ] `pytest tools/tests/test_sensing_page.py -q` passes with the new checks; `node --check` clean.
- [ ] (HUMAN) In `?mock=1` the empty button counts 30 to 0 and ends with `Done`; zone buttons fill a bar chart.
- [ ] (HUMAN, after A3.6a + B1.7) A real run: 30 s empty calibration turns `sensing` from `uncalibrated` to `ok` in the top status.

### How to test without hardware
`?mock=1` and the pytest checks.

### HUMAN steps (if any)
Real run needs people: one outside the square, then one walking in a zone. Observe the countdown and the bars.

### Out of scope
Server-side calibration (A3.6a, A3.3b).

### Gotchas
The POST may take the whole 30 s before it answers: do not time out the fetch (no `AbortController`). Empty-room calibration is the last setup step before the demo (contract §19).

### If blocked
Backend endpoint not ready: mock only.

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A5.2`, branch `<issue#>-A5.2-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A4.1 · Tamper rule part 1: node offline + silent blinding
**Role:** A (Sensing) · **Priority:** must · **Size:** M · **Milestone:** C2 · **Hardware:** no
**Depends on:** A3.6a, B1.5 (or the local fallback `Rule` class below) · **Blocks:** A4.2
**Covers (old IDs):** design section A-4 (silent rows)
**Read first:** contract §11.2 (alert catalogue), §13 (Rule API), §15 (`rules.yaml` `tamper`), §24.2; role A §A-4

### Goal
`TamperRule` raises `alert.node_offline` when a node stops sending lines and `alert.sensing_blinded` (reason `silent`) when two or more nodes are silent or the room is armed. Includes the fake state/context test helpers.

### Files
- Create: `backend/bvl/rules/tamper.py`, `backend/tests/fakes_a.py`, `backend/tests/test_tamper_silent.py`
- Modify: `backend/bvl/rules/__init__.py`: add **only** the one line `("tamper", "TamperRule"),` to the rule table (contract §13.1) if it is not there yet; nothing else in that file (B resolves conflicts)
- Do NOT touch: other rules

### Interface (exact)
```python
# backend/bvl/rules/tamper.py
try:
    from bvl.core.engine import Rule
except ImportError:                      # until B1.5 is merged
    class Rule: name = "base"; subscribes = (); \
        def on_event(self, ev, st, ctx): ...; \
        def on_tick(self, now, st, ctx): ...; \
        def on_auth_check(self, req, st, ctx): return None
class TamperRule(Rule):
    name = "tamper"
    subscribes = ()                       # tick only
    def on_tick(self, now: float, st, ctx) -> None
```
The rule reads **only** `snap = st.snapshot()` (contract §14 dict): `snap["mode"]`, `snap["armed"]`, `snap["nodes"][str(n)]["last_seen"]`. It writes `st.extras["blinded"]` (bool, via `st.extras.setdefault`; B1.4 adds `extras`). Config: `cfg = ctx.config("tamper")` with defaults `silent_s 2.0`, `rate_drop_ratio 0.2`, `rssi_drop_db 15`, `shield_s 2.0`, `restore_s 5.0` (the last two are new keys; use `cfg.get(key, default)`).
Logic each tick:
- If `snap["mode"] == "sim"`: do nothing.
- `silent_nodes` = ids `n` where `last_seen is not None and now - last_seen > silent_s`. A node never seen is not silent.
- For each silent node: `ctx.cooldown(f"node_offline:{n}", 30.0)` true -> `ctx.alert("alert.node_offline", severity="medium", title=f"Node N{n} offline", explanation=f"Node N{n} stopped sending data: someone may have unplugged or jammed the sensor. Losing visibility is treated as an intrusion signal.", response="alert only", csf=["DE.CM-02", "PR.IR"], data={"node": n, "silent_s": round(now - last_seen, 1)})`.
- If `len(silent_nodes) >= 2` or (`silent_nodes` and `snap["armed"]`): `ctx.cooldown("blinded_silent", 30.0)` true -> `ctx.alert("alert.sensing_blinded", severity="high", title="Sensing blinded: nodes silent", explanation="Several sensor nodes went silent at once (or the room is armed): the room can no longer be watched. Losing visibility is treated as an intrusion signal.", response="alert only", csf=["DE.CM-02", "PR.IR"], data={"reason": "silent", "nodes": silent_nodes}, related=[ids of node_offline events returned by ctx.alert this tick])`; set `st.extras["blinded"] = True`.
- Keep `self._alerting` (set of node ids currently silent or shielded) for A4.2.

`backend/tests/fakes_a.py` (used by A4.x tests):
```python
class FakeState:   # .extras: dict; .snapshot() -> dict (returns the dict given to the constructor, mutable via .snap)
    def __init__(self, snap: dict): ...
class FakeCtx:     # .t float; now(); emit(...), alert(...) append to .events and return {"id": "e_<n>", "type": ..., ...all kwargs..., "data": data or {}}; cooldown(key, seconds) -> True if allowed (remembers key until t+seconds); config(name) -> dict given at construction; .events list
def make_snapshot(now: float, *, last_seen: dict[int, float | None] | None = None, armed: bool = False, mode: str = "live",
                  sensing: str = "ok", rate: float = 50.0, rssi: float = -45.0) -> dict
#   nodes "0".."3" with last_seen default now-0.2; links = the 6 ids with rate_hz=rate, rssi=rssi, z 0, active False;
#   calibration {"empty_at": now-100, "zones": [], "baseline": {link: {"rate_hz": 50.0, "rssi": -45.0}}, "templates": {}}
```

### Steps
1. Write `fakes_a.py`, then `tamper.py`.
2. Tests (`test_tamper_silent.py`), `ctx = FakeCtx(config={"tamper": {"silent_s": 2.0}})`, set `ctx.t = now` before each `on_tick(now, st, ctx)`:
   - (a) all nodes seen 0.2 s ago: no events, `st.extras.get("blinded")` falsy.
   - (b) `last_seen[2] = now - 3.0`: exactly one event, type `alert.node_offline`, severity `medium`, `data["node"] == 2`, `csf == ["DE.CM-02", "PR.IR"]`, `response == "alert only"`; no `alert.sensing_blinded`.
   - (c) `last_seen[1] = last_seen[2] = now - 3.0`: two `alert.node_offline` and one `alert.sensing_blinded` (severity `high`, `data["reason"] == "silent"`, `data["nodes"] == [1, 2]`, `related` has 2 ids); `st.extras["blinded"] is True`.
   - (d) armed, one silent node: `alert.node_offline` plus `alert.sensing_blinded`.
   - (e) calling `on_tick` again 1 s later: no new alerts (cooldown); 31 s later: alert again.
   - (f) `last_seen[3] = None`: no alert. (g) `mode="sim"`: no alert.

### Acceptance criteria (all must pass)
- [ ] `pytest backend/tests/test_tamper_silent.py -q` passes (cases a to g).
- [ ] `python -c "from bvl.rules.tamper import TamperRule"` works from `backend/` on Linux.
- [ ] `pytest` passes.
- [ ] (HUMAN, C2 checkpoint, with B's engine and A2.2 live) Unplug the USB cable of one board: within about 3 s the dashboard timeline shows `alert.node_offline`; with two cables unplugged, `alert.sensing_blinded`.

### How to test without hardware
`FakeState`/`FakeCtx` as above.

### HUMAN steps (if any)
The unplug test above. Observe: the node turns red on the floor map and the alert appears.

### Out of scope
Shielded detection and restore (A4.2), foil measurement (A4.3). Making `st.snapshot()["sensing"]` read `blinded`: B1.4 does it from `st.extras["blinded"]` (contract §14).

### Gotchas
Silent means no line at all from the node, which the engine records as `last_seen` (A3.6a) on every record, `HB` included: the node is only silent when really unplugged or dead. The thresholds live in `config/rules.yaml` `tamper` (B owns the file, each rule owner edits own block; this card adds no keys).

### If blocked
B1.5 not merged: use the fallback `Rule` class.

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A4.1`, branch `<issue#>-A4.1-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A4.2 · Tamper rule part 2: shielded blinding + restored
**Role:** A (Sensing) · **Priority:** must · **Size:** M · **Milestone:** C3 · **Hardware:** no
**Depends on:** A4.1 · **Blocks:** A4.3
**Covers (old IDs):** design section A-4 (shielded and restored rows)
**Read first:** role A §A-4 (table); contract §15 `tamper` block, §11.2

### Goal
`TamperRule` also detects the foil case (all links of a node collapse in rate or RSSI) and announces when sensing is back to normal.

### Files
- Modify: `backend/bvl/rules/tamper.py`
- Create: `backend/tests/test_tamper_shield.py`
- Do NOT touch: `fakes_a.py` except to add helpers if needed

### Interface (exact)
Inputs (from `st.snapshot()`): `snap["links"][lid]["rate_hz"]`, `["rssi"]` and `snap["calibration"]["baseline"][lid]["rate_hz"]`, `["rssi"]`. Skip shield detection when `snap["sensing"] in ("uncalibrated", "calibrating")` or the baseline is empty.
- Link `lid` is **bad** when `rate_hz < rate_drop_ratio * base_rate` (base_rate not None and > 0) **or** (`rssi` is not None and `base_rssi` is not None and `rssi < base_rssi - rssi_drop_db`).
- Node `n` is **shielded** when it is not silent (A4.1) and all three links touching it (ids containing `n`, e.g. node 2: `1-2`, `2-3`, `0-2`) are bad continuously for `shield_s` (2.0 s). Track `self._bad_since[n]` (set when first bad, cleared when any of the three is good).
- When a node becomes shielded and `ctx.cooldown(f"shield:{n}", 30.0)`: `ctx.alert("alert.sensing_blinded", severity="high", title=f"Sensing blinded: node N{n} shielded", explanation=f"Node N{n} stopped hearing its neighbours: someone may be covering or jamming the sensor. Losing visibility is treated as an intrusion signal.", response="alert only", csf=["DE.CM-02", "PR.IR"], data={"reason": "shielded", "node": n, "links": [three link ids]})`; `st.extras["blinded"] = True`; add `n` to `self._alerting`.
- Restore: while `self._alerting` is not empty, if no node is silent and no node is shielded/bad for `restore_s` (5.0 s) continuously (`self._ok_since`), emit `ctx.emit("system.sensing_restored", severity="info", layer="system", title="Sensing restored: all nodes back", data={"nodes": sorted(self._alerting), "suggestion": "recalibrate_empty"})`, clear `self._alerting`, set `st.extras["blinded"] = False`. Any bad or silent node resets `_ok_since`.
- `system.sensing_restored` is in the contract §11.2 catalogue (`{nodes, suggestion}`, severity info).
- Silent nodes from A4.1 also join `_alerting`.

### Steps
1. Extend `on_tick`.
2. Tests (`test_tamper_shield.py`), baseline 50 Hz / -45 dBm, `FakeCtx.config` `{"tamper": {"silent_s": 2.0, "rate_drop_ratio": 0.2, "rssi_drop_db": 15}}`:
   - (a) node 2's three links `rate_hz=5`: no alert at t=100.0 and t=101.9; one `alert.sensing_blinded` (`reason "shielded"`, `data["node"] == 2`, `data["links"] == ["1-2", "2-3", "0-2"]` in any order, severity `high`) at t=102.0 (steps of 0.1 s); `st.extras["blinded"] is True`.
   - (b) same with `rate_hz=50` but `rssi=-62` (drop 17 dB): alert; with `rssi=-55` (drop 10): no alert.
   - (c) only 2 of 3 links bad: no alert. (d) bad for 1.5 s then good: no alert and timer reset.
   - (e) restore: after (a), set links back to normal at t=110.0: no `system.sensing_restored` at t=114.9; one at t=115.0 (`data["nodes"] == [2]`, `severity "info"`, `layer "system"`); `st.extras["blinded"] is False`.
   - (f) after (a), links return at 110.0 but go bad again at 112.0: restore timer restarts (no restored event at 115.0; one at 117.0 if good from 112.1...: compute and assert with the times you choose).
   - (g) silent case from A4.1 followed by `last_seen` fresh for 5 s -> `system.sensing_restored`.
   - (h) `snap["sensing"] == "uncalibrated"`: no shielded alert.

### Acceptance criteria (all must pass)
- [ ] `pytest backend/tests/test_tamper_shield.py backend/tests/test_tamper_silent.py -q` passes.
- [ ] `pytest` passes.

### How to test without hardware
Fake snapshots.

### HUMAN steps (if any)
none (the real foil test is A4.3).

### Out of scope
Measuring the real dB drop and tuning `rssi_drop_db` (A4.3).

### Gotchas
A wrapped node still prints `HB` lines (so `last_seen` stays fresh): that is why it shows up as shielded, not silent. Time comes from `now`/`ctx.now()`, never `time.time()`.

### If blocked
none

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A4.2`, branch `<issue#>-A4.2-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A4.3 · Foil test: measure dB, set threshold, time 5 tries
**Role:** A (Sensing) · **Priority:** must · **Size:** M · **Milestone:** C3 · **Hardware:** yes
**Depends on:** A4.2, A1.10 · **Blocks:** A7.3
**Covers (old IDs):** A-4 "Test it with real foil", contract §23 (time to detect blinding)
**Read first:** role A §A-4 (last paragraph); contract §2 scenario 5, §23

### Goal
Real numbers: how many dB and how much packet rate a foil-wrapped node loses, the tamper threshold set from them, and five stopwatch times from foil to alert.

### Files
- Modify: `docs/hardware.md` (section `## Foil measurements`), `config/rules.yaml` (**only** the `tamper:` line/block; B owns the file)
- Do NOT touch: code

### Interface (exact)
`## Foil measurements` table columns: `Try | Node | Wrap | RSSI before (dBm) | RSSI after (dBm) | Drop (dB) | Rate before (Hz) | Rate after (Hz) | Seconds foil to alert | Alert type`. Five rows (Try 1..5) plus a summary line: `Median seconds: <x>, max: <y>, min drop: <z> dB, rssi_drop_db set to: <v>`.
Threshold rule: `rssi_drop_db = floor(0.7 * min(drop over the 5 tries))`, but never below 6 and never above 15; if rate collapses below `rate_drop_ratio` in every try, keep `rssi_drop_db: 15` and write why. Example: min drop 22 dB -> `floor(15.4) = 15`.

### Steps
1. (HUMAN) 4 nodes live (A1.10 PASS), backend running, calibration done, `sensing.html` open (A5.1).
2. (HUMAN) Note RSSI and rate of the three links of node N2 from `sensing.html` (before).
3. (HUMAN) Wrap node N2 **fully** in aluminium foil (several layers, board, antenna and cable stub), power left on. Start the stopwatch at the moment the foil closes, stop when the red `alert.sensing_blinded` card appears. Note RSSI/rate after.
4. (HUMAN) Unwrap, wait for `system.sensing_restored` (about 5 s), repeat to 5 tries. Try one partially wrapped try too and write the result in the Wrap column.
5. (Agent) Fill the table and summary into `docs/hardware.md`; edit `config/rules.yaml` `tamper:` `rssi_drop_db` per the rule above (keep `silent_s`, `rate_drop_ratio`).
6. (HUMAN) Re-run 2 tries with the new value to confirm it still fires.

### Acceptance criteria (all must pass)
- [ ] `docs/hardware.md` has the table with 5 filled rows and the summary line.
- [ ] (HUMAN) 5 of 5 tries (fully wrapped) produce `alert.sensing_blinded` with `reason: "shielded"`; target: within about 3 s (record the real median).
- [ ] `python -c "import yaml;print(yaml.safe_load(open('config/rules.yaml'))['tamper'])"` shows the new `rssi_drop_db` and still has `silent_s` and `rate_drop_ratio`.
- [ ] `pytest` passes.

### How to test without hardware
Needs hardware.

### HUMAN steps (if any)
Steps 1 to 4 and 6. Observe: the node turns red, alert card with explanation, then "sensing restored".

### Out of scope
Rule code (A4.1, A4.2).

### Gotchas
A partly wrapped node may still get through: wrap fully for the demo. If an alert fires as `silent` instead of `shielded`, the foil also blocked the node's USB serial: check the cable. Report honestly if a try failed.

### If blocked
Foil does not attenuate enough: put the node in a metal tin; if still nothing, rely on unplug (scenario 5 allows it).

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A4.3`, branch `<issue#>-A4.3-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A3.3a · Zone classifier (`zones.py`) with geometry templates
**Role:** A (Sensing) · **Priority:** must · **Size:** M · **Milestone:** C3 · **Hardware:** no
**Depends on:** A3.2a · **Blocks:** A3.3b, A3.5, A3.6b
**Covers (old IDs):** A3.3 (classifier, geometry templates, gate, smoothing)
**Read first:** role A §A-3.3; contract §9 (zones), §15 (`sensing.zone_*`)

### Goal
Classify the 6 link z-scores into one of four zones using cosine similarity with geometry-derived templates, with an activity gate and 0.5 s smoothing.

### Files
- Create: `backend/bvl/sensing/zones.py`, `backend/tests/test_zones.py`
- Do NOT touch: anything else

### Interface (exact)
```python
ZONES = ["door", "desk", "workbench", "rack"]
ZONE_SIDE = {"door": "0-3", "desk": "0-1", "workbench": "1-2", "rack": "2-3"}   # side link adjacent to each zone (contract §9)
DIAGONALS = ["0-2", "1-3"]
def geometry_templates(links: list[str]) -> dict[str, np.ndarray]
#   per zone a float vector in `links` order: own side 1.0, both diagonals 0.6, the other three sides 0.1 (not normalised)
def features(z: dict[str, float | None], links: list[str]) -> np.ndarray     # clip to [0, 20], None -> 0, `links` order
@dataclass
class ZoneResult: label: str | None; similarity: float; scores: dict[str, float]; confirmed: str | None
#   label: a zone id, "uncertain", or None (no motion)
class ZoneClassifier:
    def __init__(self, links: list[str], *, gate_sum: float = 8.0, min_similarity: float = 0.7, hold_s: float = 0.5): ...
    templates: dict[str, np.ndarray]                 # starts as geometry_templates(links)
    def set_template(self, zone: str, vec) -> None  # stores a copy (A3.3b)
    def classify(self, f: np.ndarray) -> ZoneResult  # no smoothing: confirmed is None here
    def update(self, z: dict[str, float | None], now: float) -> ZoneResult   # classify + smoothing
```
Config keys: `zone_gate_sum` (8.0), `zone_min_similarity` (0.7), `zone_hold_s` (0.5).
`classify`: if `f[f > 0].sum() < gate_sum` -> `label None`, `similarity 0.0`, all scores 0.0. Else `scores[zone] = cos(f, template)`; best zone with `similarity = best`; `label = best_zone if best >= min_similarity else "uncertain"`.
`update` smoothing: `candidate = label if label in ZONES else None`. Keep `self.confirmed`, `self._cand`, `self._cand_since`. If `candidate == self.confirmed`: clear the pending candidate. Else if `candidate != self._cand`: `_cand = candidate; _cand_since = now`. When `now - _cand_since >= hold_s - 1e-9`: `confirmed = candidate`. Return the result with `confirmed` filled.

### Steps
1. Implement.
2. Tests (link order `["0-1","1-2","2-3","0-3","0-2","1-3"]`):
   - geometry: `templates["desk"] == [1.0, 0.1, 0.1, 0.1, 0.6, 0.6]`; `templates["door"] == [0.1, 0.1, 0.1, 1.0, 0.6, 0.6]`; `workbench == [0.1, 1.0, 0.1, 0.1, 0.6, 0.6]`; `rack == [0.1, 0.1, 1.0, 0.1, 0.6, 0.6]`.
   - `z = {"0-1": 20, "0-2": 20, "1-3": 20}` (others 0) -> label `desk`, similarity within 0.01 of 0.960; same with `"0-1": 10, "0-2": 6, "1-3": 6` -> `desk`, similarity 0.992 +- 0.005.
   - `z = {"0-3": 20, "0-2": 20, "1-3": 20}` -> `door`; workbench pattern -> `workbench`; rack pattern -> `rack`.
   - gate: `z = {"1-3": 3}` (sum 3 < 8) -> `label None`.
   - uncertain: `z = {"1-2": 5, "0-3": 5}` (sum 10 >= 8): both sides, no diagonals -> similarity 0.588 +- 0.01 < 0.7 -> `label == "uncertain"`.
   - clipping: z of 100 behaves like 20; negative z counts 0; `None` counts 0.
   - smoothing (steps 0.1 s): desk pattern from t=0.0: `confirmed` None at 0.0 to 0.4, `"desk"` at 0.5; a 0.3 s blip of door pattern in between does not change `confirmed`; after the pattern stops (z all 0) `confirmed` becomes None 0.5 s later.
   - `set_template("desk", [0,0,0,0,1,1])` changes the next classification (a diagonal-only pattern now yields `desk`).

### Acceptance criteria (all must pass)
- [ ] `pytest backend/tests/test_zones.py -q` passes with all cases.
- [ ] `pytest` passes.

### How to test without hardware
Pure vectors.

### HUMAN steps (if any)
none

### Out of scope
Learning templates (A3.3b), occupancy (A3.5), engine wiring (A3.6b), scikit-learn (A3.3c).

### Gotchas
The numbers in the tests were derived by hand (cosine of the clipped vector with the unnormalised template); fix a test number if it is off in the third decimal, not the algorithm. Zones are named by the contract: `door`, `desk`, `workbench`, `rack`.

### If blocked
Real data too noisy for 4 zones: link-level fallback (role A "When you are blocked"): map the strongest side link to its zone directly. Not part of this card.

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A3.3a`, branch `<issue#>-A3.3a-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A3.3b · Zone calibration (learned templates)
**Role:** A (Sensing) · **Priority:** must · **Size:** M · **Milestone:** C3 · **Hardware:** no
**Depends on:** A3.3a, A3.6a · **Blocks:** A3.6b
**Covers (old IDs):** A3.3 (learned templates / `calibrate_zone`)
**Read first:** role A §A-3.3 (learned templates); contract §12.1 (`calibrate_zone`), §11.2 (`sensing.calibrated`)

### Goal
`calibrate_zone(zone, seconds)` collects feature vectors while a person walks in a zone for 20 s and stores the mean normalised vector as that zone's template.

### Files
- Modify: `backend/bvl/sensing/zones.py` (add `ZoneCalibrator`), `backend/bvl/sensing/engine.py`
- Create: `backend/tests/test_zone_calibration.py`
- Do NOT touch: other cards' modules

### Interface (exact)
```python
class ZoneCalibrator:
    def __init__(self, zone: str, seconds: float, *, gate_sum: float = 8.0, min_samples: int = 20): ...
    def start(self, now: float) -> None
    def add(self, now: float, f: np.ndarray) -> None     # ignores vectors whose positive sum < gate_sum
    def is_done(self, now: float) -> bool
    def finish(self) -> list[float]                      # unit-length mean of the unit-normalised vectors; raises CalibrationError("not enough motion") if fewer than min_samples samples
# SensingEngine additions
def begin_calibrate_zone(self, zone: str, seconds: int) -> None     # zone must be in ZONES else ValueError
async def calibrate_zone(self, zone: str, seconds: int) -> dict     # returns {"kind": "zone", "zone": zone, "seconds": seconds}
```
Engine rules: needs an empty calibration first (else `CalibrationError("calibrate empty room first")`); while running `state_fragment()["sensing"] == "calibrating"`; each tick feeds `features(z, links)` to the calibrator; at the end: `store.set_zone_template`, `store.save()`, `classifier.set_template(zone, vec)`, `emit({"type": "sensing.calibrated", "layer": "physical", "severity": "info", "source": "sensing", "title": f"Zone {zone} calibrated", "zone": zone, "data": {"kind": "zone", "zone": zone, "seconds": seconds}})`, and `state_fragment()["calibration"]["zones"]` lists the calibrated zone ids, `["templates"][zone]` the 6 floats. Templates are loaded from the JSON file at start (constructor `load_calibration` calls `classifier.set_template` for each saved zone).

### Steps
1. Implement `ZoneCalibrator` and the engine methods.
2. Tests: (a) unit: 100 vectors `[20,0,0,0,20,20]` + 50 gated ones -> template within 0.01 of `[0.577,0,0,0,0.577,0.577]`, unit length; fewer than 20 usable -> `CalibrationError`; (b) engine (async, 10 s empty calibration as in A3.6a tests then `calibrate_zone("desk", 10)` while `drive` plays `Segment(0, 12, "desk")`): result dict, `calibration.zones == ["desk"]`, `cosine(templates["desk"], [1,0,0,0,1,1]) > 0.99`, event `sensing.calibrated` with `data == {"kind": "zone", "zone": "desk", "seconds": 10}`; (c) a new engine on the same file has the template loaded; (d) calling before empty calibration raises `CalibrationError`; (e) wrong zone name raises `ValueError`.

### Acceptance criteria (all must pass)
- [ ] `pytest backend/tests/test_zone_calibration.py -q` passes (a to e).
- [ ] `pytest` passes.

### How to test without hardware
Synthetic `desk` pattern.

### HUMAN steps (if any)
Real use: person walks inside the zone for 20 s via the wizard (A5.2); done in A6.3/A7.3 sessions.

### Out of scope
Using the template in the live loop (A3.6b already uses `classifier.templates`).

### Gotchas
Contract says 20 s (`POST /api/control/calibrate_zone {zone, seconds: 20}`). Learned templates override geometry templates for that zone only.

### If blocked
none

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A3.3b`, branch `<issue#>-A3.3b-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A3.4 · Door state machine (`door.py`)
**Role:** A (Sensing) · **Priority:** must · **Size:** L · **Milestone:** C3 · **Hardware:** no
**Depends on:** A3.2a · **Blocks:** A3.5, A3.6b
**Covers (old IDs):** A3.4
**Read first:** role A §A-3.4; `config/room.yaml` `door` block (A0.5)

### Goal
A state machine over the six link active-flags that emits IN and OUT door crossings with a confidence, a tailgate (second IN) rule and a `long_crossing` flag.

### Files
- Create: `backend/bvl/sensing/door.py`, `backend/tests/test_door.py`
- Do NOT touch: anything else

### Interface (exact)
```python
@dataclass(frozen=True)
class DoorCross: direction: str; confidence: float; long_crossing: bool; t: float     # direction "in" | "out"
class DoorStateMachine:
    def __init__(self, links: list[str], *, door_link: str = "0-3", outside_to_inside_s: float = 3.0,
                 inside_to_quiet_s: float = 4.0, inside_memory_s: float = 4.0, refractory_s: float = 2.0,
                 tailgate_window_s: float = 8.0, long_crossing_s: float = 2.5, off_s: float = 1.5,
                 pending_max_s: float = 4.0): ...
    def update(self, active: dict[str, bool], now: float) -> list[DoorCross]    # call every tick (0.1 s)
```
Config keys (room.yaml `door`): `link`, `outside_to_inside_s`, `inside_to_quiet_s`, `inside_memory_s`, `refractory_s`, `tailgate_window_s`, `long_crossing_s`; `off_s` = `sensing.z_off_s`; `pending_max_s` is a constant 4.0.
Definitions per tick: `door = active[door_link]`; `others = any(active[l] for l != door_link)`; `outside = door and not others`; `quiet = not door and not others`.
State and rules (remember previous tick values `prev_door`, `prev_others`):
1. **Door activity timing:** on door rising edge `door_on_t = now`; on falling edge `door_off_t = now`, `last_door_dur = max(0, (now - off_s) - door_on_t)` (length of real activity without the hysteresis tail).
2. **Outside tracking:** while `outside`: `outside_start` (set once), `last_outside = now`. When `outside` ends, `last_outside_dur = last_outside - outside_start`, `outside_start = None`.
3. `last_inside = now` on every tick where `others`.
4. **IN (first):** on `others` rising edge, if `now >= refractory_until`, `pending_in is None`, `last_outside is not None` and `now - last_outside <= outside_to_inside_s`: create `pending_in = {t: now, outside_dur: last_outside_dur, gap: now - last_outside}`; set `last_outside = None`.
5. **IN confirm:** with a pending IN: if `not door` -> emit IN with `long_crossing = last_door_dur > long_crossing_s`; elif `now - pending_in.t >= pending_max_s` -> emit IN with `long_crossing = True`. On emit: `pending_in = None`, `out_candidate = None`, `tail_until = now + tailgate_window_s`, `tail_quiet = False`.
   Confidence IN = `clip(0.4 + 0.3*min(1, outside_dur/1.0) + 0.3*(1 - gap/outside_to_inside_s), 0, 1)`.
6. **Tailgate (second IN):** if `tail_until` is set: while `not door` set `tail_quiet = True`; on door rising edge with `tail_quiet`, `now <= tail_until` and no pending IN: emit IN with `confidence 0.5`, `long_crossing False`; `tail_until = now + tailgate_window_s`, `tail_quiet = False`, `out_candidate = None`. `tail_until` is cleared after an OUT.
7. **OUT:** on door rising edge (and no IN emitted this tick), if `now - last_inside <= inside_memory_s` and `now >= refractory_until`: `out_candidate = now`, `out_age = now - last_inside`. While a candidate exists: if `quiet` and `now - out_candidate <= inside_to_quiet_s` -> emit OUT (confidence `clip(0.4 + 0.3*(1 - dt/inside_to_quiet_s) + 0.3*(1 - out_age/inside_memory_s), 0, 1)` with `dt = now - out_candidate`, `long_crossing False`), `refractory_until = now + refractory_s`, `out_candidate = None`, `tail_until = None`, `pending_in = None`; elif `now - out_candidate > inside_to_quiet_s` -> `out_candidate = None`.
8. Events are returned in the list; at most one per kind per tick.

### Steps
1. Implement. All time comparisons with a `1e-9` tolerance.
2. Tests: build a helper `run(seq)` where `seq` is a list of `(t, door, others)` at 0.1 s steps (`others` means `{"0-2": True, "1-3": True}`), the other links False. Cases:
   - (a) IN: door only True t 1.0..1.8; door and others True t 1.9..2.4; door False and others True from 2.5 to 6.0 -> exactly one IN, emitted at t=2.5, `long_crossing False`, `0.4 <= confidence <= 1`.
   - (b) outside only: door True 1.0..2.0 then everything False -> no events.
   - (c) OUT: others True 0.0..2.4; door True 2.0..3.5; all False from 3.6 -> one OUT at 3.6.
   - (d) OUT timeout: as (c) but door stays True until 7.0 -> no OUT.
   - (e) refractory: after (c), door True 3.7..4.5 then others True from 4.6 (inside the 2 s refractory) -> no IN before 5.6; the same pattern shifted to start after 5.7 gives an IN.
   - (f) tailgate: (a) then door False 2.5..3.9, door True again from 4.0 (others still True) -> second IN at 4.0, confidence 0.5.
   - (g) merge: door True 1.0..6.0 continuous (others rising at 1.5 and staying True) -> one IN at t=5.5 (pending age 4.0), `long_crossing True`.
   - (h) long crossing from duration: door True 1.0..5.0 with others True from 1.5; door False from 5.1 -> IN at 5.1 with `long_crossing True` (`last_door_dur = (5.1-1.5)-1.0 = 2.6 > 2.5`).
   - (i) door and others rise on the same tick with no earlier outside signature -> no IN (and no OUT as `last_inside` is old).

### Acceptance criteria (all must pass)
- [ ] `pytest backend/tests/test_door.py -q` passes (cases a to i).
- [ ] `pytest` passes.

### How to test without hardware
Direct boolean sequences, no synth needed (synth integration is A3.6b).

### HUMAN steps (if any)
none (live tuning with real crossings is A6.3/A7.3).

### Out of scope
Occupancy counting (A3.5), events/emit (A3.6b), choosing thresholds from real data (A7.3).

### Gotchas
Known limit (say it in the pitch): a person standing still in the door area and then everything going quiet can look like OUT; `occupancy` never goes below 0 (enforced in A3.5). Role file says 3 s for "everything quiet" after the door: the card uses `inside_to_quiet_s = 4.0` because the 1.5 s hysteresis delay eats into the time (documented in `room.yaml`). The IN event is emitted when the door link goes quiet (or after 4 s) so that `long_crossing` is known, not at the first sign of motion.

### If blocked
Door direction unreliable in real data: keep occupancy from IN only + operator reset button (role A "When you are blocked"); do not change this card.

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A3.4`, branch `<issue#>-A3.4-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A3.5 · Occupancy + presumed (`occupancy.py`)
**Role:** A (Sensing) · **Priority:** must · **Size:** M · **Milestone:** C3 · **Hardware:** no
**Depends on:** A3.3a, A3.4 · **Blocks:** A3.6b
**Covers (old IDs):** A3.5
**Read first:** role A §A-3.5; contract §11.2 (`zone.enter`, `zone.exit`), §14 (`zones`, `occupancy`)

### Goal
Door-count occupancy and per-zone `occupied` / `presumed` flags, producing `zone.enter` and `zone.exit` as event tuples.

### Files
- Create: `backend/bvl/sensing/occupancy.py`, `backend/tests/test_occupancy.py`
- Do NOT touch: anything else

### Interface (exact)
```python
@dataclass(frozen=True)
class ZoneEvent: type: str; zone: str; data: dict           # type "zone.enter" | "zone.exit"
class OccupancyTracker:
    def __init__(self, zones: list[str], *, presume_hold_s: float = 120.0): ...
    count: int
    def on_cross(self, direction: str, now: float) -> list[ZoneEvent]      # "in": +1; "out": -1 but never below 0
    def reset(self, now: float) -> list[ZoneEvent]                          # operator reset: count = 0
    def update(self, confirmed: str | None, scores: dict[str, float], now: float) -> list[ZoneEvent]
    def zone_states(self, now: float) -> dict[str, dict]     # {zone: {"occupied": bool, "presumed": bool, "last_motion": float | None, "score": float}}
    def body_in(self, zone: str, now: float) -> bool         # occupied or presumed
```
Rules:
- `occupied[z]` = `confirmed == z` at the last `update`. `last_motion[z] = now` while occupied. `last_zone` = the last zone that was occupied.
- `presumed[z]` = (`z == last_zone`) and not occupied and `count > 0` and `now - last_motion[z] <= presume_hold_s`. Cleared when another zone becomes occupied (that changes `last_zone`) or `count` reaches 0 (`on_cross` out or `reset`).
- A zone is **present** while occupied or presumed. Present false->true (only possible through occupied) emits `ZoneEvent("zone.enter", z, {"confidence": round(scores.get(z, 0.0), 2)})`. Present true->false emits `ZoneEvent("zone.exit", z, {"duration_s": round(now - enter_time, 1)})`. Checked at the end of `update`, `on_cross`, `reset`.
- `score` in `zone_states` = last `scores[z]` given to `update` (0.0 if none).

### Steps
1. Implement.
2. Tests (use `zones = ["door","desk","workbench","rack"]`, `scores = {"desk": 0.9}` etc.):
   - (a) `on_cross("in", 0)` -> `count 1`; `on_cross("out", 1)` twice -> `count 0` (never negative).
   - (b) count 1; `update("desk", ...)` at t=10 -> one `zone.enter` desk (`confidence 0.9`), `zone_states(10)["desk"]["occupied"]` True.
   - (c) occupied updates at t=10.0, 10.1, ..., 15.0 (so `last_motion` = 15.0), then `update(None, ...)` at t=15.1: `occupied False`, `presumed True`, no event, `body_in("desk", 15.1)` True.
   - (d) after (c): `update(None)` at t=134.9 and 135.0 gives no event (still presumed); at t=135.1 (`now - last_motion = 120.1 > 120`) exactly one `zone.exit` desk with `duration_s == 125.1`.
   - (e) after (c), `update("workbench")` at t=20: `zone.exit` desk (`duration_s 10.0`) and `zone.enter` workbench; desk presumed False.
   - (f) after (c), `on_cross("out", 30)`: count 0, `zone.exit` desk emitted, presumed False.
   - (g) count 0 and `update("desk")`: `zone.enter` still emitted (occupied, because the classifier says so) but when motion ends `presumed` is False and `zone.exit` follows at once.
   - (h) `reset(now)` with a presumed zone -> exit event, `count 0`.
   - (i) `last_motion` is `None` for a zone never occupied.

### Acceptance criteria (all must pass)
- [ ] `pytest backend/tests/test_occupancy.py -q` passes (a to i).
- [ ] `pytest` passes.

### How to test without hardware
Direct calls.

### HUMAN steps (if any)
none

### Out of scope
Emitting real events (A3.6b); `st.body_in()` itself (B implements it on `RoomState` from `zones[z].occupied OR presumed`).

### Gotchas
"Presumed" is how a person sitting still at the desk keeps counting as a body (contract §14). `POST /api/control/reset_count` must reach `reset_count()` (A3.6b).

### If blocked
none

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A3.5`, branch `<issue#>-A3.5-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A3.6b · `SensingEngine` full: zones, door, occupancy, events
**Role:** A (Sensing) · **Priority:** must · **Size:** L · **Milestone:** C3 · **Hardware:** no
**Depends on:** A3.3b, A3.4, A3.5 · **Blocks:** A6.3, A7.2
**Covers (old IDs):** A3.6 (interface part 2)
**Read first:** role A §A-3.6; contract §11.2 physical events, §14

### Goal
The engine runs the classifier, door state machine and occupancy tracker every tick, emits `zone.enter`, `zone.exit` and `door.cross` events, and returns the full sensing state.

### Files
- Modify: `backend/bvl/sensing/engine.py`
- Create: `backend/tests/test_engine_full.py`
- Do NOT touch: other modules

### Interface (exact)
In `tick(now)`, only when `sensing == "ok"` (not calibrating, not uncalibrated):
1. `z_by_link` (None -> 0.0) and `active` from A3.6a; `res = classifier.update(z_by_link, now)`.
2. `crosses = door.update(active, now)`; for each: events from `occupancy.on_cross(c.direction, now)` and emit `door.cross`.
3. Events from `occupancy.update(res.confirmed, res.scores, now)`.
Emitted dicts (no `id`/`ts`):
- `{"type": "door.cross", "layer": "physical", "severity": "info", "source": "sensing", "title": "Door: person entered" | "Door: person left", "zone": "door", "data": {"direction": "in"|"out", "confidence": round(c, 2), "occupancy_after": int, "long_crossing": bool}}`
- `{"type": "zone.enter", ..., "title": f"Movement in {label} zone", "zone": z, "data": {"confidence": x}}` where `label = room_cfg["zones"][z]["label"]`; `zone.exit` with `data {"duration_s": x}`, title `f"{label} zone empty"`.
`state_fragment()`: `occupancy = occupancy.count`, `zones = occupancy.zone_states(now)` (keys exactly `occupied, presumed, last_motion, score`), the rest as A3.6a. `reset_count()` calls `occupancy.reset(last_tick_time)` and emits the resulting `zone.exit` events. Door settings come from `room_cfg["door"]` (keys of A0.5), classifier settings from `room_cfg["sensing"]` (`zone_gate_sum`, `zone_min_similarity`, `zone_hold_s`), `presume_hold_s` too.

### Steps
1. Wire the three objects into the engine; keep A3.6a tests green.
2. Tests (`test_engine_full.py`), fixture `calibrated_engine(tmp_path)` (10 s empty calibration with synth), then:
   - (a) scenario `in` (from `SCENARIOS`, shifted so it starts after calibration): events contain one `door.cross` with `direction "in"` and `occupancy_after == 1`, and a `zone.enter` with `zone "desk"`; the `door.cross` comes within 5 s of the `zone.enter` (the IN is confirmed late on purpose, see A3.4, so the order of the two is not asserted); `state_fragment()["occupancy"] == 1`; at the end of the run `zones["desk"]` has `occupied or presumed`.
   - (b) scenario `in_out`: `door.cross in` then later `door.cross out` with `occupancy_after == 0`; final occupancy 0; a `zone.exit` for desk exists.
   - (c) scenarios `zone_door`, `zone_desk`, `zone_workbench`, `zone_rack` (each on a freshly calibrated engine): the set of zones in `zone.enter` events equals `{zone}`, and `zones[zone]["occupied"]` is True 10 s after the start of the segment.
   - (d) scenario `tailgate_gap`: two `door.cross in` events, `occupancy_after` 1 then 2, both `long_crossing False`; the second comes 1 to 8 s after the first (wrap `emit` in the test to record the engine time of each event).
   - (e) scenario `tailgate_merge`: one `door.cross in` with `long_crossing True`.
   - (f) before calibration: a `zone_desk` run emits no `zone.*`/`door.*` events.
   - (g) `reset_count()` after (a) sets `occupancy 0` and emits `zone.exit` for desk.
   - (h) events never contain `id` or `ts` keys.

### Acceptance criteria (all must pass)
- [ ] `pytest backend/tests/test_engine_full.py backend/tests/test_engine_core.py -q` passes.
- [ ] `pytest` passes.
- [ ] (HUMAN, C3 checkpoint) With 4 live nodes and a real calibration: a person walking in the desk zone makes `zone.enter` desk appear on the timeline (first live trial; record what really happened in the PR).

### How to test without hardware
Synthetic scenarios (A2.7). The expected timing windows in (d) come from the hand-derived synth model; if a window needs widening after the first run, widen the test, not the thresholds, and say so in the PR.

### HUMAN steps (if any)
The live trial at C3. Observe: floor-map zones lighting, `door.cross` on entry.

### Out of scope
Rules that consume these events (C, D), recordings (A6.x).

### Gotchas
`confidence` is rounded to 2 decimals. Only one `door.cross` per direction per tick. The engine must stay silent in `calibrating` and `uncalibrated`.

### If blocked
Zones unreliable with real data: link-level fallback (role A "When you are blocked").

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A3.6b`, branch `<issue#>-A3.6b-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A6.1 · Raw recorder (`RawRecorder`, `tools/record_raw.py`)
**Role:** A (Sensing) · **Priority:** must · **Size:** M · **Milestone:** C3 · **Hardware:** partly
**Depends on:** A2.2 · **Blocks:** A2.5, A6.2, A7.1, A6.3
**Covers (old IDs):** A6.1
**Read first:** role A §A-6 (A6.1); contract §7 (`recordings/`)

### Goal
Every raw serial line can be saved as JSONL with its receive time, from a CLI or from the running backend, so scenarios can be replayed later.

### Files
- Create: `backend/bvl/ingest/recorder.py`, `tools/record_raw.py`, `backend/tests/test_raw_recorder.py`
- Modify: `backend/bvl/ingest/pipeline.py` (the `recorder` hook already declared in A2.6, plus the `record(action, scenario)` method used by B's `POST /api/control/record`)
- Do NOT touch: B's `core/recorder.py` (that records events, not raw lines)

### Interface (exact)
```python
class RawRecorder:
    def __init__(self, directory: str | Path = "recordings", clock=time.time, calibration_path: str | Path = "data/calibration.json"): ...
    def start(self, scenario: str) -> Path      # creates recordings/<scenario>-<HHMMSS>.jsonl ; scenario must match [a-z0-9_-]+ else ValueError
    def write(self, recv_ts: float, port: str, line: str) -> None   # no-op if not recording
    def stop(self) -> int                        # returns number of lines written
    is_recording: bool
```
File format, one JSON object per line: `{"t": 1765011234.512, "port": "COM5", "line": "CSI,1,0,..."}`. Every line is written, junk included. Flush at least once per second. On `start`, if `calibration_path` exists copy it to `<recording>.calibration.json` (sidecar). `tools/record_raw.py --scenario NAME [--seconds N] [--port COM5 ...] [--baud 921600] [--dir recordings]` uses `SerialSource` + `RawRecorder`, prints line counts every 5 s, stops on Ctrl+C or after `--seconds`, prints the file path. It inserts `backend` in `sys.path`. The backend's "Record" button (B2.6) goes through `POST /api/control/record {"action": "start", "scenario": "..."}` / `{"action": "stop"}` (contract §12.1, B1.7b), which calls `IngestPipeline.record(action, scenario) -> str | None` (returns the file path; `None` if nothing was recording). Add that method here: `start` creates a `RawRecorder`, sets `pipeline.recorder`; `stop` stops it and clears `pipeline.recorder`.

### Steps
1. Implement the recorder and the CLI; in `IngestPipeline.feed_line`, call `self.recorder.write(...)` first when `self.recorder` is not None and `origin == "live"` (replayed lines are not re-recorded).
2. Tests (`tmp_path`, fake clock `lambda: 12 * 3600 + 34 * 60 + 56` is not enough for `HHMMSS`: use `datetime` from the clock value): file name matches `^normal-\d{6}\.jsonl$`; writing 3 lines then `stop()` returns 3 and the file has 3 JSON lines with keys `t`, `port`, `line`; bad scenario name (`"A b"`) raises; `write` before `start` writes nothing; sidecar copied when a calibration file exists and absent otherwise; pipeline integration: with a recorder set, `feed_line` of a junk line is also recorded.

### Acceptance criteria (all must pass)
- [ ] `pytest backend/tests/test_raw_recorder.py -q` passes.
- [ ] `python tools/record_raw.py --help` exits 0.
- [ ] (HUMAN) `python tools/record_raw.py --scenario test --seconds 10` with a board plugged creates a file with > 100 lines.

### How to test without hardware
`tmp_path` + fake lines.

### HUMAN steps (if any)
The 10 s real recording above.

### Out of scope
Replay (A2.5, A6.2), labelling (A7.1).

### Gotchas
`recordings/` is **not in git** (contract §7: gitignored, shared via the team drive; raw lines can hold MAC addresses). Never `git add` a recording; the only committed recording is the CI fixture made in A6.3.

### If blocked
none

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A6.1`, branch `<issue#>-A6.1-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A2.5 · `ReplaySource`
**Role:** A (Sensing) · **Priority:** must · **Size:** S · **Milestone:** C3 · **Hardware:** no
**Depends on:** A6.1, A2.6 · **Blocks:** A6.4
**Covers (old IDs):** A2.5
**Read first:** role A §A-2 (A2.5); contract §12.1 (`/api/control/mode`)

### Goal
Feed a raw recording into the same pipeline at real speed (or any speed), used when B switches to `mode=replay`.

### Files
- Create: `backend/bvl/ingest/replay_source.py`, `backend/tests/test_replay_source.py`
- Do NOT touch: pipeline

### Interface (exact)
```python
class ReplaySource:
    def __init__(self, path: str | Path, on_line: Callable[[float, str, str], None], *, speed: float = 1.0,
                 loop: bool = False, clock=time.monotonic, sleep=asyncio.sleep, wall=time.time,
                 calibration_loader: Callable[[Path], object] | None = None): ...
    async def run(self) -> int          # plays the file, returns lines delivered
    def stop(self) -> None
    done: bool
```
`on_line(recv_ts, port, line)`: `recv_ts = wall()` at delivery time (backend time base; the recorded `t` only paces). Pacing: line `i` is due at `start + (t_i - t_0) / speed` on `clock`; `speed <= 0` means no waiting. If a sidecar `<file>.calibration.json` exists and `calibration_loader` is given, call it with the sidecar path before playing. Malformed JSON lines are skipped. B wires: `ReplaySource(path, pipeline.feed_replay_line, calibration_loader=engine.load_calibration)` (`feed_replay_line` is added in A6.4).

### Steps
1. Implement. 2. Tests with fake `clock`/`sleep` (sleep appends the requested delay and advances the fake clock): a 3-line file with `t` = 10.0, 10.5, 12.0 at `speed=1` requests sleeps totalling 2.0 (+- 0.01); at `speed=2` totalling 1.0; `speed=0` no sleep; `stop()` mid-way ends early; a bad line is skipped; `loop=True` replays twice when stopped after the second pass; calibration loader called once with the sidecar path.

### Acceptance criteria (all must pass)
- [ ] `pytest backend/tests/test_replay_source.py -q` passes.
- [ ] `pytest` passes.

### How to test without hardware
Fakes.

### HUMAN steps (if any)
none

### Out of scope
Flagging replay (A6.4), HTTP CLI (A6.2).

### Gotchas
Never use the recorded `t` as `recv_ts` (contract §16).

### If blocked
none

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A2.5`, branch `<issue#>-A2.5-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A6.2 · `tools/replay.py` CLI
**Role:** A (Sensing) · **Priority:** must · **Size:** M · **Milestone:** C3 · **Hardware:** no
**Depends on:** A6.1, B1.7 · **Blocks:** A6.4, A6.3
**Covers (old IDs):** A6.2
**Read first:** role A §A-6 (A6.2); contract §12.1 (`POST /api/ingest/lines`), §15 (`.env`)

### Goal
Replay a recording into a running backend over HTTP at real speed through the same data path as live.

### Files
- Create: `tools/replay.py`, `tools/tests/test_replay_cli.py`
- Do NOT touch: backend

### Interface (exact)
```
python tools/replay.py <file.jsonl> [--speed 1.0] [--url http://127.0.0.1:8000] [--batch-ms 200] [--token TOKEN] [--dry-run] [--install-calibration]
```
Functions: `load_recording(path) -> list[dict]`; `make_batches(records, speed, batch_ms) -> list[tuple[float, list[str]]]` (delay in seconds since start, lines; records within one `batch_ms` window share a batch); `post_batch(client, url, token, lines)` sends `POST <url>/api/ingest/lines` with JSON `{"lines": [...], "origin": "replay"}` and `Authorization: Bearer <token>`. Token order: `--token`, env `BVL_TOKEN`, `BVL_TOKEN=` line in `.env`. `--dry-run` prints batch count, duration, lines/s and posts nothing. `--install-calibration` copies the sidecar to `data/calibration.json` and prints `restart the backend to load it`. Exit code 1 on HTTP error. Uses `httpx`.

### Steps
1. Implement (inject `sleep` and `client` for tests). 2. Tests: `make_batches` on `t` = 0.0, 0.05, 0.3, 0.31 with `batch_ms=200` gives 2 batches with delays 0.0 and 0.3 (at `speed=2`: 0.0 and 0.15); `post_batch` with `httpx.MockTransport` sees the right path, header, `origin == "replay"` and lines; token resolution order; `--dry-run` posts nothing (mock transport asserts no request); a 500 response gives exit code 1.

### Acceptance criteria (all must pass)
- [ ] `pytest tools/tests/test_replay_cli.py -q` passes.
- [ ] `python tools/replay.py --help` exits 0.
- [ ] (HUMAN, after B1.7) Backend running, `python tools/replay.py recordings/<file>.jsonl --speed 1.0`: dashboard shows the REPLAY badge and the same zone/door events as the original run.

### How to test without hardware
`httpx.MockTransport`; fixture from `write_jsonl` (A2.7).

### HUMAN steps (if any)
The live replay above.

### Out of scope
The `mode=replay` file path (A2.5).

### Gotchas
Replays are checked against today's calibration (`data/calibration.json`): record and replay with the same calibration (use `--install-calibration` otherwise).

### If blocked
Backend route missing: use `--dry-run` and tell B.

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A6.2`, branch `<issue#>-A6.2-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A6.4 · Replay always flagged as REPLAY
**Role:** A (Sensing) · **Priority:** must · **Size:** S · **Milestone:** C3 · **Hardware:** no
**Depends on:** A2.6, A2.5, A6.2 · **Blocks:** none
**Covers (old IDs):** A6.4
**Read first:** role A §A-6 (A6.4); contract §14 (`sensing` = `replay`)

### Goal
While replayed lines flow, the room state says `sensing: "replay"`; a replay is never presented as live.

### Files
- Modify: `backend/bvl/ingest/pipeline.py`
- Create: `backend/tests/test_replay_flag.py`
- Do NOT touch: engine (uses `set_replay` from A3.6a)

### Interface (exact)
In `IngestPipeline.feed_line`: `origin == "replay"` calls `sensing.set_replay(True)` (via `getattr`, no error if missing); `origin == "live"` calls `sensing.set_replay(False)`. New method `feed_replay_line(self, recv_ts, port, line)` = `feed_line(recv_ts, port, line, origin="replay")` (used by A2.5's `on_line`). `feed_lines(..., origin="replay")` (from `POST /api/ingest/lines`) sets the flag too. Replay lines are not recorded again (A6.1).

### Steps
1. Implement. 2. Tests with `FakeSensing` recording `set_replay` calls plus a real `SensingEngine`: after one replay line `state_fragment()["sensing"] == "replay"`; after a live line it is `ok`/`uncalibrated` again; `feed_lines([...], origin="replay")` flags; `ReplaySource` end to end (small file, `speed=0`) leaves `"replay"`.

### Acceptance criteria (all must pass)
- [ ] `pytest backend/tests/test_replay_flag.py -q` passes.
- [ ] `pytest` passes.
- [ ] (HUMAN) Running A6.2 on a recording shows REPLAY in the dashboard top bar (B2.5).

### How to test without hardware
Fakes plus the real engine with synth.

### HUMAN steps (if any)
The dashboard check.

### Out of scope
The `system.mode` event (B).

### Gotchas
The flag stays `replay` after the file ends until a live line arrives: this errs on the safe side.

### If blocked
none

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A6.4`, branch `<issue#>-A6.4-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A1.9 · Integrate D's `bvl_badge` and `bvl_radiowatch`
**Role:** A (Sensing) · **Priority:** must (badge), should (radiowatch) · **Size:** M · **Milestone:** C3 · **Hardware:** yes
**Depends on:** A1.4, D1.2, D4.1a · **Blocks:** none
**Covers (old IDs):** A1.9
**Read first:** contract §10.4; role A §A-1 (A1.9); D's components `firmware/components/bvl_badge/`, `bvl_radiowatch/`

### Goal
Node 0 emits `BADGE` lines and `MGMTSUM` lines appear, without breaking probes or CSI.

### Files
- Modify: `firmware/main/main.c`, `firmware/main/CMakeLists.txt`, `firmware/sdkconfig.defaults` (only if needed)
- Do NOT touch: D's component sources

### Interface (exact)
- `main/CMakeLists.txt`: require `bvl_io bvl_csi` always, and `bvl_badge` / `bvl_radiowatch` **if their folders exist** (`if(EXISTS ${CMAKE_CURRENT_LIST_DIR}/../components/bvl_badge) ...`; do not use `CONFIG_*` in `REQUIRES`, config is not available at that stage).
- `main.c`: after `bvl_io_start(); bvl_csi_start();` add `#if CONFIG_BVL_ENABLE_BADGE` / `if (bvl_node_id() == 0) bvl_badge_start();` and `#if CONFIG_BVL_ENABLE_RADIOWATCH` `bvl_radiowatch_start();` (log an error line via `bvl_out_line` if it returns non-OK).

### Steps
1. Edit the files; set `CONFIG_BVL_ENABLE_BADGE=y` in node 0's build (`idf.py menuconfig` -> Body-vs-Logs, or a `sdkconfig.defaults.badge` file used with `idf.py -D SDKCONFIG_DEFAULTS="sdkconfig.defaults;sdkconfig.defaults.badge" reconfigure`).
2. `idf.py build` for both configs.
3. HUMAN: wire RC522 on node 0 (D1.1 pin table), flash, tap a card: a `BADGE,0,<ts>,<UID>` line appears. Then enable radiowatch on one node (then all, only if probes stay healthy): `MGMTSUM,<node>,...` every 5 s.
4. HUMAN coexistence test: with radiowatch on, run `python tools/serial_stats.py --seconds 30` (A1.10): all 12 directed links still >= 40/s and no CSI line has `src` -1 (the MAC filter holds). If probes break, run radiowatch on one node only and say so in the PR.

### Acceptance criteria (all must pass)
- [ ] `idf.py build` passes with `BVL_ENABLE_BADGE=y` and with `BVL_ENABLE_RADIOWATCH=y`.
- [ ] (HUMAN) `BADGE` lines from node 0 on tap; `MGMTSUM` lines every 5 s; `serial_stats.py` PASS with radiowatch enabled.

### How to test without hardware
Build only.

### HUMAN steps (if any)
Steps 3 and 4. Expected: `BADGE,0,123456,04A1B2C3` and `MGMTSUM,0,123456,0,0,0`.

### Out of scope
Component internals (D).

### Gotchas
Promiscuous mode alongside ESP-NOW + CSI: CSI may fire for every frame on the channel; the A1.4 MAC filter must still drop unknown MACs. Never edit D's folders.

### If blocked
Components not delivered yet: build with both disabled (default) and note it.

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A1.9`, branch `<issue#>-A1.9-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A1.6b · Round-robin transmit scheduling
**Role:** A (Sensing) · **Priority:** should · **Size:** M · **Milestone:** C3 · **Hardware:** yes
**Depends on:** A1.6a, A1.10 · **Blocks:** none
**Covers (old IDs):** A1.6 (round-robin part)
**Read first:** role A §A-1 (A1.6, probe payload)

### Goal
Optional slot-based transmit scheduling that reaches at least 40 packets/s on every directed link with 4 nodes, with automatic fallback to free-running.

### Files
- Modify: `firmware/components/bvl_csi/bvl_csi.c`, `firmware/main/Kconfig.projbuild` (add `BVL_SCHEDULE_ROUND_ROBIN`, bool, default n: **new name**)
- Do NOT touch: anything else

### Interface (exact)
When `CONFIG_BVL_SCHEDULE_ROUND_ROBIN=y`: node 0 sends one probe per cycle every `1000/RATE` ms with `flags.bit0 = 1` and `cycle++`. Node `k` (1..3) on receiving a sync probe (`flags & 1`, from node 0) sends its own probe `k * 5` ms later (slot_ms = 5), `cycle` copied. If no sync probe was heard for 100 ms, a node falls back to the A1.6a free-running schedule until the next sync. Probe struct unchanged (A1.3).

### Steps
1. Implement (timer via `esp_timer_start_once` in the receive path is fine; no printing in callbacks). 2. `idf.py build` both ways. 3. HUMAN: flash 4 nodes with the option on, run `python tools/serial_stats.py --seconds 30` and compare to free-running; unplug node 0 and check the others keep transmitting (fallback).

### Acceptance criteria (all must pass)
- [ ] `idf.py build` passes with the option on and off.
- [ ] (HUMAN) `serial_stats.py` PASS (>= 40 on all 12 directed links) with the option on; fallback verified.

### How to test without hardware
Build only.

### HUMAN steps (if any)
Step 3. Paste both result tables in `docs/hardware.md` `## Throughput`.

### Out of scope
Changing the serial protocol.

### Gotchas
Default stays free-running. Keep it only if the numbers are better; otherwise leave the option off and say so.

### If blocked
Drop this card (should).

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A1.6b`, branch `<issue#>-A1.6b-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A6.3 · Recordings of every scenario (HUMAN)
**Role:** A (Sensing) · **Priority:** must · **Size:** L · **Milestone:** SUN10 · **Hardware:** yes
**Depends on:** A6.1, A6.2, A3.6b · **Blocks:** none
**Covers (old IDs):** A6.3
**Read first:** contract §2, §20, §21; role A §A-6

### Goal
One good raw recording of every scenario (contract §2, 1 to 7) on Saturday evening and again on Sunday morning in the demo spot, named clearly, replay-verified.

### Files
- Create (on disk + team drive, **not in git**): `recordings/<name>.jsonl` and sidecars (see naming), `recordings/README.md` (table of what each file is, 1 line each)
- Create (committed, the only recording in git, contract §7): `backend/tests/fixtures/replay/s1-normal.jsonl` and `backend/tests/fixtures/replay/s1-normal.expected.json`
- Do NOT touch: code

### Interface (exact)
File names = the name tokens of card T5 (scenario slug as `--scenario` value; the tool adds `-<HHMMSS>`): `recordings/sat-s1-normal-<HHMMSS>.jsonl`, `sat-s2-tailgate-...`, `sat-s3-login-no-body-...`, `sat-s4-ghost-usb-...`, `sat-s5-blind-...`, `sat-s6-exfil-...`, `sat-s7-radio-...`; Sunday morning versions start with `sun-` instead of `sat-`. Each has its `.calibration.json` sidecar (A6.1). Choreography per contract §20 (what people do); what the recording contains: CSI/HB/BADGE lines (and MGMT if radiowatch is on). Digital events (login, USB, upload) are not in raw recordings: during replay they come from `tools/inject.py --scenario <name>` (B1.9) or D's `tools/radio_replay.py` (scenario 7), so s3, s6 and s7 record the **empty room plus the sensing side** only. Recording `s5-blind` includes the foil on N2 and the unwrap.

### Steps
1. (HUMAN) Setup as for the demo: 4 nodes at the real spot, channel re-checked, empty calibration done last (`sensing.html` wizard).
2. (HUMAN) For each scenario: `python tools\record_raw.py --scenario sat-s1-normal --seconds 90` (or the dashboard Record button), run the choreography once, keep 10 s of empty room at the start and the end.
3. (HUMAN) Verify each file: `python tools\replay.py recordings\<file> --speed 1.0` with the backend running: the REPLAY badge shows and the expected zone/door/tamper events appear. Re-record if not.
4. (Agent, after files exist) Write `recordings/README.md` (stays with the recordings on the drive): a table `file | scenario | date/time | calibration sidecar | expected events (from the replay) | notes`.
4b. (Agent) CI fixture: cut ≤ 60 s (≤ 1 MB) of the best `s1-normal` recording into `backend/tests/fixtures/replay/s1-normal.jsonl`; replace every MAC address (`aa:bb:cc:dd:ee:ff` pattern) in it with `bvl.privacy.hash_mac(mac)`; replay it once and write `s1-normal.expected.json` with B's `python tools/ci/replay_regression.py --update` (B6.11) or by hand in the same format. Commit only these two files.
5. (HUMAN) Repeat on Sunday morning (`sun-`). Prefer the Sunday set for the stage. Copy every kept file to the team drive.

### Acceptance criteria (all must pass)
- [ ] 7 `sat-` files (s1 to s7) exist on the team drive (s6, s7 may be sensing-only), each replays with the REPLAY badge and its expected events; same for `sun-` by Sunday 10:00.
- [ ] `recordings/README.md` lists every file with expected events; all recordings are on the team drive.
- [ ] `git ls-files recordings/` prints nothing; the fixture exists, is ≤ 1 MB and `grep -cE '([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}' backend/tests/fixtures/replay/s1-normal.jsonl` prints `0`.
- [ ] No file bigger than 6 MB; no personal data in the files.

### How to test without hardware
The agent part (README) needs the files. Practice the flow with synthetic files: `python -m bvl.sensing.synth --scenario in --out recordings/test-synth-in.jsonl` and replay them (delete afterwards).

### HUMAN steps (if any)
Steps 1 to 3 and 5. Observe: events on the dashboard match contract §20.

### Out of scope
Evaluation numbers (A7.3).

### Gotchas
Tell people in the room they are being sensed (guardrail §18.8). The deauth recording is made against our own hotspot/phone only (§18.3). Calibrate again before every recording session; a replay uses the sidecar or today's calibration.

### If blocked
Scenario unreliable live: still record it, mark `unreliable` in the README and say so on stage (contract §21 risk 1 and 2).

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A6.3`, branch `<issue#>-A6.3-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A5.3 · `sensing.html`: subcarrier heatmap + `/ws/sensing`
**Role:** A (Sensing) · **Priority:** should · **Size:** M · **Milestone:** SUN10 · **Hardware:** no
**Depends on:** A5.1, A3.6a, B1.7 · **Blocks:** none
**Covers (old IDs):** A5.3
**Read first:** role A §A-5 (A5.3)

### Goal
A heatmap of normalised amplitude (52 subcarriers by 10 s) for one selected link, fed by a debug WebSocket `/ws/sensing?link=0-1` at 10 Hz.

### Files
- Create: `backend/bvl/sensing/debug_ws.py`, `backend/tests/test_debug_ws.py`
- Modify: `dashboard/sensing.html`, `dashboard/sensing.js`
- Do NOT touch: B's `app.py` (B mounts the route; the PR text tells B how)

### Interface (exact)
```python
# backend/bvl/sensing/debug_ws.py
def make_sensing_ws(engine, now=time.time):   # returns an async endpoint `async def sensing_ws(websocket: WebSocket)`
```
Behaviour: accept; read query `link` (must be one of the 6 ids, else close with code 4400); every 100 ms send `{"link": "0-1", "t": now(), "amps": [52 floats rounded to 3 decimals]}` using `engine.debug_amplitudes(link)`; send nothing while it returns `None`; stop on disconnect. B mounts it with `app.add_api_websocket_route("/ws/sensing", make_sensing_ws(sensing_engine))` (put this line in the PR for B). Route and message shape: contract §12.2. No token needed (read-only debug stream, same trust as `/ws/ui`).
Page: a `<select id="hm-link">` (6 links), `<canvas id="heatmap">` 52 columns by 100 rows (10 s at 10 Hz) scrolling, colour from blue (0.6) to red (1.4); `?mock=1` draws random smooth data.

### Steps
1. Implement the endpoint and a test with a tiny FastAPI app + `TestClient`: a fake engine returning a fixed 52-list; `websocket_connect("/ws/sensing?link=0-1")` receives a JSON message with keys `link`, `t`, `amps` (52 items) within 1 s; bad link closes with 4400.
2. Add the page part; extend `tools/tests/test_sensing_page.py` (ids `hm-link`, `heatmap`); `node --check dashboard/sensing.js`.

### Acceptance criteria (all must pass)
- [ ] `pytest backend/tests/test_debug_ws.py tools/tests/test_sensing_page.py -q` passes; `node --check` clean.
- [ ] (HUMAN) `?mock=1` shows a scrolling heatmap; live, a hand wave between nodes changes the pattern.

### How to test without hardware
TestClient and mock.

### HUMAN steps (if any)
The visual checks.

### Out of scope
Changing `/ws/ui`.

### Gotchas
Guard subcarriers (positions 27..37, 0) are not in the 52; the heatmap shows only useful ones.

### If blocked
none

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A5.3`, branch `<issue#>-A5.3-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A7.1 · `label_session.py`
**Role:** A (Sensing) · **Priority:** should · **Size:** M · **Milestone:** SUN10 · **Hardware:** partly
**Depends on:** A6.1 · **Blocks:** A7.2, A7.3
**Covers (old IDs):** A7.1
**Read first:** role A §A-7 (A7.1)

### Goal
An operator console tool: press keys while someone walks; labels with timestamps are saved next to a raw recording.

### Files
- Create: `tools/eval/label_session.py`, `tools/tests/test_label_session.py`
- Do NOT touch: backend

### Interface (exact)
`python tools/eval/label_session.py --scenario NAME [--dir recordings] [--no-record] [--port COM5 ...]`. Keys: `1` -> `door`, `2` -> `desk`, `3` -> `workbench`, `4` -> `rack`, `0` -> `empty`, `i` -> `in`, `o` -> `out`, `q` quit. Output `recordings/<NAME>-<HHMMSS>.labels.jsonl`, one object per line: `{"t": <time.time()>, "label": "<name>"}` (same clock as the raw recording `t`). Zone labels mean "the person is in this zone from now until the next zone label"; `in`/`out` are point events. Unless `--no-record`, it also starts `RawRecorder` + `SerialSource` so `<NAME>-<HHMMSS>.jsonl` shares the stem. Functions: `KEYMAP`, `run(key_source, clock, labels_path, on_label=None)` where `key_source` is an iterator of characters (real: `msvcrt.getwch` on Windows, `input()` line mode on other systems). Prints the current label and a running count per label.

### Steps
1. Implement. 2. Tests: a fake key iterator `"2", "3", "i", "x", "q"` with a fake clock writes 3 label lines (`desk`, `workbench`, `in`; `x` ignored); the file name pattern; `KEYMAP` content.

### Acceptance criteria (all must pass)
- [ ] `pytest tools/tests/test_label_session.py -q` passes.
- [ ] `python tools/eval/label_session.py --help` exits 0.
- [ ] (HUMAN) A real 60 s session creates `.jsonl` and `.labels.jsonl` with the same stem.

### How to test without hardware
Fake keys.

### HUMAN steps (if any)
The real session.

### Out of scope
Scoring (A7.2).

### Gotchas
The operator presses the key when the person arrives in the zone, so labels lag by about 0.5 s: A7.2 skips a settle time.

### If blocked
none

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A7.1`, branch `<issue#>-A7.1-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A7.2 · `evaluate.py` + report
**Role:** A (Sensing) · **Priority:** should · **Size:** L · **Milestone:** SUN10 · **Hardware:** no
**Depends on:** A3.6b, A6.1, A7.1 · **Blocks:** A7.3, A3.3c
**Covers (old IDs):** A7.2
**Read first:** role A §A-7; contract §23

### Goal
Run labelled recordings offline through the real engine and write accuracy numbers (zone accuracy, confusion matrix, door precision/recall, latency) to `docs/eval-results.md` and a PNG chart.

### Files
- Create: `tools/eval/evaluate.py`, `tools/tests/test_evaluate.py`, `tools/eval/requirements.txt` (`matplotlib`, pinned with `==` to the installed version)
- Modify: `docs/eval-results.md` (created by this card's output)
- Do NOT touch: backend

### Interface (exact)
```
python tools/eval/evaluate.py --empty recordings/<empty>.jsonl --session <raw.jsonl> <labels.jsonl> [--session ...] [--config config/room.yaml] [--out docs/eval-results.md] [--png docs/eval-chart.png] [--settle-s 1.5]
def evaluate_session(engine_events: list[tuple[float, dict]], labels: list[dict], ticks: list[tuple[float, str | None]], settle_s: float) -> dict
def run_offline(raw_path, config, calibration_path=None, empty_path=None) -> (events_with_time, ticks)
```
`run_offline`: create `SensingEngine` (calibration file in a temp dir); if `empty_path`, play it with `drive` and `begin_calibrate_empty(30)`; then play the session with `drive` on recorded times (`t` from the file used as both `recv_ts` and tick time: pure replay, no sleeping); collect `(tick_time, ev)` and per tick `(t, engine confirmed zone)` (add a read-only property `SensingEngine.confirmed_zone`, new name). Metrics:
- **Zone accuracy:** each zone label segment `[t_i, t_next)` (labels `door|desk|workbench|rack|empty`) after `settle_s`; predicted = most frequent non-None confirmed zone in the segment (`none` if none). Correct if equal to the label (`empty` correct if `none`). Accuracy = correct / segments; confusion matrix rows true (5 incl. `empty`), columns predicted (4 zones + `none`).
- **Door:** each `in`/`out` label matches the first `door.cross` of that direction in `[t-1, t+6]` s (one-to-one). TP = matched; FN = unmatched labels; FP = unmatched `door.cross` events. Precision, recall per direction.
- **Latency:** zone: time from segment start to the first `zone.enter` of that zone (median, max); door: event time minus label time.
- Markdown report sections: `# Evaluation results` (date), `## Zone accuracy` (table + confusion matrix), `## Door crossings` (single and paired: the session file name containing `pair` counts as paired), `## Latency`, `## Blinding` (placeholder line filled by A7.3), `## Failures` (list of segments/crossings that failed, honest). PNG: bar chart of accuracy per zone (skipped with a note if `matplotlib` is missing).

### Steps
1. Implement. 2. Test on synthetic data: write with `write_jsonl` an empty recording (40 s) and a session = `zone_desk` + labels `[{"t": start+5, "label": "desk"}, {"t": start+25, "label": "empty"}]`; `evaluate` gives zone accuracy 1.0 with one `desk` segment; an `in_out` session with labels `in` at the person's arrival and `out` at departure gives recall 1.0 for both (label times: `in` at t=5.0, `out` at t=15.0 of the scenario); with deliberately wrong labels (`rack` for the desk segment) accuracy 0.0 and a `Failures` entry; report file contains the five headings.

### Acceptance criteria (all must pass)
- [ ] `pytest tools/tests/test_evaluate.py -q` passes.
- [ ] `python tools/eval/evaluate.py --help` exits 0.
- [ ] Running on the synthetic files writes `docs/eval-results.md` (use `--out` in `tmp_path` for the test) and the PNG when matplotlib is installed.

### How to test without hardware
Synthetic, as above. Hand-derived timing windows may need widening; fix the window not the maths.

### HUMAN steps (if any)
none (real data in A7.3).

### Out of scope
Collecting data (A7.3), scikit-learn (A3.3c).

### Gotchas
Report honestly: do not drop failed segments. Synthetic 100 % is a code-path check, not a result: never put it on a slide.

### If blocked
none

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A7.2`, branch `<issue#>-A7.2-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A7.3 · Evaluation runs (HUMAN)
**Role:** A (Sensing) · **Priority:** should · **Size:** L · **Milestone:** SUN10 · **Hardware:** yes
**Depends on:** A7.1, A7.2, A4.3 · **Blocks:** A3.3c
**Covers (old IDs):** A7.3
**Read first:** contract §23; role A §A-7

### Goal
The pitch numbers: 10 walk-ins per zone, 20 single door crossings, 10 paired (tailgate) crossings, 5 foil tests, reported honestly.

### Files
- Create: `recordings/eval-*` files (below), updates to `docs/eval-results.md`
- Do NOT touch: code

### Interface (exact)
Sessions (each: empty recording first, then labelled session):
- `eval-empty-<HHMMSS>.jsonl` (60 s, nobody inside; used as `--empty`).
- `eval-zones-<HHMMSS>.jsonl` + `.labels.jsonl`: 10 walk-ins per zone (40 segments), each: person enters zone, walks around 10 s, leaves to outside, 5 s empty. Keys: `1..4`, `0`.
- `eval-door-single-<HHMMSS>` : 20 single crossings (10 `in`, 10 `out`), key `i`/`o` at the moment of crossing.
- `eval-door-pair-<HHMMSS>` : 10 paired crossings, second person 2 s behind (labels `i` twice).
- Foil: reuse the 5 tries from A4.3 (copy the table into the report; do not repeat).
Command per session: `python tools\eval\label_session.py --scenario eval-zones`.

### Steps
1. (HUMAN) Setup like the demo, empty calibration, zone calibration for the 4 zones (A5.2 wizard).
2. (HUMAN) Run the four sessions (two people: one walks, one operates keys).
3. (Agent or HUMAN) `python tools\eval\evaluate.py --empty recordings\eval-empty-*.jsonl --session <raw> <labels> ...` for each; write `docs/eval-results.md` and `docs/eval-chart.png`. Add the foil numbers from `docs/hardware.md` under `## Blinding`.
4. Add a `## Run log` section: date, who, channel, calibration time, any session repeated.

### Acceptance criteria (all must pass)
- [ ] `docs/eval-results.md` exists with real numbers for all four metrics, including failures; counts match the planned totals (or the report states the actual counts and why).
- [ ] Every number in the report can be traced to a file in `recordings/`.

### How to test without hardware
Needs hardware and people.

### HUMAN steps (if any)
Steps 1 and 2. Observe key presses recorded, zones lighting live.

### Out of scope
Tuning thresholds to improve numbers after seeing them on the same data (if you tune, say so and re-run on new data).

### Gotchas
Anything without a measurement is labelled "estimate" on slides (contract §23). Keep the audience 1.5 m away from the square.

### If blocked
Run fewer repetitions and state the real counts; never invent.

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A7.3`, branch `<issue#>-A7.3-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A7.4 · Hardware cost per room
**Role:** A (Sensing) · **Priority:** should · **Size:** S · **Milestone:** SUN10 · **Hardware:** no
**Depends on:** A0.1 · **Blocks:** none
**Covers (old IDs):** A7.4
**Read first:** contract §23 (hardware cost); `docs/hardware.md`

### Goal
A table of the real cost of one room kit with real prices.

### Files
- Modify: `docs/hardware.md` (`## Cost per room`)
- Do NOT touch: anything else

### Interface (exact)
Columns: `Item | Qty | Unit price | Currency | Source (shop link or receipt) | Line total`. Rows (adapt to what was really bought): ESP32 boards (4 nodes), USB data cables, powered USB hub **or** power banks (3), RC522 + tags, optional LD2410. Last row `TOTAL per room` and a line `Prices checked on <date>`. Prices not backed by a link or receipt are marked `estimate`.

### Steps
1. (HUMAN) Gather receipts/links. 2. (Agent) Fill the table; compute totals with `python -c`. 3. Check `grep -c "TOTAL per room" docs/hardware.md` prints 1.

### Acceptance criteria (all must pass)
- [ ] Table present, totals correct (line totals sum to the TOTAL row).
- [ ] Every row has a source or the word `estimate`.

### How to test without hardware
Not applicable (document only).

### HUMAN steps (if any)
Supplying real prices and links.

### Out of scope
Cost of laptops.

### Gotchas
Do not invent prices.

### If blocked
No receipt: mark `estimate`.

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A7.4`, branch `<issue#>-A7.4-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A3.3c · scikit-learn zone classifier (stretch)
**Role:** A (Sensing) · **Priority:** stretch · **Size:** L · **Milestone:** SUN10 · **Hardware:** no
**Depends on:** A7.2, A7.3 · **Blocks:** none
**Covers (old IDs):** A3.3 (stretch part)
**Read first:** role A §A-3.3 (stretch)

### Goal
Compare a small scikit-learn classifier with the centroid method on recorded labelled data; adopt it only if the numbers say so.

### Files
- Create: `tools/eval/train_zone_clf.py`, `tools/tests/test_train_zone_clf.py`
- Modify (only if adopted): `backend/bvl/sensing/zones.py`
- Do NOT touch: `backend/requirements.txt` unless adopted (then add pinned `scikit-learn==<version>` and tell B)

### Interface (exact)
`python tools/eval/train_zone_clf.py --empty <raw> --session <raw> <labels> [--session ...] --out docs/eval-results.md`. Builds feature vectors (clipped z, link order) per tick for zone-labelled, settled segments (gate passed), trains `LogisticRegression` and `KNeighborsClassifier(n_neighbors=5)`, evaluates with leave-one-session-out (or 5-fold if one session), appends a section `## Classifier comparison` (centroid vs logistic vs kNN accuracy) to the report. Adoption rule: only if the best sklearn model beats the centroid accuracy by >= 5 percentage points on held-out data. If adopted: save with `joblib` to `data/zone_model.joblib` and let `ZoneClassifier` use it when the file exists (`model.predict_proba`, same `min_similarity` on the max probability).

### Steps
1. Implement. 2. Test with `pytest.importorskip("sklearn")` and synthetic sessions: training runs, accuracy >= 0.9, the report section is written.

### Acceptance criteria (all must pass)
- [ ] `pytest tools/tests/test_train_zone_clf.py -q` passes (or skips when sklearn is missing).
- [ ] `docs/eval-results.md` has `## Classifier comparison` with real numbers (after A7.3) and a sentence stating the decision.

### How to test without hardware
Synthetic sessions.

### HUMAN steps (if any)
none

### Out of scope
Deep models.

### Gotchas
Do not claim improvement without held-out numbers.

### If blocked
Drop (stretch).

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A1.12`, branch `<issue#>-A1.12-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A5.4 · `sensing.html`: live confusion view (stretch)
**Role:** A (Sensing) · **Priority:** stretch · **Size:** M · **Milestone:** SUN10 · **Hardware:** no
**Depends on:** A5.1, A3.6b · **Blocks:** none
**Covers (old IDs):** A5.4
**Read first:** role A §A-5 (A5.4)

### Goal
During evaluation the page shows a live confusion matrix of true zone (set by the operator) against the predicted zone.

### Files
- Modify: `dashboard/sensing.html`, `dashboard/sensing.js`, `tools/tests/test_sensing_page.py`
- Do NOT touch: B's files

### Interface (exact)
DOM ids: `confusion`, `btn-true-door`, `btn-true-desk`, `btn-true-workbench`, `btn-true-rack`, `btn-true-empty`, `btn-confusion-reset`. Keys `1..4`, `0` also set the true label. Every state message (5 Hz) adds one count to cell (true label, predicted) where predicted = the zone with `occupied: true` in `state.zones` (the first by order door, desk, workbench, rack) or `none`. Matrix 5 rows (true incl. `empty`) by 5 columns (4 zones + `none`), with per-row accuracy and an overall accuracy; reset button clears. Counts live in memory only.

### Steps
1. Implement; `?mock=1` supplies random states. 2. Extend the page test with the ids; `node --check`.

### Acceptance criteria (all must pass)
- [ ] `pytest tools/tests/test_sensing_page.py -q` passes; `node --check dashboard/sensing.js` clean.
- [ ] (HUMAN) In mock mode pressing `2` then waiting fills the `desk` row.

### How to test without hardware
Mock.

### HUMAN steps (if any)
Visual check.

### Out of scope
Saving the matrix (A7.2 does the offline numbers).

### Gotchas
Only count while a true label is set.

### If blocked
Drop (stretch).

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A5.4`, branch `<issue#>-A5.4-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A1.11 · Relay delivery over ESP-NOW
**Role:** A (Sensing) · **Priority:** stretch / if C1 = (b) · **Size:** L · **Milestone:** C3 · **Hardware:** yes
**Depends on:** A1.4, A1.8, A1.10; **C1 delivery decision = (b)** (power banks, relay over ESP-NOW) · **Blocks:** none
**Covers (old IDs):** A1.11
**Read first:** contract §4.2, §10.1; role A §A-1 (A1.11)

### Goal
Corner nodes 1 to 3 run on power banks and send their lines to node 0 over ESP-NOW; node 0 prints them on serial in the unchanged format.

### Files
- Create: `firmware/components/bvl_csi/bvl_relay.c` (add to `SRCS`)
- Modify: `firmware/components/bvl_io/bvl_io.c` (output hook), `firmware/main/Kconfig.projbuild` (`BVL_RELAY_MODE`: bool, default n, **new name**)
- Do NOT touch: D's components

### Interface (exact)
With `BVL_RELAY_MODE=y`: on nodes 1..3 `bvl_out_line` does not write to the console but sends the line to node 0 as an ESP-NOW unicast packet `{magic "BVR1", node_id, len(1 byte), text[<=240]}` (a full CSI line with 128 CSI bytes is about 300 chars: send hex-free **binary form**: type byte `1` + packed CSI fields + raw bytes (about 150 bytes), and node 0 rebuilds the **identical** text line; other record types are sent as text). Node 0 learns peer MACs from probes (A1.4 table), re-emits via `bvl_out_line` with the original `node` field. Serial budget at node 0: 12 streams x RATE x about 300 chars <= 92 KB/s, so use `RATE <= 25` in relay mode (`RATE 20` recommended); put this in `docs/hardware.md` `## Delivery option`.

### Steps
1. Implement. 2. `idf.py build`. 3. HUMAN: nodes 1..3 on power banks, node 0 on USB; `python tools\serial_stats.py --seconds 30 --min-rate 16` with `RATE 20`: all 12 directed links reported by node 0's port.

### Acceptance criteria (all must pass)
- [ ] `idf.py build` passes with the option on and off.
- [ ] (HUMAN) `serial_stats.py` PASS at `--min-rate 16`; lines from nodes 1..3 parse without `malformed`.

### How to test without hardware
Build only.

### HUMAN steps (if any)
Step 3.

### Out of scope
Any Wi-Fi/UDP delivery (dropped: the ESP32s never join a network, contract §4.2).

### Gotchas
Relay doubles radio load on the sensing channel; expect lower rates. The backend does not care (same lines).

### If blocked
Fall back to option (a) with longer cables.

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A1.11`, branch `<issue#>-A1.11-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.

---

## A1.12 · LD2410 mmWave `MMW` lines
**Role:** A (Sensing) · **Priority:** stretch · **Size:** M · **Milestone:** SUN10 · **Hardware:** yes
**Depends on:** A1.2, A2.6 · **Blocks:** none
**Covers (old IDs):** A1.12
**Read first:** contract §10.2 (`MMW`), §11.2 (`mmw.presence`); role A §A-1 (A1.12)

### Goal
An LD2410 radar on the desk-side node reports still presence as `MMW` lines; the backend turns changes into `mmw.presence` events.

### Files
- Create: `firmware/components/bvl_csi/bvl_mmw.c` (add to `SRCS`)
- Modify: `firmware/main/Kconfig.projbuild` (`BVL_ENABLE_MMW` bool default n; `BVL_MMW_UART_TX` int 17; `BVL_MMW_UART_RX` int 16: **new names**), `backend/bvl/sensing/engine.py`, create `backend/tests/test_mmw.py`
- Do NOT touch: other cards' code

### Interface (exact)
Firmware: UART2 at 256000 baud, parse LD2410 data frames (header `F4 F3 F2 F1`, 2-byte little-endian length, data type `0x02`, head `0xAA`, then target state byte, move distance (2 bytes LE, cm), move energy (1), still distance (2), still energy (1)); verify against the LD2410 serial protocol datasheet. Emit at most 2 lines/s: `MMW,<node>,<ts_us>,<state>,<move_cm>,<move_energy>,<still_cm>,<still_energy>` (`state` 0 none, 1 moving, 2 still, 3 both).
Backend: on `MmwRecord` the engine emits when `state` changes: `{"type": "mmw.presence", "layer": "physical", "severity": "info", "source": "sensing", "title": "mmWave presence changed", "zone": None, "data": {"state": <int>, "still_cm": <int>}}`.

### Steps
1. Firmware code + build (HUMAN wiring: LD2410 TX -> GPIO16, RX -> GPIO17, 5 V, GND). 2. Python: add the event and `test_mmw.py`: `MMW,0,1,0,0,0,0,0` then `MMW,0,2,2,0,0,85,40` -> exactly one event with `data == {"state": 2, "still_cm": 85}`; repeated state -> no event.

### Acceptance criteria (all must pass)
- [ ] `pytest backend/tests/test_mmw.py -q` passes; `pytest` passes.
- [ ] `idf.py build` passes with `BVL_ENABLE_MMW=y`.
- [ ] (HUMAN) A person sitting still at the desk gives `state 2` lines.

### How to test without hardware
Python part with record objects.

### HUMAN steps (if any)
Wiring and the sit-still test.

### Out of scope
Using mmWave in rules.

### Gotchas
LD2410 runs at 3.3 V logic, 5 V supply. Stretch: cut first.

### If blocked
Drop.

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/A1.12`, branch `<issue#>-A1.12-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.
