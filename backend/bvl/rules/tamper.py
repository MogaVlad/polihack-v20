"""Sensor tamper rule: losing the sensor is itself a security event (cards A4.1, A4.2).

- ``alert.node_offline`` (medium): a node sent no line for ``silent_s``.
- ``alert.sensing_blinded`` (high), ``reason: "silent"``: two or more nodes
  silent at once, or one silent while the room is armed.

The rule reads only ``st.snapshot()`` (contract §14) and writes
``st.extras["blinded"]``; B's ``RoomState.snapshot()`` reports
``sensing: "blinded"`` from that flag. Time comes from ``now``.
CSF (contract §24.2): ``DE.CM-02``, ``PR.IR``.
"""

from __future__ import annotations

try:
    from bvl.core.engine import Rule
except ImportError:                      # until B1.5 is merged
    class Rule:                          # minimal stand-in with the contract §13.1 interface
        name = "base"
        subscribes: tuple[str, ...] = ()

        def on_event(self, ev, st, ctx):
            return None

        def on_tick(self, now, st, ctx):
            return None

        def on_auth_check(self, req, st, ctx):
            return None

CSF = ["DE.CM-02", "PR.IR"]
DEFAULTS = {"silent_s": 2.0, "rate_drop_ratio": 0.2, "rssi_drop_db": 15, "shield_s": 2.0, "restore_s": 5.0}
NODE_COOLDOWN_S = 30.0


def _cfg(ctx) -> dict:
    try:
        cfg = ctx.config("tamper") or {}
    except Exception:   # noqa: BLE001 - a missing block must never crash the rule
        cfg = {}
    return {key: cfg.get(key, default) for key, default in DEFAULTS.items()}


class TamperRule(Rule):
    name = "tamper"
    subscribes = ()                       # tick only

    def __init__(self):
        self._alerting: set[int] = set()  # node ids currently silent or shielded (A4.2 restores them)

    def _silent_nodes(self, snap: dict, now: float, silent_s: float) -> list[int]:
        silent = []
        for key, node in sorted((snap.get("nodes") or {}).items(), key=lambda kv: int(kv[0])):
            last = (node or {}).get("last_seen")
            if last is not None and now - last > silent_s:
                silent.append(int(key))
        return silent

    def on_tick(self, now: float, st, ctx) -> None:
        snap = st.snapshot()
        if snap.get("mode") == "sim":
            return
        cfg = _cfg(ctx)
        silent = self._silent_nodes(snap, now, float(cfg["silent_s"]))
        offline_ids = []
        for n in silent:
            self._alerting.add(n)
            if ctx.cooldown(f"node_offline:{n}", NODE_COOLDOWN_S):
                last = snap["nodes"][str(n)]["last_seen"]
                ev = ctx.alert(
                    "alert.node_offline", severity="medium", title=f"Node N{n} offline",
                    explanation=(f"Node N{n} stopped sending data: someone may have unplugged or jammed the sensor. "
                                 "Losing visibility is treated as an intrusion signal."),
                    response="alert only", csf=list(CSF),
                    data={"node": n, "silent_s": round(now - last, 1)},
                )
                if isinstance(ev, dict) and ev.get("id"):
                    offline_ids.append(ev["id"])
        if len(silent) >= 2 or (silent and snap.get("armed")):
            if ctx.cooldown("blinded_silent", NODE_COOLDOWN_S):
                ctx.alert(
                    "alert.sensing_blinded", severity="high", title="Sensing blinded: nodes silent",
                    explanation=("Several sensor nodes went silent at once (or the room is armed): the room can no "
                                 "longer be watched. Losing visibility is treated as an intrusion signal."),
                    response="alert only", csf=list(CSF),
                    data={"reason": "silent", "nodes": list(silent)}, related=offline_ids,
                )
            st.extras["blinded"] = True
