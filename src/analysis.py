"""Tables, figures and headline numbers for the write-up.

Run after prepare.py and code_rubric.py:  python src/analysis.py
"""
import json
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)

M = ["who", "override", "case", "metrics", "audits", "recourse", "checks"]
M_LABEL = {
    "who": "Who reviews",
    "override": "Can overrule the AI",
    "case": "Reviews each case",
    "metrics": "Tracks the review",
    "audits": "Tests across groups",
    "recourse": "Appeal for the person",
    "checks": "Independent check",
}

# Status colors (validated: blue / yellow / violet; gray is the neutral "not reported").
C_YES, C_PROG, C_NO, C_BLANK = "#257de0", "#f2a600", "#6a4ce2", "#c4c4c4"
INK, INK2 = "#191919", "#666666"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.size": 10,
    "axes.edgecolor": "#d0d0d0",
    "axes.labelcolor": INK2,
    "xtick.color": INK2,
    "ytick.color": INK,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def load():
    c = pd.read_csv(PROC / "coded_uses.csv", low_memory=False)
    c["in_use"] = c["in_use"].astype(bool)
    return c


def bucket(v):
    if v == "Yes":
        return "Yes"
    if v == "In progress":
        return "In progress"
    if v in ("Blank",) or pd.isna(v):
        return "Not reported"
    return "No / N.A. / waived"


ORDER = ["Yes", "In progress", "No / N.A. / waived", "Not reported"]
COLORS = dict(zip(ORDER, [C_YES, C_PROG, C_NO, C_BLANK]))

PRACTICES_2025 = [
    ("p_impact_assessment", "Impact assessment"),
    ("p_testing", "Pre-deployment testing"),
    ("p_independent_review", "Independent review"),
    ("p_monitoring", "Ongoing monitoring"),
    ("p_training", "Operator training"),
    ("p_failsafe", "Human oversight / fail-safe"),
    ("p_appeal", "Appeal process"),
    ("p_consultation", "Public consultation"),
]
PRACTICES_2024 = [
    ("p_impact_assessment", "Impact assessment"),
    ("p_testing", "Real-world testing"),
    ("p_independent_review", "Independent evaluation"),
    ("p_monitoring", "Ongoing monitoring"),
    ("p_human_involvement", "Human involvement in decisions"),
    ("p_notice", "Notice to people"),
    ("p_appeal", "Appeal / fallback"),
    ("p_opt_out", "Opt-out to a human"),
    ("p_consultation", "Consulting affected groups"),
]


def status_table(df, practices):
    rows = []
    for col, label in practices:
        b = df[col].map(bucket).value_counts()
        rows.append({"practice": label, **{k: int(b.get(k, 0)) for k in ORDER}})
    return pd.DataFrame(rows).set_index("practice")


def stacked(ax, tab, title, n):
    pct = tab.div(tab.sum(axis=1), axis=0) * 100
    y = range(len(pct))[::-1]
    left = pd.Series(0.0, index=pct.index)
    for k in ORDER:
        ax.barh(list(y), pct[k], left=left, color=COLORS[k], height=0.62, edgecolor="white", linewidth=1.5, label=k)
        for yi, (idx, v) in zip(y, pct[k].items()):
            if v >= 5:
                ax.text(left[idx] + v / 2, yi, f"{tab.loc[idx, k]}", ha="center", va="center",
                        fontsize=8.5, color="white" if k in ("Yes", "No / N.A. / waived") else INK)
        left += pct[k]
    ax.set_yticks(list(y))
    ax.set_yticklabels(pct.index)
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.set_title(f"{title}  (n = {n})", loc="left", fontsize=11, color=INK, fontweight="bold")
    ax.tick_params(axis="y", length=0)


def fig_practices(c):
    iu = c[c.in_use]
    t25 = status_table(iu[iu.year == 2025], PRACTICES_2025)
    t24 = status_table(iu[iu.year == 2024], PRACTICES_2024)
    fig, axes = plt.subplots(2, 1, figsize=(8.2, 7.6), gridspec_kw={"height_ratios": [9, 8]})
    stacked(axes[0], t24, "2024: rights- or safety-impacting uses in operation", int(t24.sum(axis=1).iloc[0]))
    stacked(axes[1], t25, "2025: high-impact uses deployed or piloted", int(t25.sum(axis=1).iloc[0]))
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 0.025))
    fig.text(0.01, -0.005, "Source: OMB consolidated AI use case inventories (2024 v2, 2025). Numbers in bars are use counts.",
             fontsize=7.5, color=INK2)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(FIG / "fig1_practice_status.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    return t24, t25


def fig_agencies(c):
    d = c[(c.year == 2025) & c.in_use].copy()
    d["appeal"] = d.p_appeal.map(bucket)
    tab = pd.crosstab(d.agency, d.appeal).reindex(columns=ORDER, fill_value=0)
    tab = tab.loc[tab.sum(axis=1).sort_values().index]
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    left = pd.Series(0, index=tab.index)
    for k in ORDER:
        ax.barh(tab.index, tab[k], left=left, color=COLORS[k], height=0.62, edgecolor="white", linewidth=1.5, label=k)
        left += tab[k]
    for i, (a, tot) in enumerate(tab.sum(axis=1).items()):
        ax.text(tot + 1, i, str(tot), va="center", fontsize=8.5, color=INK2)
    ax.set_title("Is there an appeal process? 2025 high-impact uses in operation, by agency", loc="left",
                 fontsize=11, color=INK, fontweight="bold")
    ax.set_xlabel("Number of uses")
    ax.tick_params(axis="y", length=0)
    ax.legend(frameon=False, loc="lower right")
    fig.text(0.01, -0.02, "Source: OMB 2025 consolidated AI use case inventory. VA's public inventory has no high-impact practice columns.",
             fontsize=7.5, color=INK2)
    fig.tight_layout()
    fig.savefig(FIG / "fig2_appeal_by_agency.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    return tab


def fig_rubric(c):
    iu = c[c.in_use]
    rows = []
    for m in M:
        rows.append({"measure": M_LABEL[m],
                     "described": iu[f"{m}_described"].mean(),
                     "claimed": iu[f"{m}_claimed"].mean(),
                     "share_described_2": (iu[f"{m}_described"] == 2).mean()})
    t = pd.DataFrame(rows).set_index("measure")
    fig, ax = plt.subplots(figsize=(8.2, 4.2))
    y = list(range(len(t)))[::-1]
    for yi, (lab, r) in zip(y, t.iterrows()):
        ax.plot([r.described, r.claimed], [yi, yi], color="#d0d0d0", lw=2, zorder=1)
    ax.scatter(t.claimed, y, s=110, color=C_YES, zorder=3, label="Any claim, including checkboxes", edgecolor="white", linewidth=1.5)
    ax.scatter(t.described, y, s=70, color=C_NO, zorder=3, label="Described in the agency's own words", edgecolor="white", linewidth=1.5)
    ax.set_yticks(y)
    ax.set_yticklabels(t.index)
    ax.set_xlim(-0.02, 2.02)
    ax.set_xticks([0, 0.5, 1, 1.5, 2])
    ax.set_xticklabels(["0\nnothing", "0.5", "1\npartial", "1.5", "2\nmeasurable"])
    ax.axvline(0, color="#e0e0e0", lw=0.8, zorder=0)
    ax.set_title(f"Average rubric score per measure (0 to 2), all {len(iu)} uses in operation, 2024 and 2025",
                 loc="left", fontsize=11, color=INK, fontweight="bold")
    ax.tick_params(axis="y", length=0)
    ax.legend(frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(FIG / "fig3_rubric_scores.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    return t


def numbers(c):
    n = {}
    y24, y25 = c[c.year == 2024], c[c.year == 2025]
    i24, i25 = y24[y24.in_use], y25[y25.in_use]
    n["n_2024_impacting"] = len(y24)
    n["n_2025_high_impact"] = len(y25)
    n["n_2024_in_use"] = len(i24)
    n["n_2025_in_use"] = len(i25)
    n["ext_2024"] = y24.p_extension.value_counts().to_dict()
    n["ext_2024_in_use"] = i24.p_extension.value_counts().to_dict()
    n["stage_2025"] = y25.stage.value_counts().to_dict()
    n["agency_2025"] = y25.agency.value_counts().to_dict()
    n["agency_2024"] = y24.agency.value_counts().to_dict()

    answered25 = i25[i25.p_appeal.ne("Blank")]
    n["answered_2025_in_use"] = len(answered25)
    n["not_reported_2025_in_use"] = int(i25.p_appeal.eq("Blank").sum())
    n["not_reported_2025_in_use_by_agency"] = i25[i25.p_appeal.eq("Blank")].agency.value_counts().to_dict()
    n["appeal_2025_in_use"] = i25.p_appeal.value_counts().to_dict()
    n["all_yes_2025"] = int(i25[[p for p, _ in PRACTICES_2025]].eq("Yes").all(axis=1).sum())
    n["all_yes_2025_by_agency"] = i25[i25[[p for p, _ in PRACTICES_2025]].eq("Yes").all(axis=1)].agency.value_counts().to_dict()
    n["any_in_progress_2025"] = int(i25[[p for p, _ in PRACTICES_2025]].eq("In progress").any(axis=1).sum())
    n["indep_reviewer_2025"] = i25.independent_reviewer.value_counts().to_dict()
    n["indep_reviewer_2024"] = i24.independent_reviewer.value_counts().to_dict()

    n["any_practice_answered_2024_in_use"] = int(i24[[p for p, _ in PRACTICES_2024]].ne("Blank").any(axis=1).sum())
    n["any_practice_answered_2024_in_use_by_agency"] = i24[i24[[p for p, _ in PRACTICES_2024]].ne("Blank").any(axis=1)].agency.value_counts().to_dict()
    n["human_involvement_2024_in_use"] = i24.human_involvement_raw.value_counts().to_dict()
    n["appeal_2024_in_use"] = i24.appeal_raw.value_counts().to_dict()

    # Rubric
    for k in ("described", "claimed"):
        n[f"grade_{k}"] = c[c.in_use].groupby("year")[f"grade_{k}"].value_counts().unstack(fill_value=0).to_dict("index")
        n[f"total_{k}_mean"] = c[c.in_use].groupby("year")[f"total_{k}"].mean().round(2).to_dict()
        n[f"total_{k}_max"] = c[c.in_use].groupby("year")[f"total_{k}"].max().to_dict()
    iu = c[c.in_use]
    n["share_named_role_or_any_human"] = round((iu.who_described >= 1).mean(), 3)
    n["share_override_explicit"] = round((iu.override_described == 2).mean(), 3)
    n["n_override_explicit"] = int((iu.override_described == 2).sum())
    n["share_case_any"] = round((iu.case_described >= 1).mean(), 3)
    n["n_metrics_review"] = int((iu.metrics_described == 2).sum())
    n["n_recourse_text"] = int((iu.recourse_described >= 1).sum())
    n["n_checks_text"] = int((iu.checks_described >= 1).sum())
    n["partly_claimed_by_agency"] = iu[iu.grade_claimed != "On paper"].groupby(["year", "agency"]).size().to_dict()
    n["partly_claimed_by_agency"] = {f"{k[0]} {k[1]}": v for k, v in n["partly_claimed_by_agency"].items()}

    # Boilerplate in the 2025 impacts answers
    imp = i25[i25.txt_impacts.notna()]
    n["impacts_answered_2025_in_use"] = len(imp)
    n["impacts_unique_2025_in_use"] = int(imp.txt_impacts.str.lower().str.strip().nunique())
    top = imp.txt_impacts.value_counts()
    n["impacts_top_2025"] = {"text": top.index[0], "n": int(top.iloc[0]),
                             "agency": imp[imp.txt_impacts == top.index[0]].agency.unique().tolist()}
    n["deferred_or_secret_2024_in_use"] = int((i24.deferred_text | i24.secrecy_text).sum())

    # VA 2024 boilerplate "FDA-cleared medical device"
    fda = c[c.text_all.fillna("").str.contains("FDA-cleared medical device to assist clinicians", regex=False)]
    n["va_fda_boilerplate"] = fda.groupby("year").size().to_dict()

    # Text length
    n["median_chars_text_in_use"] = iu.groupby("year").text_chars.median().to_dict()
    (PROC / "numbers.json").write_text(json.dumps(n, indent=1, default=str))
    return n


def link_years(c, threshold=0.9):
    """Match each 2024 impacting use to the most similar 2025 high-impact use
    name within the same agency (difflib ratio on normalized names)."""
    import difflib

    def key(x):
        return re.sub(r"[^a-z0-9]", "", str(x).lower())

    a, b = c[c.year == 2024], c[c.year == 2025].copy()
    b["k"] = b.use_case_name.map(key)
    pairs = []
    for _, r in a.iterrows():
        cand = b[b.agency == r.agency]
        if cand.empty:
            continue
        scores = cand.k.map(lambda k: difflib.SequenceMatcher(None, key(r.use_case_name), k).ratio())
        j = scores.idxmax()
        if scores[j] >= threshold:
            pairs.append({"row_24": r.row_id, "row_25": b.loc[j, "row_id"], "agency": r.agency,
                          "name_24": r.use_case_name, "name_25": b.loc[j, "use_case_name"], "match": round(scores[j], 3)})
    p = pd.DataFrame(pairs)
    x = c.set_index("row_id")
    for k in ("described", "claimed"):
        p[f"total_{k}_24"] = x.loc[p.row_24, f"total_{k}"].values
        p[f"total_{k}_25"] = x.loc[p.row_25, f"total_{k}"].values
    p["chars_24"] = x.loc[p.row_24, "text_chars"].values
    p["chars_25"] = x.loc[p.row_25, "text_chars"].values
    p["ext_24"] = x.loc[p.row_24, "p_extension"].values
    p["stage_24"] = x.loc[p.row_24, "stage"].values
    p["stage_25"] = x.loc[p.row_25, "stage"].values
    p["appeal_25"] = x.loc[p.row_25, "p_appeal"].values
    p.to_csv(PROC / "linked_2024_2025.csv", index=False)
    return p


def main():
    c = load()
    p = link_years(c)
    t24, t25 = fig_practices(c)
    tab = fig_agencies(c)
    rub = fig_rubric(c)
    n = numbers(c)
    both = p[p.stage_24.isin(["Deployed", "Pilot"]) & p.stage_25.isin(["Deployed", "Pilot"])]
    n["linked"] = {"pairs": len(p), "both_in_use": len(both),
                   "by_agency": both.agency.value_counts().to_dict(),
                   "described_mean_24": round(both.total_described_24.mean(), 2), "described_mean_25": round(both.total_described_25.mean(), 2),
                   "claimed_mean_24": round(both.total_claimed_24.mean(), 2), "claimed_mean_25": round(both.total_claimed_25.mean(), 2),
                   "described_down": int((both.total_described_25 < both.total_described_24).sum()),
                   "described_up": int((both.total_described_25 > both.total_described_24).sum()),
                   "ext_yes": int((p.ext_24 == "Yes").sum()),
                   "ext_yes_stage25": p[p.ext_24 == "Yes"].stage_25.value_counts().to_dict(),
                   "ext_yes_appeal25": p[p.ext_24 == "Yes"].appeal_25.value_counts().to_dict(),
                   "ext_yes_by_agency": p[p.ext_24 == "Yes"].agency.value_counts().to_dict()}
    (PROC / "numbers.json").write_text(json.dumps(n, indent=1, default=str))
    print(t24, t25, tab, rub.round(2), sep="\n\n")
    print(json.dumps(n, indent=1, default=str)[:6000])


if __name__ == "__main__":
    main()
