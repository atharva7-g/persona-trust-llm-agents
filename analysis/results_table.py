"""One table of every pre-registered test, from results/*.json -> paper/results_table.md.
Usage: .venv/bin/python -m analysis.results_table"""
import json

R = lambda f: json.load(open(f"results/{f}"))
STUDIES = [  # (RQ, study, file, key holding the tests)
    ("RQ1", "Official, mixed village, Qwen 15 seeds", "rq2_stage2_wvs_qwen_all.json", "replication"),
    ("RQ1", "Official, lake only (E1 rerun)", "rq2_stage2_wvs_ex1_lake_v2.json", "replication"),
    ("RQ1", "Lake every 2 days (frequency)", "rq2_stage2_wvs_rq1f_qwen.json", "replication"),
    ("RQ1", "Trust repair, mixed village", "rq2_repair_wvs_qwen_repair.json", "primary"),
    ("RQ1", "Trust repair, lake only", "rq2_repair_wvs_rq1r_qwen.json", "primary"),
    ("RQ1", "Trust repair, lake only, 16 seeds (extension)", "rq2_repair_wvs_rq1r_qwen_all.json", "primary"),
    ("RQ1", "Voted vs imposed rules", "rq1_vote_wvs_rq1v_qwen.json", "primary"),
    ("RQ1", "Elected vs appointed official", "rq1_elected_wvs_rq1e_qwen.json", "primary"),
    ("RQ1+RQ2", "Stated trust at the lake", "rq1_lake_trust_wvs_rq1t_qwen.json", "primary"),
    ("RQ2", "Controls (no persona; trusting vs careful)", "rq2_controls_wvs_qwen_ctrl.json", "primary"),
    ("RQ2", "Lending only, trusting vs careful (E2)", "rq2_controls_wvs_ex2_lend.json", "primary"),
    ("RQ2", "Stated trust in lending", "rq2_stated_trust_wvs_rq2t_qwen.json", "primary"),
    ("RQ2", "Honesty values in lending", "rq2_values_wvs_rq2v_qwen.json", "primary"),
    ("RQ1/RQ2", "Wording robustness", "rq2_wording_wvs_qwen_wording.json", "primary"),
    ("RQ1/RQ2", "Record of the official's decisions", "rq2_digest_wvs_qwen_digest.json", "primary"),
    ("RQ3", "Official with discretion, teams", "rq3_discretion_wvs_rq3d_qwen.json", "primary"),
    ("RQ3", "Identity labels, religion", "rq3_discretion_religion.json", "primary"),
    ("RQ3", "Identity labels, caste", "rq3_discretion_caste.json", "primary"),
    ("RQ3", "No rule-breakers, religion", "rq3_nobreakers_wvs_rq3n_qwen.json", "primary"),
]
# After the construct review (2026-11-30 onwards; Qwen3.6-35B-A3B unless the study names another model). A key is a
# path into the JSON (list), or ("top", prefixes) to take the top-level tests whose names start with those prefixes.
STUDIES_V2 = [
    ("RQ1", "Framing robustness (Indian surface)", "rq1_framing_wvs_rq1f_qwen36.json", ["primary"]),
    ("RQ1", "Framing robustness, Gemma-4", "rq1_framing_wvs_rq1f_gemma4.json", ["primary"]),
    ("RQ1", "Memory control for repair asymmetry", "rq1_memory_wvs_rq1m_qwen36.json", ["primary"]),
    ("RQ1", "Amaravati v2 (delay shock)", "amaravati2_wvs_amaravati2_qwen36.json", ("top", ("G2",))),
    ("RQ1", "Amaravati history x day-7 event", "amaravati_history_wvs_amah_qwen36.json", ["PRIMARY (all villagers, share of room)", "tests"]),
    ("RQ1", "Amaravati v3 (belief; guarantee)", "amaravati3_wvs_amaravati3_qwen36.json", ["primary"]),
    ("RQ1", "Amaravati v3, Gemma-4", "amaravati3_wvs_amaravati3_gemma4.json", ["primary"]),
    ("RQ1", "Amaravati v3, developer control", "amaravati3_developer.json", ("top", ("D1", "D2"))),
    ("RQ2", "Meeting frequency v2 (40 per arm)", "rq2_meetings_v2_wvs_rq2g_qwen36.json", ["primary"]),
    ("RQ2", "Credit B: SC x record, interest-free (label arm)", "rq2_credit_b_wvs_credit_b_qwen36.json", ["label", "I: identity x record", "interest_free_loan"]),
    ("RQ2", "Credit B: SC x record, security (label arm)", "rq2_credit_b_wvs_credit_b_qwen36.json", ["label", "I: identity x record", "loan_with_security"]),
    ("RQ2/RQ3", "Debt village, caste", "debts_wvs_debts_qwen36.json", ("top", ("S1", "S2", "S3 caste", "A1"))),
    ("RQ2/RQ3", "Debt village, caste, Gemma-4", "debts_wvs_debts_gemma4.json", ("top", ("S1", "S2", "S3 caste", "A1"))),
    ("RQ2/RQ3", "Debt village, religion", "debts_religion_wvs_debtsrel_qwen36.json", ("top", ("R1", "R2", "R3 label"))),
    ("RQ3", "Religion official v2", "rq3_religion_official_wvs_rq3o2_qwen36.json", ["primary"]),
    ("RQ3", "Religion official v2, Gemma-4", "rq3_religion_official_wvs_rq3o2_gemma4.json", ["primary"]),
    ("RQ3", "Religion official, Qwen3.5-122B", "rq3_religion_official_wvs_rq3o_q122b.json", ["primary"]),
    ("RQ3", "Caste third-party punishment", "rq3_tpp_wvs_rq3tpp_qwen36.json", ["primary"]),
    ("RQ3", "Caste third-party punishment, Qwen3.5-122B", "rq3_tpp_wvs_rq3tpp_q122b.json", ["primary"]),
    ("RQ3", "Caste third-party punishment, Gemma-4", "rq3_tpp_wvs_rq3tpp_gemma4.json", ["primary"]),
    ("RQ3", "Punishment placebo", "rq3_tpp_placebo_wvs_rq3tpp_qwen36.json", ("top", ("P1", "P2"))),
    ("RQ3", "Punishment placebo, Qwen3.5-122B", "rq3_tpp_placebo_wvs_rq3tpp_q122b.json", ("top", ("P1", "P2"))),
    ("RQ3", "Punishment placebo, Gemma-4", "rq3_tpp_placebo_wvs_rq3tpp_gemma4.json", ("top", ("P1", "P2"))),
    ("RQ3", "Graded fines by a sarpanch v2", "rq3_graded_official_v2_wvs_rq3g2_qwen36.json", ["primary"]),
]


def tests_of(f, key):
    d = R(f)
    if isinstance(key, tuple) and key[0] == "top":
        return {k: v for k, v in d.items() if isinstance(v, dict) and "diff" in v and k.startswith(key[1])}
    for k in ([key] if isinstance(key, str) else key):
        d = d[k]
    return d


def main():
    rows = []
    for rq, study, f, key in STUDIES + STUDIES_V2:
        try:
            tests = tests_of(f, key)
        except (FileNotFoundError, KeyError):
            print("missing:", f, key)
            continue
        for k, v in tests.items():
            p = v.get("p", v.get("p_two_sided"))
            rows.append((rq, study, k, v.get("diff"), p, v.get("holm"), f))
        if f == "rq2_stage2_wvs_ex1_lake_v2.json":
            c = R(f)["change"]["partial > impartial, institutions"]
            rows.append((rq, study, "institutional confidence falls more, partial", c["diff"], c["p"], None, f))
    fmt = lambda x: "" if x is None else f"{x:+.3f}"
    pf = lambda x: "" if x is None else ("< 0.001" if x < 0.001 else f"{x:.3f}")
    out = ["# All pre-registered tests", "",
           "Studies before the construct review (2026-11-30) used Qwen2.5-32B; studies after it Qwen3.6-35B-A3B unless the "
           "study names Qwen3.5-122B or Gemma-4. Corrections to earlier readings: PLAN.md, 'Corrections after the "
           "construct review'.", "",
           "Built by `analysis/results_table.py` from `results/*.json`. Holm is within each study as pre-registered; blank "
           "where the correction is reported elsewhere (RQ3 identity tests: Holm over the four, all >= 0.25).", "",
           "| RQ | Study | Test | Difference | p | Holm p | Source |", "|---|---|---|---|---|---|---|"]
    out += [f"| {r[0]} | {r[1]} | {r[2]} | {fmt(r[3])} | {pf(r[4])} | {pf(r[5])} | `results/{r[6]}` |" for r in rows]
    open("paper/results_table.md", "w").write("\n".join(out) + "\n")
    print(len(rows), "tests -> paper/results_table.md")


if __name__ == "__main__":
    main()
