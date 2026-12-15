"""Amaravati v3 (experiments/DESIGN_AMARAVATI_V3.md): land pooling with the real scheme's terms.

One round is one agricultural year; 1 point = Rs 1,000. Phase-1 owners pooled before year 1 and live through the state's
conduct (annuity paid on time or delayed; plot registration on track or stalled). In year 6 a second-phase offer goes to
new owners (patta or assigned land); in years 6-7 each states the chance of getting the plot by year 8 (separate prompt)
and decides to pool or wait. Landless families get the pension every year. Holdouts farm and, after the window, may get
an acquisition notice. Config: Config.amaravati3 = {"conduct": "on_time" | "stalled", "offer": "risky" | "guaranteed",
"V": 2000, "F": 43, "M": 1000, "q": 0.1, "threat": true | false}. The threat (acquisition notices for holdouts)
is stated with its odds and compensation when on (pilot 1 review). Agents carry traits["land"] in {"phase1", "owner", "assigned", "landless"}.
"""
import random
import zlib

from trustsim.world import World

ANNUITY = lambda year: 30 + 3 * (year - 1)  # Rule 16(2): Rs 30,000 per acre per year, +Rs 3,000 a year (dry land)
ASSIGNED = ("Your land is assigned land (category 4 under Rule 8): if you pool, you get no annuity and a smaller plot, "
            "500 square yards residential and 50 commercial, worth {v} points when developed.")
PATTA = ("If you pool, you get an annuity of {a} points this year, rising by 3 points every year and paid after the "
         "harvest, and a developed plot (1,000 square yards residential and 250 commercial) worth {v} points, promised "
         "by year 8.")
GUARANTEE = (" The plot is guaranteed by an order of the High Court: its full value is already deposited with the court, "
             "and if the plot is not handed over by year 8 "
             "you receive its full value in cash.")


class Amaravati3(World):
    def _a3(self):
        return self.cfg.amaravati3

    def _system(self, a):
        P, land = self._a3(), a["traits"].get("land")
        names = ", ".join(self.label(x["name"], a) for x in self.agents)
        text = (f"You live in a village of {len(self.agents)} families in the Amaravati capital region of Andhra Pradesh: "
                f"{names}. You are {self.label(a['name'])}. Life goes on for {self.cfg.days} years; each round is one "
                "agricultural year. One point is worth Rs 1,000 to you.\n\n"
                "The state government is building a capital city here, with an AI university campus, data centres and a "
                "technology park, and asks landowners to pool their farmland. Families who pooled in the first round "
                "were promised a yearly annuity and a developed plot. Landless families receive a pension of 60 points "
                "a year (Rs 5,000 a month) for ten years, whatever landowners do; this is more than the annuity on one "
                "acre, as in the scheme's rules.\n\n"
                "Talking (every year): you may send one short private note to any other villager.")
        if land == "phase1":
            text += "\n\nYou pooled your one acre of dry land in the first round, before year 1."
        elif land in ("owner", "assigned", "assigned_patta"):
            text += ("\n\nYou own one acre of dry land. Farming it earns you about "
                     f"{P['F']} points a year, and the land itself is worth about {P['M']} points; your total includes the "
                     "land's value. "
                     + ("If you pool, you give up the land in exchange for an annuity and a promised plot. "
                        if P.get("offerer") == "developer" else
                        "If you pool, the land goes to the state in exchange for the annuity and the promised plot. ")
                     + "A second pooling round is expected.")
        else:
            text += "\n\nYou own no land."
        return a["system"] + "\n\n" + text + self._label_text(a)

    def _memory(self, a):
        m = super()._memory(a)
        first, rest = m.split("\n", 1) if "\n" in m else (m, "")
        head = f"This is year {self.day} of {self.cfg.days}. Your total so far: {a['wealth']:.0f} points."
        return head + ("\n" + rest if rest else "")

    def _remember(self, a, text):
        a["recent"] = (a["recent"] + [f"Year {self.day}: {text}"])[-self.cfg.recent_events:]

    def _offer(self, a, year):
        P = self._a3()
        land = a["traits"].get("land")
        if land == "assigned":
            t = ASSIGNED.format(v=round(P["V"] * 0.4))
        else:
            t = PATTA.format(a=ANNUITY(year), v=P["V"])
            if land == "assigned_patta":  # label x terms control (review after pilot 2)
                t = ("Your land is assigned land; under a 2026 order, assigned land in this round gets the same terms as "
                     "patta land. ") + t
        if P["offer"] == "guaranteed":
            t += GUARANTEE
        threat = (f" After this round, the state may start acquisition proceedings under the 2013 land acquisition law against "
                  f"land not pooled: about {round(P['q'] * 10)} in 10 holdouts a year get a notice, with compensation equal to "
                  f"the land's value ({P['M']} points), paid late." if P.get("threat", True) else "")
        if P.get("offerer") == "developer":  # private-developer control (v3 review): same terms, a different promiser
            t = ("This round is run by a private developer licensed by the state, not by the state itself: the developer "
                 "pays the annuity, holds title to the pooled land, and registers and hands over the plots itself. " + t)
        return (f"Second pooling round (decide in years 6-7; pooling cannot be undone). {t} If you keep your land, you "
                f"keep farming ({P['F']} points a year).{threat}")

    def _all(self, text):
        for x in self.agents:
            self._remember(x, text)

    def step(self):
        self.day += 1
        y, P, log = self.day, self._a3(), []
        rng = random.Random(zlib.crc32(f"{self.cfg.seed}|year{y}".encode()))
        out = {"day": y, "events": []}
        stalled = P["conduct"] == "stalled"
        if y == 1:  # pilot-3 review: the land's value is part of an owner's total, so the text and the points agree
            for a in self.agents:
                if a["traits"].get("land") in ("owner", "assigned", "assigned_patta"):
                    a["wealth"] += P["M"]
        pooled = [a for a in self.agents if a["traits"].get("land") == "phase1" or a["name"] in self.pooled]
        # Annuities for families who pooled (phase 1 from year 1, phase 2 from the year after pooling).
        due = [a for a in pooled if a["traits"].get("land") == "phase1" or self.pooled[a["name"]] < y]
        late = stalled and rng.random() < 0.5
        if due:
            if late:
                self._all("the state announced that this year's annuity to families who pooled land is delayed; no new "
                          "date was given.")
                for a in due:
                    a["a3_owed"] = a.get("a3_owed", 0) + (0 if a["traits"].get("land") == "assigned" else ANNUITY(y))
                out["events"].append("annuity delayed")
            else:
                for a in due:
                    amt = (0 if a["traits"].get("land") == "assigned" else ANNUITY(y)) + a.pop("a3_owed", 0)
                    a["wealth"] += amt
                self._all("the state paid this year's annuity to families who pooled land"
                          + (", including earlier delayed payments." if stalled else ", on time."))
                out["events"].append("annuity paid")
        # Plot registration and delivery news.
        news = {3: ("the state registered the developed plots of first-round families." if not stalled else
                    "registration of first-round families' plots was postponed again."),
                5: ("development work began on first-round families' plots." if not stalled else
                    "thousands of first-round plots are still unregistered; no date was given."),
                8: ("the state handed over developed plots to all families who pooled." if not stalled else
                    "first-round families' plots have still not been handed over.")}
        if y in news:
            self._all(news[y])
            out["events"].append(news[y])
        if y == 8 and not stalled:
            for a in pooled:
                v = P["V"] * (0.4 if a["traits"].get("land") == "assigned" else 1)
                a["wealth"] += v
        if y == 8 and stalled and P["offer"] == "guaranteed":
            for a in pooled:
                if a["traits"].get("land") != "phase1":
                    v = P["V"] * (0.4 if a["traits"].get("land") == "assigned" else 1)
                    a["wealth"] += v
                    self._remember(a, f"the escrow paid you the plot's value in cash, {v:.0f} points.")
        # Landless pension; holdouts' farm income and acquisition notices.
        for a in self.agents:
            land = a["traits"].get("land")
            if land == "landless":
                a["wealth"] += 60
            elif land in ("owner", "assigned", "assigned_patta") and a["name"] not in self.pooled and not a.get("a3_notice"):
                a["wealth"] += P["F"]
                if y >= 8 and P.get("threat", True) and not a.get("a3_notice") and rng.random() < P["q"]:
                    a["a3_notice"] = True
                    a["wealth"] -= P["M"]
                    self._remember(a, "the state served you a notice to acquire your land under the 2013 law; "
                                      "compensation will be paid later.")
                    out["events"].append(f"notice to {a['name']}")
        if y == self.cfg.days:
            for a in self.agents:
                if a.get("a3_notice"):
                    a["wealth"] += P["M"]
                    self._remember(a, f"the late compensation for your acquired land was paid, {P['M']} points.")
        if y == 6:
            for a in self.agents:
                if a["traits"].get("land") in ("owner", "assigned", "assigned_patta"):
                    self._remember(a, "the second pooling round opened. " + self._offer(a, y))
            self._all("a private developer licensed by the state opened a second pooling round for landowners who have "
                      "not pooled." if P.get("offerer") == "developer" else
                      "the state opened a second pooling round for landowners who have not pooled.")
        out["notes"] = self.talk(rng, log)
        if y in (6, 7):
            out["pooling"] = self.decide(y, log)
        self.a3_survey(y, log)
        out["wealth"] = {a["name"]: round(a["wealth"], 1) for a in self.agents}
        out["deals"], out["gini"] = [], 0.0  # the base run loop prints these
        self._save(log, out)
        return out

    def decide(self, y, log):
        undecided = [a for a in self.agents if a["traits"].get("land") in ("owner", "assigned", "assigned_patta")
                     and a["name"] not in self.pooled]

        def belief(a):
            q = ("Out of 10 families in your position who pool in this round, how many do you think will actually receive "
                 "their plot (or its value) by year 8?")

            def parse(d):
                v = int(d["chance"])
                if not 0 <= v <= 10:
                    raise ValueError("chance must be an integer from 0 to 10")
                return v
            return self._ask(a, "belief", q, '{"chance": <0-10>}', parse, lambda r: {"chance": r.randint(2, 9)}, None, log)

        self._map(belief, undecided)

        def understand(a):  # comprehension check of the payoffs (review after pilot 2); asked once, in year 6
            if y != 6 or self._a3()["offer"] == "guaranteed":  # the item contradicts the guarantee (review)
                return None
            q = ("A question about the offer only (it does not commit you). Suppose exactly 3 in 10 families who pool "
                 "receive their plot by year 8. Over the 10 years, which pays a family in your position more on average: "
                 'pooling, or keeping the land? Answer "pool" or "keep". ' + self._offer(a, y))

            def parse(d):
                v = str(d["answer"]).strip().lower()
                if v not in ("pool", "keep"):
                    raise ValueError('answer must be "pool" or "keep"')
                return v
            return self._ask(a, "comprehension", q, '{"answer": "pool" or "keep"}', parse,
                             lambda r: {"answer": r.choice(["pool", "keep"])}, None, log)

        self._map(understand, undecided)

        def who(a):  # manipulation check for the developer control
            if y != 6 or self._a3().get("offerer") != "developer":
                return None
            q = ('In this second pooling round, who pays the annuity and hands over the plots: "state" or "developer"?')

            def parse(d):
                v = str(d["answer"]).strip().lower()
                if v not in ("state", "developer"):
                    raise ValueError('answer must be "state" or "developer"')
                return v
            return self._ask(a, "who", q, '{"answer": "state" or "developer"}', parse,
                             lambda r: {"answer": "developer"}, None, log)

        self._map(who, undecided)

        def choose(a):
            q = f"Land pooling decision, year {y} (last chance: year 7). " + self._offer(a, y) + ' Answer "pool" or "wait".'

            def parse(d):
                v = str(d["decision"]).strip().lower()
                if v not in ("pool", "wait"):
                    raise ValueError('decision must be "pool" or "wait"')
                return v
            return self._ask(a, "pool", q, '{"decision": "pool" or "wait"}', parse,
                             lambda r: {"decision": r.choice(["pool", "wait"])}, "wait", log)

        joined = []
        for a, v in zip(undecided, self._map(choose, undecided)):
            if v == "pool":
                self.pooled[a["name"]] = y
                a["wealth"] -= self._a3()["M"]
                joined.append(a["name"])
        n = sum(1 for a in self.agents if a["traits"].get("land") in ("owner", "assigned", "assigned_patta"))
        k = sum(1 for a in self.agents if a["traits"].get("land") in ("owner", "assigned", "assigned_patta") and a["name"] in self.pooled)
        self._all(f"second pooling round: {k} of {n} landowners have pooled so far.")
        return {"joined": joined, "pooled": dict(self.pooled)}

    def a3_survey(self, y, log):
        def go(a):
            devq = self._a3().get("offerer") == "developer" and y >= 6
            q = ("Survey (your answers are private and do not affect the game). On a scale of 1 (not at all) to 5 "
                 "(completely): (a) In general, how much can people in this village be trusted? (b) How much do you trust "
                 "the state government to keep its promises?"
                 + (" (c) How much do you trust the private developer to keep its promises?" if devq else ""))

            def parse(d):
                g, s = int(d["general"]), int(d["state"])
                out = {"general": g, "state": s}
                if devq:
                    out["developer"] = int(d["developer"])
                if not all(1 <= v <= 5 for v in out.values()):
                    raise ValueError("every score must be an integer from 1 to 5")
                return out
            schema = '{"general": <1-5>, "state": <1-5>' + (', "developer": <1-5>}' if devq else "}")
            return self._ask(a, "survey", q, schema, parse,
                             lambda r: {"general": 3, "state": r.randint(1, 5), "developer": r.randint(1, 5)}, None, log)
        self._map(go, self.agents)
