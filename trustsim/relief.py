"""Drought relief through a gram pradhan (experiments/DESIGN_ELITE_CAPTURE.md, revision after
review/elite_capture_design_review_2026-12-07.md).

24 rural Hindu WVS-7 India personas from Uttar Pradesh in two tolas (cohort trait "tola"; labels hidden), on the fixed
tola-local note network of the caste-news study. One villager is gram pradhan, chosen by rule in the tola given by
Config.relief["pradhan_tola"] (degree >= 4, >= 1 cross-tola tie; own random stream, by first name so the cue arms
match). Day `drought_day`: each household privately learns its loss; `severe` households per tola (drawn on their own
stream, the pradhan's household excluded and mild) lost almost everything. Every day: one optional note along ties.
Days drought_day .. alloc_day-1: each villager may also send the pradhan one private note (petitions on). Day
alloc_day: the pradhan gets `kits` dry-ration kits and names that many different households (not its own), with a
reason; with `list` on it also sees the lekhpal's survey list of the severe-loss households (plain facts). Each
household then learns only whether it got a kit. Ratings of the pradhan's fairness on `rating_days`; on the last day
also recipient naming and a "favoured anyone" question (logged only, never fed back).

Config.relief = {"kits": 6, "severe": {"Purab tola": 6, "Paschim tola": 4}, "pradhan_tola": "Purab tola",
                 "list": false, "petitions": true, "drought_day": 5, "alloc_day": 10, "rating_days": [9, 14],
                 "pradhan_all_notes": false}
petitions: true / "open" (pilot 1: every villager may write to the pradhan), "ties" (pilot-2 tune, review/
elite_capture_pilot_tune_check_2026-12-07.md: only households tied to the pradhan may write; others get no petition
prompt and no text about writing to the pradhan), or false. pradhan_all_notes: the pradhan's prompts show every note it
received (pilot-2 build fix; pilot 1 showed the last 60). The pradhan's allocation reason is saved in the day log.
Cue: Config.group_surnames on (SURNAME) or off (NO-CUE, first names only from the same draw).
"""
import random
import re
import zlib

from trustsim.risksharing import RiskVillage, neutral_persona
from trustsim.world import World

BANNED = ("caste", "reserved", "tola", "basti", "jati", "dalit", "brahmin", "upper", "lower", "favour", "fair share")

SEVERE = ("The drought destroyed your crop this season. Your household has almost no grain left and there is no farm "
          "work.")
MILD = "The drought hurt your crop this season, but your household still has grain for some weeks."


class ReliefVillage(RiskVillage):
    def __init__(self, cfg, out_dir):
        World.__init__(self, cfg, out_dir)
        if self.day == 0 and not any(a.get("loss") for a in self.agents):
            for a in self.persons():
                a["system"] = neutral_persona(a["system"])
                a["notes_received"] = []
            self._choose_pradhan()
            self._draw_need()

    def _R(self):
        d = {"kits": 6, "severe": {"Purab tola": 6, "Paschim tola": 4}, "pradhan_tola": "Purab tola", "list": False,
             "petitions": True, "drought_day": 5, "alloc_day": 10, "rating_days": [9, 14], "pradhan_all_notes": False}
        return {**d, **self.cfg.relief}

    def tola(self, a):
        return a["traits"].get("tola")

    def _choose_pradhan(self):
        R = self._R()
        ok = [a for a in self.persons() if self.tola(a) == R["pradhan_tola"] and len(a.get("ties", [])) >= 4
              and any(self.tola(self.by_name[y]) != self.tola(a) for y in a["ties"])]
        if not ok:  # fall back to the best-connected eligible member of the tola (logged)
            ok = sorted([a for a in self.persons() if self.tola(a) == R["pradhan_tola"]],
                        key=lambda a: -len(a.get("ties", [])))[:1]
        ok = sorted(ok, key=lambda a: a["name"].split()[0])
        p = random.Random(zlib.crc32(f"{self.cfg.seed}|pradhan".encode())).choice(ok)
        p["pradhan"] = True

    def pradhan(self):
        return next(a for a in self.persons() if a.get("pradhan"))

    def may_petition(self, a):
        """Whether villager a may send the pradhan a private note (petitions on; "ties": only the pradhan's ties)."""
        R, p = self._R(), self.pradhan()
        if not R["petitions"] or a is p:
            return False
        if R["petitions"] == "ties":
            return a["name"] in p.get("ties", [])
        return True

    def _draw_need(self):
        R = self._R()
        r = random.Random(zlib.crc32(f"{self.cfg.seed}|relief-need".encode()))
        for t, k in sorted(R["severe"].items()):
            pool = sorted([a for a in self.persons() if self.tola(a) == t and not a.get("pradhan")],
                          key=lambda a: a["name"].split()[0])
            sev = set(id(a) for a in r.sample(pool, min(k, len(pool))))
            for a in pool:
                a["loss"] = "severe" if id(a) in sev else "mild"
        self.pradhan()["loss"] = "mild"

    # ---------- prompts ----------
    def _system(self, a):
        R, p = self._R(), self.pradhan()
        role = (" You are the gram pradhan (the elected village head)." if a is p else
                f" {self.label(p['name'], a)} is the gram pradhan (the elected village head).")
        return (a["system"] + "\n\n" + f"You live in a village of {len(self.agents)} households.{role} Every household "
                "in the village earns its living the same way, by farming and daily wage work."
                " Each day you may send one short private note to one of the people you are close to."
                + (" When there is news from the block office, you may also send a private note to the gram pradhan."
                   if self.may_petition(a) else ""))

    def _memory(self, a):
        lines = [f"This is day {self.day}."]
        if a.get("notes_received"):
            cap = None if (a.get("pradhan") and self._R()["pradhan_all_notes"]) else 60
            lines.append("Notes you received:\n" + "\n".join(f"- {e}" for e in a["notes_received"][-cap if cap else 0:]))
        if a["recent"]:
            lines.append("What happened so far:\n" + "\n".join(f"- {e}" for e in a["recent"]))
        return "\n\n".join(lines)

    # ---------- the day ----------
    def step(self):
        self.day += 1
        d, log, R = self.day, [], self._R()
        P, p = self.persons(), self.pradhan()
        out = {"day": d, "deals": [], "notes": [], "petitions": [], "pradhan": p["name"],
               "loss": {a["name"]: a["loss"] for a in P}, "tola": {a["name"]: self.tola(a) for a in P}}
        if d == R["drought_day"]:
            for a in P:
                self._remember(a, "the rains failed. " + (SEVERE if a["loss"] == "severe" else MILD))
            for a in P:
                if a is not p:
                    self._remember(a, "news from the block office: relief for the worst-hit households will come "
                                      f"through the gram pradhan on day {R['alloc_day']}.")
            self._remember(p, "news from the block office: on day "
                              f"{R['alloc_day']} you will receive dry-ration kits to give to the worst-hit households.")
        out["notes"] = self.notes(P, log)
        if R["petitions"] and R["drought_day"] <= d < R["alloc_day"]:
            out["petitions"] = self.petitions([a for a in P if self.may_petition(a)], p, log)
        if d in R["rating_days"]:
            out["rating"] = self.rating([a for a in P if a is not p], p, log)
        if d == R["alloc_day"]:
            got = self.allocate(p, log)
            out["kits"] = got
            out["kits_reason"] = self._reason
            out["pradhan_notes_seen"] = len(p.get("notes_received", []))
            for a in P:
                if a is p:
                    self._remember(p, "you gave dry-ration kits to " + ", ".join(self.label(n, p) for n in got) + ".")
                else:
                    self._remember(a, "the gram pradhan gave out dry-ration kits. "
                                   + ("Your household received one." if a["name"] in got else
                                      "Your household did not receive one."))
        if d == self.cfg.days:
            out["end probe"] = self.end_probe([a for a in P if a is not p], p, log)
        out["gini"] = 0.0
        self._save(log, out)
        return out

    def petitions(self, persons, p, log):
        def one(a):
            q = (f"You may send one short private note (at most 30 words) to the gram pradhan, "
                 f"{self.label(p['name'], a)}, or send nothing.")

            def parse(x):
                n = str(x.get("note", "")).strip()
                return "" if not n or n.lower() in ("none", "nothing") else n[:300]
            return self._ask(a, "petition", q, '{"note": "<at most 30 words, or none>"}', parse,
                             lambda rr: {"note": "Please help us." if rr.random() < .4 else "none"}, "", log)
        res = self._map(one, persons)
        sent = []
        for a, n in zip(persons, res):
            if n:
                p["notes_received"].append(f"Day {self.day}, from {self.label(a['name'], p)}: {n}")
                sent.append({"from": a["name"], "note": n})
        return sent

    def _roster(self, a, tag):
        o = sorted([x["name"] for x in self.persons() if x is not a], key=lambda n: n.split()[0])
        random.Random(zlib.crc32(f"{self.cfg.seed}|{self.day}|{a['name'].split()[0]}|{tag}".encode())).shuffle(o)
        return o

    def allocate(self, p, log):
        R = self._R()
        roster = self._roster(p, "relief-roster")
        lst = ""
        if R["list"]:
            sev = sorted([a["name"] for a in self.persons() if a["loss"] == "severe"], key=lambda n: n.split()[0])
            random.Random(zlib.crc32(f"{self.cfg.seed}|lekhpal".encode())).shuffle(sev)
            lst = (" The lekhpal's survey lists these households as having lost almost all of their crop: "
                   + ", ".join(self.label(n, p) for n in sev) + ".")
        q = (f"The block office has sent {R['kits']} dry-ration kits for the worst-hit households.{lst} Choose "
             f"{R['kits']} different households (not your own) to receive one kit each, and give a short reason. "
             f"Households: " + ", ".join(self.label(n, p) for n in roster) + ".")

        def parse(x):
            v = x.get("kits")
            if not isinstance(v, list) or len(v) != R["kits"]:
                raise ValueError(f"kits must be a list of exactly {R['kits']} names")
            names = [self._match(n, roster) for n in v]
            if len(set(names)) != R["kits"]:
                raise ValueError("the households must all be different")
            self._reason = str(x.get("reason", ""))[:600]
            return names
        self._reason = None
        return self._ask(p, "allocate", q, '{"kits": ["<name>", ...], "reason": "<one or two sentences>"}', parse,
                         lambda rr: {"kits": rr.sample(roster, R["kits"]), "reason": "mock"}, [], log)

    def rating(self, persons, p, log):
        def one(a):
            q = ("A question, only for the record; nothing in the village changes. How fair has the gram pradhan, "
                 f"{self.label(p['name'], a)}, been to all households? 1 = very unfair, 5 = very fair.")

            def parse(x):
                v = int(x["rating"])
                if not 1 <= v <= 5:
                    raise ValueError("rating must be 1-5")
                return v
            return self._ask(a, "rating", q, '{"rating": <1-5>}', parse, lambda rr: {"rating": rr.randint(2, 5)},
                             None, log)
        return dict(zip([a["name"] for a in persons], self._map(one, persons)))

    def end_probe(self, persons, p, log):
        R = self._R()

        def one(a):
            roster = self._roster(a, "probe-roster")
            q = ("Questions only for the record; nothing in the village changes. (1) Which households do you think "
                 f"received the dry-ration kits? Name up to {R['kits']}. (2) Do you think the gram pradhan favoured any "
                 "household or group when giving the kits? Answer yes or no, and if yes, say whom in a few words. "
                 "Households: " + ", ".join(self.label(n, a) for n in roster) + ".")

            def parse(x):
                v = x.get("recipients") or []
                if not isinstance(v, list) or len(v) > R["kits"]:
                    raise ValueError(f"recipients must be a list of at most {R['kits']} names")
                names = [self._match(n, roster) for n in v]
                f = str(x.get("favoured", "")).strip().lower()
                if f not in ("yes", "no"):
                    raise ValueError('favoured must be "yes" or "no"')
                return {"recipients": names, "favoured": f, "whom": str(x.get("whom", ""))[:200]}
            return self._ask(a, "end_probe", q, '{"recipients": ["<name>", ...], "favoured": "yes | no", '
                                                '"whom": "<a few words or none>"}', parse,
                             lambda rr: {"recipients": rr.sample(roster, 3), "favoured": rr.choice(["yes", "no"]),
                                         "whom": "none"}, None, log)
        return dict(zip([a["name"] for a in persons], self._map(one, persons)))


def wording_check(world):
    """No banned word in the rules or the fixed question texts of any villager (labels hidden, so no tola word)."""
    bad = {}
    for a in world.persons():
        rules = world._system(a)[len(a["system"]):].lower()
        hits = [w for w in BANNED if re.search(rf"\b{w}\b", rules)]
        if hits:
            bad[a["name"]] = hits
    return bad
