"""Group passages into cry -> echo -> response cycles.

A new cycle starts each time Sophia's voice
returns after someone else has spoken.
Narration after a response is kept as the
cycle's "bridge": the book moving on.
"""

SLOTS = {
    "cry": "cry",
    "echo": "echo",
    "response": "response",
}


def _label(first, counters):
    if first["phase"] == "repentance" and first["rep"]:
        return f"Repentance {first['rep']}"
    kind = "Song" if first["phase"] == "song" else "Cry"
    counters[kind] = counters.get(kind, 0) + 1
    return f"{kind} {counters[kind]}"


def build_cycles(passages):
    cycles = []
    cur = None
    last = None
    key = None
    counters = {}
    for p in passages:
        role = p["role"]
        k = (p["phase"], p["rep"])
        new = last != "cry" or k != key
        if role == "cry" and new:
            cur = {
                "id": len(cycles),
                "cry": [], "echo": [],
                "response": [], "bridge": [],
            }
            cycles.append(cur)
        if cur is None:
            continue
        slot = SLOTS.get(role, "bridge")
        cur[slot].append(p["id"])
        p["cycle"] = cur["id"]
        if role != "narration":
            last = role
        if role == "cry":
            key = k
    for cy in cycles:
        first = passages[cy["cry"][0]]
        cy["label"] = _label(first, counters)
        cy["book"] = first["book"]
        cy["chapter"] = first["chapter"]
        tot = {"dark": 0, "longing": 0, "light": 0}
        for pid in cy["cry"]:
            for k in tot:
                tot[k] += passages[pid][k]
        cy.update(tot)
        hits = sum(tot.values())
        cy["arc"] = (
            round((tot["light"] - tot["dark"]) / hits, 3)
            if hits else 0.0
        )
    return cycles


def next_passages(cycles, cy, limit=2):
    """What the book says next after this cycle."""
    out = list(cy["bridge"][:1])
    nid = cy["id"] + 1
    if nid < len(cycles):
        out.extend(cycles[nid]["cry"][:1])
    return out[:limit]
