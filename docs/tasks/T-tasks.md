# Team task cards (T): whole-team checklists, mostly HUMAN

> How to use: read `docs/00-SHARED-CONTRACT.md` and the card you were given. Follow the pickup protocol in `docs/tasks/README.md`.
> These cards are for **people** (the whole team or named roles), not for coding agents. An AI helper may print checklists, draft files and update docs, but the physical and social steps are HUMAN steps.
> Conventions: the repo is PUBLIC (R4): nothing secret or personal is ever committed. Milestones: C1 = H+4, C2 = H+9, C3 = H+14, SUN10 = Sunday 10:00 freeze (R8). New files introduced by these cards: `docs/interfaces.md` (T2), `docs/rehearsal-log.md` (T6), `docs/stage-checklist.md` is NOT created: T7 lives in this card.

## Index

| ID | Title | Priority | Size | Milestone | Depends on | Hardware? |
|---|---|---|---|---|---|---|
| T1 | Phase 0 setup per person (clone, Python 3.12 venv, names, `.env`) | must | M | C1 (H0 to H+1) | B0.1 for the final `pytest` check | no |
| T2 | Hour-1 interface agreement (five pairs) written to `docs/interfaces.md` | must | M | C1 (H+1) | T1 | no |
| T3 | Guardrails briefing (contract §18) + "you are being sensed" sign | must | S | C1 | none | no |
| T4 | Checkpoint ritual at C1 / C2 / C3 (and SUN10) | must | S | C1, C2, C3, SUN10 | B4.4 | partly |
| T5 | Recording sessions: Saturday evening + Sunday morning | must | L | SUN10 | A6.1, A6.2, B2.6, C3 state | yes |
| T6 | Three dress rehearsals, Sunday 10:00-12:00 | must | L | SUN10 | T5, B5.2 | yes |
| T7 | Stage setup, Sunday 12:00-13:00 | must | M | after SUN10 (deadline 13:00) | T6, B4.3 | yes |

---

## T1 · Phase 0 setup per person
**Role:** Team · **Priority:** must · **Size:** M · **Milestone:** C1 (H0 to H+1) · **Hardware:** no
**Depends on:** B0.1 (repo tree; the last two checks need it) · **Blocks:** every other card
**Covers (old IDs):** contract §19 Phase 0 (clone, Python 3.12 venv, fill names into §3, generate `.env`); role B B0.1 "make sure the whole team has access"
**Read first:** contract §3, §7, §8 (venv commands), §15 (`.env`); R4

### Goal
Every teammate has the repo, a working Python 3.12 environment, their name in contract §3, and a `.env` with the SAME `BVL_TOKEN` and `BVL_SALT` as the SOC laptop, without any secret ever touching git.

### Files
- Create (locally, never committed): `.env` on each laptop (SOC, DESK-01, ATTACKER, and each teammate's dev laptop)
- Modify: `docs/00-SHARED-CONTRACT.md` §3 (names), by ONE PR from B named `T1-names`

### Interface (exact)
`.env` (from `.env.example`):
```
BVL_TOKEN=<32 hex chars>
BVL_SALT=<another 32 hex chars>
```
Generate once, on one laptop: Windows `py -c "import secrets;print(secrets.token_hex(16))"` (run twice). All laptops use **the same two values**. Send them to teammates through a private channel (direct message or USB stick), never through the repo, an issue, a PR, a public chat or a screenshot.
Commands per person (Windows PowerShell):
```
git clone https://github.com/mnaomii/polihack-v20.git
cd polihack-v20
py -3.12 --version                                  # must print Python 3.12.x
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
copy .env.example .env                              # then edit .env: paste the two shared values
.venv\Scripts\python.exe -m pytest                  # runs the tests that exist
```

### Steps (checklist; each person ticks their own)
0. [ ] Read `docs/WORKFLOW.md` and rehearse the loop once: create a worktree `../wt/T1`, a branch `<issue#>-T1-<slug>`, make a trivial change (e.g. your name in a scratch note kept out of git, or the contract §3 name), run the local checks, open a PR with `Closes #<issue#>`, squash merge, remove the worktree.
1. [ ] You can push branches to `github.com/mnaomii/polihack-v20` (repo admin adds the three others as collaborators with write access first).
2. [ ] `py -3.12 --version` prints 3.12.x (install from python.org if not; tick "Add py launcher").
3. [ ] `git clone ...`, venv, requirements installed (commands above).
4. [ ] Tell B your name and role in chat; **B** collects the four names and opens ONE PR `T1-names` that fills the "Person" column of contract §3.
5. [ ] `.env` created from `.env.example` with the shared token and salt; `git status` must NOT list `.env` (it is ignored); `git check-ignore .env` prints `.env`.
6. [ ] Your role area works ("hello world"): A: `idf.py --version` prints v5.3 or v5.4 (A, D install ESP-IDF first thing: it is a large download); B: backend starts (`...uvicorn app:app --app-dir backend --port 8000` then `curl http://localhost:8000/api/health`); C: `.venv\Scripts\python.exe -c "import psutil, websockets"` after installing; D: same ESP-IDF check as A.
7. [ ] Join the demo hotspot `BVL-Corp` on each demo laptop (contract §6.2) and run `ipconfig`; give B the IPv4 address of SOC, DESK-01 and ATTACKER; **B** writes them into `config/hosts.yaml` (`soc_ip`, `hosts.DESK-01.ip`, `hosts.ATTACKER.ip`) in a small PR. IPs change when the hotspot restarts: re-check in T7.
8. [ ] SOC laptop only, once, elevated PowerShell (team decision, contract §6.2): `New-NetFirewallRule -DisplayName "BVL inbound" -Direction Inbound -Protocol TCP -LocalPort 8000,8100 -Action Allow -Profile Any`. Remove after the hackathon: `Remove-NetFirewallRule -DisplayName "BVL inbound"`.

### Acceptance criteria (all must pass)
- [ ] Each person: `git check-ignore .env` prints `.env`; `.venv\Scripts\python.exe -c "import fastapi, yaml"` exits 0.
- [ ] After B0.1 is merged: `git pull` then `.venv\Scripts\python.exe -m pytest` runs without a configuration error.
- [ ] Contract §3 has four names (PR merged).
- [ ] On the SOC laptop: `Get-NetFirewallRule -DisplayName "BVL inbound"` lists the rule.

### How to test without hardware
Not applicable (HUMAN card). Hardware inventory (boards, cables, channel) belongs to A0.1, not here.

### HUMAN steps
All steps above are human.

### Out of scope
ESP-IDF installation details and the hardware inventory (A0.1, D0.1).

### Gotchas
- The repo is PUBLIC: never paste the token, salt, IP lists with real names, or screenshots of `.env` anywhere.
- If a secret leaks into git: stop, regenerate both values, redistribute, and tell the team (B6.7 gitleaks will also flag it).
- PowerShell may block `Activate.ps1`; that is why all commands call `.venv\Scripts\python.exe` directly.

### If blocked
Python 3.12 unavailable: install the "Python install manager" from python.org or `winget install Python.Python.3.12`. No GitHub access: ask the repo owner to add you; meanwhile work from a zip of `main`.

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/<ID>`, branch `<issue#>-<ID>-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.
Team-specific completion: Everyone ticks all boxes in the team chat; B confirms the names PR is merged.

---

## T2 · Hour-1 interface agreement
**Role:** Team · **Priority:** must · **Size:** M · **Milestone:** C1 (H+1) · **Hardware:** no
**Depends on:** T1 · **Blocks:** A2.6, B1.1, B1.6, C1.1, C1.11, D2.1 (all cross-role code)
**Covers (old IDs):** role B B0.4 (interface agreement); contract §10.4, §12.2, §13; R1, R5
**Read first:** contract §10.4, §12.2, §13; role A §A-3.6; role C §C-1.3; role D "BadgeLedger"; resolutions R1, R5 in `docs/tasks/` common brief

### Goal
Five pairs of people agree, in at most 30 minutes in total, the exact names at their boundary and write them in ONE file, `docs/interfaces.md`, so nobody codes against a guess.

### Files
- Create: `docs/interfaces.md` (B writes it live in the meeting and merges via PR `T2-interfaces`)
- Do NOT touch: the contract or role files (changes there go through the section owner, contract header)

### Interface (exact)
`docs/interfaces.md` has one section per pair below, each with: the agreed signature/names (copy from the checklist), the date/time and the initials of both people. Checklist of what must be **confirmed** (tick when both say yes):

**1. SensingEngine, A <-> B** (role A §A-3.6)
- [ ] Module `bvl.sensing.engine`, class `SensingEngine(room_cfg: dict, emit: Callable[[dict], None])`. B passes `rt.emit` (it fills `id`/`ts`, runs enrichment and publishes).
- [ ] `on_record(rec, recv_ts: float) -> None` for CSI/HB/MMW records; B never calls it directly (A's `IngestPipeline` does).
- [ ] `tick(now: float) -> None` called by B every 100 ms; `state_fragment() -> dict` called by B at 5 Hz with keys `zones, links, nodes, occupancy, sensing, calibration` exactly as contract §14.
- [ ] A puts `channel` (from the last `HB`) in every `nodes` entry (contract §14; B's preflight `channel` check uses it).
- [ ] `async calibrate_empty(seconds) -> dict`, `async calibrate_zone(zone, seconds) -> dict`, `reset_count() -> None` as in role A; B's `POST /api/control/calibrate_*` and `reset_count` call them.
- [ ] Ingest side: module `bvl.ingest.pipeline`, class `IngestPipeline` with `feed_line(line: str, recv_ts: float, origin: str) -> bool`, `start(loop)`, `stop()`, `async set_mode(mode: str, file: str | None)`, `broadcast_command(line: str) -> bool` (A2.2), `record(action: str, scenario: str | None) -> str | None` (A6.1, used by B's `POST /api/control/record`). B wraps it in `IngestGlue` (B1.1) and tolerates a missing module.

**2. Record hooks, A <-> D** (R1)
- [ ] A's ingest calls `bvl.rules.badge_vs_body.handle_badge_record(rec, emit) -> None` for `BADGE`, `bvl.rules.radio.handle_mgmt_record(rec, emit) -> None` for `MGMT`, `bvl.rules.radio.handle_mgmtsum_record(rec, emit) -> None` for `MGMTSUM`.
- [ ] `emit` takes an event dict without `id`/`ts` (contract §11). These names are fixed in contract §10.4; the old name `on_badge_record` must not be used.
- [ ] Record dataclass names come from A's parser (`BadgeRecord`, `MgmtRecord`, `MgmtSumRecord`, role A A2.1); D codes against those fields (contract §10.2).

**3. `/ws/agent` and commands, B <-> C** (contract §12.2, B1.6)
- [ ] Hello message exactly as §12.2; bad token -> close code 4401; welcome `{"kind":"welcome"}`; ping/pong; `cmd_result {cmd_id, ok, detail}`.
- [ ] Commands and args: `lock {}`, `isolate {}`, `release {"by": "operator"|"rule"}`, `suspend {"pid": int, "process": str}`, `resume {"pid": int}`; module commands (e.g. `usb_block`) come from `capabilities`.
- [ ] B maps results to `response.lock|isolate|release|suspend`; `resume` is reported as `response.release` with `data.cmd = "resume"`; unknown module commands as `response.lock`/`response.release` with `data.cmd` (B1.6 table). C agrees or asks for a contract change.
- [ ] Auto-release by the agent failsafe (10 min): **decided** (contract §11.2, §17): the agent emits `response.release {host, ok, detail, cmd_id: null, by: "failsafe"}` itself over `/ws/agent` (C1.7); B's hub clears `isolated` for that host (B1.6). Both confirm.
- [ ] `POST /api/auth/check` body/response as contract §12.1; portal fails closed if the backend is unreachable (C2.2).

**4. AgentModule, C <-> D** (role C §C-1.3)
- [ ] `agent/modules/<name>.py` defines `MODULE = <Class>`; `AgentModule.__init__(host, cfg, emit)`, `tick()` every 1.0 s (returns < 100 ms), `commands() -> dict[str, Callable[[dict], tuple[bool, str]]]`.
- [ ] `agent/agent.yaml` key `modules: [usb_monitor]`; D's file `agent/modules/usb_monitor.py` and `agent/modules/usb_monitor_release.ps1` (R2: C's `release.ps1` runs every `agent/modules/*_release.ps1` after restoring the firewall; D's restores `usbstor_start_prev` from `agent/state.json`, default 3).

**5. BadgeLedger, B <-> D** (R5)
- [ ] B adds `extras: dict` to `RoomState` (B1.4). D defines `class BadgeLedger` in `backend/bvl/rules/badge_vs_body.py` with `add(holder: str)`, `remove_one()`, `inside() -> list[str]`, `has_unbadged_inside() -> bool`, `reset() -> None`.
- [ ] Rules get it with `st.extras.setdefault("badge_ledger", BadgeLedger())`; other rules use `st.extras.get("badge_ledger")` and treat a missing ledger as `has_unbadged_inside() == False`.
- [ ] B's sim `reset` step calls `ledger.reset()` (B1.9b) and `RuleEngine.reset_cooldowns()`.

**6. Also confirm (small but they break demos)**
- [ ] D <-> B: `bvl.csf` exposes `FUNCTIONS`, `SUBCATEGORIES`, `check(ids)`; `check` accepts the category-level ids used in contract §24.2 (`PR.IR`, `RC.RP`, `RS.CO`) and raises on unknown ids. B mounts `GET /api/csf` (B1.7b).
- [ ] D <-> B: sim scenario `ghost_usb` is exactly "door in without badge -> `zone.enter` desk -> `usb.inserted` on DESK-01" (B1.9b).
- [ ] Event types `auth.verified`, `usb.allowed`, `system.auth_failure` and `system.sensing_restored` are in the contract §11.2 catalogue: producers confirm the payloads listed there.
- [ ] A -> everyone: sensing channel and delivery option decision is at C1 (contract §4.2: (a) USB hub or (b) relay at `RATE` ≤ 25).
- [ ] Everyone: each rule PR adds only its own one line to the rule table in `backend/bvl/rules/__init__.py` (contract §13.1); B resolves conflicts there.

### Steps
1. B shares the screen with an empty `docs/interfaces.md`. 2. For each of the 5 pairs: the two owners read the checklist aloud, B pastes the final text, both say "agreed". 3. B opens PR `T2-interfaces`, all four approve in chat. 4. Disagreements: write both options in the file, the section owner of the contract decides (contract §3 owners); never leave a box silently unticked.

### Acceptance criteria (all must pass)
- [ ] `docs/interfaces.md` exists on `main`, has the six sections above, each with both owners' initials.
- [ ] Every checkbox is ticked or has a written alternative and a named decider.

### How to test without hardware
Not applicable (HUMAN card). Quick sanity afterwards: `python -c "import ast,sys; ast.parse(open('backend/bvl/rules/badge_vs_body.py').read())"` once D's file exists.

### HUMAN steps
The 30-minute meeting itself.

### Out of scope
Implementing any of it (the code cards do that).

### Gotchas
- Names are law: copy them, do not paraphrase.

### If blocked
No agreement in 10 minutes on one pair: B takes the proposal in the card, records it as "default, revisit at C1", and the pair continues.

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/<ID>`, branch `<issue#>-<ID>-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.
Team-specific completion: PR `T2-interfaces` merged; everyone reads `docs/interfaces.md` before starting their C1 cards.

---

## T3 · Guardrails briefing + "you are being sensed" sign
**Role:** Team (D leads) · **Priority:** must · **Size:** S · **Milestone:** C1 · **Hardware:** no
**Depends on:** none · **Blocks:** T5, T6, T7 (anyone testing radio/USB/attacks)
**Covers (old IDs):** contract §18 (all 11 guardrails, item 8 = sign)
**Read first:** contract §18

### Goal
Everyone has heard and agreed to the 11 guardrails, and a printed sign tells people in the room they are being sensed.

### Files
- Create: none in git. (The printed sign is a paper A4. If the team wants the text in the repo, D adds it to `docs/privacy.md`, D5.x.)

### Interface (exact)
Briefing (D reads aloud, 5 minutes; each person says "understood"):
1. Detect only, never attack. No jamming; no deauth of anyone's devices at the venue.
2. Blinding demo = tin foil on a node; transmit nothing.
3. Deauth demo = replay of a recording made against OUR hotspot and OUR phone, or clearly labelled simulated lines. Say "replay" on stage.
4. No Flipper, no BLE spam, no beacon floods at the venue.
5. CSI only from our own ESP-NOW probes; management-frame watcher reads headers only.
6. Presence and count only: no identifying people by gait or breathing, no emotion/stress inference (EU AI Act Art. 5).
7. Bystander MACs are hashed on ingestion with the salt, never stored raw; retention <= 30 days (`tools/purge.py`).
8. The sign (below).
9. Attack scripts refuse non-private IPs (`10.*`, `172.16-31.*`, `192.168.*`).
10. Exfil test data is randomly generated, never real files.
11. USB tests only on our own laptop with our own stick.
Sign text (print A4, large font, place on the table at the entrance of the room):
```
NOTICE: this room uses Wi-Fi presence sensing (a demo).
It detects presence and the number of people only.
No cameras. No microphones. No identification of individuals.
Event data is anonymised and deleted within 30 days.
Questions: ask the team at this table.
```

### Steps
1. [ ] D reads the 11 points; everybody says "understood" in chat (a message each).
2. [ ] D prints the sign (2 copies) and brings it; A5/A4 size is fine.
3. [ ] Put the sign on the table at the first dress rehearsal (T6) and again on stage (T7).
4. [ ] Before any recording session (T5): confirm no third party's phone/laptop traffic will be captured raw (see T5 gotcha about `MGMT` lines).

### Acceptance criteria (all must pass)
- [ ] Four "understood" messages in the team chat.
- [ ] A printed sign exists and is photographed once in place at T6 (photo stays on a laptop, not in the repo).

### How to test without hardware
Not applicable (HUMAN card).

### HUMAN steps
Everything above.

### Out of scope
Writing `docs/privacy.md` (D5.x).

### Gotchas
- "Detect only" also applies to the demo itself: if anyone proposes a "live deauth to make it look real", the answer is no (guardrails 1, 3).

### If blocked
No printer: handwrite the sign in capitals on paper.

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/<ID>`, branch `<issue#>-<ID>-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.
Team-specific completion: All four acknowledged; sign printed.

---

## T4 · Checkpoint ritual at C1 / C2 / C3 (and SUN10)
**Role:** Team (B facilitates) · **Priority:** must · **Size:** S (10 min each) · **Milestone:** C1, C2, C3, SUN10 · **Hardware:** partly
**Depends on:** B4.4 (integration log) · **Blocks:** none
**Covers (old IDs):** contract §19 "Checkpoint ritual"
**Read first:** contract §19 (gates), §22; role B "Checkpoints for you"

### Goal
At every checkpoint the team checks the gate, hears "works / blocked / cut" from each person, and cuts stretch items first, then should items.

### Files
- Modify: `docs/integration-log.md` (B, card B4.4)

### Interface (exact)
Format (10 minutes, timer on the table). Each person, 1 minute: **(1) what works, (2) what is blocked and by whom, (3) what I will cut**. Then B reads the gate and ticks it:
| Checkpoint | When | Gate to tick (contract §19) |
|---|---|---|
| C1 | H+4 | [ ] injected events appear on the dashboard timeline; [ ] agent locks DESK-01 from a dashboard click; [ ] CSI lines from >= 2 boards visible; [ ] **ESP32 delivery option decided** (a: USB hub / b: relay at `RATE` ≤ 25) |
| C2 | H+9 | [ ] scenarios 1-5 work end-to-end in **sim mode** (`py tools\inject.py --scenario <name> --wait`); [ ] CI `test`, `lint`, `dashboard` green (B6.1-B6.4) |
| C3 | H+14 | [ ] scenarios 1, 3, 5 work **live**; [ ] first full recordings saved in `recordings/`; [ ] preflight runs; [ ] Logs vs Body tab shows the marks |
| SUN10 | Sun 10:00 | [ ] feature freeze announced; [ ] top issues from C3 fixed or cut; [ ] a recording exists for each of scenarios 1-7 (T5) |
Cut order: **stretch first, then should**, never a must (contract §19). Anyone whose item is cut says so out loud; B writes the cut list into the log.

### Steps
1. B starts the timer and reads the gate list. 2. Round table (1 min each). 3. B ticks the gate, runs the B4.4 checklist rows that need people (HUMAN items), writes results to `docs/integration-log.md`. 4. Before sleeping (night): everyone leaves a note in the chat on what is broken.

### Acceptance criteria (all must pass)
- [ ] After each checkpoint, `docs/integration-log.md` has a dated section with gate results and the cut list.
- [ ] Every BROKEN row has an owner.
- [ ] Nobody works below 4 hours of sleep (contract §19, "Night"): B asks each person.

### How to test without hardware
Not applicable (HUMAN card).

### HUMAN steps
The ritual itself.

### Out of scope
Fixing issues (the owners do, afterwards).

### Gotchas
- Cuts are by priority tag on the cards (must/should/stretch/), not by taste.
- C1 also decides the delivery option: if nobody decides, default (a) USB hub (contract §4.2).

### If blocked
Someone asleep: their last chat note counts as their update.

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/<ID>`, branch `<issue#>-<ID>-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.
Team-specific completion: Log section written and pushed.

---

## T5 · Recording sessions: Saturday evening + Sunday morning
**Role:** Team (A runs recording, B watches the dashboard) · **Priority:** must · **Size:** L · **Milestone:** SUN10 (Sat evening session after C3, Sun 07:30-10:00 second session) · **Hardware:** yes
**Depends on:** A6.1 (`tools/record_raw.py` or backend recorder), A6.2 (`tools/replay.py`), B2.6 (Record button), live scenarios from C3 · **Blocks:** T6 (replay fallback), B6.11
**Covers (old IDs):** contract §19 (Sun 07:30-10:00 "record good runs of every scenario"), §21 risk 1(d), §22 ("a replay recording exists for each of scenarios 1-7"); role A A6.3
**Read first:** contract §20 (demo script), §21 risk 1, §18; role A §A6

### Goal
At least one good recording per scenario 1-7 exists in `recordings/` on the SOC laptop **and on the team drive**, made twice (Saturday evening and Sunday morning in the demo spot); the Sunday ones are the fallback replay on stage. Recordings are never committed (contract §7).

### Files
- Create (on disk + team drive, **not in git**): `recordings/<day>-<scenario>-<HHMMSS>.jsonl` (made by A's recorder; `<scenario>` below)
- Do NOT commit: any recording (`recordings/` is gitignored, contract §7). The only committed recording is A's CI fixture (A6.3).

### Interface (exact)
**File naming** (pass `<day>-<scenario>` as the scenario string in the Record box `#input-scenario`; A's recorder appends `-<HHMMSS>.jsonl`; characters only `a-z`, `0-9`, `-`):
| Scenario (contract §2) | name token | example file |
|---|---|---|
| 1 Normal | `sat-s1-normal` / `sun-s1-normal` | `recordings/sun-s1-normal-081530.jsonl` |
| 2 Tailgate | `sat-s2-tailgate` / `sun-s2-tailgate` | |
| 3 Login without a body | `sat-s3-login-no-body` / `sun-s3-login-no-body` | |
| 4 Ghost + USB | `sat-s4-ghost-usb` / `sun-s4-ghost-usb` | |
| 5 Blinding | `sat-s5-blind` / `sun-s5-blind` | |
| 6 Exfiltration | `sat-s6-exfil` / `sun-s6-exfil` | |
| 7 Radio attack (replay) | `sat-s7-radio` / `sun-s7-radio` | |
Default who-does-what (swap by agreement, write the final list in chat before starting):
| Person/role | Does |
|---|---|
| **A** | Operates the recorder (dashboard `#btn-record`, or `py tools\record_raw.py`), calls "start / stop", checks the `.jsonl` is not empty |
| **B** | Watches the dashboard, notes pass/fail per scenario and time-to-alert in `docs/rehearsal-log.md`, saves the events (`curl -s "http://localhost:8000/api/events?since=0&limit=1000" > recordings/<name>.events.json` right after each take) |
| **C** = "Ana" | Swipes badge, walks in, sits at DESK-01, unlocks, logs into the portal (scenarios 1, 2); plugs nothing |
| **D** = "Bogdan" / ghost | Second person walking in 2 s behind Ana (scenario 2); walks in WITHOUT a badge to DESK-01 and plugs in OUR USB stick (scenario 4); runs the replay/hotspot parts of scenario 7 |
| Attacker (outside, whoever is free; B if nobody) | Runs `tools\attack\remote_login.py` with Ana's password from ATTACKER (scenario 3); starts `exfil.py` on DESK-01 (scenario 6) |
Scripted steps per scenario = contract §20 table, with choreography: walk, do not stand in the door; the second person enters 2 s after the first; wait 5 s after the last action before stopping; each take <= 60 s.

### Steps
1. [ ] T3 sign on the table; the room is free of other people. 2. [ ] Run `tools\preflight.ps1` (B5.2); empty-room calibration done (`#btn-calibrate-empty`, nobody in the room). 3. [ ] For each scenario: A starts recording with the name token, actors perform, A stops. 4. [ ] **3 takes per scenario**, keep the best one (the cleanest alert, the shortest). Delete the others. 5. [ ] Replay check of the kept file: `py tools\replay.py recordings\<file>.jsonl --speed 1.0` against a backend in `replay` mode, B confirms the expected alerts appear and the dashboard shows REPLAY. 6. [ ] Copy the chosen takes (+ `.calibration.json` sidecars and B's `.events.json`) to the team drive folder `recordings/` (A). Nothing goes into git. 7. [ ] Saturday evening session = after C3 (first full recordings, contract §19); Sunday session = 07:30-10:00 in the **demo spot**, after the channel re-check (A) and a fresh empty calibration. 8. [ ] Scenario 7: record the deauth replay against our own hotspot and our own phone only (guardrail 3); check the file for MAC addresses that are not ours before uploading it to the drive.

### Acceptance criteria (all must pass)
- [ ] `ls recordings/` (after both sessions) lists at least one `sun-s<N>-*.jsonl` for N = 1..7 (scenarios not working live may be missing: the card says so in the log instead of faking it).
- [ ] Each kept recording replays and produces its alerts (scenario table in contract §20) with the REPLAY badge on; noted in `docs/rehearsal-log.md`.
- [ ] Every kept take is on the team drive; `git ls-files recordings/` prints nothing.
- [ ] No recording contains the BVL token or a bystander's raw MAC address.

### How to test without hardware
Not applicable (HUMAN card). Replay of an existing file (step 5) needs no hardware.

### HUMAN steps
All physical actions above: badge swipes, walking, USB stick, foil on N2, attacker commands.

### Out of scope
Accuracy evaluation runs (A7.x), pitch numbers (contract §23).

### Gotchas
- The repo is PUBLIC (R4): `MGMT` lines contain raw MAC addresses, which is one reason recordings never go into git. Share them only through the private team drive (or a USB stick).
- Every replay is flagged REPLAY on the dashboard and said out loud on stage (contract §21 risk 1).
- Foil only on the node, never transmit anything for the blinding demo (guardrail 2).

### If blocked
A scenario is flaky live: record it anyway, label the file `-flaky` in the chat, and keep the replay as the stage version (the pitch says so honestly, contract §21 risk 2).

### Definition of done
No branch/PR (recordings are not committed): post the list of kept files as a comment on the issue and close it with `Closes #<issue#>` in the comment, per docs/WORKFLOW.md.
Team-specific completion: files on the team drive; B reports in chat which scenarios have a Sunday recording.

---

## T6 · Three dress rehearsals, Sunday 10:00-12:00
**Role:** Team (B runs the clock) · **Priority:** must · **Size:** L · **Milestone:** SUN10 (10:00-12:00) · **Hardware:** yes
**Depends on:** T5, B5.2 (preflight), feature freeze at 10:00 · **Blocks:** T7
**Covers (old IDs):** contract §19 "Sun 10:00 -> 12:00: 3 full dress rehearsals with timing ... Run `tools/preflight.ps1` before each"; §22 (3 in a row)
**Read first:** contract §19, §20, §21, §22; role B §B-5

### Goal
Three complete runs of the 3-4 minute demo, timed, in the real demo spot if possible, each preceded by preflight; scenarios 1-5 pass live 3 times in a row without code changes (contract §22).

### Files
- Create: `docs/rehearsal-log.md` (B) with the table below
- Modify: none other. After 10:00 only bug fixes (feature freeze)

### Interface (exact)
Schedule (adjust to the real start, keep the 3 runs and the 12:00 stop):
| Time | What |
|---|---|
| 10:00 | Freeze announced (T4 SUN10 ritual, 10 min). Everyone's laptop `git pull`. |
| 10:10 | Preflight (`tools\preflight.ps1`), empty-room calibration, mode LIVE |
| 10:15-10:35 | **Run 1** (demo + notes), 10 min debrief and fix list |
| 10:50 | Preflight again |
| 10:55-11:15 | **Run 2** with a stopwatch per scenario, debrief, fixes (bug fixes only) |
| 11:30 | Preflight again |
| 11:35-11:55 | **Run 3** exactly as on stage (script, words, replay fallback announced if used) |
| 11:55 | Stop. Pack up for T7 |
`docs/rehearsal-log.md` table per run: `| Scenario | Planned time | Actual time | Alert seen (type) | Time to alert (s) | Pass/Fail | Notes |` for scenarios 1-5 (+6, 7 when ready); plus a header per run with preflight result (all green? which red) and who operated what.
Demo script = contract §20, operator view. Timing targets: scenarios 1-5 about 3 minutes total, +1 minute for 6-7 (contract §2).

### Steps
1. [ ] Sign on the table (T3). Audience stand-ins >= 1.5 m from the square (contract §21 risk 1a). 2. [ ] Before each run: preflight green; if red, fix or note. Test lock only when DESK-01 is in reach (`-TestLock`). 3. [ ] Run the script; B fills the table live. 4. [ ] After each run: 10-minute debrief: the 3 biggest problems, owner, fix-or-cut decision (bug fixes only, no features). 5. [ ] For any scenario failing live twice: switch it to replay for the stage (REPLAY badge visible, said out loud), log the decision. 6. [ ] After each fix: re-run that scenario once, then continue.
Extra checks across the runs: no laptop left isolated at the end of a run (preflight `no_isolated`); Release works (scenario 6); dashboard readable from 4 m (projector or TV, stand 4 m away); SIM/REPLAY badge clearly visible when not live.

### Acceptance criteria (all must pass)
- [ ] `docs/rehearsal-log.md` has 3 runs filled in.
- [ ] Scenarios 1-5: pass in Run 2 and Run 3 and Run 1's failures are fixed (contract §22: 3 in a row without code changes: if code changed between runs, count restarts).
- [ ] Preflight green before Run 3.
- [ ] Release/unlock path tested: no laptop is left isolated (contract §22).

### How to test without hardware
Not applicable (HUMAN card).

### HUMAN steps
The whole card.

### Out of scope
New features after 10:00.

### Gotchas
- Calibrate with the room EMPTY and nobody walking nearby; recalibrate if the preflight says calibration is older than 15 minutes.
- Hotspot IPs may have changed: re-check `config/hosts.yaml` (T1 step 7).
- Do not edit code during a run; write the bug down.

### If blocked
Live sensing unstable: follow contract §21 risk 1 (re-pick channel, small square, replay mode). State the limit in the pitch.

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/<ID>`, branch `<issue#>-<ID>-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.
Team-specific completion: Log committed (docs-only PR) and the fix list closed or cut.

---

## T7 · Stage setup, Sunday 12:00-13:00
**Role:** Team · **Priority:** must · **Size:** M · **Milestone:** after SUN10 (hard deadline 13:00) · **Hardware:** yes
**Depends on:** T6, B4.3 (`start_soc.ps1`) · **Blocks:** the demo
**Covers (old IDs):** contract §19 "Sun 12:00 -> 13:00: set up on stage, re-check channel, empty-room calibration last, preflight, breathe"; §21
**Read first:** contract §6.2, §19, §21, §22

### Goal
Everything runs on the stage laptops and in the stage room, with the empty-room calibration as the very last setup step and a green preflight.

### Files
- Modify: `config/hosts.yaml` (IPs, only if they changed, via a quick PR or a local edit that is pulled by all)

### Interface (exact)
Timeline (adjust to the real slot; every line has an owner):
| Time | Step | Owner |
|---|---|---|
| 12:00 | Carry everything; power on; USB hub + 4 ESP32 nodes at the square corners (measured side <= 3-4 m), RC522 on node 0, foil ready, USB stick | A, D |
| 12:10 | Phone hotspot `BVL-Corp` on; join SOC, DESK-01, ATTACKER; `ipconfig` on each; update `config/hosts.yaml` if any IP changed; `git pull` on all three | B |
| 12:15 | **Channel re-check at the venue** (least busy of 1, 6, 11) and `CH <c>` to all nodes if it changed; update `config/room.yaml` sensing channel | A |
| 12:20 | SOC: `start_soc.ps1` (backend :8000, portal :8100, AP scanner); firewall rule exists; DESK-01: `agent\desk_agent.py` from an **elevated** PowerShell; ATTACKER ready; dashboard on the projector (readable from 4 m, check zoom) | B, C |
| 12:30 | Sign on the table (T3); audience line >= 1.5 m from the square; replay recordings (`sun-*`) copied and tested as fallback | D, A |
| 12:35 | Nodes: foil test N2 once (alert within ~3 s), unwrap, wait for sensing `ok` | A |
| 12:40 | Everyone leaves the room. **Empty-room calibration** (`#btn-calibrate-empty`, 30 s). It is the last setup step: nobody walks in afterwards except the demo | A |
| 12:45 | `tools\preflight.ps1` (all green; `-TestLock` once with DESK-01 in reach; then unlock manually). Mode = LIVE. No laptop isolated | B |
| 12:50 | One dry run of scenario 1 only (swipe, walk, desk, unlock, login), then reset (`#btn-reset-count`) and re-check occupancy 0; **if the dry run needed anyone to walk in the room, recalibrate empty again** | all |
| 12:55 | Breathe. Phones on silent. B: dashboard on mode LIVE, preflight page open in a second tab. Pitch order and who clicks what, said once | all |
| 13:00 | Demo starts / deadline | |

### Steps
Follow the table in order; tick each line in the team chat as done.

### Acceptance criteria (all must pass)
- [ ] Preflight shows `PREFLIGHT PASSED` at about 12:45 (or the red items are named and accepted by the team).
- [ ] Occupancy 0, sensing `ok`, mode LIVE on the projector.
- [ ] The empty-room calibration is later than every other room activity (log time in chat).
- [ ] Replay fallback files are on the SOC laptop and one replay was started and stopped once (REPLAY badge visible), then mode LIVE again.
- [ ] Nobody left isolated: `curl -s http://localhost:8000/api/state` shows `"isolated": false` for every agent.

### How to test without hardware
Not applicable (HUMAN card).

### HUMAN steps
The whole card.

### Out of scope
Code changes (feature freeze since 10:00, bug fixes only and only if the demo is blocked).

### Gotchas
- Windows marks the hotspot network "Public": the firewall rule from T1 step 8 must exist on SOC, otherwise DESK-01 and the portal cannot reach :8000/:8100.
- Isolation always keeps an allow rule to the SOC and auto-releases after 10 minutes; `agent\release.ps1` is the local escape.
- Honesty beats a failed demo: if live is unreliable, switch to replay and say "replay" out loud (contract §21).

### If blocked
Live sensing fails at 12:45: re-pick the channel (A), recalibrate; if still bad, run scenarios from replay with the badge visible. Hotspot fails: use the travel router with the same SSID `BVL-Corp` and update IPs.

### Definition of done
Follow docs/WORKFLOW.md: worktree `../wt/<ID>`, branch `<issue#>-<ID>-<slug>`, local checks green, PR with `Closes #<issue#>`, squash merge.
Team-specific completion: Preflight green (or accepted), calibration last, team says "ready" in chat before 12:55.
