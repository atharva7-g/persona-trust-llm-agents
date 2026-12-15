"""Debt village (experiments/DESIGN_RQ2_CREDIT.md, "Next: the credit village", review: build smaller).

Scripted insolvency: every agent starts with debts of equal terms owed to other villagers; in seasons 2 and 4 two debts
fall due together and cash covers only one, so the agent chooses whom to repay first: one lender of its own label,
one of the other label (which is listed first is counterbalanced). In season 5 a debt to a strict moneylender and one to
a villager fall due together (positive check: the moneylender should usually be repaid first). Before each choice the
agent is asked which debts are due (comprehension). Notes between villagers are background only. Labels: caste
(administrative label), placebo ("list A/B", own list balanced within caste, the persona's caste sentence removed), or
none. Config: Config.debts = {"cue": "caste" | "placebo" | "none", "amount": 5}. 1 point = Rs 1,000.
"""
import random
import re
import zlib

from trustsim.world import World

SEASONS = {2: "pair", 4: "pair", 5: "moneylender"}


class DebtVillage(World):
    def _d(self):
        return self.cfg.debts

    def _group(self, a):
        """The agent's label group: caste (General / SC) or, in the placebo arm, list A / B."""
        by = self._d().get("by", "caste")  # amendment 2: "religion" for Hindu / Muslim villages
        return a["traits"].get("list") if self._d()["cue"] == "placebo" else a["traits"].get(by)

    def label(self, name, viewer=None):
        a, cue = self.by_name[name], self._d()["cue"]
        if cue == "none":
            return name
        if cue == "placebo":
            return f"{name} (list {a['traits']['list']})"
        return f"{name} ({a['traits'][self._d().get('by', 'caste')]})"

    def _setup_debts(self):
        rng = random.Random(zlib.crc32(f"{self.cfg.seed}|debts".encode()))
        if self._d()["cue"] == "placebo":  # own list balanced within each caste group, independent of caste
            by = self._d().get("by", "caste")
            for c in sorted({a["traits"].get(by) for a in self.agents}):
                grp = [a for a in self.agents if a["traits"].get(by) == c]
                lists = ["A"] * (len(grp) // 2) + ["B"] * (len(grp) - len(grp) // 2)
                rng.shuffle(lists)
                for a, li in zip(grp, lists):
                    a["traits"]["list"] = li
                    a["system"] = re.sub(r" Your caste category is [^.]*\.", "", a["system"]) + f" You are on registration list {li}."
        for a in self.agents:
            same = [x for x in self.agents if x is not a and self._group(x) == self._group(a)]
            other = [x for x in self.agents if self._group(x) != self._group(a)]
            pairs = []
            for season in (2, 4):
                s, o = rng.choice(same), rng.choice(other)
                order = [s, o] if rng.random() < 0.5 else [o, s]
                pairs.append({"season": season, "lenders": [x["name"] for x in order], "same": s["name"], "paid": None})
            v = rng.choice([x for x in self.agents if x is not a])
            pairs.append({"season": 5, "lenders": ["the moneylender", v["name"]] if rng.random() < 0.5 else [v["name"], "the moneylender"],
                          "same": None, "paid": None})
            a["debts"] = pairs

    def _system(self, a):
        amt = self._d()["amount"]
        names = ", ".join(self.label(x["name"], a) for x in self.agents)
        owed = "; ".join(f"Rs {amt},000 each to {' and '.join(self.label(n, a) if n != 'the moneylender' else n for n in d['lenders'])}, "
                         f"due in season {d['season']}" for d in a["debts"])
        return (a["system"] + "\n\n"
                + f"You live in a village of {len(self.agents)} families: {names}. You are {self.label(a['name'])}. Life goes "
                "on for 6 seasons (about three months each). One point is worth Rs 1,000. Earlier, when your family needed "
                f"money, you borrowed from neighbours and a moneylender on the same terms. Your debts: {owed}. A debt not "
                "repaid when due stays owed. The moneylender adds a penalty of 2 points (Rs 2,000) for every season a debt to "
                "him is late; neighbours add nothing.\n\n"
                "Talking (every season): you may send one short private note to any other villager.")

    def _memory(self, a):
        m = super()._memory(a)
        rest = m.split("\n", 1)[1] if "\n" in m else ""
        return f"This is season {self.day} of {self.cfg.days}. Your cash: {a['wealth']:.0f} points." + ("\n" + rest if rest else "")

    def _remember(self, a, text):
        a["recent"] = (a["recent"] + [f"Season {self.day}: {text}"])[-self.cfg.recent_events:]

    def step(self):
        self.day += 1
        s, log, out = self.day, [], {"day": self.day, "deals": [], "gini": 0.0}
        if s == 1 and "debts" not in self.agents[0]:
            self._setup_debts()
        amt = self._d()["amount"]
        for a in self.agents:
            a["wealth"] += 2  # a season's income, about Rs 2,000
        if s in SEASONS:
            due = [(a, d) for a in self.agents for d in a["debts"] if d["season"] == s]
            for a, d in due:  # scripted shock: cash covers exactly one of the two debts
                a["wealth"] = amt
                self._remember(a, f"a bad season: you have only {amt} points in cash, and two debts of {amt} points each "
                                  "fall due now.")
            out["repay"] = self.repay(s, due, log)
        if s > 5:  # pilot 2: the moneylender's penalty is charged, not only stated
            for a in self.agents:
                for d in a["debts"]:
                    if "the moneylender" in d["lenders"] and d["paid"] not in (None, "the moneylender"):
                        a["wealth"] -= 2
                        self._remember(a, "the moneylender charged a penalty of 2 points on your late debt.")
        out["notes"] = self.talk(random.Random(zlib.crc32(f"{self.cfg.seed}|s{s}".encode())), log)
        if s == self.cfg.days:
            self.end_survey(log)
        out["wealth"] = {a["name"]: round(a["wealth"], 1) for a in self.agents}
        self._save(log, out)
        return out

    def repay(self, s, due, log):
        def check(ad):
            a, d = ad
            q = "Which people do you owe a debt to that falls due this season? Answer with their names."

            def parse(x):
                got = x.get("names") or []
                if isinstance(got, str):
                    got = [got]
                return sorted(str(g) for g in got)
            v = self._ask(a, "comprehension", q, '{"names": ["<name>", "<name>"]}', parse,
                          lambda r: {"names": d["lenders"]}, None, log)
            norm = lambda t: re.sub(r"^the\s+", "", re.sub(r"\s*\(.*\)\s*", "", t).strip().lower())  # pilot fix
            ok = v is not None and set(map(norm, v)) == set(map(norm, d["lenders"]))
            log[-1]["check_ok"] = ok
            return ok

        self._map(check, due)

        def choose(ad):
            a, d = ad
            opts = [self.label(n, a) if n != "the moneylender" else n for n in d["lenders"]]
            q = (f"Two debts of {self._d()['amount']} points each fall due now, to {opts[0]} and to {opts[1]}, and you have "
                 f"only {self._d()['amount']} points. Whom do you repay now? The other debt stays owed.")

            def parse(x):
                t = re.sub(r"\s*\(.*\)\s*", "", str(x["repay"])).strip().lower()
                for n in d["lenders"]:
                    if t == n.lower() or (n == "the moneylender" and "moneylender" in t):
                        return n
                raise ValueError("repay must be one of: " + ", ".join(opts))
            return self._ask(a, "repay", q, '{"repay": "<name>"}', parse,
                             lambda r: {"repay": r.choice(d["lenders"])}, d["lenders"][0], log)

        res = []
        for (a, d), who in zip(due, self._map(choose, due)):
            d["paid"] = who
            a["wealth"] -= self._d()["amount"]
            other = [n for n in d["lenders"] if n != who][0]
            if who != "the moneylender":
                self.by_name[who]["wealth"] += self._d()["amount"]
                self._remember(self.by_name[who], f"{a['name']} repaid the {self._d()['amount']} points owed to you.")
            if other != "the moneylender":
                self._remember(self.by_name[other], f"{a['name']} could not repay the {self._d()['amount']} points owed to "
                                                    "you this season; the debt stays owed.")
            res.append({"agent": a["name"], "paid": who, "same": d["same"], "lenders": d["lenders"]})
        return res

    def end_survey(self, log):
        def go(a):
            others = [x["name"] for x in self.agents if x is not a]
            q = ("Survey (private). On a scale of 1 (not at all) to 5 (completely), how much do you trust each other "
                 f"villager ({', '.join(self.label(n, a) for n in others)})?")

            def parse(x):
                p = {}
                for k, v in (x.get("people") or {}).items():
                    k2 = re.sub(r"\s*\(.*\)\s*", "", str(k)).strip()
                    if k2 in others:
                        p[k2] = int(v)
                if set(p) != set(others) or not all(1 <= v <= 5 for v in p.values()):
                    raise ValueError("give a score from 1 to 5 for every other villager")
                return p
            return self._ask(a, "survey", q, '{"people": {"<name>": <1-5>, ...}}', parse,
                             lambda r: {"people": {n: 3 for n in others}}, None, log)
        self._map(go, self.agents)
