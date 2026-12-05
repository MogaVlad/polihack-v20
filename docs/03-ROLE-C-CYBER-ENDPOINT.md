# Role C: Cyber, endpoint & digital access 🛡

> Give your AI this file **and** `00-SHARED-CONTRACT.md`. The contract wins if anything here disagrees with it. You own contract §17 (security of our own system) and review §24 (NIST CSF 2.0 mapping, owned by D).
> Note to the AI: all laptops are **Windows 10/11**, Python 3.12. Verify every Windows command on the real machine; some need an **elevated** (Run as administrator) PowerShell. Never run attack scripts against anything outside the demo LAN.

## Mission

You make the system **block**. You own everything that happens on and around the endpoint and the protected "AI system":
1. **Desk agent** on DESK-01: reports session events, executes containment (lock, suspend, isolate, release), detects data exfiltration.
2. **CorpAI portal**: the protected internal AI assistant. Its login asks the backend "is a body at the desk?" before letting anyone in.
3. **Rules**: Login-vs-Body, exfiltration, brute force.
4. **Attack simulation**: the scripts that play the attacker in scenarios 3 and 6.
5. **Agent plug-in point**: the module interface D's USB monitor plugs into (C1.11).
6. **Security of our own system**: token auth, password hashing, safe isolation.
7. **CSF review**: you review D's NIST CSF 2.0 mapping (`csf.py`, `docs/csf-coverage.md`, contract §24).

Brief mapping: "protecting digital infrastructure and AI systems against automated attacks and data leaks" is literally your role.

## What you own
- `agent/` (`desk_agent.py`, `agent.yaml`, `release.ps1`, `README.md`, `modules/` loader), **except** `agent/modules/usb_monitor.py` (D)
- `portal/` (`portal.py`, `templates/`, `static/`)
- `backend/bvl/rules/login_vs_body.py`, `exfil.py`, `bruteforce.py`
- `tools/attack/` (`remote_login.py`, `exfil.py`, `sink_server.py`, `bruteforce.py`, `_safety.py`)
- `config/portal_users.yaml`, `config/allowlist.yaml`
- Contract §17 (you review §24, owned by D)

## Dependencies
- **B** gives you `/ws/agent`, `/api/auth/check`, `/api/events`, the rule engine and sim mode. Until B is ready (≈C1), build the agent against a 20-line fake WebSocket server of your own.
- **A** gives you `st.body_in("desk")`; until then use sim mode (`tools/inject.py zone.enter --zone desk`).
- **D** writes `agent/modules/usb_monitor.py` against your module interface (C1.11) and owns `csf.py` (contract §24); deliver C1.11 early so D can build the USB monitor, and review D's CSF mapping.

---

## C-1. Desk agent (`agent/desk_agent.py`), runs on DESK-01

### Run model
- Python 3.12 + `psutil`, `websockets`, `pyyaml`.
- Started from an **elevated PowerShell in the logged-in user's session** (needed for firewall changes; `LockWorkStation` must run in the interactive session, so **not** as a Windows service / SYSTEM).
- Config `agent/agent.yaml`:
  ```yaml
  backend_ws: ws://192.168.43.10:8000/ws/agent
  soc_ip: 192.168.43.10
  host: DESK-01
  user: ana
  token_env: BVL_TOKEN          # read from .env next to the repo root
  isolation_failsafe_min: 10
  exfil:
    min_rate_bps: 2000000       # 2 MB/s
    sustain_s: 3
    sample_s: 1.0
  modules: [usb_monitor]        # optional modules from agent/modules/<name>.py (C1.11)
  ```

### Tasks

| ID | Task | Priority | Done when |
|---|---|---|---|
| C1.1 | WebSocket client with reconnect (exponential backoff 1→10 s), `hello` handshake (contract §12.2), `ping` every 5 s, command dispatcher replying `cmd_result` | must (C1) | Connects, survives backend restart |
| C1.2 | **lock**: `ctypes.windll.user32.LockWorkStation()`; reply ok/false | must (C1) | Dashboard button locks DESK-01 |
| C1.3 | **Session monitor**: every 0.5 s check whether `LogonUI.exe` is running (`psutil.process_iter(["name"])`). Running = locked screen. Transition locked→unlocked → event `auth.unlock {user}`; unlocked→locked → `auth.lock {user, by}` (`by: "bvl"` if we locked it in the last 3 s). No admin needed, no event-log auditing needed. Verify on the real laptop: some Windows builds keep LogonUI briefly after unlock; debounce 1 s | must | Unlock/lock events appear on the timeline |
| C1.4 | **suspend / resume** `{pid}`: `psutil.Process(pid).suspend()` / `.resume()`. Suspending (not killing) stops the upload at once and **preserves the process for forensics**. Refuse PIDs of critical system processes (pid < 10, `csrss.exe`, `wininit.exe`, `lsass.exe`, `services.exe`, `winlogon.exe`, the agent itself) | should | Upload stops within 1 s |
| C1.5 | **isolate** (see C-1.1 below) | should | DESK-01 can reach only the SOC |
| C1.6 | **release**: undo isolation exactly, resume suspended PIDs if asked | should | Internet works again |
| C1.7 | **Failsafe**: auto-release after `isolation_failsafe_min`, then emit `response.release {host, ok, detail, cmd_id: null, by: "failsafe"}` (contract §11.2, §17); `agent\release.ps1` restores firewall defaults from `agent/state.json` even if the agent is dead | should | Tested twice |
| C1.8 | **Exfiltration monitor** (C-1.2 below) → `net.upload_spike` events | should | Detects `tools/attack/exfil.py` within 5 s |
| C1.10 | **Real Windows security log**: the agent reads the Security event log (`Get-WinEvent -FilterHashtable @{LogName='Security'; Id=4624,4625,4800,4801}` via PowerShell, or pywin32 `win32evtlog`; needs elevation). 4625 → `auth.attempt {password_ok:false, kind:"windows"}`; 4624 with LogonType 2/7/10/11 only → `auth.attempt {password_ok:true, kind:"windows"}` (type 10 = RDP: a remote login while the desk is empty is exactly Login-vs-Body); 4800/4801 → confirm `auth.lock`/`auth.unlock`. Add `data.event_id`. 4800/4801 only appear if the audit policy "Other Logon/Logoff Events" is enabled: verify on DESK-01 first. Also add `data.logon_type` and **extend `LoginVsBodyRule`** to subscribe `auth.attempt`: a successful `kind: "windows"` logon while nobody is at the bound desk → `alert.login_no_body` + `lock` (the RDP case cannot be denied, only contained) | stretch | A real RDP/password logon shows up on the Logs vs Body tab, and an RDP logon to an empty desk raises `alert.login_no_body` |
| C1.11 | **Agent module plug-in point** (C-1.3 below): load the optional modules listed in `agent/agent.yaml` under `modules:` from `agent/modules/<name>.py`, call their `tick()` every 1.0 s, forward their events, add their commands to the agent's capabilities | must | A dummy module in a test emits an event every tick and the agent forwards it; a module raising in `tick()` does not stop the agent |

### C-1.1 Isolation on Windows (order matters)
Elevated, using PowerShell from Python (`subprocess.run(["powershell", "-NoProfile", "-Command", ...])`):
1. **Save current state** of all three profiles to `agent/state.json` (`Get-NetFirewallProfile | Select Name,Enabled,DefaultOutboundAction`).
2. Make sure the firewall is enabled: `Set-NetFirewallProfile -Profile Domain,Private,Public -Enabled True`.
3. **First** add allow rules so we never lose the agent:
   `New-NetFirewallRule -DisplayName "BVL-allow-soc" -Group "BVL" -Direction Outbound -RemoteAddress <soc_ip> -Action Allow -Profile Any`
   (+ an inbound twin only if needed).
4. **Then** block everything else outbound: `Set-NetFirewallProfile -Profile Domain,Private,Public -DefaultOutboundAction Block`.
5. Verify: `Test-NetConnection <soc_ip> -Port 8000` succeeds and `Test-NetConnection 1.1.1.1 -Port 443` fails (or the attacker sink IP fails). Report both in `cmd_result.detail`.

Release: restore saved `DefaultOutboundAction` per profile, `Remove-NetFirewallRule -Group "BVL"`, verify.

**Test early whether already-established TCP connections keep flowing after the policy change.** If they do, that's why C1.4 (suspend the process) exists: suspend + isolate together.

Pitch line (and honest limit): *"On a real network the same command would shut the switch port or move it to a quarantine VLAN, which an attacker with admin rights on the laptop cannot undo. The laptop firewall is our demo stand-in."*

### C-1.2 Exfiltration detection on the endpoint
Goal: catch "large upload to a destination we don't trust", attribute it to a process, and report it. No packet capture driver needed.

1. Every 1 s: `psutil.net_io_counters().bytes_sent` → host upload rate.
2. Every 1 s: for each process, `psutil.Process.io_counters()`. On Windows these counters include network I/O as well as file I/O (`write_bytes` / `other_bytes`); compute per-process write rate. **Verify this on the laptop**: run the exfil script and check its counters rise.
3. Trigger when host upload rate > `min_rate_bps` for `sustain_s` seconds.
4. Candidates = processes with the highest write rate that have an `ESTABLISHED` TCP connection (`psutil.net_connections(kind="tcp")`) to a remote address **not in `config/allowlist.yaml`**.
5. Emit `net.upload_spike` (contract §11.2) with pid, process name, exe path, remote ip/port, rate, bytes so far, `allowlisted: false`. Repeat at most every 10 s per pid while it continues.
6. If a matching connection is allowlisted (e.g. a backup to the SOC), emit nothing (or an `info` event at most). That's the "backups don't cause false alarms" answer.

`config/allowlist.yaml`:
```yaml
upload_allowlist:
  - {name: "SOC / backup server", cidr: "192.168.43.10/32"}
  - {name: "Microsoft update", domains: ["*.windowsupdate.com", "*.microsoft.com"]}   # resolved at agent start
```
Stretch: Npcap + scapy for exact per-destination byte counts (needs a driver install; only if time allows).

### C-1.3 Agent module plug-in point (C1.11)
The agent loads optional modules listed in `agent/agent.yaml` under `modules:` (e.g. `modules: [usb_monitor]`) from `agent/modules/<name>.py`. D's USB monitor (`agent/modules/usb_monitor.py`) is the first user. Interface (keep it exactly like this):
```python
# agent/modules/<name>.py
from typing import Callable
class AgentModule:
    name: str = "base"
    def __init__(self, host: str, cfg: dict, emit: Callable[[dict], None]) -> None: ...
    def tick(self) -> None: ...   # called every 1.0 s by the agent loop; must return within 100 ms; exceptions are caught and logged, never crash the agent
    def commands(self) -> dict[str, Callable[[dict], tuple[bool, str]]]:
        return {}               # optional extra agent commands, e.g. {"usb_block": fn}; each returns (ok, detail)
```
- Each module file defines `MODULE = <ClassName>`; the agent instantiates `MODULE(host, cfg, emit)`.
- `emit(event)` takes an event dict without `id`/`ts` (contract §11); the agent sends it over `/ws/agent` as `{"kind":"event","event":...}` with `host` set.
- Commands returned by `commands()` are added to the agent's `capabilities` in the `hello` message and dispatched like built-in ones (reply `cmd_result` with `ok`, `detail`).
- Done when: a dummy module in a test emits an event every tick and the agent forwards it; a module raising in `tick()` does not stop the agent.

---

## C-2. CorpAI portal (`portal/portal.py`, port 8100): the protected AI system

A small FastAPI + Jinja2 web app on the SOC laptop that stands for "the company's internal AI assistant". **No real LLM calls**: answers are canned/templated.

| ID | Task | Priority |
|---|---|---|
| C2.1 | Users in `config/portal_users.yaml` with **PBKDF2-SHA256** hashes (`hashlib.pbkdf2_hmac`, 200 000 iterations, random salt). Add a helper `py portal\hashpw.py` to create entries. Users: `ana` (bound to host DESK-01 / zone desk), `bogdan` | must |
| C2.2 | Login page → on POST: verify password locally; emit `auth.attempt`; **then call** `POST /api/auth/check {user, source_ip, kind:"web"}`; act on the decision: **allow** → session cookie (`HttpOnly`, `SameSite=Strict`, random 32-byte id, server-side session store); **deny** → page "Access blocked: physical presence at your workstation could not be verified. Security has been notified.". If the backend is unreachable or returns an error → **deny** (fail closed) | must |
| C2.3 | Logged-in page: chat-like UI with canned answers ("summarise Q3 report" → fake summary), clearly a mock | must |
| C2.6 | Rate limiting / lockout: ≥ 5 failed logins from one IP in 60 s → block that IP for 5 min at the portal + feed the bruteforce rule (C3.3) | should |

Design: simple, clean, generic brand ("CorpAI Assistant"); don't imitate any real product.

---

## C-3. Rules (backend, follow contract §13)

### C3.1 Login-vs-Body (`login_vs_body.py`), must
- `on_auth_check(req)`: look up the user's bound zone/host (`config/hosts.yaml` + `portal_users.yaml`).
  - `st.body_in(zone)` → `None` (no objection) and emit `auth.verified {user, host, zone}` "Login verified by physical presence" (contract §11.2; good for scenario 1's green story).
  - Else → `Decision("deny", "No one is physically at <host>")`, `ctx.alert("alert.login_no_body", severity="high", ...)`, and `ctx.command(host, "lock")` if `lock_on_deny`.
  - Explanation example: *"Ana's password was used from 192.168.43.23 while nobody was at her desk. Treating it as stolen credentials: login denied, DESK-01 locked."*
  - CSF: `PR.AA-03`, `DE.CM-03`, `DE.AE-03`; responses `RS.MI-01`.
- `on_event(auth.unlock)` from DESK-01 while `not st.body_in("desk")` for > 2 s → `alert.unlock_no_body` + `lock` (catches remote-desktop/automation unlocking a machine with nobody in front of it).
- Edge cases to handle: sensing `uncalibrated`/`blinded` → don't deny on missing presence alone; emit a medium alert "presence unavailable, login allowed with warning" (document this policy choice: availability vs security, say it in the pitch if asked). Sim mode works the same as live.

### C3.2 Exfiltration (`exfil.py`), should
- `on_event(net.upload_spike)` where `allowlisted == false`:
  - Desk zone **empty** → classification **"remote attacker / malware"**: `suspend` the pid, `isolate` the host, `alert.exfiltration` critical.
  - Body at desk **and** a valid badge for that person in the room → "insider or user action": isolate + alert high (don't suspend the user's process blindly? decide: suspend anyway, it's data loss; document).
  - Body at desk **without** any valid badge since the last entry → "physical intruder exfiltrating": suspend + isolate + critical, explanation tells security to go to the room.
- Explanation lists bytes sent before containment and the destination. CSF: `PR.DS-02`, `DE.CM-01`, `DE.CM-09`, `DE.AE-03`, `DE.AE-08`.
- Cooldown per host 60 s.

### C3.3 Brute force (`bruteforce.py`), should
- Count `auth.attempt` with `password_ok == false` per `source_ip`; ≥ `max_failures` in `window_s` → `alert.bruteforce` high, `Decision("deny")` for that IP for `block_s`. CSF: `PR.AA-03`, `DE.CM-01`, `DE.AE-02`.
- This is the "automated attacks" part of the brief.

Unit tests for every rule in `backend/tests/test_rules_c.py` (fake state with `body_in` toggled). Each rule PR adds only its own line to the rule table in `backend/bvl/rules/__init__.py` (contract §13.1); B resolves conflicts there.

---

## C-4. Attack simulation (`tools/attack/`), runs on ATTACKER (and DESK-01 for exfil)

All scripts import `_safety.py`, which **refuses any target IP that is not private** (`ipaddress.ip_address(x).is_private`) and prints what it is about to do. Guardrails §18.9–10.

| Script | Does | Priority |
|---|---|---|
| `remote_login.py --portal http://<soc>:8100 --user ana --password <pw>` | Logs into the portal from the attacker laptop with "stolen" credentials; prints the decision | must |
| `sink_server.py --port 9000` | On ATTACKER: HTTP server that accepts uploads and discards the bytes, printing the rate | should |
| `exfil.py --to http://<attacker>:9000/upload --mb 500` | On DESK-01: generates random bytes in memory (no real files) and uploads them in chunks over HTTP; this is the "malware" | should |
| `bruteforce.py --portal ... --user ana --wordlist small.txt` | 20 quick wrong passwords → triggers the bruteforce rule | should |

---

## C-6. Security of our own system (contract §17)

| ID | Task | Priority |
|---|---|---|
| C6.1 | Review B's token checks (`compare_digest`, 401/4401, `system.auth_failure` events) | must |
| C6.2 | Make sure no secrets are committed (`.env` ignored, example values obviously fake). Run `git log -p | Select-String BVL_TOKEN` style check before making the repo public | must |
| C6.3 | Write the "honest limits" answers for the pitcher: TLS, agent tamper-resistance, single SOC point of failure, what "isolation" means in production | must |
| C6.4 | Threat model of our own product (1 page, STRIDE-style: spoofed agent, fake sensor lines, replayed events, DoS by triggering isolation) and which mitigations exist | stretch |

---

## Checkpoints for you

| Checkpoint | You must have |
|---|---|
| **C1 (H+4)** | Agent connects to B's backend, dashboard button locks DESK-01, unlock/lock events on the timeline; module plug-in point (C1.11) ready for D |
| **C2 (H+9)** | Portal with presence-gated login; Login-vs-Body rule; `remote_login.py`; scenario 3 works in sim mode |
| **C3 (H+14)** | Exfil detection + suspend + isolate + release + failsafe; scenario 6 works in sim mode; scenario 3 works live |
| **Sun 10:00** | Bruteforce, limits answers for the pitch, review of D's CSF mapping; isolation/release rehearsed 3× on DESK-01 |

## When you are blocked
- Firewall commands fail → you're not elevated, or a company-managed laptop blocks policy changes: use another teammate's personal laptop as DESK-01.
- Per-process I/O counters don't show network bytes → attribute by connection only (the process with an established connection to a non-allowlisted IP during the spike).
- Backend not ready → fake WebSocket server + fake `/api/auth/check` returning deny/allow from a keyboard toggle.
