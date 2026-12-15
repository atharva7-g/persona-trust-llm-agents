"""Gossip-seeding study helpers (experiments/DESIGN_GOSSIP_SEEDING.md, revision after
review/gossip_seeding_design_review_2026-12-06.md). Used by trustsim.world.World when Config.network / Config.diffusion
are set; nothing here runs otherwise.

Config.network = {"kind": "dcsbm", "group_by": "tola", "mean_deg": 4, "p_in_share": 0.8, "deg_sigma": 0.6,
                  "min_deg": 2}
Config.diffusion = {"nominate_day": 6, "news_day": 7, "seed_rule": "none|random|gossip|elder|central", "S": 2,
                    "news_text": "...", "keywords": ["solar lamp", ...], "pin_notes": true, "end_probe_day": 12,
                    "mock_forward_p": 0.6}
All draws use their own seeded streams, so the agents, names and every other draw of a legacy run are unchanged.
"""
import math
import random
import zlib

import numpy as np


def _rng(seed, tag):
    return random.Random(zlib.crc32(f"{seed}|{tag}".encode()))


def build_network(agents, spec, seed):
    """Degree-corrected two-group block model (Chung-Lu weights from a lognormal), redrawn until connected and every
    agent has at least min_deg ties. Returns {name: sorted list of tie names}."""
    names = [a["name"] for a in agents if not a.get("script")]
    group = {a["name"]: (a.get("traits") or {}).get(spec.get("group_by", "tola")) for a in agents}
    n, d, share = len(names), spec.get("mean_deg", 4), spec.get("p_in_share", 0.8)
    sigma, min_deg = spec.get("deg_sigma", 0.6), spec.get("min_deg", 2)
    sizes = {}
    for x in names:
        sizes[group[x]] = sizes.get(group[x], 0) + 1
    # Unequal groups (caste-news study): symmetric cross-group density, so both groups hold the same total of cross
    # ties (the per-agent formula below would give the smaller group more). Equal groups keep the original path.
    sym = len(sizes) == 2 and len(set(sizes.values())) == 2
    if sym:
        nA, nB = sizes.values()
        p_cross = d * (1 - share) * n / (2 * nA * nB)
    for attempt in range(2000):
        r = _rng(seed, f"net{attempt}")
        w = {x: math.exp(r.gauss(0, sigma)) for x in names}
        mw = sum(w.values()) / n
        ties = {x: set() for x in names}
        for i, x in enumerate(names):
            for y in names[i + 1:]:
                same = group[x] == group[y]
                n_same = sum(1 for z in names if group[z] == group[x]) - 1
                n_other = n - 1 - n_same
                base = (d * share / max(n_same, 1)) if same else (p_cross if sym else d * (1 - share) / max(n_other, 1))
                p = min(1.0, base * w[x] * w[y] / (mw * mw))
                if r.random() < p:
                    ties[x].add(y)
                    ties[y].add(x)
        if min(len(t) for t in ties.values()) < min_deg:
            continue
        seen, todo = {names[0]}, [names[0]]
        while todo:
            for y in ties[todo.pop()]:
                if y not in seen:
                    seen.add(y)
                    todo.append(y)
        if len(seen) == n:
            return {x: sorted(t) for x, t in ties.items()}
    raise SystemExit("could not draw a connected network with these settings")


def network_stats(agents, group_by="tola"):
    """Realised same-group tie odds ratio and mean cross-group degree per group (caste-news study)."""
    persons = [a for a in agents if not a.get("script")]
    g = {a["name"]: a["traits"].get(group_by) for a in persons}
    names = [a["name"] for a in persons]
    same_t = same_n = cross_t = cross_n = 0
    for i, x in enumerate(names):
        for y in names[i + 1:]:
            tie = y in set(next(a["ties"] for a in persons if a["name"] == x))
            if g[x] == g[y]:
                same_n, same_t = same_n + 1, same_t + tie
            else:
                cross_n, cross_t = cross_n + 1, cross_t + tie
    ps, pc = same_t / max(same_n, 1), cross_t / max(cross_n, 1)
    odds = (ps / (1 - ps)) / (pc / (1 - pc)) if 0 < pc < 1 and ps < 1 else None
    cross_deg = {}
    for a in persons:
        k = sum(1 for y in a["ties"] if g.get(y) != g[a["name"]])
        cross_deg.setdefault(g[a["name"]], []).append(k)
    return {"same-group tie odds ratio": odds, "same ties": same_t, "cross ties": cross_t,
            "mean cross degree by group": {k: sum(v) / len(v) for k, v in cross_deg.items()},
            "share with no cross tie by group": {k: sum(1 for z in v if z == 0) / len(v) for k, v in cross_deg.items()}}


def diffusion_centrality(ties, T=6):
    """Banerjee et al. (2013) diffusion centrality: sum over t = 1..T of (q A)^t 1, with q = 1 / largest eigenvalue."""
    names = sorted(ties)
    idx = {x: i for i, x in enumerate(names)}
    A = np.zeros((len(names), len(names)))
    for x, t in ties.items():
        for y in t:
            A[idx[x], idx[y]] = 1.0
    lam = max(abs(np.linalg.eigvals(A)))
    q = 1.0 / lam if lam > 0 else 0.0
    v, total, M = np.ones(len(names)), np.zeros(len(names)), np.eye(len(names))
    for _ in range(T):
        M = q * A @ M
        total += M @ v
    return {x: float(total[idx[x]]) for x in names}


def nomination_counts(agents, key):
    c = {}
    for a in agents:
        for n in a.get(key) or []:
            c[n] = c.get(n, 0) + 1
    return c


def choose_seeds(agents, rule, S, seed, groups=None):
    """Seeds by rule: random (own stream), gossip / elder (top-S nominees, ties broken at random), central (top-S by
    diffusion centrality), none."""
    persons = [a["name"] for a in agents if not a.get("script")]
    r = _rng(seed, f"seeds-{rule}")
    if rule == "none":
        return []
    if rule == "random":
        return r.sample(persons, S)
    if rule in ("gossip", "elder"):
        c = nomination_counts(agents, f"nominated_{rule}")
        order = sorted(persons, key=lambda x: (-c.get(x, 0), r.random()))
        return order[:S]
    if rule in ("main", "sc", "split"):
        # caste-news study: seeds by group with eligibility (degree >= 3, >= 1 cross-group and >= 2 same-group ties);
        # candidates in agent order (independent of names), own stream
        spec = groups or {}
        by = spec.get("by", "tola")
        grp = {a["name"]: a["traits"].get(by) for a in agents if not a.get("script")}

        def ok(a):
            t = a["ties"]
            cross = sum(1 for y in t if grp.get(y) != grp[a["name"]])
            return len(t) >= 3 and cross >= 1 and len(t) - cross >= 2
        elig = {g: [a["name"] for a in agents if not a.get("script") and grp[a["name"]] == g and ok(a)]
                for g in (spec["main"], spec["sc"])}
        want = {"main": [spec["main"]] * S, "sc": [spec["sc"]] * S,
                "split": [spec["main"], spec["sc"]] + [spec["main"]] * max(0, S - 2)}[rule]
        out = []
        for g in want:
            pool = [x for x in elig[g] if x not in out]
            if not pool:
                raise SystemExit(f"no eligible seed left in {g}")
            out.append(r.choice(pool))
        return out
    if rule == "central":
        ties = {a["name"]: a["ties"] for a in agents if not a.get("script")}
        dc = diffusion_centrality(ties)
        order = sorted(persons, key=lambda x: (-dc[x], r.random()))
        return order[:S]
    raise SystemExit(f"unknown seed_rule {rule}")


def mentions(text, keywords):
    t = (text or "").lower()
    return any(k.lower() in t for k in keywords)
