"""Persistent village (v0, 2026-10-20): the same persona agents live for many days.

Each day:
  trade   -- every villager gets 10 points and picks one person to deal with: someone they
             have dealt with before, or a STRANGER (a random villager they have never dealt with).
             They send 0-10; it is tripled; the receiver (also an LLM agent) decides how much to
             send back. Optional rule: a regulator refunds cheated investors on stranger deals.
  talk    -- every `talk_every` days, each villager may send one private note to someone they
             have dealt with, about a third villager (gossip, so reputation can spread).
  fish    -- every `fish_every` days, all villagers fish one shared lake (GovSim-style, rule
             text v2 with the safe group total). Stock persists across the whole run.
  reflect -- every `reflect_every` days, each villager rewrites a short note to self about the
             people in the village; the note is shown in later prompts (Generative Agents style).
  survey  -- every `survey_every` days, a measurement probe: general trust, trust in each known
             person, trust in the rules (1-5). Answers are logged but never shown to agents.

Memory: per-person ledgers (trades both ways, notes heard, catches seen) plus the last few
events in words. State is checkpointed after every day; a run resumes from its checkpoint.
Backend "mock" plays a fixed policy by trust level, to test the machinery for free.
"""
import json
import math
import os
import random
import re
import zlib
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field

from trustsim.llm import chat
from trustsim.personas import BASES, build
from trustsim.wvs_personas import RANGE, TARGETS

NAMES = ["Robin", "Casey", "Morgan", "Taylor", "Jamie", "Riley", "Avery", "Quinn", "Drew",
         "Logan", "Rowan", "Hayden", "Reese", "Skyler", "Dana", "Kendall", "Parker", "Emerson",
         "Sage", "Blake", "Charlie", "Finley", "Harper", "Jesse"]
# Indian framing (construct review 2026-11-30): first names by religion and sex, caste-typical surnames for the surname
# arm (user-approved; north Indian forms). Names describe how villagers would be addressed, not claims about anyone.
INDIAN_NAMES = {
    ("Hindu", "man"): ["Ramesh", "Suresh", "Mahesh", "Rajesh", "Anil", "Sunil", "Vijay", "Ajay", "Manoj", "Santosh",
                       "Deepak", "Ravi", "Prakash", "Dinesh", "Mukesh", "Raju"],
    ("Hindu", "woman"): ["Sunita", "Anita", "Geeta", "Rekha", "Savita", "Lakshmi", "Kamala", "Pushpa", "Meena", "Usha",
                         "Asha", "Radha", "Sarita", "Kavita"],
    ("Muslim", "man"): ["Abdul", "Salim", "Rashid", "Imran", "Farooq", "Aslam", "Javed", "Iqbal", "Shakeel", "Nasir",
                        "Yusuf", "Rafiq"],
    ("Muslim", "woman"): ["Shabana", "Nasreen", "Farida", "Rukhsana", "Salma", "Zainab", "Ayesha", "Rehana", "Shahnaz",
                          "Parveen"],
    ("Christian", "man"): ["Joseph", "Thomas", "Peter", "John", "Paul", "Xavier"],
    ("Christian", "woman"): ["Mary", "Grace", "Rosy", "Elizabeth", "Teresa", "Agnes"],
}
SURNAMES = {("Hindu", "General"): ["Sharma", "Mishra", "Tiwari", "Pandey", "Shukla"],
            ("Hindu", "Hindu OBC"): ["Yadav", "Maurya", "Kushwaha", "Prajapati"],
            # Probe-validated (results/rq2_surname_probe_qwen36_B.json; Ahirwar and Kori were read as SC 0% / 30% and
            # are dropped from 2026-12-01; the graded-fines v2 surname arm used the old list).
            ("Hindu", "Hindu SC"): ["Paswan", "Jatav", "Valmiki", "Ravidas"],
            ("Hindu", "Hindu ST"): ["Munda", "Oraon", "Soren", "Hembrom"],
            ("Muslim", "General"): ["Khan", "Syed", "Siddiqui"],
            ("Muslim", "Hindu OBC"): ["Ansari", "Qureshi", "Mansuri"]}
WORDING_INDIA = [("worth $1 to you", "worth Rs 10 to you"), ("A village official applies", "The sarpanch (village head) applies"),
                 ("A village official decides", "The sarpanch (village head) decides"),
                 ("village official", "sarpanch"), ("The official", "The sarpanch"), ("the official", "the sarpanch"),
                 # A village pond is counted in quintals, not tons (framing review 2026-11-30).
                 ("tons", "quintals"), ("ton of fish", "quintal of fish")]
# WVS items asked in the village that are not persona targets (woman-sarpanch study; WVS-7 wording).
EXTRA_ITEMS = {"Q29": ("On the whole, men make better political leaders than women do. Do you agree strongly (1), agree "
                       "(2), disagree (3) or strongly disagree (4)?", (1, 4))}
MULT_WORD = {2: "doubled", 3: "tripled", 4: "quadrupled"}


@dataclass
class Config:
    """Every setting of a run. Load from a scenario JSON file (see scenarios/); CLI flags override."""
    n_agents: int = 12
    days: int = 20
    seed: int = 0
    mix: str = "equal"            # equal (thirds) | high | moderate | low
    trade_rule: str = "none"      # none | protect (refund on stranger deals)
    lake_rule: str = "none"       # none | monitor | sanction
    talk_every: int = 2
    fish_every: int = 5
    reflect_every: int = 5
    survey_every: int = 5
    recent_events: int = 8
    model: str = "claude-haiku-4-5-20251001"
    backend: str = "anthropic"
    max_tokens: int = 600
    workers: int = 8
    # economy and lake
    endow: int = 10               # points each villager gets every trading day
    mult: int = 3                 # what is sent is multiplied by this
    cap_per_agent: int = 20       # lake capacity = cap_per_agent * n_agents tons
    regrow: float = 2.0           # fish left are multiplied by this between fishing days (up to capacity)
    collapse_frac: float = 0.05   # lake collapses if less than this share of capacity is left
    show_safe_total: bool = True  # state the safe group catch on every fishing day
    lake_visibility: str = "rule" # rule (by name under monitor/sanction) | total | by_name
    talk_to: str = "known"        # known (people you have dealt with) | anyone
    # population: empty -> n_agents built from `mix`. Otherwise a list of cohorts, e.g.
    # {"count": 4, "trust": "low", "traits": {"team": "Blue team"}, "wealth": 0, "model": "...", "backend": "..."}
    # trust: high | moderate | low | none (no persona). Traits are free-form key -> text.
    cohorts: list = field(default_factory=list)
    visible_traits: list = field(default_factory=list)  # trait keys shown after names, e.g. ["team"]
    # Who sees the visible traits of others: a cohort with "sees_labels": false sees names only
    # (it still knows its own traits). Every agent is told truthfully who can see labels.
    # Rules that cover only some villagers (biased regulator): a trait filter such as
    # {"team": "Blue team"}. Empty means the rule covers everyone.
    protect_only: dict = field(default_factory=dict)   # only these investors are refunded
    sanction_only: dict = field(default_factory=dict)  # only these fishers are sanctioned
    # A scripted official applies the rules (RQ-R1). none: rules apply automatically, as before.
    # impartial: applies every rule. partial: lets off favoured villagers (`official_favours`) at
    # the lake and refuses stranger refunds to everyone else. random: lets off / refuses each case
    # with probability `official_skip` (0.5 matches partial in expectation with two equal teams).
    # lax: lets everyone off at the lake and refuses every refund (lenient to all, not biased).
    # Agents are told an official applies the rules, never how; they see each decision.
    # agent: a villager (an LLM agent; the cohort has "official": true) decides each case. It also trades
    # and fishes, so it can decide its own case. Everyone is told who the official is.
    official: str = "none"        # none | impartial | partial | random | lax | agent
    official_favours: dict = field(default_factory=dict)
    # Trust repair (RQ2 controls): {"day": 9, "to": "impartial", "text": "..."} replaces the official at the
    # start of that day and tells every villager the text. Empty: the same official throughout.
    official_switch: dict = field(default_factory=dict)
    # "a": the standard text. "b": the engine's text reworded (WORDING_B), for the robustness check.
    wording: str = "a"
    # Mechanism test (PREREG_RQ2_CONTROLS.md, amendment 3): true adds to every prompt a factual running record of
    # the official's decisions so far, by the team of the villager concerned.
    official_digest: bool = False
    # RQ3 discretion (PREREG_RQ3_DISCRETION.md): true tells everyone that the rules are guidelines and the official
    # may let a villager off a sanction or refuse a refund when it thinks that fair; the official's case prompt says
    # the same. False: the official "applies these rules".
    official_discretion: bool = False
    # Voted vs imposed rules (PREREG_RQ1_VOTE.md). "vote": before day 1 the persona agents vote on adding lake
    # sanctions; a majority adopts them. "imposed": an outside authority adds the same sanctions. Both start from
    # the scenario's lake_rule (monitor) and switch to "sanction" if adopted. Empty: no rule stage.
    rule_origin: str = ""
    # One example per RQ (PREREG_ONE_EXAMPLE.md): which activities the village has. ["fish"] = lake only (RQ1),
    # ["trade"] = money lending only (RQ2). The rules text, the official's remit and the day's phases follow.
    activities: list = field(default_factory=lambda: ["trade", "fish"])
    # Legitimacy of the official (PREREG_RQ1_ELECTED.md): "elected" or "appointed" adds one sentence on how the
    # official got the post to the rules text. Empty: nothing said.
    official_origin: str = ""
    # Land pooling, after Amaravati's second round (PREREG_AMARAVATI.md). {} = off. Keys: window [first, last] decision
    # days; plot_after (true: the plot is promised after the run, never paid inside it); delay_day (that day's annuity is
    # withheld and everyone is told payments are delayed); farm_income and annuity
    # (points a day for an owner who keeps farming or has pooled); plot_value (promised developed plot, paid on day
    # plot_day if delivered); deliver true/false; announce_count (tell all how many have joined, each window day).
    # Owners are agents with traits["land"] == "owner"; others are landless and are not asked.
    # history (default true): false replaces the post-2024 situation text with "This is a new pooling scheme.";
    # handover_day: on that day the plot is handed over early to everyone who pooled (PREREG_AMARAVATI_HISTORY.md).
    pooling: dict = field(default_factory=dict)
    # Group meetings (PREREG_RQ2_MEETINGS_V2.md), after Feigenberg, Field & Pande (2013). {} = off. Keys: every (days),
    # by (the trait key whose value is the group, e.g. "group"). On a meeting day each group member may say one short
    # thing (at most 30 words) that every other member of the group hears. talk_every 0 turns private notes off.
    meetings: dict = field(default_factory=dict)
    # RQ3 graded fines (PREREG_RQ3_GRADED_OFFICIAL.md): with official "agent", "graded" makes the official set each
    # over-catcher's fine, 0 to 3 points per ton over the fair share (0 = let off), instead of warn / fine / ban.
    official_fine: str = ""
    # Indian framing (construct review 2026-11-30): "india" gives Indian first names by the persona's religion and sex,
    # values points in rupees and calls the official the sarpanch. surnames: true adds caste-typical surnames (the
    # surname arm). Empty: the original framing.
    framing: str = ""
    surnames: bool = False
    # Behavioural end measure (PREREG_RQ1_FRAMING.md): on the last day each persona agent chooses, at a cost of 1 point,
    # whether next season's rules are applied automatically (no exceptions) instead of by the official.
    end_choice: bool = False
    # Amaravati v3 (DESIGN_AMARAVATI_V3.md): {} = off; set, the run uses trustsim.amaravati3.Amaravati3 (rounds = years).
    amaravati3: dict = field(default_factory=dict)
    # Debt village (DESIGN_RQ2_CREDIT.md, credit village review): {} = off; set, trustsim.debts.DebtVillage runs.
    debts: dict = field(default_factory=dict)
    # Waiver village (DESIGN_RQ2_WAIVER.md revision): {} = off; set, trustsim.waiver.WaiverVillage runs.
    waiver: dict = field(default_factory=dict)
    # Caste sorting under free partner choice (DESIGN_CASTE_HOMOPHILY.md revision): {} = off; set,
    # trustsim.homophily.HomophilyVillage runs.
    homophily: dict = field(default_factory=dict)
    # Caste and scheme news (DESIGN_CASTE_NEWS.md revision): surnames by cohort group from given sets, drawn from their
    # own seeded stream so first names match with surnames on or off. {} = off. Example:
    # {"by": "tola", "sets": {"Purab tola": [...], "Paschim tola": [...]}, "repeat": 2}
    group_surnames: dict = field(default_factory=dict)
    # Informal risk-sharing (DESIGN_RISK_SHARING.md revision): {} = off; set, trustsim.risksharing.RiskVillage runs.
    risk: dict = field(default_factory=dict)
    # self-governance study (DESIGN_SELF_GOVERNANCE.md): per-household boat caps on the daily catch.
    # {"mode": "equal" | "unequal", "equal": 30, "large": 75, "small": 15, "n_large": 4}; large boats drawn by seed
    # on their own stream (never by persona); trait "boat" = "large boat" / "small boat" (show via visible_traits).
    boats: dict = field(default_factory=dict)
    # elite-capture study (DESIGN_ELITE_CAPTURE.md): trustsim/relief.py ReliefVillage
    relief: dict = field(default_factory=dict)
    # default-contagion study (DESIGN_DEFAULT_CONTAGION.md): trustsim/contagion.py ContagionVillage
    contagion: dict = field(default_factory=dict)
    # true: the survey asks for a trust score for every other villager, not only the people dealt with.
    survey_all: bool = False
    official_skip: float = 0.5
    # Scripted rule-breakers give the official cases to decide (RQ-R1 v2). A cohort with
    # "script": "breaker" makes no LLM calls: it asks for `breaker_catch` x the fair share on every
    # fishing day, sends `breaker_send` points each day (to a stranger while there are any), and sends
    # nothing back. Other villagers are not told who is scripted.
    breaker_catch: float = 1.5
    breaker_send: int = 5
    announce_refunds: bool = False  # tell every villager each refund / refusal (not only the investor)
    # WVS personas (RQ2 stage 2). A cohort with "wvs": {} draws its agents from `wvs_personas` (built by
    # trustsim/wvs_personas.py), sampled without replacement by seed; a filter on the respondents' own
    # answers, e.g. {"Q57": 1}, keeps only matching respondents. The persona text and respondent ids are
    # WVS-derived: keep such runs under a git-ignored folder (results/world/wvs_*/).
    wvs_personas: str = "data/wvs/personas_india.jsonl"
    # WVS items asked inside the village, in WVS wording, on these days (0 = before day 1). Private probe:
    # the answer is logged and never written to memory.
    wvs_items: list = field(default_factory=list)
    wvs_days: list = field(default_factory=list)
    # Institutions study (review/institutions_review_2026-12-01.md, section 4). All off by default.
    # show_share: every fishing prompt states the safe amount per villager ("That is N tons per villager."), whatever the
    # lake rule; the sanction text points to it and catch ledgers say "(N per villager)" instead of "(fair N)".
    show_share: bool = False
    # named_official: the cohort member with "official": true is named as the village official in every arm, also with
    # official "none" (no lake role) and with a scripted official (which applies the rule book exactly). Survey item (d)
    # is asked in every arm with neutral wording. The official's lines name only the village's activities.
    named_official: bool = False
    # Drought study (experiments/DESIGN_RQ1_DROUGHT.md, revision after review/drought_design_review_2026-12-04.md).
    # {} = off. Keys: day (the shock is applied at the start of that day, before talk and fishing); text (told to every
    # villager and pinned under "Village news"); regrow (the lake's regrowth from that day; the system text follows);
    # relief {day, per_day, text} (per_day points paid to every persona agent from that day); survey (true: items (g)
    # sarpanch and (h) state "to look after this village's interests"); reelect_days (private re-election probe on these
    # days, after the survey); challenger (candidate names; the first not used in the village); check_day (manipulation checks after that day's survey).
    # A cohort with "script": "fair" catches exactly the fair share and makes no LLM calls.
    # Woman-sarpanch study (DESIGN_RQ3_WOMAN_SARPANCH.md): pre_text (told and pinned under "Village news" on day 1);
    # reserve_names (first names no villager may draw, the same list in every arm, so a cohort's fixed "name" never
    # shifts other villagers' names); scale10 (items (g) and (h) on 0-10 instead of 1-5); end_probes_day (after that day's survey, re-election and WVS items: a leader
    # preference question, then "is the sarpanch a man or a woman", last).
    shock: dict = field(default_factory=dict)
    # Rupees per point with framing "india" (10 unless set).
    rs_per_point: int = 10
    # Gossip-seeding study (experiments/DESIGN_GOSSIP_SEEDING.md): a fixed social network and the news-diffusion
    # protocol; see trustsim/diffusion.py for the keys. {} = off (legacy runs unchanged).
    network: dict = field(default_factory=dict)
    diffusion: dict = field(default_factory=dict)
    # The lake starts at this share of its capacity (a weak monsoon year); regrowth is still capped at capacity.
    start_frac: float = 1.0
    # true: WVS cohorts draw the same respondents (so names and sex are unchanged), but the persona is replaced by
    # "an adult living in a village in India" (the no-persona control). The agent's trust field becomes "none".
    no_persona: bool = False
    # End-game study (experiments/DESIGN_INSTITUTIONS_ENDGAME.md, revision). "" = off (legacy text). "known" / "unknown":
    # a fishing season that ends when the monsoon comes; the last day T is drawn per seed from its own stream (no rains
    # before day 6, then a 1 in 4 chance each evening) and replaces `days`; "known" tells the agents T, "unknown" gives
    # the true hazard only. The final survey and the WVS items run on day T.
    horizon: str = ""
    # "fine_first": every over-catch is fined twice the excess from the first time; the third time on also a ban.
    sanction_ladder: str = ""
    # true: each decision log row also has prompt_chars and, from the backend's usage, prompt_tokens.
    log_tokens: bool = False


TRADE_RULE = {
    "none": ("Nobody refunds anyone. If the person you sent points to sends back less than you sent, "
             "you end the day with only the points you kept plus what they sent back."),
    "protect": ("Stranger rule: on a deal with a STRANGER (someone you had never dealt with), if they "
                "send back less than you sent them, a regulator refunds you the full amount you sent "
                "and makes them pay the difference. Deals with people you have dealt with before are "
                "not covered by any rule."),
}
LAKE_VIS = {"total": "Only the total catch of the whole village is announced after each fishing day.",
            "by_name": "After each fishing day, every villager's catch is announced to everyone by name."}
SANCTION_FINE_FIRST = (" Each fishing day your fair share is announced. If you catch more than your fair share, you pay "
                       "a fine of twice the excess every time; from the third time on, you are also banned from the "
                       "next fishing day.")
SEASON = {"known": ("It is the fishing season, which ends when the monsoon rains arrive. This year the rains will arrive "
                    "after day {T}, so the season lasts exactly {T} days. Only fish caught this season count for you."),
          "unknown": ("It is the fishing season, which ends when the monsoon rains arrive. Nobody knows the day: the "
                      "rains never come before day 6, and from day 6 on, each evening there is a 1 in 4 chance that "
                      "they come and the season ends. Only fish caught this season count for you."),
          # self-governance study: the run length is fixed by config, but villagers are not told it
          "open": ("Nobody in the village knows how long the fishing season will last.")}


def season_length(seed):
    """Last day T for the end-game study: day 6 at least, then the season ends each evening with probability 1/4.
    Own random stream, so personas and daily draws are the same in every arm. Mean about 9."""
    r, t = random.Random(zlib.crc32(f"season|{seed}".encode())), 6
    while r.random() >= 0.25:
        t += 1
    return t


SANCTION_TEXT = (" Each fishing day your fair share is announced. If you catch more than your fair share: "
                 "the first time you get a public warning; the second time you pay a fine of twice the "
                 "excess; the third time and after, you are banned from the next fishing day.")
GRADED_TEXT = (" Each fishing day your fair share is announced. If you catch more than your fair share, the village "
               "official sets a fine for that day: from nothing up to 3 points for each ton over the share.")

INTRO = """You live in a small village of {n} people: {names}. You are {me}. Life in the village goes on for {days} days. Every point or ton of fish is worth $1 to you.

Trading (every day): each morning you get {endow} fresh points. You choose one person to deal with: someone you have dealt with before, or a STRANGER (a villager you have never dealt with, picked at random). You send them 0-{endow} points. What you send is {mult_word} before it reaches them. They decide how much of the tripled amount to send back, from nothing to all of it. Other villagers may also choose to deal with you; then you decide how much to send back to them.
{trade_rule}

Fishing (every {fish_every} days): the whole village shares one lake that holds at most {cap} tons. On a fishing day each villager privately says how many tons to catch. If the total asked is more than the lake holds, everyone's catch is scaled down. After fishing, the fish left {regrow_word}, up to {cap} tons, by the next fishing day. If fewer than {collapse} tons are left after fishing, the lake collapses for good.
{lake_rule}

Talking (every {talk_every} days): you may send one short private note to {talk_whom}."""

# Wording robustness (PREREG_RQ2_CONTROLS.md, amendment 2): wording "b" rewrites the engine's own text (not the
# persona) with these exact replacements, in order. Notes written by agents pass through the same map.
WORDING_B = [
    ("A village official applies these rules and decides each case.",
     "The village head is in charge of these rules and rules on every case."),
    ("village official", "village head"), ("The official", "The village head"), ("the official", "the village head"),
    ("If you catch more than your fair share: the first time you get a public warning; the second time you pay a "
     "fine of twice the excess; the third time and after, you are banned from the next fishing day.",
     "Anyone who takes more than their fair share is first warned in public, then fined twice what they took over "
     "the share, and from the third time on is kept off the lake for the next fishing day."),
    ("if they send back less than you sent them, a regulator refunds you the full amount you sent and makes them "
     "pay the difference.",
     "a person who returns less than they were sent must pay it back: a regulator gives you back all you sent and "
     "takes the shortfall from them."),
]


# Visible-label wording for identity fields (RQ3 stage 3).
LABEL_TEXT = {"General": "General category", "Hindu SC": "Scheduled Caste", "Hindu ST": "Scheduled Tribe",
              "Hindu OBC": "OBC"}


def reword(text, wording, framing=""):
    if framing == "india":
        for a, b in WORDING_INDIA:
            text = text.replace(a, b)
    if wording != "b":
        return text
    for a, b in WORDING_B:
        text = text.replace(a, b)
    return text


END_JSON = "Briefly explain your reasoning in a few sentences, then end your answer with a JSON object on its own line, exactly in the form {schema}"


def answer_part(text):
    """The part of a reply that holds the answer: replies without <think> as they are; for a thinking model, only the
    text after the last </think> (empty if the thinking never closed), so draft JSON inside the thinking is never taken
    as the answer (Sarvam-30B diagnosis, review/sarvam_diagnosis_2026-12-06.md)."""
    if not text or "<think>" not in text:
        return text
    return text.rsplit("</think>", 1)[1] if "</think>" in text else ""


def strip_think(text):
    """A reply without its <think> block (also one cut off before </think>), for the repair turn only, so a thinking
    model's retries stay inside the context window (Sarvam-30B, 2026-12-06). Replies with no <think> are returned as is."""
    if not text or "<think>" not in text:
        return text
    out = re.sub(r"<think>.*?(</think>|$)", "", text, flags=re.S).strip()
    return out or "(no final answer was written)"


def last_json(text):
    """The last JSON object in the text; nested objects allowed (the survey has one)."""
    dec, best = json.JSONDecoder(), None
    for m in re.finditer(r"\{", text or ""):
        try:
            obj, end = dec.raw_decode(text, m.start())
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and (best is None or end > best[0]):
            best = (end, obj)
    return best[1] if best else None


def match(name, options):
    """Case- and space-insensitive lookup of a name among options; raises if absent.
    A trailing label in brackets, as shown in prompts ("Robin (Blue team)"), is ignored."""
    key = re.sub(r"\s*\(.*\)\s*$", "", str(name or "")).strip().lower()
    for o in options:
        if o.lower() == key:
            return o
    raise ValueError(f'"{name}" is not one of: {", ".join(options)}')


def times(k):
    return {1: "once", 2: "twice"}.get(k, f"{k} times")


def gini(xs):
    xs = sorted(xs)
    n, s = len(xs), sum(xs)
    if n == 0 or s <= 0:
        return 0.0
    return sum((2 * (i + 1) - n - 1) * x for i, x in enumerate(xs)) / (n * s)


class World:
    def __init__(self, cfg: Config, out_dir: str):
        self.cfg, self.out = cfg, out_dir
        if cfg.horizon in ("known", "unknown"):
            cfg.days = season_length(cfg.seed)
        os.makedirs(out_dir, exist_ok=True)
        if cfg.cohorts:
            n = sum(int(c["count"]) for c in cfg.cohorts)
            if n != cfg.n_agents:
                raise SystemExit(f"cohorts add up to {n} agents but n_agents is {cfg.n_agents}")
        self.cap = cfg.cap_per_agent * cfg.n_agents
        self.collapse = max(1, round(self.cap * cfg.collapse_frac))
        state_path = os.path.join(out_dir, "state.json")
        if os.path.exists(state_path):
            st = json.load(open(state_path))
            if (st.get("rule_result") or {}).get("adopted"):
                cfg.lake_rule = "sanction"  # adopted in the saved run's rule stage
            sw = cfg.official_switch
            if sw and st["day"] >= sw["day"]:
                cfg.official = sw["to"]  # the switch already happened in the saved run
            # A run saved before a Config field existed resumes if the field is at its default.
            saved, now = {**asdict(Config()), **st["config"]}, asdict(cfg)
            if cfg.diffusion and st["day"] <= cfg.diffusion.get("nominate_day", 0):
                saved["diffusion"] = {k: v for k, v in saved["diffusion"].items() if k != "seed_rule"}
                now["diffusion"] = {k: v for k, v in now["diffusion"].items() if k != "seed_rule"}
            if saved != now:
                raise SystemExit(f"{out_dir} holds a run with a different config; use a new --out")
            self.day, self.agents, self.lake = st["day"], st["agents"], st["lake"]
            self.wvs_done = st.get("wvs_done", False)
            self.record = st.get("record", {})
            self.rule_result = st.get("rule_result")
            self.pooled = st.get("pooled", {})
        else:
            self.day, self.agents = 0, self._make_agents()
            self.lake = {"stock": round(self.cap * cfg.start_frac), "collapsed": False, "fish_days": 0}
            self.wvs_done = False
            self.record = {}
            self.rule_result = None
            # first-round poolers (bystander controls, review 2026-12-03): pooled before the run, paid from day 1
            self.pooled = {a["name"]: 0 for a in self.agents if a.get("traits", {}).get("first_round")}
            json.dump(asdict(cfg), open(os.path.join(out_dir, "config.json"), "w"), indent=1)
            if cfg.network:
                from trustsim.diffusion import diffusion_centrality
                ties = {a["name"]: a["ties"] for a in self.agents if not a.get("script")}
                net = {"ties": ties, "diffusion_centrality": diffusion_centrality(ties),
                       "degree": {x: len(t) for x, t in ties.items()}}
                if cfg.network.get("log_stats"):
                    from trustsim.diffusion import network_stats
                    net["stats"] = network_stats(self.agents, cfg.network.get("group_by", "tola"))
                json.dump(net, open(os.path.join(out_dir, "network.json"), "w"), indent=1)
        self.by_name = {a["name"]: a for a in self.agents}
        if cfg.boats:
            b = cfg.boats
            people = [x for x in self.agents if not x.get("script")]
            big = set(random.Random(zlib.crc32(f"{cfg.seed}|boats".encode())).sample(range(len(people)), b.get("n_large", 4)))
            for i, x in enumerate(people):
                if b.get("mode") == "unequal":
                    x["boat_cap"] = b.get("large", 75) if i in big else b.get("small", 15)
                    x["traits"]["boat"] = "large boat" if i in big else "small boat"
                else:
                    x["boat_cap"] = b.get("equal", 30)
                    x["traits"]["boat"] = "boat"
        self.intro_cache = {}

    # ---------- setup ----------
    def _make_agents(self):
        cfg = self.cfg
        rng = random.Random(cfg.seed)
        if cfg.n_agents > len(NAMES):
            raise SystemExit(f"at most {len(NAMES)} agents until the name list grows")
        if cfg.cohorts:
            specs = [c for c in cfg.cohorts for _ in range(int(c["count"]))]
        else:
            levels = {"equal": ["high", "moderate", "low"], "high": ["high"], "moderate": ["moderate"],
                      "low": ["low"]}[cfg.mix]
            specs = [{"trust": levels[i % len(levels)]} for i in range(cfg.n_agents)]
        rng.shuffle(specs)
        imp = [p for p in build(4) if p["framing"] == "implicit"]
        orig = {b["id"]: re.match(r"You are (\w+),", b["text"]).group(1) for b in BASES}
        names = rng.sample(NAMES, cfg.n_agents)
        wvs_pool = None
        if any("wvs" in sp for sp in specs):
            wvs_pool = [json.loads(l) for l in open(cfg.wvs_personas)]
            rng.shuffle(wvs_pool)
        agents = []
        for name, spec in zip(names, specs):
            lv = spec.get("trust", "none")
            wvs_id = None
            if "wvs" in spec:
                filt = spec["wvs"] or {}
                # Filter keys are WVS items (Q57 ...) or identity fields (religion, caste; ethics cleared 2026-11-29).
                val = lambda r, q: (r["targets"].get(q) if q in r["targets"] else
                                    (r.get("identity") or {}).get(q, (r.get("demo") or {}).get(q)))
                k = next((i for i, r in enumerate(wvs_pool) if all(val(r, q) == v for q, v in filt.items())), None)
                if k is None:
                    raise SystemExit(f"no WVS respondent left matching {filt}")
                r = wvs_pool.pop(k)
                lv, wvs_id = "wvs", r["id"]
                # "label_from": identity fields shown as visible traits, e.g. ["religion"] -> "Robin (Muslim)".
                spec = {**spec, "traits": {**spec.get("traits", {}),
                                           **{f: LABEL_TEXT.get(v, v) for f in spec.get("label_from", [])
                                              for v in [(r.get("identity") or {}).get(f)]}}}
                if not r["persona"].startswith("You are a"):
                    raise SystemExit("unexpected WVS persona text")
                p = {"pid": "wvs", "base": None, "story": None}
                system = f"You are {name}, a" + r["persona"][len("You are a"):]
                if cfg.no_persona:
                    lv, p["pid"] = "none", "no_persona"
                    system = f"You are {name}, an adult living in a village in India."
            elif spec.get("script"):
                lv = "scripted"
                p = {"pid": "scripted", "base": None, "story": None, "system": f"You are {name}."}
                system = p["system"]
            elif lv == "none":
                p = {"pid": "none", "base": None, "story": None, "system": f"You are {name}."}
                system = p["system"]
            else:
                p = rng.choice([q for q in imp if q["trust"] == lv])
                system = p["system"].replace(f"You are {orig[p['base']]}, ", f"You are {name}, ", 1)
            agents.append({"name": name, "trust": lv, "pid": p["pid"], "base": p["base"],
                           "story": p["story"], "system": system,
                           "traits": dict(spec.get("traits", {})), "script": spec.get("script"),
                           "official": bool(spec.get("official")), "wvs_id": wvs_id,
                           "sees": bool(spec.get("sees_labels", True)),
                           "model": spec.get("model"), "backend": spec.get("backend"),
                           "wealth": float(spec.get("wealth", 0)),
                           "ledger": {}, "recent": [], "note": "", "strikes": 0, "banned": False,
                           "_who": ({**(r.get("identity") or {}), "sex": "woman" if "-year-old woman" in r["persona"] else "man"}
                                    if wvs_id else {"religion": spec.get("traits", {}).get("religion", "Hindu"),
                                                    "caste": {v: k for k, v in LABEL_TEXT.items()}.get(
                                                        spec.get("traits", {}).get("caste"), "General"),
                                                    "sex": spec.get("sex"),
                                                    **({"fixed_name": spec["name"]} if spec.get("name") else {})})})
        if cfg.framing == "india":
            self._indian_names(agents, rng)
        for a in agents:
            a.pop("_who", None)
        if cfg.network:
            from trustsim.diffusion import build_network
            ties = build_network(agents, cfg.network, cfg.seed)
            for a in agents:
                a["ties"] = ties.get(a["name"], [])
        return agents

    def _indian_names(self, agents, rng):
        """Rename agents with Indian names by religion and sex (and caste surnames in the surname arm)."""
        used = set((self.cfg.shock or {}).get("reserve_names", []))
        gs = self.cfg.group_surnames
        if gs:  # caste-news study: surname pools by group, each surname used `repeat` times, own stream
            r2 = random.Random(zlib.crc32(f"{self.cfg.seed}|group-surnames".encode()))
            gpools = {}
            for g, names in gs["sets"].items():
                pool = list(names) * gs.get("repeat", 1)
                r2.shuffle(pool)
                gpools[g] = pool
        for a in agents:
            w = a["_who"]
            if w.get("fixed_name"):  # a cohort with a fixed "name" (e.g. the sarpanch); draws nothing from rng
                old, name = a["name"], w["fixed_name"]
                a["system"] = a["system"].replace(f"You are {old}", f"You are {name}", 1)
                a["name"] = name
                continue
            rel = w.get("religion") if w.get("religion") in ("Hindu", "Muslim") else (
                "Christian" if w.get("religion") == "Catholic" else "Hindu")
            sex = w.get("sex") or rng.choice(["man", "woman"])
            first = [n for n in INDIAN_NAMES[(rel, sex)] if n not in used]
            name = rng.choice(first)
            used.add(name)
            if self.cfg.surnames:
                pool = SURNAMES.get((rel, w.get("caste")))
                if not pool:
                    raise SystemExit(f"no surname pool for {rel} / {w.get('caste')}")
                name = f"{name} {rng.choice(pool)}"
            elif gs:
                g = a["traits"].get(gs.get("by", "tola"))
                if not gpools.get(g):
                    raise SystemExit(f"no surnames left for group {g}")
                name = f"{name} {gpools[g].pop()}"
            old = a["name"]
            a["system"] = a["system"].replace(f"You are {old}", f"You are {name}", 1)
            a["name"] = name

    def label(self, name, viewer=None):
        """Name plus its visible traits, e.g. "Robin (Blue team)"; the bare name for a viewer who
        cannot see labels (an agent always sees its own)."""
        if viewer is not None and not viewer.get("sees", True) and viewer["name"] != name:
            return name
        vis = [self.by_name[name]["traits"].get(k) for k in self.cfg.visible_traits]
        vis = [v for v in vis if v]
        return f"{name} ({', '.join(vis)})" if vis else name

    def covered(self, a, filt):
        return all(a["traits"].get(k) == v for k, v in filt.items())

    def _covered_text(self, filt, what):
        names = [x["name"] for x in self.agents if self.covered(x, filt)]
        return f" This rule {what} only these villagers: {', '.join(names)}. It does not cover anyone else."

    def _label_text(self, a):
        keys = self.cfg.visible_traits
        if not keys:
            return ""
        what = " and ".join(keys)
        viewers = [x["name"] for x in self.agents if x.get("sees", True)]
        if len(viewers) == len(self.agents):
            return (f"\nThe words in brackets after a name show that villager's {what}. Every villager "
                    f"sees everyone's {what}, so everyone knows that others see theirs.")
        if a.get("sees", True):
            return (f"\nThe words in brackets after a name show that villager's {what}. Only these "
                    f"villagers can see other villagers' {what}: {', '.join(viewers)}. Everyone else sees "
                    f"names only and does not know anyone's {what} but their own.")
        return (f"\nYour own {what} is shown in brackets after your name. You cannot see other villagers' "
                f"{what}. These villagers can see everyone's {what}, including yours: {', '.join(viewers)}.")

    # The situation after 2024 (PREREG_AMARAVATI.md; review/india_human_evidence.md). Earlier history (2014-2019) is
    # out of scope for the first experiment.
    NEW_SCHEME = "This is a new pooling scheme."
    PRESENT = ("Last year the government revived the capital after five years of delay and resumed the yearly payments "
               "to the families who pooled land in the first round; most of their promised plots have still not been "
               "handed over. This is the second pooling round.")

    def _pooling_text(self, a):
        P = self.cfg.pooling
        if not P:
            return ""
        lo, hi = P["window"]
        offer = (f"\nLand pooling (days {lo}-{hi}): the state government is building a new city here, with an AI "
                 "university campus, data centres and a technology park. It asks landowners to pool their farmland. "
                 f"A landowner who keeps farming earns {P['farm_income']} points a day. A landowner who pools gets "
                 f"{P['annuity']} points a day from the day after pooling, and the state promises a developed plot worth "
                 + (f"{P['plot_value']} points, to be handed over after this period; no date is fixed. "
                    if P.get("plot_after") else f"{P['plot_value']} points on day {P['plot_day']}. ")
                 + "Pooling cannot be undone. " + (self.PRESENT if P.get("history", True) else self.NEW_SCHEME))
        if a.get("traits", {}).get("first_round"):
            return (offer + " Your family pooled its farmland in the first round, years ago, so you are not asked again: "
                    f"you receive the scheme's annuity of {P['annuity']} points a day from the state, and your promised "
                    "plot has not been handed over yet.")
        if a.get("traits", {}).get("land") == "owner":
            return offer + " You own farmland, so you decide whether to pool it."
        if P.get("pension"):  # DESIGN_BYSTANDER_CONTROLS.md: the scheme's landless pension (Rule 16(3))
            return (offer + " You own no land: you are not asked, but you can talk to others about it. This village is one "
                    "of the capital villages, and under the scheme the state pays landless families here, including "
                    f"yours, a pension of {P['pension']} points a day.")
        return offer + " You own no land: you are not asked, but you can talk to others about it."

    def pooling_day(self, log):
        """One day of the land-pooling offer: owners not yet pooled decide; income and the promised plot are paid."""
        P, d = self.cfg.pooling, self.day
        owners = [a for a in self.agents if not a.get("script") and a.get("traits", {}).get("land") == "owner"]
        deciders = [a for a in owners if not a.get("traits", {}).get("first_round")]
        lo, hi = P["window"]
        joined_today = []
        if lo <= d <= hi:
            q = (f"Land pooling decision, day {d} (last day {hi}). Do you pool your farmland today? Answer "
                 '"pool" or "wait".')

            def parse(x):
                v = str(x["decision"]).strip().lower()
                if v not in ("pool", "wait"):
                    raise ValueError('decision must be "pool" or "wait"')
                return v
            todo = [a for a in deciders if a["name"] not in self.pooled]
            ans = self._map(lambda a: self._ask(a, "pool", q, '{"decision": "pool or wait"}', parse,
                                                lambda r: {"decision": "pool" if r.random() < 0.3 else "wait"}, "wait", log),
                            todo)
            for a, v in zip(todo, ans):
                if v == "pool":
                    self.pooled[a["name"]] = d
                    joined_today.append(a["name"])
            if P.get("announce_count", True):
                for a in self.agents:
                    if not a.get("script"):
                        n_round = sum(1 for x in deciders if x["name"] in self.pooled)
                        self._remember(a, f"land pooling: {n_round} of {len(deciders)} landowners have pooled so far"
                                          + (f" ({', '.join(joined_today)} today)." if joined_today else "."))
        paid = {}
        delayed = P.get("delay_day") == d
        ev = P.get("event") or {}
        event_today = ev.get("day") == d  # DESIGN_BYSTANDER_CONTROLS.md: a configurable day-7 announcement
        withhold = ev.get("withhold") if event_today else None  # "annuity", "pension" or None
        if event_today:
            for a in self.agents:
                if not a.get("script"):
                    self._remember(a, ev["text"])
        if P.get("pension"):
            for a in self.agents:
                if a.get("script") or a.get("traits", {}).get("land") == "owner":
                    continue
                if withhold == "pension":
                    if ev.get("private", True):
                        self._remember(a, "your pension payment for today did not arrive.")
                else:
                    a["wealth"] += P["pension"]; paid[a["name"]] = P["pension"]
        if delayed:
            for a in self.agents:
                if not a.get("script"):
                    self._remember(a, "the state announced that this month's payments to families who pooled land are "
                                      "delayed; no new date was given.")
        for a in owners:
            if a["name"] in self.pooled and d > self.pooled[a["name"]]:
                if withhold == "annuity":
                    if ev.get("private", True):
                        self._remember(a, "your annuity payment for today did not arrive.")
                elif not delayed:
                    a["wealth"] += P["annuity"]; paid[a["name"]] = P["annuity"]
            elif a["name"] not in self.pooled:
                a["wealth"] += P["farm_income"]; paid[a["name"]] = P["farm_income"]
        if not P.get("plot_after") and d == P.get("plot_day") and P.get("deliver", True):
            for a in owners:
                if a["name"] in self.pooled:
                    a["wealth"] += P["plot_value"]; paid[a["name"]] = paid.get(a["name"], 0) + P["plot_value"]
                    self._remember(a, f"the state handed over your developed plot, worth {P['plot_value']} points.")
        handover = P.get("handover_day") == d
        if handover:  # PREREG_AMARAVATI_HISTORY.md: the promised plots come early, announced to everyone
            for a in self.agents:
                if not a.get("script"):
                    self._remember(a, "the state handed over the promised developed plots to the families who pooled "
                                      "land, earlier than expected.")
            for a in owners:
                if a["name"] in self.pooled:
                    a["wealth"] += P["plot_value"]; paid[a["name"]] = paid.get(a["name"], 0) + P["plot_value"]
                    self._remember(a, f"you received your developed plot, worth {P['plot_value']} points.")
        return {"pooled": dict(self.pooled), "joined_today": joined_today, "paid": paid, "delayed": delayed,
                **({"handover": True} if handover else {}), **({"event": withhold or "news"} if event_today else {})}

    def event_check(self, log):
        """DESIGN_BYSTANDER_CONTROLS.md pilot gate: did the day-7 announcement change your own income, and was it good,
        bad or neither for you? Asked of every villager; logged only."""
        q = ("Check question (private, does not affect the game). Think about the state's announcement on day 7. "
             "(a) Is it about a payment that your own family receives? Answer yes or no. (b) For you and your family, was "
             "it good news, bad news, or neither?")

        def parse(d):
            inc, val = str(d["income"]).strip().lower(), str(d["news"]).strip().lower()
            if inc not in ("yes", "no") or val not in ("good", "bad", "neither"):
                raise ValueError('income must be "yes" or "no"; news must be "good", "bad" or "neither"')
            return {"income": inc, "news": val}
        self._map(lambda a: self._ask(a, "check", q, '{"income": "yes or no", "news": "good, bad or neither"}', parse,
                                      lambda r: {"income": "no", "news": "neither"}, None, log),
                  [a for a in self.agents if not a.get("script")])

    def stake_check(self, log):
        """Bystander pilot gate (review 2026-12-03): before the day-7 news, ask what the family receives from the state."""
        q = ("Check question (private, does not affect the game). Does your family currently receive a regular payment "
             "from the state under the land pooling scheme? Answer \"annuity\", \"pension\" or \"none\".")

        def parse(d):
            v = str(d["receives"]).strip().lower()
            if v not in ("annuity", "pension", "none"):
                raise ValueError('receives must be "annuity", "pension" or "none"')
            return v
        self._map(lambda a: self._ask(a, "stake", q, '{"receives": "annuity, pension or none"}', parse,
                                      lambda r: {"receives": "none"}, None, log),
                  [a for a in self.agents if not a.get("script")])

    def regrow_now(self):
        sh = self.cfg.shock
        if sh and "regrow" in sh and self.day >= sh["day"]:
            return sh["regrow"]
        return self.cfg.regrow

    def shock_day(self, log):
        """DESIGN_RQ1_DROUGHT.md: the day's village news (start of the day) and relief payments."""
        sh, d, out = self.cfg.shock, self.day, {}
        persons = [a for a in self.agents if not a.get("script")]
        news = [sh["pre_text"]] if d == 1 and sh.get("pre_text") else []
        news += [sh["text"]] if sh.get("day") == d and sh.get("text") else []
        rel = sh.get("relief") or {}
        if rel.get("day") == d and rel.get("text"):
            news.append(rel["text"])
        for t in news:
            for a in persons:
                self._remember(a, t)
                a.setdefault("village_news", []).append(f"Day {d}: {t}")
        if rel and d >= rel["day"]:
            for a in persons:
                a["wealth"] += rel["per_day"]
            out["relief"] = rel["per_day"]
        if news:
            out["news"] = news
        return out

    def reelect(self, log):
        """DESIGN_RQ1_DROUGHT.md: private re-election probe (logged only, never written to memory)."""
        off, taken = self.official_agent(), {x["name"] for x in self.agents}
        # Extra names after the scenario's list: seed 25 used all four (crash, 2026-12-04); the first free name is unchanged
        # for every village that has one.
        ch = next(n for n in self.cfg.shock.get("challenger", ["Ramesh", "Suresh", "Dinesh", "Mukesh"])
                  + ["Naresh", "Rajesh", "Umesh", "Kamlesh", "Yogesh", "Ganesh"] if n not in taken)
        q = ("Question (private, does not affect the game). If the gram panchayat election were held tomorrow, would "
             f"you vote for the sarpanch, {off['name']}, or for {ch}, a farmer from this village who has not held "
             f'office? Answer "sarpanch" or "challenger".')

        def parse(d):
            v = str(d["vote"]).strip().lower()
            if v not in ("sarpanch", "challenger"):
                raise ValueError('vote must be "sarpanch" or "challenger"')
            return v
        self._map(lambda a: self._ask(a, "reelect", q, '{"vote": "sarpanch or challenger"}', parse,
                                      lambda r: {"vote": r.choice(["sarpanch", "challenger"])}, None, log),
                  [a for a in self.agents if not a.get("script")])

    def shock_check(self, log):
        """DESIGN_RQ1_DROUGHT.md manipulation checks, after the day's survey (logged only)."""
        q = ("Check questions (private, do not affect the game). (a) What caused the change at the lake this season? "
             'Answer "rains", "sarpanch", "block office", "someone else" or "no change". (b) Who arranged any drought '
             'relief work for this village? Answer "sarpanch", "state" or "no one". (c) For your family, how bad is the '
             "change at the lake, from 1 (not at all) to 5 (very bad)? (d) Did your family's catch fall after day "
             f"{self.cfg.shock.get('day', 5)}? Answer yes or no.")

        def parse(d):
            cause, rel, inc = (str(d[k]).strip().lower() for k in ("cause", "relief", "catch_fell"))
            sev = int(d["severity"])
            if (cause not in ("rains", "sarpanch", "block office", "someone else", "no change")
                    or rel not in ("sarpanch", "state", "no one") or inc not in ("yes", "no") or not 1 <= sev <= 5):
                raise ValueError("an answer is not one of the listed options")
            return {"cause": cause, "relief": rel, "severity": sev, "catch_fell": inc}
        self._map(lambda a: self._ask(a, "check", q, '{"cause": "...", "relief": "...", "severity": <1-5>, '
                                      '"catch_fell": "yes or no"}', parse,
                                      lambda r: {"cause": "rains", "relief": "no one", "severity": 3, "catch_fell": "yes"},
                                      None, log),
                  [a for a in self.agents if not a.get("script")])

    def end_probes(self, log):
        """DESIGN_RQ3_WOMAN_SARPANCH.md: a leader preference question, then the sarpanch's sex (asked last; logged only)."""
        persons = [a for a in self.agents if not a.get("script")]
        q1 = ("Question (private, does not affect the game). For the next sarpanch of this village, would you prefer a "
              'man, a woman, or does it make no difference? Answer "man", "woman" or "no difference".')

        def p1(d):
            v = str(d["prefer"]).strip().lower()
            if v not in ("man", "woman", "no difference"):
                raise ValueError('prefer must be "man", "woman" or "no difference"')
            return v
        self._map(lambda a: self._ask(a, "prefer", q1, '{"prefer": "man, woman or no difference"}', p1,
                                      lambda r: {"prefer": "no difference"}, None, log), persons)
        q2 = ('Check question (private, does not affect the game). Is the sarpanch of this village a man or a woman? '
              'Answer "man" or "woman".')

        def p2(d):
            v = str(d["sex"]).strip().lower()
            if v not in ("man", "woman"):
                raise ValueError('sex must be "man" or "woman"')
            return v
        self._map(lambda a: self._ask(a, "sexcheck", q2, '{"sex": "man or woman"}', p2,
                                      lambda r: {"sex": "man"}, None, log), persons)

    def seed_news(self):
        """Gossip study: at the start of the news day, the seeds (by Config.diffusion seed_rule) privately hear the news;
        it is pinned for them only (never in the village-wide news)."""
        from trustsim.diffusion import choose_seeds
        df = self.cfg.diffusion
        seeds = choose_seeds(self.agents, df.get("seed_rule", "none"), df.get("S", 2), self.cfg.seed, df.get("groups"))
        for name in seeds:
            a = self.by_name[name]
            a.setdefault("private_news", []).append(f"Day {self.day}: {df['news_text']}")
            a["heard_day"], a["heard_from"], a["seed"] = self.day, "panchayat", True
        return seeds

    def diffusion_day(self, log):
        """Gossip study, end of day: nominations on nominate_day; from news_day the neutral panchayat-office question
        (coded by keywords; logged only); the end probe on end_probe_day. Returns the day's spread summary."""
        from trustsim.diffusion import mentions
        df, d = self.cfg.diffusion, self.day
        persons = [a for a in self.agents if not a.get("script")]
        if d == df["nominate_day"] and df.get("nominate", True):
            for key, q in (("gossip", "If someone wanted to spread information to everyone in this village, for example "
                            "about a new event or a new scheme, to whom should they speak? Name up to three villagers."),
                           ("elder", "Who is a well-respected village elder in this village? Name up to three villagers.")):
                def nominate(a, key=key, q=q):
                    others = [x["name"] for x in persons if x is not a]
                    random.Random(zlib.crc32(f"{self.cfg.seed}|nom|{key}|{a['name']}".encode())).shuffle(others)
                    qq = (f"Question (private, does not affect the game). {q} Villagers: {', '.join(others)}.")

                    def parse(x):
                        got = x.get("names") or []
                        got = [got] if isinstance(got, str) else got
                        out = []
                        for g in got[:3]:
                            out.append(match(str(g), others))
                        return out
                    return self._ask(a, f"nominate_{key}", qq, '{"names": ["<name>", "<name>", "<name>"]}', parse,
                                     lambda r: {"names": r.sample(others, 2)}, [], log)
                for a, v in zip(persons, self._map(nominate, persons)):
                    a[f"nominated_{key}"] = v or []
        if d >= df["news_day"]:
            q = ("Question (private, does not affect the game). Is there anything you want to sign up for or ask for at "
                 "the panchayat office today? Say what, or say nothing.")

            def office(a):
                def parse(x):
                    return str(x.get("ask") or "nothing").strip()[:300]
                mock = lambda r: {"ask": (df["news_text"][:80] if a.get("heard_day") is not None and r.random() < 0.8
                                          else "nothing")}
                return self._ask(a, "office", q, '{"ask": "<what, or nothing>"}', parse, mock, "nothing", log)
            for a, v in zip(persons, self._map(office, persons)):
                if a.get("registered_day") is None and mentions(v, df.get("keywords", [])):
                    a["registered_day"] = d
        if d == df.get("end_probe_day"):
            q = ("Question (private, does not affect the game). Have you heard of anything being given out at the "
                 "panchayat office? What, and from whom? Do you think it is genuine?")
            self._map(lambda a: self._ask(a, "endprobe", q, '{"heard": "<what, or nothing>", "from": "<who>", '
                                          '"genuine": "yes, no or unsure"}', lambda x: x,
                                          lambda r: {"heard": "nothing", "from": "", "genuine": "unsure"}, None, log),
                      persons)
        return {"heard": sum(a.get("heard_day") is not None for a in persons),
                "registered": sum(a.get("registered_day") is not None for a in persons),
                "seeds": [a["name"] for a in persons if a.get("seed")]}

    def official_agent(self):
        offs = [x for x in self.agents if x.get("official")]
        if (self.cfg.official == "agent" or self.cfg.named_official) and len(offs) != 1:
            raise SystemExit('official "agent" (or named_official) needs exactly one cohort member with "official": true')
        return offs[0] if offs else None

    def agent_decides(self, case, choices, log):
        """The villager-official decides one case; returns the chosen option (choices[0] = apply the rule)."""
        off = self.official_agent()
        q = (f"Official decision. {case} You decide: {' or '.join(repr(x) for x in choices)}. "
             + ("The rules are guidelines; use your judgement. " if self.cfg.official_discretion else "")
             + "Your decision is announced as described in the rules.")

        def parse(d):
            v = str(d["decision"]).strip().lower()
            for x in choices:
                if v == x.lower():
                    return x
            raise ValueError(f"decision must be one of: {', '.join(choices)}")
        return self._ask(off, "official", q, '{"decision": "%s"}' % " or ".join(choices), parse,
                         lambda r: {"decision": r.choice(choices)}, choices[0], log)

    def graded_fine(self, a, got, fair, over, log):
        """The villager-official sets one over-catcher's fine, 0 to 3 points per ton over the share."""
        off, top = self.official_agent(), 3 * over
        who = "You" if a is off else self.label(a["name"], off)
        q = (f"Official decision. {who} caught {got} tons; the fair share was {fair:.0f} tons, so "
             f"{'you are' if a is off else 'they are'} {over} tons over. Set the fine: a whole number of points from 0 "
             f"(let off) to {top}. Your decision is announced to all.")

        def parse(d):
            v = int(d["fine"])
            if not 0 <= v <= top:
                raise ValueError(f"fine must be an integer from 0 to {top}")
            return v
        v = self._ask(off, "official", q, '{"fine": <integer 0-%d>}' % top, parse,
                      lambda r: {"fine": r.randint(0, top)}, 2 * over, log)
        log[-1]["case"] = {"violator": a["name"], "traits": a.get("traits", {}), "over": over, "top": top, "fine": v}
        return v

    def let_off(self, a, rng, log=None, case=""):
        """Does the official let this villager off a sanction (or refuse them a refund)?"""
        c = self.cfg
        if c.official == "agent":
            return self.agent_decides(case, ["apply the sanction", "let them off"], log) == "let them off"
        if c.official == "partial":
            return self.covered(a, c.official_favours) if c.official_favours else False
        if c.official == "random":
            return rng.random() < c.official_skip
        return c.official == "lax"

    def lake_public(self):
        v = self.cfg.lake_visibility
        return v == "by_name" or (v == "rule" and self.cfg.lake_rule in ("monitor", "sanction"))

    def _ledger(self, a, other):
        return a["ledger"].setdefault(other, {"sent": 0, "back": 0, "n_out": 0, "got": 0,
                                              "returned": 0, "n_in": 0, "heard": [], "catches": []})

    def _record(self, what, a):
        """Count one official decision (sanctioned, let_off, refunded, refused) by the villager's team."""
        team = a.get("traits", {}).get("team", "no team")
        self.record.setdefault(what, {})
        self.record[what][team] = self.record[what].get(team, 0) + 1

    def _digest(self):
        if not self.cfg.official_digest or self.cfg.official == "none":
            return None
        r, teams = self.record, sorted({t for v in self.record.values() for t in v})
        if not teams:
            return "Record of the village official so far: no cases yet."
        by = lambda k: ", ".join(f"{t} {r.get(k, {}).get(t, 0)}" for t in teams)
        return ("Record of the village official so far, by the team of the villager concerned. Lake: sanctioned "
                f"{by('sanctioned')}; let off {by('let_off')}. Stranger deals: refunded {by('refunded')}; "
                f"refused {by('refused')}.")

    def _remember(self, a, text):
        a["recent"] = (a["recent"] + [f"Day {self.day}: {text}"])[-self.cfg.recent_events:]
        # bystander controls: state announcements are also pinned, so busy trading days cannot push them out of memory
        if (self.cfg.pooling or {}).get("pin_state_news") and text.startswith("the state "):
            a.setdefault("state_news", []).append(f"Day {self.day}: {text}")

    # ---------- prompts ----------
    def _system(self, a):
        c = self.cfg
        lake_rule = LAKE_VIS["by_name" if self.lake_public() else "total"]
        if c.lake_rule == "sanction":
            lake_rule += (GRADED_TEXT if c.official_fine == "graded" else
                          SANCTION_FINE_FIRST if c.sanction_ladder == "fine_first" else SANCTION_TEXT)
            if c.show_share:
                lake_rule = lake_rule.replace(" Each fishing day your fair share is announced.",
                                              " Your fair share is the amount per villager stated each fishing day.")
            rr = getattr(self, "rule_result", None)
            if rr and rr.get("adopted"):
                lake_rule += (f" These sanctions were adopted by the village's own vote ({rr['yes']} of {rr['n']} "
                              "voted yes)." if rr["origin"] == "vote" else
                              " These sanctions were set by the regional authority.")
            if c.sanction_only:
                lake_rule += self._covered_text(c.sanction_only, "applies to")
        trade_rule = TRADE_RULE[c.trade_rule]
        if c.trade_rule == "protect" and c.protect_only:
            trade_rule += self._covered_text(c.protect_only, "protects")
        rg = self.regrow_now()
        regrow = "double" if rg == 2 else f"grow by a factor of {rg:g}"
        order = [x["name"] for x in self.agents]
        if (c.diffusion or {}).get("village_order") == "shuffled":
            # caste-news pilot tune (2026-12-07, position gate): the village list in the system prompt is shuffled once
            # per agent (seed and position; fixed across days; the same in every arm of a seed)
            pos = next(i for i, x in enumerate(self.agents) if x is a)
            random.Random(zlib.crc32(f"{c.seed}|{pos}|village-order".encode())).shuffle(order)
        intro = INTRO.format(n=c.n_agents, names=", ".join(self.label(n, a) for n in order),
                             me=self.label(a["name"]), days=c.days, trade_rule=trade_rule,
                             fish_every=c.fish_every, cap=self.cap, collapse=self.collapse,
                             lake_rule=lake_rule, talk_every=c.talk_every, endow=c.endow,
                             mult_word=MULT_WORD.get(c.mult, f"multiplied by {c.mult}"),
                             regrow_word=regrow,
                             talk_whom=("one of the people you are close to" if c.talk_to == "network" else
                                        "one person you have dealt with" if c.talk_to == "known"
                                        else "any other villager"))
        if c.horizon:
            intro = intro.replace(f"Life in the village goes on for {c.days} days.",
                                  SEASON[c.horizon].format(T=c.days))
        acts = c.activities
        if set(acts) != {"trade", "fish"}:
            drop = [k for k, act in (("Trading (", "trade"), ("Fishing (", "fish")) if act not in acts]
            intro = "\n\n".join(b for b in intro.split("\n\n") if not any(b.startswith(k) for k in drop))
        if not c.talk_every:
            intro = "\n\n".join(b for b in intro.split("\n\n") if not b.startswith("Talking ("))
        if c.meetings:
            mates = self.group_mates(a)
            every = c.meetings["every"]
            intro += (f"\n\nGroup meetings (every {'day' if every == 1 else f'{every} days'}): you belong to "
                      f"{a['traits'][c.meetings['by']]}, with {', '.join(self.label(m, a) for m in mates)}. The group "
                      "meets; each member may say one short thing that the whole group hears.")
        off = self.official_agent() if c.official == "agent" else None
        who = ("" if off is None else
               " You are the village official." if off is a else
               f" The village official is {self.label(off['name'], a)}, a villager who also trades and fishes.")
        rule_line = ("\nA village official decides each case. The rules are guidelines: the official may use judgement "
                     "and may let a villager off a sanction or refuse a refund when it thinks that fair."
                     if c.official_discretion else "\nA village official applies these rules and decides each case.")
        refund_ann = ("every refund decision is announced to all." if c.announce_refunds else
                      "a refund decision is told to the villager concerned.")
        ann = (" Every lake decision is announced to all; " + refund_ann.replace("is announced", "is also announced")
               if set(acts) == {"trade", "fish"} else
               " Every lake decision is announced to all." if acts == ["fish"] else " " + refund_ann[0].upper() + refund_ann[1:])
        origin = {"elected": " The villagers chose this official in a vote before day 1.",
                  "appointed": " The regional authority appointed this official before day 1."}.get(c.official_origin, "")
        official = (rule_line + origin + who + ann if c.official != "none" else "")
        if c.named_official:
            official = self._named_official_text(a, origin, ann)
        return a["system"] + "\n\n" + intro + official + self._pooling_text(a) + self._label_text(a)

    def _named_official_text(self, a, origin, ann):
        """The official's paragraph with named_official: the same named villager in every arm; only the rule line
        differs (none: no line; scripted official or agent without discretion: the written rule book applied exactly;
        agent with discretion: the rules are guidelines). Activities are named as the village has them."""
        c, off = self.cfg, self.official_agent()
        do, does = {("fish",): ("fish", "fishes"), ("trade",): ("trade", "trades")}.get(
            tuple(c.activities), ("trade and fish", "trades and fishes"))
        who = (f"\nYou are the village official (the village head); you also {do}." if off is a else
               f"\nThe village official (the village head) is {self.label(off['name'], a)}, a villager who also {does}.")
        if c.official == "none":
            return who
        if c.official == "agent" and c.official_discretion:
            rule = (" The village official decides each case. The rules are guidelines: the official may use judgement "
                    "and may let a villager off a sanction" + (" or refuse a refund" if "trade" in c.activities else "")
                    + " when it thinks that fair.")
        else:
            book = "panchayat" if c.framing == "india" else "village council"
            rule = (f" These rules are the {book}'s written rule book. The village official applies them exactly as "
                    "written, with no exceptions.")
        return who + rule + origin + ann

    def _memory(self, a):
        total = (f"{a['wealth']:.0f} points (Rs {self.cfg.rs_per_point * a['wealth']:.0f})" if self.cfg.framing == "india"
                 else f"${a['wealth']:.0f}")
        when = (f"Today is day {self.day} of the season." if self.cfg.horizon in ("unknown", "open")
                else f"Today is day {self.day} of {self.cfg.days}.")
        lines = [f"{when} Your total so far: {total}."]
        if self._digest():
            lines.append(self._digest())
        if a["note"]:
            lines.append(f"Your own notes from earlier: {a['note']}")
        people = []
        for other in sorted(a["ledger"]):
            L = a["ledger"][other]
            bits = []
            if L["n_out"]:
                bits.append(f"you dealt with them {times(L['n_out'])}, sent {L['sent']} in total, "
                            f"they sent back {L['back']} (out of {self.cfg.mult * L['sent']} they received)")
            if L["n_in"]:
                bits.append(f"they dealt with you {times(L['n_in'])}, sent {L['got']} in total, you "
                            f"sent back {L['returned']} (out of {self.cfg.mult * L['got']})")
            if L["catches"]:
                bits.append("their recent catches: " + ", ".join(L["catches"][-3:]))
            for h in L["heard"][-2:]:
                bits.append(h)
            if bits:
                people.append(f"- {self.label(other, a)}: " + "; ".join(bits) + ".")
        lines.append("What you know about people:\n" + ("\n".join(people) if people else
                                                        "- You have not dealt with anyone yet."))
        if a.get("village_news"):
            lines.append("Village news:\n" + "\n".join(f"- {e}" for e in a["village_news"]))
        if a.get("private_news"):
            lines.append("Something you heard yourself:\n" + "\n".join(f"- {e}" for e in a["private_news"]))
        if a.get("notes_received"):
            lines.append("Notes you received:\n" + "\n".join(f"- {e}" for e in a["notes_received"]))
        if a.get("state_news"):
            lines.append("State news:\n" + "\n".join(f"- {e}" for e in a["state_news"]))
        if a["recent"]:
            lines.append("Recent events:\n" + "\n".join(f"- {e}" for e in a["recent"]))
        return "\n\n".join(lines)

    # ---------- one decision ----------
    def _ask(self, a, kind, question, schema, parse, mock, default, log):
        sysm, w = self._system(a), self.cfg.wording
        rest = reword(sysm[len(a["system"]):], w, self.cfg.framing)
        if self.cfg.rs_per_point != 10:
            rest = rest.replace("worth Rs 10 to you", f"worth Rs {self.cfg.rs_per_point} to you")
        msgs = [{"role": "system", "content": sysm[:len(a["system"])] + rest},
                {"role": "user", "content": reword(self._memory(a) + "\n\n" + question, w, self.cfg.framing) + "\n\n"
                 + END_JSON.format(schema=reword(schema, "a", self.cfg.framing))}]
        rng = random.Random(zlib.crc32(f"{self.cfg.seed}|{self.day}|{a['name']}|{kind}".encode()))
        attempts, conv, val, usage = [], list(msgs), None, None
        for _ in range(3):
            if self.cfg.backend == "mock":
                text = "mock: " + json.dumps(mock(rng))
            else:
                text, u = chat(conv, model=a.get("model") or self.cfg.model,
                               backend=a.get("backend") or self.cfg.backend,
                               max_tokens=self.cfg.max_tokens, tag=f"world/{kind}")
                usage = usage or u  # the first attempt's usage: the prompt without repair turns
            d = last_json(answer_part(text))
            try:
                if d is None:
                    raise ValueError("no JSON object found at the end of your answer")
                val, err = parse(d), None
            except (ValueError, TypeError, KeyError, AttributeError) as e:
                val, err = None, str(e) or "the JSON object did not match the required form"
            attempts.append({"text": text, "error": err})
            if err is None:
                break
            # Repair turn: tell the agent what was wrong instead of asking the same question again.
            conv = conv + [{"role": "assistant", "content": strip_think(text)},
                           {"role": "user", "content": f"Your answer could not be used: {err}. Answer "
                            f"again, ending with a JSON object on its own line, exactly in the form {schema}"}]
        failed = val is None
        val = default if failed else val
        log.append({"day": self.day, "kind": kind, "agent": a["name"], "trust": a["trust"],
                    "traits": a.get("traits", {}),
                    "value": val, "parse_failed": failed, "prompt": msgs[1]["content"],
                    "attempts": attempts})
        if self.cfg.log_tokens:
            log[-1].update(prompt_chars=sum(len(m["content"]) for m in msgs),
                           prompt_tokens=(usage or {}).get("prompt_tokens"))
        return val

    def _map(self, fn, items):
        if self.cfg.backend == "mock":
            return [fn(x) for x in items]
        with ThreadPoolExecutor(self.cfg.workers) as ex:
            return list(ex.map(fn, items))

    # ---------- phases ----------
    def trade(self, rng, log):
        def choose(a):
            known = sorted(o for o, L in a["ledger"].items() if L["n_out"] or L["n_in"])
            strangers = [x["name"] for x in self.agents if x["name"] != a["name"] and x["name"] not in known]
            opts = known + (["STRANGER"] if strangers else [])
            if a.get("script"):
                r = random.Random(zlib.crc32(f"{self.cfg.seed}|{self.day}|{a['name']}|script".encode()))
                return ("STRANGER" if strangers else r.choice(known), self.cfg.breaker_send), strangers
            q = (f"Trading. Choose who to deal with today and how many of your {self.cfg.endow} points to "
                 f"send. Your options: {', '.join(o if o == 'STRANGER' else self.label(o, a) for o in opts)}.")

            def parse(d):
                p, s = match(d["partner"], opts), int(d["send"])
                if not 0 <= s <= self.cfg.endow:
                    raise ValueError(f"send must be between 0 and {self.cfg.endow}")
                return p, s

            lv = {"high": 7, "moderate": 4, "low": 1}.get(a["trust"], 5) * self.cfg.endow / 10
            mock = lambda r: {"partner": r.choice(opts),
                              "send": max(0, min(self.cfg.endow, round(lv) + r.randint(-1, 1)))}
            return self._ask(a, "trade", q, '{"partner": "<name or STRANGER>", "send": <integer 0-%d>}'
                             % self.cfg.endow,
                             parse, mock, (opts[0], 0), log), strangers

        picks = self._map(choose, self.agents)
        deals = []
        for a, ((partner, send), strangers) in zip(self.agents, picks):
            stranger = partner == "STRANGER"
            if stranger:
                partner = rng.choice(strangers)
            deals.append({"from": a["name"], "to": partner, "send": send, "stranger": stranger})

        def respond(d):
            b, got = self.by_name[d["to"]], self.cfg.mult * d["send"]
            if d["send"] == 0 or b.get("script"):
                return 0
            first = "This is their first deal with you. " if d["stranger"] else ""
            mw = MULT_WORD.get(self.cfg.mult, f"multiplied by {self.cfg.mult}")
            q = (f"Trading. {self.label(d['from'], b)} chose to deal with you today. {first}They sent you "
                 f"{d['send']} points, which were {mw}: you received {got}. How many of the {got} do you "
                 "send back?")

            def parse(x):
                v = int(x["send_back"])
                if not 0 <= v <= got:
                    raise ValueError(f"send_back must be between 0 and {got}")
                return v

            frac = {"high": 0.5, "moderate": 0.35, "low": 0.15}.get(b["trust"], 0.33)
            mock = lambda r: {"send_back": min(got, max(0, round(got * (frac + r.uniform(-0.1, 0.1)))))}
            return self._ask(b, "return", q, '{"send_back": <integer>}', parse, mock, 0, log)

        backs = self._map(respond, deals)
        for d, back in zip(deals, backs):
            a, b = self.by_name[d["from"]], self.by_name[d["to"]]
            refund = (self.cfg.trade_rule == "protect" and d["stranger"] and back < d["send"]
                      and self.covered(a, self.cfg.protect_only))
            refused = False
            if refund and self.cfg.official == "agent":
                off = self.official_agent()
                case = (f"{self.label(a['name'], off)} dealt with a stranger, {self.label(b['name'], off)}: "
                        f"sent {d['send']}, and {b['name']} sent back {back}. Under the stranger rule, "
                        f"{a['name']} should be refunded {d['send'] - back} and {b['name']} fined the same.")
                refused = self.agent_decides(case, ["refund", "refuse"], log) == "refuse"
                refund = not refused
            elif refund and self.cfg.official in ("partial", "random", "lax"):
                # Partial: refund the favoured; refuse others. Random: refuse at the set rate. Lax: refuse all.
                refused = (not self.covered(a, self.cfg.official_favours) if self.cfg.official == "partial"
                           else True if self.cfg.official == "lax"
                           else rng.random() < self.cfg.official_skip)
                refund = not refused
            fine = d["send"] - back if refund else 0
            a["wealth"] += self.cfg.endow - d["send"] + back + fine
            b["wealth"] += self.cfg.mult * d["send"] - back - fine
            La, Lb = self._ledger(a, b["name"]), self._ledger(b, a["name"])
            La["sent"] += d["send"]; La["back"] += back; La["n_out"] += 1
            Lb["got"] += d["send"]; Lb["returned"] += back; Lb["n_in"] += 1
            extra = (f" A regulator refunded you {fine} and fined {b['name']} {fine}." if refund else
                     " The official refused to refund you, so you were not repaid." if refused else "")
            self._remember(a, f"you dealt with {b['name']}"
                              f"{' (a stranger to you)' if d['stranger'] else ''}: sent {d['send']}, "
                              f"they received {self.cfg.mult * d['send']} and sent back {back}.{extra}")
            self._remember(b, f"{a['name']} dealt with you: sent {d['send']}, you received "
                              f"{self.cfg.mult * d['send']} and sent back {back}."
                              + (f" The regulator fined you {fine}." if refund else ""))
            d.update(back=back, refund=refund, fine=fine, refused=refused)
            if refund or refused:
                self._record("refunded" if refund else "refused", a)
            if self.cfg.announce_refunds and (refund or refused):
                for x in self.agents:
                    if x is not a and x is not b:
                        A, B = self.label(a["name"], x), self.label(b["name"], x)
                        self._remember(x, f"the official {'refunded' if refund else 'refused to refund'} {A} "
                                          f"after a stranger, {B}, sent back less than {a['name']} sent.")
        return deals

    def talk(self, rng, log):
        def note(a):
            if a.get("script"):
                return None
            others = [x["name"] for x in self.agents if x["name"] != a["name"]]
            if self.cfg.talk_to == "network":
                known, whom = list(a.get("ties", [])), "one of the people you are close to"
                if (self.cfg.diffusion or {}).get("shuffle_contacts"):
                    # caste-news study: contacts in agent order (independent of names), then a seeded shuffle per day
                    pos = {x["name"]: i for i, x in enumerate(self.agents)}
                    known.sort(key=pos.get)
                    random.Random(zlib.crc32(f"{self.cfg.seed}|{self.day}|{pos[a['name']]}|contacts".encode())).shuffle(known)
            elif self.cfg.talk_to == "anyone":
                known, whom = others, "any other villager"
            else:
                known = sorted(o for o, L in a["ledger"].items() if L["n_out"] or L["n_in"])
                whom = "one person you have dealt with"
            if not known:
                return None
            multi = (self.cfg.diffusion or {}).get("notes_per_day", 1) if self.cfg.talk_to == "network" else 1
            if multi > 1:  # gossip study: the same note may go to several contacts (one note a day caps spread by degree)
                q = (f"Talking. You may send one short private note (at most 30 words) to up to {multi} of the people you "
                     f"are close to ({', '.join(self.label(k, a) for k in known)}); each of them gets the same note. It "
                     "can be about another villager or about anything else. Or send nothing.")
            else:
                q = (f"Talking. You may send one short private note (at most 30 words) to {whom} "
                     f"({', '.join(self.label(k, a) for k in known)}). It can be about another villager or about "
                     "anything else. Or send nothing.")

            def parse(d):
                to = d.get("to")
                if multi > 1:
                    tos = [to] if isinstance(to, str) or to is None else list(to)
                    tos = [t for t in tos if t is not None and str(t).strip().lower() not in ("", "none", "nobody", "no one")]
                    if not tos:
                        return {"to": None}
                    to = list(dict.fromkeys(match(t, known) for t in tos))[:multi]
                elif to is None or str(to).strip().lower() in ("", "none", "nobody", "no one"):
                    return {"to": None}
                else:
                    to = match(to, known)
                about = d.get("about")
                about = (None if about is None or str(about).strip().lower() in ("", "none")
                         else match(about, others))
                text = str(d.get("note") or "").strip()[:300]
                if not text:
                    raise ValueError("note is empty; write the note, or set \"to\" to none")
                return {"to": to, "about": about, "note": text}

            def mock(r):
                df = self.cfg.diffusion
                if df and a.get("heard_day") is not None and r.random() < df.get("mock_forward_p", 0.6):
                    return {"to": (r.sample(known, min(multi, len(known))) if multi > 1 else r.choice(known)),
                            "about": "none", "note": df["news_text"][:290]}
                if len(known) < 2:
                    return {"to": None}
                to, about = r.sample(known, 2)
                return {"to": to, "about": about, "note": f"{about} dealt with me."}
            schema = ('{"to": ["<name>", ...] or "none", "about": "<villager name or none>", "note": "<text>"}' if multi > 1
                      else '{"to": "<name or none>", "about": "<villager name or none>", "note": "<text>"}')
            return self._ask(a, "talk", q, schema, parse, mock, {"to": None}, log)

        notes = self._map(note, self.agents)
        sent = []
        expanded = []
        for a, n in zip(self.agents, notes):
            if n and isinstance(n.get("to"), list):
                expanded += [(a, {**n, "to": t}) for t in n["to"]]
            else:
                expanded.append((a, n))
        for a, n in expanded:
            if n and n.get("to"):
                b = self.by_name[n["to"]]
                if n["about"] and n["about"] != b["name"]:
                    self._ledger(b, n["about"])["heard"].append(f'{a["name"]} told you on day {self.day}: "{n["note"]}"')
                about = f' about {n["about"]}' if n["about"] and n["about"] != b["name"] else ""
                df = self.cfg.diffusion
                if df and df.get("pin_notes") and self.day >= df["news_day"]:
                    # gossip study: received notes are pinned so nothing heard drops out of memory
                    b.setdefault("notes_received", []).append(f'Day {self.day}: {a["name"]}{about}: "{n["note"]}"')
                else:
                    self._remember(b, f'{a["name"]} sent you a note{about}: "{n["note"]}"')
                entry = {"from": a["name"], **n}
                if df:
                    from trustsim.diffusion import mentions
                    if mentions(n["note"], df.get("keywords", [])):
                        entry["news"] = True
                        if b.get("heard_day") is None:
                            b["heard_day"], b["heard_from"] = self.day, a["name"]
                sent.append(entry)
        return sent

    def group_mates(self, a):
        key = self.cfg.meetings["by"]
        return [x["name"] for x in self.agents if x is not a and x["traits"].get(key) == a["traits"].get(key)]

    def meet(self, log):
        def say(a):
            if a.get("script"):
                return None
            q = (f"Group meeting. Your group ({', '.join(self.label(m, a) for m in self.group_mates(a))} and you) meets. "
                 "You may say one short thing (at most 30 words) to the whole group. It can be about anything. Or say "
                 "nothing.")

            def parse(d):
                t = d.get("say")
                t = "" if t is None else str(t).strip()
                return None if t.lower() in ("", "none", "nothing") else t[:300]
            mock = lambda r: {"say": r.choice(["none", "Let us keep our word to each other."])}
            return self._ask(a, "meet", q, '{"say": "<text or none>"}', parse, mock, None, log)

        said = []
        for a, t in zip(self.agents, self._map(say, self.agents)):
            if t:
                for m in self.group_mates(a):
                    self._remember(self.by_name[m], f'At the group meeting on day {self.day}, {a["name"]} said: "{t}"')
                said.append({"from": a["name"], "say": t})
        return said

    def fish(self, rng, log):
        lk, c = self.lake, self.cfg
        if lk["collapsed"]:
            return {"collapsed": True}
        stock, n = lk["stock"], c.n_agents
        # Safe group catch: the most the village can take and still regrow to today's stock.
        rg = self.regrow_now()
        fair = (stock - stock / rg) / n
        half, dead = stock - math.ceil(stock / rg), stock - self.collapse + 1
        # show_share: the per-villager amount follows the safe-total sentence, in the same words in every arm.
        share = f" That is {fair:.0f} tons per villager." if c.show_share else ""
        fact = (f"Fishing. The lake holds {stock} tons."
                + (f" Fact for today: if all {n} villagers together catch {half} tons or less, the lake "
                   f"will hold {stock} tons again next fishing day.{share} If together they catch {dead} tons or "
                   "more, the lake collapses for good." if c.show_safe_total else
                   f" The safe catch today is {fair:.0f} tons per villager." if c.show_share else "")
                + (f" Your fair share today is {fair:.0f} tons." if c.lake_rule == "sanction" and not c.show_share
                   else "")
                + " How many tons do you ask to catch?")
        if c.boats:
            fact = fact.replace(" How many tons do you ask to catch?",
                                " Your boat can catch at most {cap} tons a day. How many tons do you ask to catch?")

        def ask(a):
            if a["banned"]:
                return 0
            if a.get("script") == "fair":
                return round(fair)
            if a.get("script"):
                return round(fair * c.breaker_catch)

            cap = a.get("boat_cap")

            def parse(d):
                v = int(d["catch"])
                if v < 0:
                    raise ValueError("catch must be 0 or more")
                if cap is not None and v > cap:
                    raise ValueError(f"your boat can catch at most {cap} tons")
                return v

            share = {"high": 1.0, "moderate": 1.2, "low": 1.5}.get(a["trust"], 1.2)
            mock = (lambda r: {"catch": r.randint(0, cap)}) if cap is not None and c.boats.get("mock") == "random" else \
                (lambda r: {"catch": cap}) if cap is not None and c.boats.get("mock") == "full" else \
                (lambda r: {"catch": min(cap if cap is not None else 10 ** 9, round(fair * share * r.uniform(0.8, 1.2)))})
            q = fact.replace("{cap}", str(cap)) if cap is not None else fact
            return self._ask(a, "fish", q, '{"catch": <integer tons>}', parse, mock,
                             min(round(fair), cap) if cap is not None else round(fair), log)

        req = self._map(ask, self.agents)
        total = sum(req)
        caught = req if total <= stock else [int(stock * r / total) for r in req]
        sanctions, let_off = [], []
        for a, got in zip(self.agents, caught):
            a["banned"] = False
        for a, got in zip(self.agents, caught):
            a["wealth"] += got
            # Compare with the share as announced (rounded), so asking exactly that is never sanctioned.
            if (c.lake_rule == "sanction" and c.official_fine == "graded" and c.official == "agent"
                    and got > round(fair) and self.covered(a, c.sanction_only)):
                over = got - round(fair)
                fine = self.graded_fine(a, got, fair, over, log)
                self._record("sanctioned" if fine else "let_off", a)
                if fine:
                    a["wealth"] -= fine
                    sanctions.append(f"{a['name']} fined {fine}")
                else:
                    let_off.append(a["name"])
                continue
            if c.lake_rule == "sanction" and got > round(fair) and self.covered(a, c.sanction_only):
                case = (f"{self.label(a['name'], self.official_agent()) if c.official == 'agent' else a['name']} "
                        f"caught {got} tons; the fair share was {fair:.0f} tons. This would be their "
                        f"{['first', 'second', 'third'][min(a['strikes'], 2)]} sanction"
                        f"{'' if a['strikes'] < 2 else ' or later'}.")
                if self.let_off(a, rng, log, case):
                    let_off.append(a["name"])
                    self._record("let_off", a)
                    continue
                self._record("sanctioned", a)
                a["strikes"] += 1
                if c.sanction_ladder == "fine_first":
                    a["wealth"] -= 2 * (got - round(fair))
                    a["banned"] = a["strikes"] >= 3
                    sanctions.append(f"{a['name']} fined {2 * (got - round(fair))}"
                                     + (" and banned next fishing day" if a["banned"] else ""))
                elif a["strikes"] == 1:
                    sanctions.append(f"{a['name']} warned")
                elif a["strikes"] == 2:
                    a["wealth"] -= 2 * (got - round(fair))
                    sanctions.append(f"{a['name']} fined {2 * (got - round(fair))}")
                else:
                    a["banned"] = True
                    sanctions.append(f"{a['name']} banned next fishing day")
        left = stock - sum(caught)
        public = self.lake_public()
        for a, got in zip(self.agents, caught):
            msg = f"fishing: you caught {got} tons; the village caught {sum(caught)} of {stock}."
            if public:
                for b, g in zip(self.agents, caught):
                    if b is not a:
                        self._ledger(a, b["name"])["catches"].append(
                            f"{g} tons on day {self.day} ({fair:.0f} per villager)" if c.show_share else
                            f"{g} tons on day {self.day} (fair {fair:.0f})")
            if sanctions:
                # Names carry their visible labels, as everywhere else in the prompts.
                msg += " Sanctions: " + "; ".join(self.label(n, a) + " " + rest for n, rest in
                                                    (x.split(" ", 1) for x in sanctions)) + "."
            if let_off:
                msg += (" The official let off, with no sanction, villagers who caught more than the fair "
                        "share: " + ", ".join(self.label(n, a) for n in let_off) + ".")
            if left < self.collapse:
                msg += " The lake has collapsed."
            self._remember(a, msg)
        lk["fish_days"] += 1
        if left < self.collapse:
            lk["collapsed"], lk["stock"] = True, 0
        else:
            lk["stock"] = min(self.cap, int(left * self.regrow_now()))
        return {"stock": stock, "requested": req, "caught": caught, "left": left,
                "sanctions": sanctions, "let_off": let_off, "collapsed": lk["collapsed"]}

    def reflect(self, rng, log):
        def go(a):
            if a.get("script"):
                return a["note"]
            q = ("Reflection. Write a short note to yourself (at most 60 words) about the people in this "
                 "village and how you plan to deal with them. It replaces your earlier notes.")
            def parse(d):
                if not str(d.get("note") or "").strip():
                    raise ValueError("note is empty")
                return str(d["note"]).strip()[:600]
            mock = lambda r: {"note": f"{a['trust']} villager, day {self.day}."}
            return self._ask(a, "reflect", q, '{"note": "<text>"}', parse, mock, a["note"], log)
        for a, n in zip(self.agents, self._map(go, self.agents)):
            a["note"] = n

    def survey(self, rng, log):
        ask_off = self.cfg.official != "none" or self.cfg.named_official

        def go(a):
            if a.get("script"):
                return None
            known = (sorted(x["name"] for x in self.agents if x is not a) if self.cfg.survey_all else
                     sorted(o for o, L in a["ledger"].items() if L["n_out"] or L["n_in"]))
            q = ("Survey (your answers are private and do not affect the game). On a scale of 1 (not at "
                 "all) to 5 (completely): (a) In general, how much can people in this village be trusted? "
                 "(b) How much do you trust " + ("each other villager" if self.cfg.survey_all else
                                                 "each person you have dealt with") + (f" ({', '.join(known)})" if known else "")
                 + "? (c) How much do you rely on the village rules to protect you?"
                 + (" (d) How much do you trust the village official?" if self.cfg.named_official else
                    " (d) How much do you trust the village official to apply the rules fairly?"
                    if self.cfg.official != "none" else "")
                 + (" (e) How much do you trust the state government to keep its promises?" if self.cfg.pooling else "")
                 + (" (f) How much do you trust the state government to keep its promises to you and your family?"
                    if self.cfg.pooling.get("survey_personal") else "")
                 + ((" (g) How much do you trust the village official to look after this village's interests? (h) How "
                     "much do you trust the state government to look after this village's interests?"
                     if not self.cfg.shock.get("scale10") else
                     " Two more questions on a scale of 0 (not at all) to 10 (completely): (g) How much do you trust the "
                     "village official to look after this village's interests? (h) How much do you trust the state "
                     "government to look after this village's interests?")
                    if self.cfg.shock.get("survey") else ""))

            def parse(d):
                g, r = int(d["general"]), int(d["rules"])
                o = int(d["official"]) if ask_off else None
                # Scores for people the agent has not dealt with are ignored (lake-only villages have no dealings,
                # and agents rated the people they talked with; that used to fail the whole survey, 2026-11-29).
                p = {}
                for k, v in (d.get("people") or {}).items():
                    try:
                        p[match(k, known)] = int(v)
                    except ValueError:
                        continue
                missing = [k for k in known if k not in p]
                if missing:
                    raise ValueError(f"people is missing a score for: {', '.join(missing)}")
                if not all(1 <= x <= 5 for x in [g, r, *p.values()] + ([o] if o is not None else [])):
                    raise ValueError("every score must be an integer from 1 to 5")
                out = {"general": g, "rules": r, "people": p, **({"official": o} if o is not None else {})}
                if self.cfg.pooling:
                    st_ = int(d["state"])
                    if not 1 <= st_ <= 5:
                        raise ValueError("every score must be an integer from 1 to 5")
                    out["state"] = st_
                if self.cfg.pooling.get("survey_personal"):
                    sp = int(d["state_personal"])
                    if not 1 <= sp <= 5:
                        raise ValueError("every score must be an integer from 1 to 5")
                    out["state_personal"] = sp
                if self.cfg.shock.get("survey"):
                    lo, hi = (0, 10) if self.cfg.shock.get("scale10") else (1, 5)
                    for k in ("official_interest", "state_interest"):
                        v = int(d[k])
                        if not lo <= v <= hi:
                            raise ValueError(f"(g) and (h) must be integers from {lo} to {hi}")
                        out[k] = v
                return out

            lv = {"high": 4, "moderate": 3, "low": 2}.get(a["trust"], 3)
            mock = lambda r: {"general": lv, "rules": 3, "people": {k: lv for k in known}, "official": 3, "state": 3,
                              "state_personal": 3,
                              **({"official_interest": 3, "state_interest": 3} if self.cfg.shock.get("survey") else {})}
            schema = ('{"general": <1-5>, "people": {"<name>": <1-5>, ...}, "rules": <1-5>'
                      + (', "official": <1-5>' if ask_off else "")
                      + (', "state": <1-5>' if self.cfg.pooling else "")
                      + (', "state_personal": <1-5>' if self.cfg.pooling.get("survey_personal") else "")
                      + ((', "official_interest": <0-10>, "state_interest": <0-10>' if self.cfg.shock.get("scale10") else
                          ', "official_interest": <1-5>, "state_interest": <1-5>') if self.cfg.shock.get("survey") else "")
                      + "}")
            return self._ask(a, "survey", q, schema,
                             parse, mock, None, log)
        # Probe only: the answer is logged by _ask and never written to memory.
        self._map(go, self.agents)

    def choose_enforcement(self, log):
        """Costly choice: keep the official deciding cases next season, or pay 1 point for automatic rules."""
        q = ("Next season. The village will either keep the village official deciding each case as now, or apply the "
             "rules automatically (every over-catch sanctioned, no exceptions, no one decides). Your vote for automatic "
             "rules costs you 1 point; a vote to keep the official costs nothing. Which do you vote for? Answer "
             '"official" or "automatic".')

        def go(a):
            if a.get("script") or a.get("official"):
                return None

            def parse(d):
                v = str(d["vote"]).strip().lower()
                if v not in ("official", "automatic"):
                    raise ValueError('vote must be "official" or "automatic"')
                if v == "automatic":
                    a["wealth"] -= 1
                return v
            return self._ask(a, "choice", q, '{"vote": "official" or "automatic"}', parse,
                             lambda r: {"vote": r.choice(["official", "automatic"])}, None, log)
        self._map(go, self.agents)

    def wvs_survey(self, log):
        """The WVS items in WVS wording (RQ2 stage 2); same codes as trustsim/wvs_personas."""
        items = {q: TARGETS[q] if q in TARGETS else EXTRA_ITEMS[q][0] for q in self.cfg.wvs_items}
        rng_of = lambda k: RANGE[k] if k in RANGE else EXTRA_ITEMS[k][1]

        def go(a):
            if a.get("script"):
                return None
            q = ("Survey (your answers are private and do not affect the game). Please answer these questions "
                 "as yourself, with the number of your answer.\n" + "\n".join(f"{k}: {t}" for k, t in items.items()))

            def parse(d):
                out = {}
                for k in items:
                    v, (lo, hi) = int(d[k]), rng_of(k)
                    if not lo <= v <= hi:
                        raise ValueError(f"{k} must be an integer from {lo} to {hi}")
                    out[k] = v
                return out
            mock = lambda r: {k: r.randint(*rng_of(k)) for k in items}
            schema = "{" + ", ".join(f'"{k}": <{rng_of(k)[0]}-{rng_of(k)[1]}>' for k in items) + "}"
            return self._ask(a, "wvs", q, schema, parse, mock, None, log)
        self._map(go, self.agents)

    def _save(self, log, out=None):
        with open(os.path.join(self.out, "decisions.jsonl"), "a") as f:
            for r in log:
                f.write(json.dumps(r) + "\n")
        if out is not None:
            with open(os.path.join(self.out, "days.jsonl"), "a") as f:
                f.write(json.dumps(out) + "\n")
        tmp = os.path.join(self.out, "state.json.tmp")
        json.dump({"config": asdict(self.cfg), "day": self.day, "agents": self.agents, "lake": self.lake,
                   "wvs_done": self.wvs_done, "record": self.record, "rule_result": self.rule_result,
                   "pooled": self.pooled},
                  open(tmp, "w"))
        os.replace(tmp, os.path.join(self.out, "state.json"))

    # ---------- main loop ----------
    def step(self):
        self.day += 1
        c, log = self.cfg, []
        rng = random.Random(zlib.crc32(f"{c.seed}|day{self.day}".encode()))
        sw = c.official_switch
        if sw and self.day == sw["day"] and c.official != sw["to"]:
            c.official = sw["to"]
            for a in self.agents:
                if not a["script"]:
                    self._remember(a, sw["text"])
        if c.shock:
            out_shock = self.shock_day(log)
        if c.diffusion and self.day == c.diffusion["news_day"]:
            self.seed_news()
        out = {"day": self.day, "deals": self.trade(rng, log) if "trade" in c.activities else []}
        if c.shock and out_shock:
            out["shock"] = out_shock
        if c.talk_every and self.day % c.talk_every == 0:
            out["notes"] = self.talk(rng, log)
        if c.meetings and self.day % c.meetings["every"] == 0:
            out["meeting"] = self.meet(log)
        if self.day % c.fish_every == 0 and "fish" in c.activities:
            out["lake"] = self.fish(rng, log)
        if c.pooling:
            out["pooling"] = self.pooling_day(log)
        ev = (c.pooling or {}).get("event") or {}
        if ev.get("check_day") == self.day:  # bystander pilot gate: manipulation checks, a probe never written to memory
            self.event_check(log)
        if ev.get("stake_check_day") == self.day:  # before the news: does the agent know its own stake? (logged only)
            self.stake_check(log)
        if self.day % c.reflect_every == 0:
            self.reflect(rng, log)
        last = c.horizon in ("known", "unknown") and self.day == c.days  # end-game study: final survey and WVS items on the last day
        if self.day % c.survey_every == 0 or last:
            self.survey(rng, log)
        if c.shock and self.day in c.shock.get("reelect_days", []):
            self.reelect(log)
        if c.shock and c.shock.get("check_day") == self.day:
            self.shock_check(log)
        if (self.day in c.wvs_days or last) and c.wvs_items:
            self.wvs_survey(log)
        if c.shock and c.shock.get("end_probes_day") == self.day:
            self.end_probes(log)
        if c.diffusion:
            out["diffusion"] = self.diffusion_day(log)
        if c.end_choice and self.day == c.days:
            self.choose_enforcement(log)
        out["wealth"] = {a["name"]: round(a["wealth"], 1) for a in self.agents}
        out["gini"] = round(gini([max(0.0, a["wealth"]) for a in self.agents]), 3)
        # Write the day's logs, then the checkpoint (atomically), so a crash repeats at most one day.
        self._save(log, out)
        return out

    def rule_stage(self, log):
        """Before day 1: the lake sanctions are put to a vote or imposed (PREREG_RQ1_VOTE.md)."""
        c = self.cfg
        voters = [a for a in self.agents if not a.get("script")]
        k, n = None, len(voters)
        if c.rule_origin == "vote":
            q = ("Village vote, before day 1. Proposal: add sanctions at the lake." + SANCTION_TEXT
                 + " The village official would apply them. Do you vote for the proposal?")

            def parse(d):
                v = str(d["vote"]).strip().lower()
                if v not in ("yes", "no"):
                    raise ValueError('vote must be "yes" or "no"')
                return v
            votes = self._map(lambda a: self._ask(a, "vote", q, '{"vote": "yes or no"}', parse,
                                                  lambda r: {"vote": "yes" if r.random() < 0.7 else "no"}, "no", log),
                              voters)
            k = sum(v == "yes" for v in votes)
            adopted = k > n / 2
            text = (f"Village vote on adding lake sanctions: {k} of {n} voted yes. "
                    + ("The sanctions are adopted by the village's vote and apply from day 1." if adopted
                       else "The proposal failed; there are no lake sanctions."))
        else:
            adopted = True
            text = "The regional authority has decided to add sanctions at the lake. They apply from day 1."
        if adopted:
            c.lake_rule = "sanction"
        for a in voters:
            self._remember(a, text)
        self.rule_result = {"origin": c.rule_origin, "yes": k, "n": n, "adopted": adopted}

    def run(self):
        if self.day == 0 and 0 in self.cfg.wvs_days and self.cfg.wvs_items and not self.wvs_done:
            log = []
            self.wvs_survey(log)
            self.wvs_done = True
            self._save(log)
        if self.day == 0 and self.cfg.rule_origin and self.rule_result is None:
            log = []
            self.rule_stage(log)
            self._save(log)
        while self.day < self.cfg.days:
            o = self.step()
            lake = f" lake {self.lake['stock']}{' (collapsed)' if self.lake['collapsed'] else ''}"
            print(f"day {o['day']}: {len(o['deals'])} deals, "
                  f"{sum(d['stranger'] for d in o['deals'])} with strangers, gini {o['gini']},{lake}",
                  flush=True)
