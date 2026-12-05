# Role B: Platform engineer (backend core, rule engine, dashboard)

> Give your AI this file **and** `00-SHARED-CONTRACT.md`. The contract wins if anything here disagrees with it. You **own** contract §11–§14 (events, API, rule API, room state): if something there must change, you change it and tell the team.
> Note to the AI: everything runs on **Windows 10/11, Python 3.12**. No npm/build step for the dashboard.

## Mission

Build the spine every other role plugs into, **fast**: the backend process, event bus, room state, rule engine, API, agent command channel, sim mode and the dashboard the judges look at. Your first deliverable (backend + `/api/events` + timeline on screen + `tools/inject.py`) **unblocks the other three people**, so it comes before anything pretty.

## What you own
- `backend/app.py`, `backend/bvl/core/` (`events.py`, `bus.py`, `state.py`, `engine.py`, `api.py`, `agents.py`, `recorder.py`, `sim.py`, `report.py`)
- `backend/requirements.txt`, `.env.example`, `README.md`
- `dashboard/index.html`, `dashboard/app.js`, `dashboard/style.css` (not `sensing.*`: that's A)
- `tools/inject.py`, `tools/preflight.ps1`
- `.github/workflows/` (CI), `tools/ci/` (CI helper scripts), `tools/check.ps1` + `tools/check.sh` (local mirror of CI)
- `config/hosts.yaml`, `config/rules.yaml` (structure; rule owners fill their blocks)

---

## B-0. Phase 0 (first hour)

| ID | Task | Priority |
|---|---|---|
| B0.1 | In the existing GitHub repo `polihack-v20` (no new repo): create the folder tree from contract §7, `.gitignore`, `README.md` with "how to run"; `docs/` already holds the plan files. Make sure the whole team has access. Follow the branch + PR workflow in contract §7 | must |
| B0.2 | `backend/requirements.txt`: `fastapi`, `uvicorn[standard]`, `pyserial`, `numpy`, `pyyaml`, `httpx`, `python-dotenv`, `jinja2`, `pytest`. Others append their deps | must |
| B0.3 | `.env.example` + instructions to generate `BVL_TOKEN` and `BVL_SALT` (contract §15) | must |
| B0.4 | Agree interfaces in 15 minutes: `SensingEngine` with A (A's file §A-3.6), the record hooks for BADGE/MGMT with D, `/ws/agent` with C | must |

---

## B-1. Backend core

### B1.1 Process layout (`backend/app.py`), must
- FastAPI app; on startup: load `.env`, all `config/*.yaml`, create `EventBus`, `RoomState`, `RuleEngine` (rules from `bvl.rules.RULES`), `AgentHub`, `Recorder`, and A's `SensingEngine` + ingest sources.
- Background asyncio tasks: engine tick (200 ms), sensing tick (100 ms, calls `sensing.tick`), state broadcast (5 Hz), recorder flush.
- Serve `dashboard/` as static files at `/` (`index.html` default).
- Run: `.venv\Scripts\python.exe -m uvicorn app:app --app-dir backend --host 0.0.0.0 --port 8000`

### B1.2 Events (`events.py`), must
- `make_event(type, *, severity="info", layer=None, source, title, zone=None, host=None, data=None, related=(), source_ts=None) -> dict`
- Fills `id` (`"e_" + secrets.token_hex(6)`) and `ts = time.time()`.
- Infers `layer` from the type prefix if not given: `zone./door./badge./sensing./mmw.` → physical; `auth./net./usb.` → digital; `radio.` → radio; `response.` → response; `system.` → system; `alert.` → layer of the first related event, else `system`.
- `validate_event(dict)`: required fields, severity enum, `alert.*` must have `data.explanation`, `data.response`, `data.csf` (ids exist in `bvl/csf.py`, written by D).

### B1.3 Event bus (`bus.py`), must
- `publish(ev)`: append to an in-memory ring (last 5 000 events), hand to the recorder, to the rule engine, and to every `/ws/ui` client.
- Must be **non-blocking**: rules get events through an `asyncio.Queue`; slow WebSocket clients get dropped messages, not a stalled bus.
- `recent(type_prefix, within_s, **match)` for `ctx.recent` (supports `data__field=value` matching).

### B1.4 Room state (`state.py`), must
- `RoomState` holds everything in contract §14. Sensing fields come from `sensing.state_fragment()`; agent fields from `AgentHub`; `armed`, `mode`, `last_badge`, `radio` from events.
- Methods: `body_in(zone) -> bool` (occupied or presumed), `zone_empty(zone)`, `snapshot() -> dict` (JSON-serialisable).
- `snapshot()["sensing"]` is `"blinded"` while A's tamper rule has set `extras["blinded"]` (contract §14); `nodes[n].channel` comes from A's fragment.

### B1.5 Rule engine (`engine.py`), must
Exactly the API in contract §13:
- Loads rules, routes events by `subscribes` (prefix match), calls `on_tick` every 200 ms.
- `RuleContext` methods: `now`, `emit`, `alert`, `command`, `recent`, `config`, `cooldown`.
- Wraps every rule call in try/except → `system.rule_error` event, rule keeps running.
- `auth_check(req)`: calls `on_auth_check` on all rules with a 300 ms total timeout; merges deny > allow (any deny → deny, else allow); **fails closed** (deny, reason "policy engine error") on exception or timeout; emits `auth.login` with the decision and, for deny, `response.deny_login`.
- Write `backend/tests/test_engine.py`: a dummy rule that alerts on an injected event; cooldown works; a crashing rule doesn't crash the engine; auth merge order.

### B1.6 Agent hub (`agents.py`), must
- `/ws/agent` handshake per contract §12.2; token check with `secrets.compare_digest`; bad token → close 4401 + `system.auth_failure`.
- Track connected agents → `state.agents[host]` (`connected`, `locked`, `isolated`, `suspended_pids`), emit `system.agent` on connect/disconnect.
- `send_command(host, cmd, args, reason) -> cmd_id`; pending map with 5 s timeout → `response.failed`. On `cmd_result` emit the matching `response.*` event with `data.csf` (`RS.MI-01` for lock/isolate/suspend, `RC.RP` for release/resume) and update state.
- Events received from the agent go through `validate_event` and onto the bus with `source = "agent:<host>"`.
- An agent-sent `response.release` with `by: "failsafe"` (the agent's 10-minute auto-release, contract §17) sets `state.agents[host].isolated = False`.

### B1.7 API (`api.py`), must
All endpoints in contract §12.1 (including `health`, `control/record`, `radio/aps`, `csf`, `config/room`, `sim/*`) and the `/ws/sensing` mount from §12.2. Notes:
- Bearer token dependency on every write endpoint. The dashboard gets the token injected: serve `index.html` through a tiny template that sets `window.BVL_TOKEN` (demo-grade; mention TLS + real auth for production).
- `POST /api/ingest/lines` → A's parser → same path as serial lines (used by replay and D's radio replay).
- `POST /api/control/calibrate_*` → A's `SensingEngine` coroutines.
- `POST /api/control/mode`: `live` (serial sources on), `replay` (serial paused, A's replay source started with `file`), `sim` (serial paused, sensing events only come from injection). Emit `system.mode`.
- `GET /api/preflight`: run checks (B5).

### B1.8 Recorder (`recorder.py`), must
- Append every event as one JSON line to `data/events-YYYYMMDD.jsonl`.
- `GET /api/events?since=` reads from memory ring.
- Stretch (good for cyber judges, CSF PR.PS-04): **hash chain**: each line also stores `prev_hash` and `hash = sha256(prev_hash + canonical_json(event))`. Add `GET /api/audit/verify` → `{ok, checked, first_bad_line}` and show "Audit log integrity ✓" on the dashboard.

### B1.9 Sim mode (`sim.py`) + `tools/inject.py`, must, **by C1**
- `tools/inject.py` CLI:
  ```
  py tools\inject.py zone.enter --zone desk
  py tools\inject.py door.cross --data "{\"direction\":\"in\"}"
  py tools\inject.py badge.swipe --data "{\"holder\":\"Ana\",\"authorized\":true,\"uid_hash\":\"x\"}"
  py tools\inject.py usb.inserted --host DESK-01 --data "{\"drive\":\"E:\",\"kind\":\"storage\",\"volume_label\":\"KINGSTON\",\"volume_serial_hash\":\"x\"}"
  py tools\inject.py --scenario tailgate        # scripted sequence with delays
  ```
  `--zone` / `--host` set the event's `zone` / `host`. Reads `BVL_TOKEN` from `.env`, posts to `/api/events`.
- In **sim** mode the state's zones/occupancy are driven by injected `zone.*`/`door.cross` events (so `st.body_in()` works without hardware). This is what C and D develop against.
- Scripted scenarios in `backend/bvl/core/sim.py`: `normal`, `tailgate`, `empty_room`, `ghost_usb`, `blind` (+ `exfil`, `radio` if useful): sequences of events with delays; trigger from CLI or the dashboard dev panel. `ghost_usb` = door in without badge → `zone.enter desk` → `usb.inserted` on DESK-01 (coordinate the exact sequence with D, D3.3).

### B1.10 Body-check enrichment, must
- On every incoming event with `layer == "digital"`, add `data.body_check = {zone, body, sensing}` exactly as defined in contract §11.1 (zone from `config/hosts.yaml` host/user binding; `body = st.body_in(zone)`; `sensing` = current room sensing state).
- Done in one place (`events.py` or `bus.py`) before the event reaches rules, recorder and `/ws/ui`.
- Unit test: an `auth.attempt` for `ana` with the desk empty gets `body: false`; with sim `zone.enter desk` first it gets `body: true`.

---

## B-2. Main dashboard (`dashboard/index.html`, `app.js`, `style.css`)

**Audience:** judges looking at a projector from 3–5 m. Design for that: dark background, high contrast, minimum 18 px body text, 28 px+ for key numbers, severity shown with colour **and** an icon/word (never colour alone). Test on the real projector or a TV if you can.

### Layout (1920×1080)
```
┌───────────────────────────────────────────────────────────────────────────────┐
│ BODY-vs-LOGS   ● LIVE / REPLAY / SIM   Nodes ●●●●   Agent DESK-01 ●   ARMED ☐  │  top bar
│ CSF:  [GV] [ID] [PR] [DE] [RS] [RC]   (tiles light up as events happen)        │
├───────────────────────────────────────┬───────────────────────────────────────┤
│                                       │  ALERT CARD (latest high/critical)     │
│     2D floor map (SVG)                │  title, explanation, response, CSF     │
│     - 4 nodes, 6 links (colour=z)     │  chips, evidence list, [Release] etc.  │
│     - zones fill: solid=motion,       ├───────────────────────────────────────┤
│       hatched=presumed                │  TIMELINE (newest on top)               │
│     - door arrow animates in/out      │  HH:MM:SS  icon  layer  title           │
│     - occupancy counter (big)         │  filter chips: physical digital radio   │
│     - DESK-01 laptop icon             │  response                               │
├───────────────────────────────────────┴───────────────────────────────────────┤
│ controls: Calibrate empty | Arm/Disarm | Reset count | Release DESK-01 | Mode | Record │
└───────────────────────────────────────────────────────────────────────────────┘
```

The right column's TIMELINE panel has two tabs: **Timeline** | **Logs vs Body** (B2.12).

### Tasks
| ID | Task | Priority |
|---|---|---|
| B2.1 | Skeleton page, WebSocket client with auto-reconnect (`/ws/ui`), on load fetch `/api/events?since=` to fill the timeline | must (C1) |
| B2.2 | Timeline: newest first, icon + time + title, colour by layer, severity badge; click → expand JSON `data`; alerts show their `related` evidence as indented children | must (C1) |
| B2.3 | Floor map in SVG from `config/room.yaml` (expose it via `GET /api/config/room`): nodes (green online / red offline), links (stroke width + colour from `z`, grey if no data), zone polygons with labels, door marker on the left side, DESK-01 laptop icon in the desk zone (lock/isolated overlays from `state.agents`) | must |
| B2.4 | Alert card: latest `alert.*` with severity ≥ high: big title, `explanation`, `response`, CSF chips, time, evidence; buttons depending on type (`Release DESK-01`, `Acknowledge`) | must |
| B2.5 | Top bar status: mode badge (**REPLAY** and **SIM** in a loud colour; honesty matters), nodes, agent, armed, sensing state (`uncalibrated` / `blinded` shown in red) | must |
| B2.6 | Controls bar wired to `/api/control/*`, with a confirmation for destructive ones (release, mode change) | must |
| B2.7 | Door animation (arrow in/out for 1.5 s) and occupancy counter | should |
| B2.8 | CSF strip: six Function tiles; when an event with `data.csf` arrives, the tile of each Function prefix (`DE`, `RS`...) pulses; hover shows ids and official titles from `GET /api/csf` (D's `csf.py`) | should |
| B2.9 | Dev panel (hidden, `?dev=1`): buttons for every sim scenario and every injectable event type | must (for C/D testing) |
| B2.10 | Sound on critical alerts (short tone, toggle in the top bar) | stretch |
| B2.11 | Link to A's `sensing.html` and to the incident report | should |
| B2.12 | **Logs vs Body tab** next to the timeline: 4 columns `TIME \| LOG SAYS \| ROOM SAYS \| CHECK`, digital/radio/badge events only, filters `All` / `Suspicious only` / by host. ROOM SAYS comes from `data.body_check` (e.g. "Desk: EMPTY", "Desk: person", "Sensing blinded") | must |
| B2.13 | **Highlight suspicious rows**: keep a client-side map of event id → alert id from every `alert.*` event's `related` list; any row listed there is red ✗ and labelled with the alert type. `body_check.body == true` → green ✓; `sensing` not `ok` → amber ⚠; no body_check → grey — | must |
| B2.14 | Click a red row → open its alert card and the incident report link | should |

### Logs vs Body view (B2.12–B2.14)
```
┌─ LOGS vs BODY ──────────────── [All] [Suspicious only] ─┐
│ TIME     LOG SAYS                    ROOM SAYS    CHECK │
│ 14:00:03 Badge: Ana (authorized)     1 in at door   ✓   │
│ 14:00:41 Unlock DESK-01 (ana)        Desk: person   ✓   │
│ 14:02:10 Login ana from .23          Desk: EMPTY    ✗ ──┼─► alert.login_no_body
│ 14:04:20 Login bogdan                Sensing blinded ⚠  │
└─────────────────────────────────────────────────────────┘
```
| Mark | Meaning | Colour |
|---|---|---|
| ✓ Verified | Room confirms the log | Green |
| ✗ Contradicted | Room disagrees; row is evidence in an alert | Red, links to the alert |
| ⚠ Can't verify | Sensing blinded or uncalibrated | Amber |
| — Not applicable | No physical side | Grey |

Pitch line: *"Every security tool shows you logs. We show you which logs the room disagrees with."*

Keep it readable from 4 m: 4 columns only, large font, colour **and** symbol.

---

## B-3. Incident report (CSF RS.AN / RS.CO), should

`GET /api/report/{alert_id}` → HTML page (printable) and `?format=md`:
- Header: alert type, severity, time, room, one-line summary.
- **Detect**: the alert's evidence chain (related events) with times, ordered.
- **Respond**: all `response.*` events within ±60 s for the same host/zone.
- **Recover**: release/recalibration events after it.
- CSF ids with official titles, and a note "generated automatically by Body-vs-Logs".
- Button on the alert card: "Incident report".

---

## B-4. Integration duties

You are the integrator. At each checkpoint you run the whole system on the SOC laptop and keep a short `docs/integration-log.md` (what works, what's broken, who's on it).

| ID | Task | Priority |
|---|---|---|
| B4.1 | Turn `bvl/rules/__init__.py` into a guarded loader (rule table, contract §13.1); a missing rule file doesn't break startup (import guarded with a clear log line). Each rule PR adds only its own table line; you resolve merge conflicts in this file | must |
| B4.2 | `README.md`: exact commands to start backend, portal, agent, scanner on each laptop; the order; where `.env` goes | must |
| B4.3 | `start_soc.ps1`: starts backend (:8000), portal (:8100), AP scanner in separate windows | should |

---

## B-5. Preflight (`tools/preflight.ps1` + `GET /api/preflight`), must

Checks, each green/red with a reason, shown as a page `/preflight.html` and printed by the script:
1. Backend up, `.env` loaded, token set (not the example value).
2. 4 nodes online, all on the configured channel, same firmware version, `rate_hz` ≥ 30 on all 6 links.
3. Calibration exists and is < 15 minutes old.
4. Agent DESK-01 connected; a **test lock** round-trip succeeds (optional checkbox, it locks the screen!).
5. Portal :8100 reachable from the SOC laptop; ports 8000 and 8100 open (`Test-NetConnection <ip> -Port 8100`).
6. IPs in `config/hosts.yaml` match the machines (ping each).
7. Mode is LIVE; disk space for recordings; clock OK.
8. No laptop currently isolated.

---

## B-6. Continuous integration (GitHub Actions)

**Goal:** catch cross-role breakage on every push, in under 3 minutes. CI must **never delay C1**: you are the critical path until then.

**When:** B6.1–B6.4 right after C1. B6.5–B6.9 after C2. Stretch items only if you are ahead.

| ID | Task | What it catches | Priority |
|---|---|---|---|
| B6.1 | `.github/workflows/ci.yml`: on every push and PR, `ubuntu-latest`, Python 3.12 (`actions/setup-python` with pip cache), install `backend/requirements.txt`, run `pytest backend/tests` | Broken rules or engine | must |
| B6.2 | Lint for errors only: `ruff check --select E9,F .` (syntax errors, undefined names, unused imports). No style rules: they would block people for nothing | Typos and crashes in any role's Python | must |
| B6.3 | Dashboard check: `node --check` on every `dashboard/*.js`; fail if any `<script src>` or `<link href>` in `dashboard/*.html` points to `http://` or `https://` | JS syntax errors; CDN links that break when venue Wi-Fi is down | must |
| B6.4 | `tools/check.ps1` (Windows) and `tools/check.sh` (Linux/macOS): run exactly the B6.1–B6.3 commands locally. Everyone runs it before pushing / opening a PR | Broken pushes, before CI even runs | must |
| B6.5 | **Scenario test** job: start the backend in **sim** mode inside CI, run `tools/inject.py --scenario <name>` for scenarios 1–5, then assert via `GET /api/events` that each scenario produced the alerts listed for it in contract §20 (and that scenario 1 produced none) | Cross-role integration breakage; this is the C2 gate, automated | should |
| B6.6 | `tools/ci/check_contract.py`: every `alert.*` type emitted in `backend/bvl/rules/` exists in the contract §11.2 catalogue; every CSF id used exists in `backend/bvl/csf.py`; every `config/*.yaml` parses | One person renames an event or id and others break silently | should |
| B6.7 | Secret scan: run the **gitleaks CLI** (`gitleaks detect`) on every push; also fail if `.env` is tracked by git | A leaked `BVL_TOKEN` in a repo judges may open | should |
| B6.8 | Dependency hygiene: fail if any line in `requirements.txt` is not pinned with `==`; run `pip-audit` | Makes the pitch answer "few, pinned dependencies" true | should |
| B6.9 | Windows job on `windows-latest`: `python -c "import ..."` for the agent and portal modules (Windows-only code) | Windows-specific code that breaks on import | should |
| B6.10 | Firmware build job with Espressif's ESP-IDF CI action, target `esp32`, only when `firmware/**` changes | Compile errors in A's or D's firmware | stretch |
| B6.11 | Replay regression: run the committed fixture `backend/tests/fixtures/replay/s1-normal.jsonl` through the pipeline (replay mode) and compare emitted `zone.*` / `door.cross` events with its `.expected.json`. `recordings/` itself is not in git (contract §7) | A sensing tweak breaking a scenario that worked yesterday | stretch |
| B6.12 | Headless dashboard smoke test (Playwright): load the dashboard in sim mode, run one scenario, fail on any browser console error, upload a screenshot as a CI artifact | JS errors that only appear at runtime | stretch |

**Keep CI fast**
- Main job under 3 minutes: pip cache, `concurrency` with `cancel-in-progress: true` so a new push cancels the old run.
- Path filters: the firmware job runs only when `firmware/**` changes.
- Linux by default. Windows runners are slower and count 2× minutes on private repos: use them only for B6.9.
- The team works with one branch + PR per task (contract §7): protect `main` so B6.1–B6.3 must pass before merging. A red run on a PR is fixed before merging.
- Add a CI status badge to `README.md`.

**Pitch line:** *"Every rule has unit tests, and CI replays the attack scenarios on every commit."*

---

## Checkpoints for you

| Checkpoint | You must have |
|---|---|
| **C1 (H+4)** | Backend runs; `/api/events` + `/ws/ui`; dashboard timeline shows injected events; `tools/inject.py`; `/ws/agent` handshake + `lock` command from a dashboard button reaches C's agent |
| **C2 (H+9)** | Rule engine with all registered rules; room state; sim mode + scripted scenarios; floor map; alert card; scenarios 1–5 pass in **sim** mode; CI B6.1–B6.4 green |
| **C3 (H+14)** | Live data on the map; controls; preflight; recorder; dashboard readable on a projector; Logs vs Body tab with ✓/✗/⚠ marks; CI scenario test (B6.5) green |
| **Sun 10:00** | CSF strip, incident report, polish; integration log up to date |

## When you are blocked
- WebSocket trouble → poll `GET /api/state` + `GET /api/events?since=` every 500 ms. Ugly but works.
- Running out of time on the map → draw a static SVG of the square and only colour zones and nodes; links are a nice-to-have.
