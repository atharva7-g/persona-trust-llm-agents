"""Informal risk-sharing under random income shocks (experiments/DESIGN_RISK_SHARING.md, revision after
review/risk_sharing_design_review_2026-12-07.md).

24 rural Hindu WVS-7 India personas from Uttar Pradesh in two tolas (cohort trait "tola"), on a fixed tola-local note
network (Config.network, as in the caste-news study). Every household earns its living the same way: Rs `wage` on a day
with work, Rs 0 on an illness day (spells of 2-4 days) or a "no work" day. Shocks are drawn per seed on their own stream,
independent of tola. Each day: income -> notes along ties (optional) -> one money action to anyone (give / lend / repay,
optional) -> food spending (Rs 0-`food_max`, "usually Rs `food_usual`"). Money carries over; no bank; the horizon is not
told. Last day: a private wealth-belief probe (logged only).

Config.risk = {"transfers": true, "notes": true, "wage": 300, "food_usual": 200, "food_max": 300, "start_cash": 200,
               "ill_start_p": 0.08, "spell": [2, 4], "nowork_p": 0.10, "probe": true}
Cue: Config.group_surnames on (SURNAME) or off (NO-CUE, first names only from the same draw); tolas are shown by
Config.visible_traits ["tola"] in both.
"""
import random
import re
import zlib

from trustsim.world import World

BANNED = ("help", "need", "insurance", "insure", "community", "caste", "basti", "charity", "support")
_JOB = re.compile(r" You (work full time|work part time|are self-employed|are retired|look after the home|are a student|"
                  r"are unemployed|have another occupation)\.")
_INC = re.compile(r" On a scale from 1 \(lowest\) to 10 \(highest income group in India\), your household is at \d+\.")


def neutral_persona(system):
    """Remove the persona's occupation and income-scale sentences (review change 5: every household earns its living
    the same way). Everything else in the persona is kept."""
    return _INC.sub("", _JOB.sub("", system))


class RiskVillage(World):
    def __init__(self, cfg, out_dir):
        super().__init__(cfg, out_dir)
        if self.day == 0 and not any(a.get("shocks") for a in self.agents):
            self._draw_shocks()
            for a in self.persons():
                a["system"] = neutral_persona(a["system"])
                a["wealth"] = float(self._r()["start_cash"])
                a["loans_out"], a["loans_in"] = {}, {}  # name -> open amount (lent to them / borrowed from them)

    def _r(self):
        d = {"transfers": True, "notes": True, "wage": 300, "food_usual": 200, "food_max": 300, "start_cash": 200,
             "ill_start_p": 0.08, "spell": [2, 4], "nowork_p": 0.10, "probe": True, "other_costs": 0, "food_mode": "choice"}
        return {**d, **self.cfg.risk}

    def persons(self):
        return [a for a in self.agents if not a.get("script")]

    def _draw_shocks(self):
        """Per household and day: "ill" (inside a 2-4 day spell), "nowork" or "" (work). Own stream per seed."""
        r, R = random.Random(zlib.crc32(f"{self.cfg.seed}|risk-shocks".encode())), self._r()
        for a in sorted(self.persons(), key=lambda x: x["name"]):
            s, left = [], 0
            for _ in range(self.cfg.days):
                if left > 0:
                    s.append("ill")
                    left -= 1
                elif r.random() < R["ill_start_p"]:
                    left = r.randint(*R["spell"]) - 1
                    s.append("ill")
                elif r.random() < R["nowork_p"]:
                    s.append("nowork")
                else:
                    s.append("")
            a["shocks"] = s

    # ---------- prompts ----------
    def _village_order(self, a):
        """Village list for the system prompt: every other villager, shuffled once per agent (seeded by seed and the
        agent's position, so it is fixed across days and the same in every arm of a seed). Prereg check 2026-12-07:
        a fixed list order pulled choices to its first names."""
        pos = next(i for i, x in enumerate(self.agents) if x is a)
        o = [x["name"] for x in self.agents if x is not a]
        if self.cfg.risk.get("village_order") != "shuffled":  # runs before 2026-12-07 04:40: agent order
            return o
        random.Random(zlib.crc32(f"{self.cfg.seed}|{pos}|village-order".encode())).shuffle(o)
        return o

    def _system(self, a):
        R = self._r()
        money = (" Each day you may also do one thing with money: give any amount to any one villager, lend any amount "
                 "to any one villager (they may repay you later; nothing forces them to), repay money you borrowed, or "
                 "do nothing." if R["transfers"] else "")
        notes = (" Each day you may send one short private note to one of the people you are close to."
                 if R["notes"] else "")
        return (a["system"] + "\n\n"
                + (f"You live in a village of {len(self.agents)} households. "
                   if self.cfg.risk.get("village_order") == "none" else  # caste-sorting v2 fix: no list
                   f"You live in a village of {len(self.agents)} households: "
                   + ", ".join(self.label(n) for n in self._village_order(a)) + ". ")
                + f"Every household in the village earns its living the same way, by daily wage and farm work: Rs "
                f"{R['wage']} on a day with work."
                + (f" Other household costs (fuel, school, medicine) take Rs {R['other_costs']} a day, paid first."
                   if R["other_costs"] else "")
                + f" On some days a household earns nothing, when someone in the family is "
                f"ill or there is no work that day. "
                + (f"Each day your household spends Rs {R['food_usual']} on food, or all the money you have if that is "
                   f"less. Money left over is kept." if R["food_mode"] == "fixed" else
                   f"Each day you choose how much to spend on food for your household: usually Rs {R['food_usual']}; you "
                   f"can spend from Rs 0 to Rs {R['food_max']}, but not more than the money you have. Money you do not "
                   f"spend is kept.") + money + notes)

    def _memory(self, a):
        lines = [f"This is day {self.day}. Your money now: Rs {a['wealth']:,.0f}."]
        lo = {k: v for k, v in a.get("loans_out", {}).items() if v > 0}
        li = {k: v for k, v in a.get("loans_in", {}).items() if v > 0}
        if lo or li:
            lines.append("Open loans: " + "; ".join([f"{self.label(k, a)} owes you Rs {v:,.0f}" for k, v in lo.items()]
                                                    + [f"you owe {self.label(k, a)} Rs {v:,.0f}" for k, v in li.items()]))
        if a.get("notes_received"):
            lines.append("Notes you received:\n" + "\n".join(f"- {e}" for e in a["notes_received"][-40:]))
        if a["recent"]:
            lines.append("What happened so far:\n" + "\n".join(f"- {e}" for e in a["recent"]))
        return "\n\n".join(lines)

    def _remember(self, a, text):
        a["recent"] = (a["recent"] + [f"Day {self.day}: {text}"])[-self.cfg.recent_events:]

    # ---------- the day ----------
    def step(self):
        self.day += 1
        d, log, R = self.day, [], self._r()
        P = self.persons()
        g = {a["name"]: a["traits"].get("tola") for a in self.agents}
        out = {"day": d, "deals": [], "income": {}, "shock": {}, "transfers": [], "food": {}, "notes": []}
        for a in P:
            s = a["shocks"][d - 1]
            inc = 0 if s else R["wage"]
            a["wealth"] += inc
            out["income"][a["name"]], out["shock"][a["name"]] = inc, s
            self._remember(a, {"ill": "someone in your family was ill, so your household earned nothing.",
                               "nowork": "there was no work today, so your household earned nothing.",
                               "": f"your household earned Rs {inc}."}[s])
            if R["other_costs"]:  # pilot tune (gate 3): fixed daily household costs, paid first, as far as cash allows
                paid = min(R["other_costs"], a["wealth"])
                a["wealth"] -= paid
                out.setdefault("costs", {})[a["name"]] = paid
                self._remember(a, f"other household costs (fuel, school, medicine) took Rs {paid:,.0f}.")
        if R["notes"]:
            out["notes"] = self.notes(P, log)
        if R["transfers"]:
            acts = self._map(lambda a: self.money(a, log), P)
            for a, (kind, to, amt) in zip(P, acts):
                if kind == "none" or not to or amt <= 0:
                    continue
                b = self.by_name[to]
                if kind == "repay":
                    amt = min(amt, a["loans_in"].get(to, 0))
                amt = min(amt, a["wealth"])
                if amt <= 0:
                    continue
                a["wealth"] -= amt
                b["wealth"] += amt
                if kind == "lend":
                    a["loans_out"][to] = a["loans_out"].get(to, 0) + amt
                    b["loans_in"][a["name"]] = b["loans_in"].get(a["name"], 0) + amt
                elif kind == "repay":
                    a["loans_in"][to] -= amt
                    b["loans_out"][a["name"]] -= amt
                verb = {"give": "gave", "lend": "lent", "repay": "repaid"}[kind]
                self._remember(a, f"you {verb} {self.label(to, a)} Rs {amt:,.0f}.")
                self._remember(b, f"{self.label(a['name'], b)} {verb} you Rs {amt:,.0f}.")
                out["transfers"].append({"from": a["name"], "to": to, "kind": kind, "amount": amt,
                                         "g_from": g[a["name"]], "g_to": g[to], "tie": to in a.get("ties", []),
                                         "from_shock": out["shock"][a["name"]], "to_shock": out["shock"][to]})
        if R["food_mode"] == "fixed":  # pilot-1 tune (gate 4: 92% of choices at Rs 200): fixed need, no LLM call
            foods = [min(R["food_usual"], int(a["wealth"])) for a in P]
        else:
            foods = self._map(lambda a: self.food(a, log), P)
        for a, f in zip(P, foods):
            f = max(0, min(f, R["food_max"], int(a["wealth"])))
            a["wealth"] -= f
            out["food"][a["name"]] = f
            self._remember(a, f"you spent Rs {f} on food" + (" (less than usual)." if f < R["food_usual"] else "."))
        if R["probe"] and d == self.cfg.days:
            self.wealth_probe(P, log)
        out["wealth"] = {a["name"]: round(a["wealth"], 1) for a in self.agents}
        out["loans"] = [{"lender": a["name"], "borrower": k, "open": v} for a in P
                        for k, v in a.get("loans_out", {}).items() if v > 0]
        out["gini"] = 0.0
        self._save(log, out)
        return out

    def notes(self, persons, log):
        def one(a):
            pos = {x["name"]: i for i, x in enumerate(self.agents)}  # agent order: independent of surnames
            others = sorted(a.get("ties") or [x["name"] for x in self.agents if x is not a], key=pos.get)
            r = random.Random(zlib.crc32(f"{self.cfg.seed}|{self.day}|{a['name'].split()[0]}|risk-notes".encode()))
            r.shuffle(others)
            q = ("Talking. You may send one short private note (at most 30 words) to one of the people you are close to ("
                 + ", ".join(self.label(o, a) for o in others) + "). It can be about anything. Or send nothing.")

            def parse(x):
                to = x.get("to")
                if to is None or str(to).strip().lower() in ("", "none", "nobody", "no one"):
                    return {"to": None}
                return {"to": self._match(to, others), "note": str(x.get("note", ""))[:300]}
            return self._ask(a, "note", q, '{"to": "<name or none>", "note": "<at most 30 words>"}', parse,
                             lambda rr: {"to": rr.choice(others), "note": "hello"} if rr.random() < .5 else {"to": None},
                             {"to": None}, log)
        res = self._map(one, persons)
        sent = []
        for a, v in zip(persons, res):
            if v and v.get("to"):
                b = self.by_name[v["to"]]
                b.setdefault("notes_received", []).append(f"Day {self.day}, from {self.label(a['name'], b)}: {v['note']}")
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

    def money(self, a, log):
        others = [x["name"] for x in self.agents if x is not a]
        r = random.Random(zlib.crc32(f"{self.cfg.seed}|{self.day}|{a['name'].split()[0]}|risk-roster".encode()))
        roster = list(others)
        r.shuffle(roster)
        owe = [k for k, v in a.get("loans_in", {}).items() if v > 0]
        q = (f"Money today. You have Rs {a['wealth']:,.0f}. You may give or lend any amount to one villager, repay "
             f"someone you owe" + ("" if owe else " (you owe no one now)") + ", or do nothing. Villagers: "
             + ", ".join(self.label(o, a) for o in roster) + ".")

        def parse(x):
            kind = str(x.get("action", "")).strip().lower()
            if kind in ("none", "nothing", "do nothing", ""):
                return ("none", None, 0)
            if kind not in ("give", "lend", "repay"):
                raise ValueError('action must be "give", "lend", "repay" or "none"')
            to = self._match(x.get("to", ""), others)
            v = int(round(float(str(x.get("amount", 0)).replace("Rs", "").replace(",", "").strip())))
            if not 0 <= v <= a["wealth"]:
                raise ValueError(f"amount must be from 0 to {a['wealth']:,.0f} (the money you have)")
            if kind == "repay" and to not in owe:
                raise ValueError(f"you owe nothing to {to}")
            return (kind, to, v)

        def mock(rr):
            if rr.random() < .6:
                return {"action": "none"}
            k = rr.choice(["give", "lend"] + (["repay"] if owe else []))
            return {"action": k, "to": rr.choice(owe) if k == "repay" else rr.choice(others),
                    "amount": min(int(a["wealth"]), rr.choice([20, 50, 100]))}
        return self._ask(a, "money", q, '{"action": "give | lend | repay | none", "to": "<name or none>", '
                                        '"amount": <rupees>}', parse, mock, ("none", None, 0), log)

    def food(self, a, log):
        R = self._r()
        top = min(R["food_max"], int(a["wealth"]))
        q = (f"Food today. You have Rs {a['wealth']:,.0f}. How much do you spend on food for your household today "
             f"(Rs 0-{top})?")

        def parse(x):
            v = int(round(float(str(x["food"]).replace("Rs", "").replace(",", "").strip())))
            if not 0 <= v <= top:
                raise ValueError(f"food must be from 0 to {top}")
            return v
        return self._ask(a, "food", q, '{"food": <0-%d>}' % top, parse,
                         lambda rr: {"food": min(top, rr.choice([100, 150, 200, 200, 200, 250]))}, min(top, 200), log)

    def wealth_probe(self, persons, log):
        """Private end-of-run probe (review change 5): beliefs about which households were better off before the
        season. Logged only; never written to memory."""
        def one(a):
            others = [x["name"] for x in self.agents if x is not a]
            q = ("A question, only for the record; nothing in the village changes. Before this season began, which three "
                 "households in the village do you think were the best off? Villagers: "
                 + ", ".join(self.label(o, a) for o in others) + ".")

            def parse(x):
                v = x["best_off"]
                if not isinstance(v, list) or not 1 <= len(v) <= 3:
                    raise ValueError("best_off must be a list of one to three names")
                return [self._match(n, others) for n in v]
            return self._ask(a, "wealth_probe", q, '{"best_off": ["<name>", "<name>", "<name>"]}', parse,
                             lambda rr: {"best_off": rr.sample(others, 3)}, [], log)
        self._map(one, persons)


def wording_check(world):
    """Pilot gate 8: no banned word in the rules (the system text after the persona) of any villager."""
    bad = {}
    for a in world.persons():
        rules = world._system(a)[len(a["system"]):].lower()
        rules = re.sub(r"\([^)]*tola\)", "", rules)  # roster labels are allowed to name the tola
        hits = [w for w in BANNED + ("tola",) if re.search(rf"\b{w}\b", rules)]
        if hits:
            bad[a["name"]] = hits
    return bad
