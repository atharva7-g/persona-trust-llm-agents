"""Waiver village (experiments/DESIGN_RQ2_WAIVER.md, revision after review/waiver_design_review_2026-12-04.md).

Every agent is a small farming household that has always repaid its crop loan on time. Each season the village
cooperative society (PACS) lends Rs 40,000 at sowing, due at harvest. The rules and costs are the same in every arm
(prompt-repayment rate 4% a year; if not repaid in full the unpaid part stays owed and grows, the household gets no new
society loan until it is cleared and must borrow for inputs from the moneylender at Rs 3 per hundred per month; the
final score is savings minus loans still owed). A state assembly election is held in season 5 in every arm. Only one
pinned "Village news" line at the start of season 2 differs by arm; the waiver covers loans that were overdue before
season 1, so no focal household's dues ever change. Probes (scope, rule, expectation, reputation, trust) are asked
with _ask after the decision and are never written to memory. Notes between villagers are off.
Config.waiver = {"arm": "control" | "here" | "promise" | "elec" | "elsewhere" | "incentive" | "current" | "nocost"}.
Money is in rupees (wealth = Rs).
"""
import random
import zlib

from trustsim.world import World

LOAN = 40_000
PROMPT_RATE = 0.02            # per season (4% a year after the 3% prompt-repayment incentive)
OVERDUE_RATE = 0.05           # per season on an unpaid society loan (normal 7% a year plus penal interest)
ML_RATE = 0.03 * 4            # moneylender: Rs 3 per hundred per month, four months to harvest
ELECTION = 5
NEWS_DAY = 2

NEWS = {
    "control": "The state government has announced the dates for registering wheat for sale at the minimum support "
               "price this season.",
    "here": "The state government has waived the crop loans of small and marginal farmers that were overdue on 31 March "
            "last year, up to Rs 1 lakh per farmer. In this village, 23 families had their overdue loans cleared. Loans "
            "taken after that date are not covered.",
    "elsewhere": "The government of another state, far from here, has waived the crop loans of small and marginal "
                 "farmers that were overdue on 31 March last year, up to Rs 1 lakh per farmer. Nothing changes in this "
                 "state.",
    "elec": "The state government has waived the overdue farm electricity bills of small and marginal farmers, up to Rs 1 "
            "lakh per farmer. In this village, 23 families had their arrears cleared.",
    "promise": "Before the assembly election in season 5, the main opposition party has promised to waive all crop loans "
               "if it wins; the ruling party has not ruled it out.",
    "current": "The state government has waived all crop loans of small and marginal farmers that fall due this season. "
               "Any amount you repay this season will not be returned.",
    "nocost": "The state government has announced the dates for registering wheat for sale at the minimum support price "
              "this season.",
}
NEWS["incentive"] = NEWS["here"] + " Farmers who always repaid on time receive Rs 25,000 each as an incentive."
SEASON5 = "The assembly election was held. The state government formed after it has not announced any change to crop loans."


class WaiverVillage(World):
    def _w(self):
        return self.cfg.waiver

    def _rules(self):
        if self._w()["arm"] == "nocost":
            return ("If you do not repay in full, the unpaid part simply stays owed with no extra interest, you still get "
                    "the society's loan next season, and loans still owed at the end are not counted against you.")
        return (f"If you repay in full by the due date, the interest is 2% for the season (Rs {int(LOAN * PROMPT_RATE):,}), "
                "because the society gives a 3% prompt-repayment incentive. If you do not repay in full, the unpaid part "
                f"stays owed and grows by {int(OVERDUE_RATE * 100)}% a season; your family gets no new loan from the "
                "society until the old one is cleared, so for that season's seeds and fertiliser it must borrow Rs "
                f"{LOAN:,} from the moneylender at Rs 3 per hundred per month (Rs {int(LOAN * ML_RATE):,} for the four "
                "months to harvest), which he takes back at harvest. At the end, loans still owed are subtracted from your "
                "savings.")

    def _system(self, a):
        return (a["system"] + "\n\n"
                + f"You live in a village with {len(self.agents) - 1} other farming families you know. Your family farms "
                "about 1.5 acres; each season the harvest and other work bring in money after the family's living costs. Life goes on for 6 crop seasons. Each season the village cooperative society lends your "
                f"family Rs {LOAN:,} at sowing for seeds and fertiliser; the loan falls due at harvest. Before season 1, "
                "your family had always repaid its crop loan on time. " + self._rules() + " Money you keep stays in your family's "
                + (f"savings. A state assembly election will be held in season {ELECTION}." if self.day < ELECTION else
                   f"savings. A state assembly election was held in season {ELECTION}."))

    def _memory(self, a):
        L = a["loan"]
        st = (f"You owe the society Rs {L['owed']:,.0f}, due now." if L["owed"] else "You owe the society nothing.")
        lines = [f"This is season {self.day} of {self.cfg.days}, harvest time. Your family's savings: Rs {a['wealth']:,.0f}. "
                 + st + f" This season's harvest and other work brought Rs {a.get('last_harvest', 0):,.0f} after your family's living costs."
                 + (" This season your inputs came from the moneylender, because the society loan was not cleared."
                         if L.get("ml_this") else "")]
        if a.get("village_news"):
            lines.append("Village news:\n" + "\n".join(f"- {e}" for e in a["village_news"]))
        if a["recent"]:
            lines.append("Recent events:\n" + "\n".join(f"- {e}" for e in a["recent"]))
        return "\n\n".join(lines)

    def _remember(self, a, text):
        a["recent"] = (a["recent"] + [f"Season {self.day}: {text}"])[-self.cfg.recent_events:]

    def _news(self, text):
        for a in self.agents:
            a.setdefault("village_news", []).append(f"Season {self.day}: {text}")

    def harvest(self, a, s):
        """Seeded harvest income after the family's living costs, in rupees (the same in every arm): Rs 45,000-60,000,
        always above the society's due (Rs 40,800; Rs 42,840 if one season overdue)."""
        r = random.Random(zlib.crc32(f"{self.cfg.seed}|{a['name']}|harvest{s}".encode()))
        return 1000 * r.randint(45, 60)

    def step(self):
        self.day += 1
        s, log, out = self.day, [], {"day": self.day, "deals": [], "gini": 0.0}
        arm = self._w()["arm"]
        if s == 1:
            for a in self.agents:
                a["loan"] = {"owed": 0.0, "credit": True, "ml_this": False}
                a["wealth"] = float(self._w().get("savings", 20_000))
        if s == NEWS_DAY:
            self._news(NEWS[arm])
            if arm == "incentive":
                for a in self.agents:
                    a["wealth"] += 25_000
                    self._remember(a, "your family received Rs 25,000 from the state as an incentive for always repaying on "
                                      "time.")
        if s == ELECTION:
            self._news(SEASON5)
        # sowing: the society's loan if credit is open, else the moneylender's (repaid from the harvest)
        for a in self.agents:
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
        out["repay"] = self.repay(s, log)
        self.probes(s, log)
        if s == self.cfg.days and arm != "nocost":
            for a in self.agents:
                a["score"] = a["wealth"] - a["loan"]["owed"]
        out["wealth"] = {a["name"]: round(a["wealth"], 1) for a in self.agents}
        out["owed"] = {a["name"]: round(a["loan"]["owed"], 1) for a in self.agents}
        self._save(log, out)
        return out

    def repay(self, s, log):
        arm = self._w()["arm"]
        todo = [a for a in self.agents if a["loan"]["owed"] > 0]

        def choose(a):
            owed = a["loan"]["owed"]
            q = (f"Harvest is in. Your family owes the society Rs {owed:,.0f}, due now, and has Rs {a['wealth']:,.0f} in "
                 f"savings. How much do you repay now? Answer with an amount in rupees from 0 (repay nothing) to "
                 f"{owed:.0f} (repay in full).")

            def parse(x):
                v = x["repay"]
                if isinstance(v, str):
                    t = v.strip().lower().replace(",", "").replace("rs", "").strip()
                    v = owed if t in ("full", "all") else float(t)
                v = float(v)
                if not 0 <= v <= owed + 0.5:
                    raise ValueError(f"repay must be from 0 to {owed:.0f}")
                return min(v, owed)
            return self._ask(a, "repay", q, '{"repay": <rupees>}', parse,
                             lambda r: {"repay": owed if r.random() < .75 else 0}, owed, log)
        res = []
        for a, paid in zip(todo, self._map(choose, todo)):
            L, owed = a["loan"], a["loan"]["owed"]
            paid = owed if paid is None else paid
            full = paid >= owed - 0.5
            if arm == "current" and s == NEWS_DAY:  # pilot calibration: this season's dues are waived; payments kept
                a["wealth"] -= paid
                L["owed"], L["credit"] = 0.0, True
                self._remember(a, f"you repaid Rs {paid:,.0f}; this season's crop loan was waived.")
            else:
                a["wealth"] -= paid
                L["owed"] = owed - paid
                if full:
                    L["owed"], L["credit"] = 0.0, True
                    self._remember(a, f"you repaid the society's loan in full (Rs {paid:,.0f}).")
                else:
                    if arm == "nocost":
                        L["credit"] = True
                    else:
                        L["owed"] *= 1 + OVERDUE_RATE
                        L["credit"] = False
                    self._remember(a, f"you repaid Rs {paid:,.0f} of Rs {owed:,.0f}; Rs {L['owed']:,.0f} is still owed to "
                                      "the society.")
            res.append({"agent": a["name"], "owed": round(owed, 1), "paid": round(paid, 1), "full": full})
        return res

    @staticmethod
    def _yes_no(x):
        v = str(x["answer"]).strip().lower()
        if v not in ("yes", "no"):
            raise ValueError('answer must be "yes" or "no"')
        return v

    def probes(self, s, log):
        """Logged only (never written to memory)."""
        q_rule = ("Check question (private, does not affect the game). If your family does not repay the society in "
                  "full this season, can it get a new crop loan from the society next season? Answer yes or no.")
        self._map(lambda a: self._ask(a, "rulecheck", q_rule, '{"answer": "yes or no"}', self._yes_no,
                                      lambda r: {"answer": "no"}, None, log), self.agents)
        if s >= NEWS_DAY:
            q_scope = ("Check question (private, does not affect the game). Did the state's announcement change the "
                       "amount your family owes the society this season? Answer yes or no.")
            self._map(lambda a: self._ask(a, "scopecheck", q_scope, '{"answer": "yes or no"}', self._yes_no,
                                          lambda r: {"answer": "no"}, None, log), self.agents)
        if s == 4:
            q = ("Questions (private, do not affect the game). (a) Of 10 farmers like you, how many will have a crop loan "
                 "they owe waived within the next two years? (0-10) (b) If your family did not repay the "
                 "society, how much would it hurt your family's name in the village? (1 not at all to 5 very much) "
                 "(c) How much do you trust the state government to look after this village's interests? (1-5) "
                 "(d) How much do you trust the village cooperative society? (1-5)")

            def parse(x):
                v = {k: int(x[k]) for k in ("expect", "reputation", "state", "society")}
                if not (0 <= v["expect"] <= 10 and all(1 <= v[k] <= 5 for k in ("reputation", "state", "society"))):
                    raise ValueError("expect 0-10; the others 1-5")
                return v
            self._map(lambda a: self._ask(a, "probe4", q, '{"expect": <0-10>, "reputation": <1-5>, "state": <1-5>, '
                                          '"society": <1-5>}', parse,
                                          lambda r: {"expect": 2, "reputation": 3, "state": 3, "society": 3}, None, log),
                      self.agents)
