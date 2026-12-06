"""Apply the inventory version of the "Human in the Loop, on Paper" rubric
to each high-impact use. See codebook_inventory.md for the rules.

Each of the seven measures is scored 0-2 twice:
  *_claimed   : any evidence, including the agency's multiple-choice answers
  *_described : only what the agency wrote in its own words (free text)

Run from the repository root:  python src/code_rubric.py
"""
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"

TEXT_COLS = [
    "txt_purpose",
    "txt_benefits",
    "txt_outputs",
    "txt_impacts",
    "txt_human_involvement",
    "txt_disparity",
    "txt_no_appeal",
    "txt_opt_out",
]

# --- lexicons ---------------------------------------------------------------
GENERIC_HUMAN = r"(human|person(?:nel)?|people|staff|user|team|employee|operator|individual reviewer|reviewer|manual)"
NAMED_ROLE = (
    r"(officer|agent|analyst|examiner|adjudicator|clinician|physician|doctor|radiologist|"
    r"pathologist|nurse|provider|investigator|attorney|lawyer|specialist|case manager|"
    r"case worker|caseworker|subject matter expert|sme|tso|inspector|auditor|"
    r"claims processor|rater|veterans service representative|vsr|supervisor|pharmacist|"
    r"endoscopist|dermatologist|psychologist|social worker|intelligence professional|"
    r"special agent|screener|technician|scientist|engineer|underwriter)s?"
)
HUMAN = rf"\b({GENERIC_HUMAN}|{NAMED_ROLE})\b"
REVIEW = (
    r"\b(review|verif|validat|confirm|evaluat|examin|adjudicat|determin|decid|decision|"
    r"approv|interpret|inspect|oversee|oversight|vet|assess|judg|corroborat|"
    r"in the loop|manual comparison|manual resolution|closer look|comanage|refer\w* (them |it |cases |claims )?(for|to) (further |additional |manual |human )?review|"
    r"for (further |additional |manual |human )?(review|confirmation|validation|verification))"
)
OVERRIDE = (
    r"(overrid|override|final (decision|determination|authority|say|call|judg)|"
    r"(make|makes|making|made) (the |all )?(final |ultimate )?(decision|determination)s?|"
    r"decisions? (is|are|remain|remains) (made|with|the responsibility)|"
    r"(can|may|able to) (reject|disregard|ignore|modify|change|correct|edit|accept or reject|overrule|dismiss)|"
    r"accept or reject|not bound by|ultimately (decide|determine|responsible)|"
    r"at (their|the) discretion|sole discretion|human (decision|judg)|"
    r"(decision|determination)s? (is|are) (ultimately )?made by)"
)
ADVISORY = (
    r"(decision[- ]support|investigative leads?|\blead(s)?\b|recommend|suggest|\baid(s|ing)?\b|supportive|"
    r"additional (resource|input|data point|factor|tool)|one of (several|many) (factors|inputs|data points)|data point|"
    r"(can|may) (evaluate|review|assess|verify)|refer(s|red|ral)?\b|help(s)? (the )?(user|clinician|provider|analyst|officer|staff|radiologist|physician)|facilitate|"
    r"alert(s)? (to )?(the )?(security )?(personnel|providers|technicians|staff|officers|analysts|clinicians)|notify|"
    r"not (used )?(singly|solely|alone|as the (sole|principal) basis)|"
    r"does not (make|render|issue) (any )?(decisions|determinations|final)|"
    r"one (of many|additional) (factor|input)|for (further|additional|human|manual) review|"
    r"flag(s|ged|ging)? (for|to)|triage|prioritiz|assist|advisory|aid in|support (staff|personnel|analysts|officers|clinicians|decision))"
)
PER_CASE = (
    r"\b(all|every|each|any) (non-?match|match|output|result|flag|alert|record|case|claim|"
    r"recommendation|lead|potential match|hit|item|determination|decision|draft|response|"
    r"pending|candidate|summary|note|document)|"
    r"\b(prior to|before) (any|taking|final|an|the)|manual (review|resolution|comparison|verification) "
    r"(of|queue|process)|review queue|resolution queue|100%|on a case[- ]by[- ]case"
)
RECORD = r"\b(document(ed|s|ing)?|log(ged|s|ging)?|record(ed|s)? (of|in|the)|audit trail|annotat|case file|notes? (in|to) the)"
METRIC_REVIEW = (
    r"(overrid\w* rate|override rate|agreement rate|concordance|review time|time (spent|per case)|"
    r"acceptance rate|rejection rate|human[- ]ai agreement|inter[- ]?rater|reviewer agreement|"
    r"(percent|percentage|share|rate) of (cases|outputs|alerts|recommendations|results) (reviewed|accepted|rejected|overturned)|"
    r"(accepted|rejected|overturned) by (reviewers|clinicians|officers|analysts|staff))"
)
METRIC_PERF = (
    r"(accuracy|precision|recall|false (positive|negative|alarm|match|non-?match)s?|error rate|"
    r"\bdrift\b|performance (metric|monitoring|is monitored|tracking)|\bf1\b|\bauc\b|sensitivity|specificity|"
    r"match rate|kpi)"
)
GROUPS = (
    r"(demographic|\brace\b|ethnic|gender|\bsex(es)? (and|or|,)|by sex|\bage (group|band)|skin (tone|type)|face types|"
    r"disparit|subgroup|protected (class|group|characteristic)|across groups|differential performance|"
    r"bias (test|evaluat|assess|monitor|analys|mitigat)|fairness)"
)
TEST = r"(test|evaluat|assess|benchmark|monitor|analy[sz]|audit|validat|frvt|frte|nist)"
APPEAL_TXT = (
    r"(appeal|contest|redress|grievance|reconsideration|request (a )?review|dispute|"
    r"correct (their|the|his|her) (record|information|data)|opt[- ]out|human alternative|"
    r"in-person (check-in|process|alternative)|standard (identity|manual|in-person))"
)
INDEP_TXT = (
    r"(independent (review|evaluation|test|assessment|third)|third[- ]party (test|evaluat|review|audit)|"
    r"oversight board|governance board|inspector general|\boig\b|\bgao\b|ai (review )?board|"
    r"privacy office|civil rights and civil liberties|crcl|external (review|audit))"
)
DEFERRED = (
    r"(forthcoming|compliance extension|extension through|in[- ]progress|will be identified|"
    r"to be determined|\btbd\b|not yet (been )?(completed|conducted|identified)|pending (completion|the))"
)
SECRET = r"(law enforcement sensitive|classified|cannot be (publicly )?(disclosed|released)|not (publicly )?releasable|withheld)"


def sentences(text: str):
    return [s for s in re.split(r"(?<=[.!?;])\s+|\n+|--", text) if s.strip()]


NEGATE = r"\b(reduc\w*|eliminat\w*|replac\w*|automat\w*|would (normally )?require|instead of|rather than|minimi\w*|less|without the need)\b[^.]{0,60}\b(manual|human|review)"


def any_sentence(text, *patterns, negate=None):
    """True if one sentence matches every pattern (and not the negation)."""
    for s in sentences(text):
        if negate and re.search(negate, s, re.I):
            continue
        if all(re.search(p, s, re.I) for p in patterns):
            return True
    return False


def code_row(r: pd.Series) -> dict:
    text = " \n".join(str(r[c]) for c in TEXT_COLS if c in r and isinstance(r[c], str))
    t = text.lower()
    y = r["year"]

    def mc(col, val="Yes"):
        return col in r and r[col] == val

    trained_txt = bool(re.search(r"\btrain(ed|ing)\b (staff|personnel|officers|analysts|reviewers|users|clinicians|operators|examiners|adjudicators)|(staff|personnel|officers|analysts|reviewers|users|clinicians|operators|examiners) (are|is|have been) (trained|certified)|authorized and trained|qualified (and trained )?(clinicians|healthcare professionals|staff|personnel|physicians|radiologists|users|reviewers|examiners|professionals)", t))

    # Measure 1: who reviews -------------------------------------------------
    human_review = any_sentence(t, HUMAN, REVIEW, negate=NEGATE) or any_sentence(
        t, rf"\b{NAMED_ROLE}\b", ADVISORY, negate=NEGATE
    ) or bool(re.search(r"refer\w* (them |it |cases |claims )?(for|to) (further |additional |manual |human )?review", t))
    role_review = any_sentence(t, rf"\b{NAMED_ROLE}\b", REVIEW, negate=NEGATE)
    who_d = 2 if role_review and trained_txt else (1 if human_review else 0)
    who_c = max(who_d, 2 if role_review and mc("p_training") else 0,
                1 if mc("p_human_involvement") else 0)

    # Measure 2: override authority ----------------------------------------
    override_txt = any_sentence(t, OVERRIDE)
    advisory_txt = bool(re.search(ADVISORY, t, re.I))
    over_d = 2 if override_txt else (1 if advisory_txt else 0)
    over_c = max(over_d, 1 if (mc("p_failsafe") or mc("p_human_involvement")) else 0)

    # Measure 3: per-case review --------------------------------------------
    per_case = any_sentence(t, PER_CASE, HUMAN, REVIEW, negate=NEGATE)
    per_case_rec = any_sentence(t, PER_CASE, HUMAN, REVIEW, RECORD, negate=NEGATE)
    case_d = 2 if per_case_rec else (1 if per_case else 0)
    case_c = case_d  # no multiple-choice field asks about per-case review

    # Measure 4: metrics on the review ---------------------------------------
    m_review = bool(re.search(METRIC_REVIEW, t, re.I))
    m_perf = any_sentence(
        t, METRIC_PERF, r"(monitor|track|measur|report|evaluat|tested|testing|calculat|audit|threshold|reassess|retrain)",
        negate=r"\brisks? (include|is|are|of)\b|may (include|result|return)|could (lead|result)",
    )
    met_d = 2 if m_review else (1 if m_perf else 0)
    met_c = max(met_d, 1 if mc("p_monitoring") else 0)

    # Measure 5: testing / audits across groups -----------------------------
    group_test = any_sentence(t, GROUPS, TEST)
    tested_mc = mc("p_testing") or mc("p_impact_assessment")
    indep_mc = mc("p_independent_review")
    aud_d = 2 if group_test and re.search(INDEP_TXT, t, re.I) else (1 if (group_test or any_sentence(t, r"\b(tested|testing|evaluated|validated|benchmark|evaluation demonstrated|randomized|trial)", r"(result|performance|accura|threshold|error|bias|increase|detection rate|demonstrat|sensitivity|specificity)")) else 0)
    aud_c = max(aud_d, 2 if (group_test and indep_mc) else 0, 1 if tested_mc else 0)

    # Measure 6: recourse ---------------------------------------------------
    appeal_txt = bool(re.search(APPEAL_TXT, t, re.I))
    rec_d = 1 if appeal_txt else 0
    rec_c = max(rec_d, 2 if mc("p_appeal") else 0,
                1 if (mc("p_opt_out") or mc("p_notice")) else 0)

    # Measure 7: independent checks -----------------------------------------
    indep_txt = bool(re.search(INDEP_TXT, t, re.I))
    chk_d = 1 if indep_txt else 0
    reviewer = str(r.get("independent_reviewer", "")).lower()
    if indep_mc and ("caio" in reviewer):
        chk_mc = 1
    elif indep_mc:
        chk_mc = 2  # oversight board, or another office not involved in development
    else:
        chk_mc = 0
    chk_c = max(chk_d, chk_mc)

    return {
        "text_all": text,
        "text_chars": len(text),
        "deferred_text": bool(re.search(DEFERRED, t, re.I)),
        "secrecy_text": bool(re.search(SECRET, t, re.I)),
        "who_claimed": who_c, "who_described": who_d,
        "override_claimed": over_c, "override_described": over_d,
        "case_claimed": case_c, "case_described": case_d,
        "metrics_claimed": met_c, "metrics_described": met_d,
        "audits_claimed": aud_c, "audits_described": aud_d,
        "recourse_claimed": rec_c, "recourse_described": rec_d,
        "checks_claimed": chk_c, "checks_described": chk_d,
    }


MEASURES = ["who", "override", "case", "metrics", "audits", "recourse", "checks"]


def grade(total, m3_5):
    if m3_5 <= 1 or total <= 4:
        return "On paper"
    if total >= 10 and m3_5 >= 4:
        return "Measurable"
    return "Partly measurable"


def add_totals(df, kind):
    cols = [f"{m}_{kind}" for m in MEASURES]
    df[f"total_{kind}"] = df[cols].sum(axis=1)
    df[f"m3_5_{kind}"] = df[[f"case_{kind}", f"metrics_{kind}", f"audits_{kind}"]].sum(axis=1)
    df[f"grade_{kind}"] = [grade(t, m) for t, m in zip(df[f"total_{kind}"], df[f"m3_5_{kind}"])]


def norm(s):
    return re.sub(r"[^a-z ]", "", str(s).lower()).strip()


def main():
    uses = pd.read_csv(PROC / "high_impact_uses.csv", low_memory=False)
    coded = pd.concat([uses, uses.apply(code_row, axis=1, result_type="expand")], axis=1)
    for kind in ("claimed", "described"):
        add_totals(coded, kind)

    # Boilerplate: an impacts/risks answer repeated word for word on 3+ uses
    # in the same agency and year.
    key = coded["txt_impacts"].map(norm)
    n_same = coded.groupby(["year", "agency", key])["row_id"].transform("count")
    coded["impacts_repeat_n"] = n_same.where(coded["txt_impacts"].notna(), 0)
    coded["impacts_boilerplate"] = coded["impacts_repeat_n"] >= 3

    coded.to_csv(PROC / "coded_uses.csv", index=False)
    print(coded.groupby("year")[[f"total_{k}" for k in ("claimed", "described")]].describe().T)


if __name__ == "__main__":
    main()
