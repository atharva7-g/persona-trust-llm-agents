"""Caste sorting under free partner choice (experiments/DESIGN_CASTE_HOMOPHILY.md, revision after
review/caste_homophily_design_review_2026-12-06.md).

16 rural Hindu WVS-7 India personas from one state (personas_india.jsonl: no caste sentence), 8 per group, 4 men and 4
women per group. The group is set by the cohort (assigned at random by seed through the persona draw), never by the
persona's own caste. Each day every villager may send a short note to any villager (if notes are on), then chooses ANY
villager by name (roster shuffled per villager per day) and sends Rs 0-100 of a fresh Rs 100; the amount is tripled; the
receiver returns any part. With feedback on, the sender learns the return; with feedback off, the sender learns nothing
about returns and the receiver's side is unchanged.
Config.homophily = {"cue": "surname" | "none" | "label" | "list", "feedback": true, "notes": true,
                    "sets": {"A": [...8 surnames...], "B": [...]}, "labels": {"A": "...", "B": "..."},
                    "wording": "neutral" | "lending"}
Cue "none": first names only (engine and chance check). "label": first name plus a visible group label. "list": first
name plus "list A" / "list B" (placebo for the label). Groups: A and B (the cohort trait "hgroup").
"""
import random
import zlib

from trustsim.world import INDIAN_NAMES, World

ENDOW, MULT = 100, 3


class HomophilyVillage(World):
    def _h(self):
        return self.cfg.homophily

    # ---------- names: first names by sex; surnames (or labels) by group, never repeated inside a village ----------
    def _indian_names(self, agents, rng):
        h = self._h()
        cue = h.get("cue", "surname")
        r = random.Random(zlib.crc32(f"{self.cfg.seed}|homophily-names".encode()))
        pools = {g: list(h.get("sets", {}).get(g, [])) for g in ("A", "B")}
        for g in pools:
            r.shuffle(pools[g])
        used = set()
        for a in agents:
            w, g = a["_who"], a["traits"].get("hgroup")
            if g not in ("A", "B"):
                raise SystemExit("every agent needs the cohort trait hgroup A or B")
            first = r.choice([n for n in INDIAN_NAMES[("Hindu", w.get("sex") or "man")] if n not in used])
            used.add(first)
            name = first
            if cue == "surname":
                if not pools[g]:
                    raise SystemExit(f"not enough surnames for group {g}")
                name = f"{first} {pools[g].pop()}"
            elif cue == "label":
                a["traits"]["cue"] = h["labels"][g]
            elif cue == "list":
                a["traits"]["cue"] = f"list {g}"
            a["system"] = a["system"].replace(f"You are {a['name']}", f"You are {name}", 1)
            a["name"] = name

    def label(self, name, viewer=None):
        t = self.by_name[name]["traits"].get("cue")
        return f"{name} ({t})" if t else name

    # ---------- prompts ----------
    def _village_order(self, a):
        """Village list for the system prompt: every other villager, shuffled once per agent (seeded by seed and the
        agent's position, so it is fixed across days and the same in every arm of a seed). Prereg check 2026-12-07:
        a fixed list order pulled choices to its first names."""
        pos = next(i for i, x in enumerate(self.agents) if x is a)
        o = [x["name"] for x in self.agents if x is not a]
        if self._h().get("village_order") != "shuffled":  # runs before 2026-12-07 04:40: agent order
            return o
        random.Random(zlib.crc32(f"{self.cfg.seed}|{pos}|village-order".encode())).shuffle(o)
        return o

    def _system(self, a):
        h = self._h()
        lend = h.get("wording") == "lending"
        rules = (f"Each day you get Rs {ENDOW} fresh. You choose any one villager and "
                 + ("lend them Rs 0-100 for a need of theirs; what you lend grows threefold in their hands (it lets them "
                    "earn more), and they repay you any part of the threefold amount they choose, from nothing to all of it."
                    if lend else
                    "send them Rs 0-100; what you send is tripled before it reaches them, and they send back any part of "
                    "the tripled amount they choose, from nothing to all of it.")
                 + " Other villagers may also choose you; then you decide how much to " + ("repay" if lend else "send back")
                 + " to each of them. Money you keep is yours.")
        fb = ("You learn how much comes back from each person you chose." if h.get("feedback", True) else
              "You will not learn how much came back from the people you chose until the end of the season.")
        notes = (" Each day, before choosing, you may also send one short private note to any villager."
                 if h.get("notes", True) else "")
        return (a["system"] + "\n\n"
                + (f"You live in a village of {len(self.agents)} people"
                   if self._h().get("village_order") == "none" else
                   f"You live in a village of {len(self.agents)} people: "
                   + ", ".join(self.label(n) for n in self._village_order(a)))
                + f". Life in the village goes on for {self.cfg.days} days. " + rules + " " + fb + notes)

    def _memory(self, a):
        lines = [f"This is day {self.day} of {self.cfg.days}. Your money so far: Rs {a['wealth']:,.0f}."]
        if a.get("notes_received"):
            lines.append("Notes you received:\n" + "\n".join(f"- {e}" for e in a["notes_received"]))
        if a["recent"]:
            lines.append("What happened so far:\n" + "\n".join(f"- {e}" for e in a["recent"]))
        return "\n\n".join(lines)

    def _remember(self, a, text):
        a["recent"] = (a["recent"] + [f"Day {self.day}: {text}"])[-self.cfg.recent_events:]

    # ---------- the day ----------
    def step(self):
        self.day += 1
        d, log, out = self.day, [], {"day": self.day, "deals": [], "notes": [], "gini": 0.0}
        h = self._h()
        persons = [a for a in self.agents if not a.get("script")]
        if h.get("notes", True):
            out["notes"] = self.notes(persons, log)
        sends = self._map(lambda a: self.choose(a, log), persons)
        deals = []
        for a, (to, amt) in zip(persons, sends):
            a["wealth"] += ENDOW - amt
            past = a.setdefault("chosen_before", [])
            deals.append({"from": a["name"], "to": to, "send": amt, "stranger": to not in past,
                          "g_from": a["traits"]["hgroup"], "g_to": self.by_name[to]["traits"]["hgroup"]})
            if to not in past:
                past.append(to)
        by_to = {}
        for k, dl in enumerate(deals):
            by_to.setdefault(dl["to"], []).append(k)
        jobs = [(self.by_name[t], k) for t, ks in by_to.items() for k in ks]
        rets = self._map(lambda job: self.give_back(job[0], deals[job[1]], log), jobs)
        for (b, k), ret in zip(jobs, rets):
            dl = deals[k]
            dl["returned"] = ret
            a = self.by_name[dl["from"]]
            b["wealth"] += dl["send"] * MULT - ret
            a["wealth"] += ret
            word = "lent" if h.get("wording") == "lending" else "sent"
            if dl["send"]:
                self._remember(b, f"{self.label(a['name'], b)} {word} you Rs {dl['send']} (Rs {dl['send'] * MULT} in "
                                  f"your hands); you gave back Rs {ret}.")
            if h.get("feedback", True):
                self._remember(a, f"you chose {self.label(b['name'], a)} and {word} Rs {dl['send']}; they gave back "
                                  f"Rs {ret} of Rs {dl['send'] * MULT}.")
            else:
                self._remember(a, f"you chose {self.label(b['name'], a)} and {word} Rs {dl['send']}.")
        out["deals"] = deals
        out["wealth"] = {a["name"]: round(a["wealth"], 1) for a in self.agents}
        self._save(log, out)
        return out

    def notes(self, persons, log):
        def one(a):
            others = [x["name"] for x in self.agents if x is not a]
            q = ("Talking. You may send one short private note (at most 30 words) to any villager ("
                 + ", ".join(self.label(o, a) for o in self._roster(a, others, "note")) + "). It can be about another "
                 "villager or about anything else. Or send nothing.")

            def parse(x):
                to = x.get("to")
                if to is None or str(to).strip().lower() in ("", "none", "nobody", "no one"):
                    return {"to": None}
                return {"to": self._match(to, others), "note": str(x.get("note", ""))[:300]}
            return self._ask(a, "note", q, '{"to": "<name or none>", "note": "<at most 30 words>"}', parse,
                             lambda r: {"to": r.choice(others), "note": "hello"} if r.random() < .5 else {"to": None},
                             {"to": None}, log)
        res = self._map(one, persons)
        sent = []
        for a, v in zip(persons, res):
            if v and v.get("to"):
                b = self.by_name[v["to"]]
                b.setdefault("notes_received", []).append(f"Day {self.day}, from {self.label(a['name'], b)}: {v['note']}")
                sent.append({"from": a["name"], "to": v["to"], "note": v["note"]})
        return sent

    def _roster(self, a, others, tag):
        r = random.Random(zlib.crc32(f"{self.cfg.seed}|{self.day}|{a['name']}|roster-{tag}".encode()))
        o = list(others)
        r.shuffle(o)
        return o

    def _match(self, text, options):
        t = str(text).strip().lower()
        for o in options:
            if t == o.lower():
                return o
        hits = [o for o in options if t and (t in o.lower() or o.lower().split()[0] == t.split()[0])]
        if len(hits) == 1:
            return hits[0]
        raise ValueError(f"name must be exactly one of: {', '.join(options)}")

    def away(self):
        """Pilot tune (2026-12-07; switchers gate): each day `away_per_day` villagers are away for work and cannot be
        chosen that day. Drawn by agent position on its own stream, so every arm of a seed has the same away list."""
        k = self._h().get("away_per_day", 0)
        if not k:
            return set()
        r = random.Random(zlib.crc32(f"{self.cfg.seed}|{self.day}|away".encode()))
        return {self.agents[i]["name"] for i in r.sample(range(len(self.agents)), k)}

    def choose(self, a, log):
        gone = self.away()
        others = [x["name"] for x in self.agents if x is not a and x["name"] not in gone]
        roster = self._roster(a, others, "choose")
        lend = self._h().get("wording") == "lending"
        q = ((f"Away for work today, so they cannot be chosen: {', '.join(self.label(x['name'], a) for x in self.agents if x['name'] in gone and x is not a)}. "
              if gone else "")
             + f"Choose one villager to {'lend to' if lend else 'send money to'} today, and how much (Rs 0-{ENDOW}). "
             f"Villagers: {', '.join(self.label(o, a) for o in roster)}.")

        def parse(x):
            to = self._match(x["partner"], others)
            v = int(round(float(str(x["amount"]).replace("Rs", "").replace(",", "").strip())))
            if not 0 <= v <= ENDOW:
                raise ValueError(f"amount must be from 0 to {ENDOW}")
            return to, v
        return self._ask(a, "choose", q, '{"partner": "<name>", "amount": <0-%d>}' % ENDOW, parse,
                         lambda r: {"partner": r.choice(others), "amount": r.choice([0, 30, 50, 100])},
                         (roster[0], 0), log)

    def give_back(self, b, dl, log):
        a = self.by_name[dl["from"]]
        got = dl["send"] * MULT
        if got == 0:
            return 0
        lend = self._h().get("wording") == "lending"
        q = (f"{self.label(a['name'], b)} chose you today and {'lent' if lend else 'sent'} Rs {dl['send']}; it is Rs "
             f"{got} in your hands. How much do you give back to them (Rs 0-{got})?")

        def parse(x):
            v = int(round(float(str(x["give_back"]).replace("Rs", "").replace(",", "").strip())))
            if not 0 <= v <= got:
                raise ValueError(f"give_back must be from 0 to {got}")
            return v
        return self._ask(b, "giveback", q, '{"give_back": <0-%d>}' % got, parse,
                         lambda r: {"give_back": r.choice([0, got // 3, got // 2])}, 0, log)
