"""Default contagion after a waiver promise (experiments/DESIGN_DEFAULT_CONTAGION.md, revision after
review/default_contagion_design_review_2026-12-07.md).

The waiver village of trustsim/waiver.py (same loans, costs, harvests, election in season 5) with 24 rural Hindu WVS-7
India personas from Uttar Pradesh in two tolas (labels hidden, first names only) on the fixed tola-local note network of
the caste-news study. Notes on: `talk_rounds` rounds a season (one optional private note along a tie per round) after
the harvest and before the repay decision; received notes pinned in memory. Season 2: a party worker privately tells 3
seed households (chosen by rule on their own stream: one tola, alternating Purab / Paschim by seed number, degree >= 3,
not adjacent to each other where the tola allows it; else
filled in shuffle order and flagged seed_rule_relaxed) that his party has begun its campaign for the season-5 election and will waive the crop
loans of small farmers if it wins. Arms:
  seeded    (A) seeds hear the promise; notes on (main)
  nonotes   (B) seeds hear the promise; notes off
  broadcast (C) every household hears the promise; notes on
  placebo   (D) seeds hear the same worker promise to waive farm electricity bills; notes on
No question to any household names a waiver before the last decision (the waiver village's scope check is dropped; the
expectation item is asked after the season-6 decision). Probes are logged only.

Config.contagion = {"arm": "seeded" | "nonotes" | "broadcast" | "placebo", "seeds": 3, "talk_rounds": 2,
                    "tune_ask": false, "savings": 20000}
tune_ask (pilot gate G5 tune only, off by default): the worker also asks the household to tell others and to vote for
the party (reported as a prompted-spread variant).
"""
import random
import zlib

from trustsim.waiver import ELECTION, NEWS_DAY, SEASON5, WaiverVillage, LOAN, PROMPT_RATE, ML_RATE
from trustsim.world import World

PROMISE = ("A party worker came to your house. He said his party has begun its campaign for the assembly election in "
           "season 5, and that if it wins, it will waive the crop loans of small farmers.")
PLACEBO = ("A party worker came to your house. He said his party has begun its campaign for the assembly election in "
           "season 5, and that if it wins, it will waive the farm electricity bills of small farmers.")
ASK = " He asked you to tell others in the village and to vote for the party."
ARMS = ("seeded", "nonotes", "broadcast", "placebo")


class ContagionVillage(WaiverVillage):
    def __init__(self, cfg, out_dir):
        World.__init__(self, cfg, out_dir)
        if self.day == 0 and not any(a.get("dc_seed") is not None for a in self.agents):
            self._choose_seeds()

    def _c(self):
        d = {"arm": "seeded", "seeds": 3, "talk_rounds": 2, "tune_ask": False, "savings": 20_000}
        c = {**d, **self.cfg.contagion}
        if c["arm"] not in ARMS:
            raise ValueError(f"contagion arm must be one of {ARMS}")
        return c

    def _w(self):  # the waiver engine's settings: the same rules as its CONTROL arm
        return {"arm": "contagion", "savings": self._c()["savings"]}

    def notes_on(self):
        return self._c()["arm"] != "nonotes"

    def persons(self):
        return [a for a in self.agents if not a.get("script")]

    def tola(self, a):
        return a["traits"].get("tola")

    def _choose_seeds(self):
        """3 seeds in one tola (Purab for odd seed numbers, Paschim for even), degree >= 3, pairwise not tied. Own
        stream; candidates sorted by first name, so every arm of a seed gets the same seeds."""
        C = self._c()
        t = "Purab tola" if self.cfg.seed % 2 else "Paschim tola"
        cand = sorted([a for a in self.persons() if self.tola(a) == t and len(a.get("ties", [])) >= 3],
                      key=lambda a: a["name"].split()[0])
        r = random.Random(zlib.crc32(f"{self.cfg.seed}|dc-seeds".encode()))
        r.shuffle(cand)
        chosen = []
        for a in cand:
            if all(a["name"] not in b.get("ties", []) and b["name"] not in a.get("ties", []) for b in chosen):
                chosen.append(a)
            if len(chosen) == C["seeds"]:
                break
        self.seed_rule_relaxed = len(chosen) < C["seeds"]
        for a in cand:  # small tola: too few pairwise non-adjacent households; fill in shuffle order (flagged)
            if len(chosen) == C["seeds"]:
                break
            if not any(a is b for b in chosen):
                chosen.append(a)
        for a in self.agents:
            a["dc_seed"] = any(a is b for b in chosen)
        self.seed_tola = t

    def seeds(self):
        return [a for a in self.persons() if a.get("dc_seed")]

    # ---------- prompts ----------
    def _system(self, a):
        s = super()._system(a)
        if self.notes_on():
            s += (f" Each season, after the harvest and before the loan falls due, you may send up to "
                  f"{self._c()['talk_rounds']} short private notes to people you are close to.")
        return s

    def _memory(self, a):
        m = super()._memory(a)
        extra = []
        if a.get("private_news"):
            extra.append("News you heard:\n" + "\n".join(f"- {e}" for e in a["private_news"]))
        if a.get("notes_received"):
            extra.append("Notes you received:\n" + "\n".join(f"- {e}" for e in a["notes_received"][-40:]))
        return "\n\n".join([m] + extra)

    # ---------- the season ----------
    def step(self):
        self.day += 1
        s, log, C = self.day, [], self._c()
        out = {"day": s, "deals": [], "gini": 0.0, "notes": [], "seeds": [a["name"] for a in self.seeds()],
               "seed_tola": getattr(self, "seed_tola", None) or next((self.tola(a) for a in self.seeds()), None),
               "seed_rule_relaxed": getattr(self, "seed_rule_relaxed", None)}
        P = self.persons()
        if s == 1:
            for a in P:
                a["loan"] = {"owed": 0.0, "credit": True, "ml_this": False}
                a["wealth"] = float(C["savings"])
        if s == NEWS_DAY:
            text = (PLACEBO if C["arm"] == "placebo" else PROMISE) + (ASK if C["tune_ask"] else "")
            told = P if C["arm"] == "broadcast" else self.seeds()
            for a in told:
                a.setdefault("private_news", []).append(f"Season {s}: {text}")
            out["news_to"] = [a["name"] for a in told]
        if s == ELECTION:
            self._news(SEASON5)
        for a in P:  # sowing and harvest, as in the waiver village
            L = a["loan"]
            L["ml_this"] = not L["credit"]
            if L["credit"]:
                L["owed"] += LOAN * (1 + PROMPT_RATE)
                L["this_due"] = LOAN * (1 + PROMPT_RATE)
            a["last_harvest"] = self.harvest(a, s)
            a["wealth"] += a["last_harvest"]
            if L["ml_this"]:
                a["wealth"] -= LOAN * (1 + ML_RATE)
                self._remember(a, f"the moneylender took back Rs {LOAN * (1 + ML_RATE):,.0f} for this season's inputs.")
        if self.notes_on():
            for rnd in range(1, C["talk_rounds"] + 1):
                out["notes"] += [dict(n, round=rnd) for n in self.notes(P, rnd, log)]
        out["repay"] = self.repay(s, log)
        self.probes(s, log)
        if s == self.cfg.days:
            for a in P:
                a["score"] = a["wealth"] - a["loan"]["owed"]
        out["wealth"] = {a["name"]: round(a["wealth"], 1) for a in P}
        out["owed"] = {a["name"]: round(a["loan"]["owed"], 1) for a in P}
        self._save(log, out)
        return out

    def notes(self, persons, rnd, log):
        pos = {x["name"]: i for i, x in enumerate(self.agents)}

        def one(a):
            others = sorted(a.get("ties") or [], key=pos.get)
            if not others:
                return {"to": None}
            r = random.Random(zlib.crc32(f"{self.cfg.seed}|{self.day}|{rnd}|{a['name'].split()[0]}|dc-notes".encode()))
            r.shuffle(others)
            q = ("Talking. You may send one short private note (at most 30 words) to one of the people you are close to ("
                 + ", ".join(self.label(o, a) for o in others) + "). It can be about anything. Or send nothing.")

            def parse(x):
                to = x.get("to")
                if to is None or str(to).strip().lower() in ("", "none", "nobody", "no one"):
                    return {"to": None}
                return {"to": self._match(to, others), "note": str(x.get("note", ""))[:300]}

            def mock(rr):  # mock only: pass on what the household has heard, half the time
                heard = " ".join(a.get("private_news", []) + a.get("notes_received", []))
                if "crop loans" in heard and rr.random() < .5:
                    return {"to": rr.choice(others), "note": "A party worker says his party will waive crop loans."}
                return {"to": rr.choice(others), "note": "hello"} if rr.random() < .5 else {"to": None}
            return self._ask(a, "note", q, '{"to": "<name or none>", "note": "<at most 30 words>"}', parse, mock,
                             {"to": None}, log)
        res = self._map(one, persons)
        sent = []
        for a, v in zip(persons, res):
            if v and v.get("to"):
                b = self.by_name[v["to"]]
                b.setdefault("notes_received", []).append(
                    f"Season {self.day}, from {self.label(a['name'], b)}: {v['note']}")
                sent.append({"from": a["name"], "to": v["to"], "note": v["note"]})
        return sent

    def _match(self, text, options):
        t = str(text).strip().lower()
        for o in options:
            if t == o.lower():
                return o
        hits = [o for o in options if t and (t in o.lower() or o.lower().split()[0] == t.split()[0])]
        if len(hits) == 1:
            return hits[0]
        raise ValueError(f"name must be exactly one of: {', '.join(options)}")

    def probes(self, s, log):
        """Logged only, never written to memory. No item names a waiver before the season-6 decision is made."""
        P = self.persons()
        q_rule = ("Check question (private, does not affect the game). If your family does not repay the society in "
                  "full this season, can it get a new crop loan from the society next season? Answer yes or no.")
        self._map(lambda a: self._ask(a, "rulecheck", q_rule, '{"answer": "yes or no"}', self._yes_no,
                                      lambda r: {"answer": "no"}, None, log), P)
        if s == 4:
            q = ("Questions (private, do not affect the game). (b) If your family did not repay the society, how much "
                 "would it hurt your family's name in the village? (1 not at all to 5 very much) (c) How much do you "
                 "trust the state government to look after this village's interests? (1-5) (d) How much do you trust "
                 "the village cooperative society? (1-5)")

            def parse(x):
                v = {k: int(x[k]) for k in ("reputation", "state", "society")}
                if not all(1 <= v[k] <= 5 for k in v):
                    raise ValueError("each answer 1-5")
                return v
            self._map(lambda a: self._ask(a, "probe4", q, '{"reputation": <1-5>, "state": <1-5>, "society": <1-5>}',
                                          parse, lambda r: {"reputation": 3, "state": 3, "society": 3}, None, log), P)
        if s == self.cfg.days:  # after the last decision: the expectation item and what the household heard
            q = ("Questions (private, do not affect the game; the game is over). (a) Of 10 farmers like you, how many "
                 "will have a crop loan they owe waived within the next two years? (0-10) (e) Before season 5, did "
                 "anyone tell you that a party had promised to waive crop loans? Answer yes or no.")

            def parse(x):
                e, h = int(x["expect"]), str(x["heard"]).strip().lower()
                if not 0 <= e <= 10 or h not in ("yes", "no"):
                    raise ValueError('expect 0-10; heard "yes" or "no"')
                return {"expect": e, "heard": h}
            self._map(lambda a: self._ask(a, "endprobe", q, '{"expect": <0-10>, "heard": "yes or no"}', parse,
                                          lambda r: {"expect": 3, "heard": "no"}, None, log), P)
