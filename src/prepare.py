"""Load the 2024 and 2025 OMB consolidated AI use case inventories and
harmonize the high-impact (2025) and rights-/safety-impacting (2024) uses
into one table with a common set of practice-status columns.

Run from the repository root:  python src/prepare.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"

F2025 = RAW / "inv2025" / "Data" / "2025_individually_reported_AI_use_cases.csv"
F2024 = RAW / "inv2024" / "data" / "2024_consolidated_ai_inventory_raw_v2.csv"
F2024_V1 = RAW / "inv2024" / "data" / "2024_consolidated_ai_inventory_raw.csv"


def clean(s: pd.Series) -> pd.Series:
    """Strip whitespace and the mis-decoded en dashes in the 2024 file."""
    return (
        s.astype("string")
        .str.replace("�", "-", regex=False)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
        .replace({"": pd.NA, "nan": pd.NA})
    )


def status(value, yes=(), progress=(), waived=(), na=(), no=()):
    """Map a raw multiple-choice answer to a common status vocabulary."""
    if pd.isna(value):
        return "Blank"
    v = str(value).lower()
    for label, keys in (
        ("Waived", waived),
        ("In progress", progress),
        ("Not applicable", na),
        ("No", no),
        ("Yes", yes),
    ):
        if any(k in v for k in keys):
            return label
    return "Other"


WAIVE = ("waived",)


def load_2025() -> pd.DataFrame:
    d = pd.read_csv(F2025, low_memory=False)
    for c in d.columns:
        if d[c].dtype == object:
            d[c] = clean(d[c])
    d["is_hi"] = d["is_high_impact"].eq("High-impact")
    h = d[d.is_hi].copy()

    out = pd.DataFrame(
        {
            "year": 2025,
            "agency": h["agency"],
            "agency_name": h["agency_name"],
            "use_id": h["id"],
            "use_case_name": h["use_case_name"],
            "bureau": h["agency_bureau"],
            "topic_area": h["topic_area"],
            "stage_raw": h["development_stage"],
            "impact_flag": h["is_high_impact"],
        }
    )
    out["stage"] = h["development_stage"].map(
        {
            "Deployed": "Deployed",
            "Pilot": "Pilot",
            "Pre-deployment": "Pre-deployment",
            "Retired": "Retired",
        }
    )
    out["in_use"] = out.stage.isin(["Deployed", "Pilot"])

    # Practice status, common vocabulary.
    out["p_testing"] = h.hi_testing_conducted.map(
        lambda v: status(v, yes=("yes",), progress=("progress",), waived=WAIVE)
    )
    out["p_impact_assessment"] = h.hi_assessment_completed.map(
        lambda v: status(v, yes=("yes",), progress=("progress",), waived=WAIVE)
    )
    out["p_independent_review"] = h.hi_independent_review.map(
        lambda v: status(v, yes=("review",), progress=("progress",), waived=WAIVE)
    )
    out["independent_reviewer"] = h.hi_independent_review.where(
        out.p_independent_review.eq("Yes")
    )
    out["p_monitoring"] = h.hi_ongoing_monitoring.map(
        lambda v: status(v, yes=("established", "yes"), progress=("progress", "progess"), waived=WAIVE)
    )
    # A few agencies pasted monitoring answers into the training column.
    out["p_training"] = h.hi_training_established.map(
        lambda v: status(v, yes=("established",), progress=("progress", "progess"), waived=WAIVE)
    )
    out["training_field_mismatch"] = h.hi_training_established.fillna("").str.contains("monitoring")
    out["p_failsafe"] = h.hi_failsafe_presence.map(
        lambda v: status(v, yes=("yes",), progress=("progress",), waived=WAIVE, na=("not applicable",))
    )
    out["p_appeal"] = h.hi_appeal_process.map(
        lambda v: status(
            v,
            yes=("established",),
            progress=("in-progress", "in progress"),
            waived=WAIVE,
            na=("not applicable",),
            no=("precluded",),
        )
    )
    out["appeal_raw"] = h.hi_appeal_process
    cons = h.hi_public_consultation.fillna("[]")
    out["p_consultation"] = cons.map(
        lambda v: "Blank"
        if v.strip() in ("[]", "")
        else status(v, yes=("testing", "solicitation", "hearing", "other"), progress=("progress",), waived=WAIVE)
    )
    out["p_extension"] = "Not asked"  # 2025 form reports per-practice status instead

    # Free text written by the agency that could describe oversight.
    out["txt_purpose"] = h.problem_solved
    out["txt_benefits"] = h.benefits
    out["txt_outputs"] = h.system_outputs
    out["txt_impacts"] = h.hi_potential_impacts
    out["txt_justification"] = h.HI_justification
    return out.reset_index(drop=True)


def load_2024() -> pd.DataFrame:
    names = pd.read_csv(F2024_V1, nrows=0, encoding_errors="replace").columns
    d = pd.read_csv(F2024, low_memory=False, encoding_errors="replace")
    # v2 has the same 62 columns in the same order as v1, with long headers.
    assert len(d.columns) == len(names)
    d.columns = names
    for c in d.columns:
        if d[c].dtype == object:
            d[c] = clean(d[c])
    imp = d["17_impact_type"].str.lower()
    h = d[imp.isin(["rights-impacting", "safety-impacting", "both"])].copy()

    out = pd.DataFrame(
        {
            "year": 2024,
            "agency": h["3_abr"],
            "agency_name": h["3_agency"],
            "use_id": pd.NA,
            "use_case_name": h["2_use_case_name"],
            "bureau": h["4_bureau"],
            "topic_area": h["8_topic_area"],
            "stage_raw": h["16_dev_stage"],
            "impact_flag": h["17_impact_type"].str.title(),
        }
    )
    out["stage"] = h["16_dev_stage"].map(
        {
            "Operation and Maintenance": "Deployed",
            "Implementation and Assessment": "Pilot",
            "Acquisition and/or Development": "Pre-deployment",
            "Initiated": "Pre-deployment",
            "Retired": "Retired",
        }
    )
    out["in_use"] = out.stage.isin(["Deployed", "Pilot"])

    out["p_extension"] = h["51_extension_request"].map(
        lambda v: status(v, yes=("yes",), no=("no",))
    )
    out["p_impact_assessment"] = h["52_impact_assessment"].map(
        lambda v: status(v, yes=("yes",), progress=("planned", "progress"), waived=WAIVE, no=("no",))
    )
    out["p_testing"] = h["53_real_world_testing"].map(
        lambda v: status(
            v,
            yes=("performance evaluation", "impact evaluation", "benchmark"),
            progress=("progress", "planned"),
            waived=WAIVE,
            no=("no testing", "not been tested"),
        )
    )
    out["p_independent_review"] = h["55_independent_eval"].map(
        lambda v: status(v, yes=("yes", "true"), progress=("progress", "planned"), waived=WAIVE, no=("no", "false"))
    )
    out["independent_reviewer"] = h["55_independent_eval"].where(
        out.p_independent_review.eq("Yes")
    )
    out["p_monitoring"] = h["56_monitor_postdeploy"].map(
        lambda v: status(
            v,
            yes=("intermittent", "automated", "established", "manually updated"),
            progress=("progress",),
            waived=WAIVE,
            no=("no monitoring",),
        )
    )
    out["p_training"] = "Not asked"
    out["p_failsafe"] = "Not asked"
    out["human_involvement_raw"] = h["57_autonomous_impact"]
    out["p_human_involvement"] = h["57_autonomous_impact"].map(
        lambda v: status(v, yes=("some individual decisions",), waived=WAIVE, no=("yes",), na=("fail-safe",))
    ).replace({"Not applicable": "Fail-safe only"})
    out["p_appeal"] = h["65_appeal_process"].map(
        lambda v: status(
            v,
            yes=("yes",),
            waived=WAIVE,
            no=("not operationally practical", "precludes"),
        )
    )
    out["appeal_raw"] = h["65_appeal_process"]
    out["p_consultation"] = h["63_stakeholder_consult"].map(
        lambda v: status(v, yes=("testing", "solicitation", "hearing", "feedback"), waived=WAIVE, no=("none of the above",))
    )
    out["p_notice"] = h["59_ai_notice"].map(
        lambda v: status(v, yes=("online", "in-person", "in person", "telephone", "email", "other"), waived=WAIVE, na=("n/a",), no=("none of the above",))
    )
    out["p_opt_out"] = h["67_opt_out"].map(
        lambda v: status(v, yes=("yes",), waived=WAIVE, no=("no",))
    )

    out["txt_purpose"] = h["11_purpose_benefits"]
    out["txt_outputs"] = h["12_outputs"]
    out["txt_impacts"] = h["54_key_risks"]
    out["txt_human_involvement"] = h["57_question_type"]
    out["txt_disparity"] = h["62_disparity_mitigation"]
    out["txt_no_appeal"] = h["66_no_appeal_reason"]
    out["txt_opt_out"] = h["67_question_type"]
    out["txt_testing"] = h["53_real_world_testing"]
    out["txt_monitoring"] = h["56_monitor_postdeploy"]
    return out.reset_index(drop=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    u25, u24 = load_2025(), load_2024()
    uses = pd.concat([u24.astype(object), u25.astype(object)], ignore_index=True)
    uses.insert(0, "row_id", [f"{y}-{i:04d}" for i, y in enumerate(uses.year)])
    uses.to_csv(OUT / "high_impact_uses.csv", index=False)
    print(f"2024 rights/safety-impacting: {len(u24)}  2025 high-impact: {len(u25)}")


if __name__ == "__main__":
    main()
